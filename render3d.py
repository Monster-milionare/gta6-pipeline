"""Render dos POVs em 3D "joguinho" (personagens redondinhos, low-poly), estilo serie de suspense.

Pipeline: voz (edge-tts) -> linha do tempo de planos de camera (cortes a cada ~2-3 s) -> motor
three.js em Chromium headless (pov3d/engine.html) renderiza cada quadro -> legenda palavra a
palavra + carta/UI + titulo (Pillow) -> ffmpeg -> mix com a trilha original.
Roda de graca no GitHub Actions (Chromium + SwiftShader, sem GPU).
"""
import base64
import re
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import config
import cenografo
import chamada_longo
import estilos
import musica
import musica_real
import render as R
import tts

W, H, FPS = config.W, config.H, config.FPS
MOTOR = config.BASE_DIR / "pov3d" / "engine.html"
FLAGS = ["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist", "--enable-unsafe-swiftshader"]
CORTE_MIN = 1.6
MUSICA_VOL = 0.30   # musica = 30% da voz (pedido do Andre)


def _cams_do_falante(quem, cena_cams):
    if quem in ("", "narrador", None):
        return cena_cams
    if quem == "prot":
        return ["eu-frente", "eu-lado"]
    if quem[1:].isdigit():
        n = quem[1:]
        return [f"f{n}c", f"f{n}"]
    return cena_cams


def _linha_do_tempo(cenas, tempos_cena, spans_por_cena=None):
    """Cada cena vira N planos. Com dialogo, cada fala ganha camera no PERSONAGEM que fala (boca mexendo);
    o narrador usa as cameras de cenario. Duracao minima de plano = CORTE_MIN."""
    shots = []
    for ci, (c, (a, b)) in enumerate(zip(cenas, tempos_cena)):
        spans = (spans_por_cena or {}).get(ci) or [(a, b, "narrador")]
        for si, (sa, sb, quem) in enumerate(spans):
            if si == 0:
                sa = a
            if si == len(spans) - 1:
                sb = b
            cams = _cams_do_falante(quem, c["cams"])
            dur = sb - sa
            n = max(1, min(len(cams), int(dur / CORTE_MIN)))
            cams = cams[:n]
            fal = c.get("falante", "")
            if quem not in ("", "narrador", None):
                fal = quem
            for i, cam in enumerate(cams):
                shots.append({"t0": sa + dur * i / n, "t1": sa + dur * (i + 1) / n, "amb": c["amb"], "cam": cam,
                              "falante": fal, "hora": c.get("hora"), "fx": c.get("fx", "")})
    shots[0]["t0"] = 0.0
    shots[-1]["t1"] = tempos_cena[-1][1] + 2.0
    return shots


# ---------------------------------------------------------------- overlays
def _fonte_carta(tam):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, tam)
    return ImageFont.load_default()


def _carta(linhas, mostrar_chars, titulo="Carta ao Rei D. Manuel"):
    """Pergaminho (a 'tela do celular' do Tiao): texto digitado aos poucos."""
    w, h = 820, 700
    im = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([34, 40, w + 34, h + 40], radius=34, fill=(0, 0, 0, 120))          # sombra
    d.rounded_rectangle([20, 20, w + 20, h + 20], radius=34, fill=(238, 220, 176, 250), outline=(120, 80, 40, 255), width=8)
    ft, fc = _fonte_carta(44), _fonte_carta(42)
    d.text((60, 52), titulo, font=ft, fill=(110, 40, 30, 255))
    d.line([(60, 120), (w - 20, 120)], fill=(120, 80, 40, 255), width=4)
    y, restante = 150, mostrar_chars
    for ln in linhas:
        if restante <= 0:
            break
        parte = ln[:restante]
        restante -= len(ln)
        d.text((60, y), parte, font=fc, fill=(50, 30, 20, 255))
        y += 62
    return im


def _barra_ep(ep, titulo):
    f1, f2 = R._fonte(60), R._fonte(46)
    w = 900
    im = Image.new("RGBA", (w, 190), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, 90], radius=36, fill=(255, 214, 10, 250), outline=(10, 8, 20, 255), width=6)
    bb = f1.getbbox(ep)
    d.text(((w - (bb[2] - bb[0])) // 2 - bb[0], 12 - bb[1] + 4), ep, font=f1, fill=(15, 10, 30, 255))
    t = R._texto_contorno(titulo.upper(), 70, (255, 255, 255), 8)
    if t.width > w:
        k = w / t.width
        t = t.resize((int(t.width * k), int(t.height * k)), Image.LANCZOS)
    im.alpha_composite(t, ((w - t.width) // 2, 100))
    return im


def _cartao_longo(chamada):
    """Cartao final: aponta para o video longo sobre o mesmo assunto."""
    w = 940
    f1 = R._fonte(58)
    im = Image.new("RGBA", (w, 330), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, 120], radius=40, fill=(229, 32, 32, 252), outline=(255, 255, 255, 255), width=7)
    txt = "VÍDEO COMPLETO NO CANAL"
    bb = f1.getbbox(txt)
    d.text(((w - (bb[2] - bb[0])) // 2 - bb[0] + 34, 60 - (bb[3] - bb[1]) // 2 - bb[1]), txt, font=f1, fill=(255, 255, 255, 255))
    d.polygon([(90, 36), (90, 84), (132, 60)], fill=(255, 255, 255, 255))
    if chamada:
        t = R._texto_contorno(chamada.upper(), 74, (255, 214, 10), 9)
        if t.width > w:
            k = w / t.width
            t = t.resize((int(t.width * k), int(t.height * k)), Image.LANCZOS)
        im.alpha_composite(t, ((w - t.width) // 2, 142))
    sub = R._texto_contorno("ASSISTE NA ABA VÍDEOS DO CANAL", 46, (255, 255, 255), 7)
    im.alpha_composite(sub, ((w - sub.width) // 2, 248))
    return im


def _cartao_inscreva(formato):
    """Pilula vermelha 'INSCREVA-SE' com sino + a promessa do proximo video (conversao de inscritos)."""
    w = 820
    f1 = R._fonte(62)
    im = Image.new("RGBA", (w, 230), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, 116], radius=58, fill=(229, 32, 32, 252), outline=(255, 255, 255, 255), width=7)
    d.rounded_rectangle([30, 30, 104, 86], radius=16, fill=(255, 255, 255, 255))   # simbolo de "play"
    d.polygon([(58, 44), (58, 72), (82, 58)], fill=(229, 32, 32, 255))
    txt = "INSCREVA-SE"
    bb = f1.getbbox(txt)
    d.text(((w - (bb[2] - bb[0])) // 2 - bb[0] + 40, 58 - (bb[3] - bb[1]) // 2 - bb[1]), txt, font=f1, fill=(255, 255, 255, 255))
    sub = {"escolha": "A MAIS VOTADA VIRA A PARTE 2", "quem-venceria": "TODO DIA UM DUELO NOVO",
           "futuro": "TODO DIA UM FUTURO NOVO", "serie": "A MAIS VOTADA É O DIA DE AMANHÃ"}.get(formato, "TODO DIA UMA HISTÓRIA NOVA")
    t = R._texto_contorno(sub, 52, (255, 214, 10), 8)
    if t.width > w:
        k = w / t.width
        t = t.resize((int(t.width * k), int(t.height * k)), Image.LANCZOS)
    im.alpha_composite(t, ((w - t.width) // 2, 128))
    return im


# ---------------------------------------------------------------- render
def _borrao(frame, forca):
    """Borrao de movimento horizontal (chicote de camera)."""
    k = int(9 + forca * 70) | 1
    ker = np.zeros((1, k), np.float32)
    ker[0, :] = 1.0 / k
    return cv2.filter2D(frame, -1, ker)


def render_pov3d(conteudo: dict, out_path: Path, estilo_nome: str | None = None, fake_tts: bool = False,
                 largura: int | None = None):
    from playwright.sync_api import sync_playwright
    import os
    import diretor
    import sfx as SFX
    work = config.OUT_DIR / f"_work_{conteudo['id']}"
    work.mkdir(parents=True, exist_ok=True)
    estilo = estilos.ESTILOS[estilo_nome or conteudo.get("estilo") or "sepia"]
    conteudo = cenografo.preparar(conteudo)
    cenas = conteudo["cenas"]

    sintetizar = tts.synthesize_sentences
    if fake_tts or os.environ.get("CANAL_FAKE_TTS") == "1":
        import tts_fake
        sintetizar = tts_fake.synthesize_sentences
    import vozes
    try:   # narrador alterna: um video voz masculina, o seguinte feminina (conta os videos ja publicados)
        import json as _json
        n_pub = len(_json.loads((config.STATE_DIR / "videos.json").read_text(encoding="utf-8")))
    except Exception:
        n_pub = R.hash_seed(conteudo["id"], 1, 1)
    feminino = conteudo.get("narradora") if conteudo.get("narradora") is not None else bool(n_pub % 2)
    elenco_vozes = vozes.Elenco(conteudo.get("elenco") or {}, semente=conteudo["id"], feminino=feminino, n_pub=n_pub)
    print(f"[render3d] narracao: voz {'feminina' if feminino else 'masculina'} ({elenco_vozes.narrador[0]})", flush=True)
    P = diretor.planejar(conteudo, sintetizar, elenco_vozes, work)
    import qualidade
    Q = qualidade.avaliar(conteudo, P)
    for a in Q["avisos"]:
        print(f"[qualidade] aviso: {a}", flush=True)
    if Q["erros"] and not os.environ.get("PLANOB_IGNORAR_QUALIDADE"):
        raise SystemExit("[qualidade] video barrado antes do render: " + " | ".join(Q["erros"]))
    env, dur_voz, tempos_cena = P["env"], P["dur_voz"], P["tempos_cena"]
    shots, legendas = P["shots"], P["legendas"]
    longo = chamada_longo.info(conteudo)
    total = dur_voz + (3.4 if longo else 0.8)     # rabo curto: o Short reinicia logo (loop) em vez de 1,6 s de tela parada
    cartao_longo = _cartao_longo(longo["chamada"]) if longo else None
    t_cta, cartao_cta = None, None
    if cartao_longo is None and len(tempos_cena) >= 2:
        # pedido de inscricao na ultima cena (a do voto), com o sino de notificacao
        t_cta = max(tempos_cena[-1][0], dur_voz * 0.6)
        cartao_cta = _cartao_inscreva(conteudo.get("formato", ""))
        P["sfx"] = sorted(list(P["sfx"]) + [(t_cta + 0.05, "sino")])
    cel = _celular_plano(conteudo, tempos_cena, dur_voz)     # SERIE2D:celular - mensagens da Bia na tela
    for c_ in cel:
        for tm_, _ in c_["tempos"]:
            P["sfx"] = sorted(list(P["sfx"]) + [(tm_, "plim")])
    if cartao_cta is not None and cel:        # o botao de inscricao espera o celular do fim sair da tela
        fim_cel = max((c_["t1"] for c_ in cel if c_["t0"] <= t_cta + 0.5 <= c_["t1"] + 3), default=None)
        if fim_cel and fim_cel > t_cta:
            P["sfx"] = sorted([x for x in P["sfx"] if not (x[1] == "sino" and abs(x[0] - (t_cta + 0.05)) < 0.01)] + [(fim_cel + 0.05, "sino")])
            t_cta = fim_cel
    nframes = int(total * FPS)

    segmentos = musica_real.plano_por_cenas([c for c, _ in P["climas"]], [t for _, t in P["climas"]], estilo.musica)
    music_wav = work / "musica.wav"
    faixas = musica_real.gerar(total + 1, segmentos, str(music_wav), seed=R.hash_seed(conteudo["id"], 9, 9))
    if faixas is None:
        musica.gerar(total + 2, estilo.musica, str(music_wav), seed=R.hash_seed(conteudo["id"], 9, 9))
    sfx_wav = work / "sfx.wav"
    n_sfx = SFX.gerar_trilha(P["sfx"], total, str(sfx_wav), seed=R.hash_seed(conteudo["id"], 3, 3))
    print(f"[render3d] {len(shots)} planos, {len(P['eventos'])} eventos, {len(P['acoes'])} acoes, {n_sfx} efeitos", flush=True)

    video_tmp = work / "video.mp4"
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", str(video_tmp)], stdin=subprocess.PIPE)

    vig = R._vinheta(0.55)
    ep = conteudo.get("episodio") or {"e-se": "E SE...?", "voce-acorda": "VOCÊ ACORDA EM...", "quem-venceria": "QUEM VENCERIA?", "debate": "QUEM TEM RAZÃO?",
                                       "pov": "POV", "escolha": "VOCÊ ESCOLHE", "futuro": "VOCÊ ACORDA NO FUTURO"}.get(conteudo.get("formato", "e-se"), "30 DIAS PRA MUDAR")   # SERIE2D:chip3d
    barra = _barra_ep(ep, conteudo.get("titulo_curto") or conteudo["titulo"])
    uis = [(tempos_cena[i], c["ui"]) for i, c in enumerate(cenas) if c.get("ui")]
    leg_idx = 0
    motor_2d = conteudo.get("motor") == "2d"

    with sync_playwright() as pw:
        br = pw.chromium.launch(args=FLAGS)
        pg = br.new_page(viewport={"width": W, "height": H})
        pg.goto((MOTOR.parent / ("engine2d.html" if motor_2d else MOTOR.name)).resolve().as_uri())
        pg.wait_for_timeout(600)
        if conteudo.get("elenco"):
            pg.evaluate("e => window.setElenco(e)", conteudo["elenco"])
        pg.evaluate("s => window.setShots(s)", shots)
        pg.evaluate("tl => window.setTimeline && window.setTimeline(tl)",
                    {"eventos": P["eventos"], "acoes": P["acoes"], "pov": P["pov"], "maosCor": conteudo.get("maos_cor"),
                     "presenca": P.get("presenca")})
        for fi in range(nframes):
            t = fi / FPS
            amp = float(env[min(fi, len(env) - 1)]) if fi < len(env) else 0.0
            dados = pg.evaluate("([t, a]) => window.frame(t, a)", [t, amp])
            buf = np.frombuffer(base64.b64decode(dados.split(",", 1)[1]), np.uint8)
            frame = cv2.cvtColor(cv2.imdecode(buf, cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
            if frame.shape[1] != W:
                frame = cv2.resize(frame, (W, H), interpolation=cv2.INTER_LANCZOS4)
            frame = cv2.multiply(frame, vig, scale=1 / 255.0)

            # chicote de camera: borrao de movimento no comeco do plano
            for s in shots:
                if s["t0"] <= t < s["t1"]:
                    if s.get("mov") == "chicote" and t - s["t0"] < 0.22 and s["t0"] > 0.1:
                        frame = _borrao(frame, 1 - (t - s["t0"]) / 0.22)
                    if s.get("transicao") == "porta" and t - s["t0"] < 0.75:
                        frame = R.porta_abrindo(frame.copy(), (t - s["t0"]) / 0.75)
                    break

            # carta (UI dentro da cena)
            for (a, b), ui in uis:
                if a - 0.1 <= t <= b + 0.5:
                    linhas = ui["linhas"]
                    total_ch = sum(len(x) for x in linhas)
                    prog = min(1.0, max(0.0, (t - a) / max(0.5, (b - a) * 0.7)))
                    im = _carta(linhas, int(total_ch * prog), ui.get("titulo", "Carta ao Rei D. Manuel"))
                    ent = min(1.0, (t - a + 0.1) / 0.25)
                    _off = int((1 - ent) * 140)
                    R._blit(frame, im, (W - im.width) // 2, int(H * 0.30) + _off, opac=min(1.0, ent))
                    break

            # carimbo de ano / data
            for ci, (cena, (a0, b0)) in enumerate(zip(cenas, tempos_cena)):
                if cena.get("ano") and a0 <= t < a0 + 2.4:
                    spr = R._carimbo_ano(str(cena["ano"]))
                    ent = min(1.0, (t - a0) / 0.25)
                    k = 0.55 + 0.45 * (1 - (1 - ent) ** 3) if ent < 1 else 1.0
                    im = spr.resize((int(spr.width * k), int(spr.height * k)), Image.BILINEAR)
                    sai = min(1.0, (a0 + 2.4 - t) / 0.3)
                    R._blit(frame, im, (W - im.width) // 2, int(H * 0.52), opac=min(ent, sai))
                    break

            # chip do episodio + titulo (primeiros 3 s)
            if t < 3.2:
                ent = min(1.0, t / 0.3)
                sai = min(1.0, (3.2 - t) / 0.35)
                R._blit(frame, barra, (W - barra.width) // 2, int(H * 0.06) + int((1 - ent) * -90), opac=min(ent, sai))

            # legenda palavra a palavra: SO durante a fala, um bloco por vez, nunca misturando falas
            leg_idx, bl = diretor.legenda_em(legendas, t, leg_idx)
            if bl is not None:
                ws = bl["palavras"]
                ativa = 0
                for j, w in enumerate(ws):
                    if t >= w[1] - 0.02:
                        ativa = j
                spr = R._chunk_sprite(tuple(x[0] for x in ws), ativa, (255, 214, 10), None, 96)
                pop = 1.0 + 0.12 * max(0.0, 1 - (t - ws[ativa][1]) / 0.12)
                sai = min(1.0, (bl["t1"] - t) / 0.08)
                im = spr if pop < 1.01 else spr.resize((int(spr.width * pop), int(spr.height * pop)), Image.BILINEAR)
                R._blit(frame, im, (W - im.width) // 2, int(H * (0.235 if t < 3.2 else 0.17)) - im.height // 2, opac=max(0.0, sai))

            # chamada final para o video longo (ultimos ~3.7 s)
            if cartao_longo is not None and t >= dur_voz - 0.3:
                ent = min(1.0, (t - (dur_voz - 0.3)) / 0.3)
                k = 0.7 + 0.3 * (1 - (1 - ent) ** 3)
                pulso = 1.0 + 0.03 * np.sin(t * 7)
                im = cartao_longo.resize((int(cartao_longo.width * k * pulso), int(cartao_longo.height * k * pulso)), Image.BILINEAR)
                R._blit(frame, im, (W - im.width) // 2, int(H * 0.56), opac=ent)

            if cartao_cta is not None and t >= t_cta:
                ent = min(1.0, (t - t_cta) / 0.25)
                k = (0.6 + 0.4 * (1 - (1 - ent) ** 3)) * (1.0 + 0.035 * np.sin((t - t_cta) * 8))
                im = cartao_cta.resize((int(cartao_cta.width * k), int(cartao_cta.height * k)), Image.BILINEAR)
                R._blit(frame, im, (W - im.width) // 2, int(H * 0.66), opac=ent)

            cel_on = any(c_["t0"] - 0.1 <= t <= c_["t1"] + 0.2 for c_ in cel)
            if conteudo.get("serie") and not cel_on:      # SERIE2D:hud - dia + barras que mudam no fim do episodio
                hud = _hud_serie(conteudo["serie"], t, tempos_cena[-1][0] if tempos_cena else dur_voz)
                R._blit(frame, hud, W - hud.width - 18, int(H * 0.30), opac=min(1.0, max(0.0, (t - 0.4) / 0.4)))
            for c_ in cel:
                if c_["t0"] <= t <= c_["t1"]:
                    im_, ent_ = _celular_quadro(c_, t)
                    R._blit(frame, im_, (W - im_.width) // 2, int(H * 0.34) + int((1 - ent_) * 700), opac=min(1.0, ent_ * 1.4))
            cv2.rectangle(frame, (0, 0), (int(W * fi / nframes), 10), (255, 214, 10), -1)
            if t > 3.2:
                h_im = R._texto_contorno(R.HANDLE, 40, (255, 255, 255), 6)
                R._blit(frame, h_im, W - h_im.width - 20, 36, opac=0.8)
            proc.stdin.write(frame.tobytes())
            if fi % 150 == 0:
                print(f"[render3d] quadro {fi}/{nframes}", flush=True)
        br.close()
    proc.stdin.close()
    proc.wait()

    # voz 100%, musica 30% com ducking leve sob a voz, efeitos por cima
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(video_tmp), "-i", str(work / "voz.wav"), "-i", str(music_wav), "-i", str(sfx_wav),
         "-filter_complex",
         "[1:a]aresample=44100,aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-1.5:LRA=9,apad,asplit=2[v][vk];"
         f"[2:a]aresample=44100,aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-1.5:LRA=9,volume={MUSICA_VOL * 1.25:.3f}[m0];"
         "[m0][vk]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=350[m];"
         "[3:a]aresample=44100,aformat=channel_layouts=stereo,volume=0.9[s];"
         "[v][m][s]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95[a]",
         "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.2f}", str(out_path)],
        check=True)
    creditos = [f for f in (faixas or []) if isinstance(f, tuple)]
    return {"duracao": total, "estilo": estilo.nome, "faixas": faixas, "creditos": creditos}


# SERIE2D: HUD e celular da serie "30 Dias Pra Mudar"
_HUD_ROT = [("chance", "BIA", (255, 92, 140), "%"), ("forma", "FORMA", (90, 210, 120), "%"), ("moral", "MORAL", (255, 196, 40), "%"),
            ("grana", "GRANA", (120, 190, 255), "R$")]


def _hud_serie(info, t, t_fim):
    """Caixa com DIA X/30 e 4 barras. As barras andam de "antes" para "depois" no comeco da ultima cena."""
    w, lin = 300, 58
    im = Image.new("RGBA", (w, 70 + lin * len(_HUD_ROT) + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, im.height - 1], radius=24, fill=(12, 10, 24, 185), outline=(255, 255, 255, 110), width=3)
    tit = R._texto_contorno(f"DIA {info.get('dia', 1)}/30", 52, (255, 214, 10), 6)
    im.alpha_composite(tit, ((w - tit.width) // 2, 6))
    k = min(1.0, max(0.0, (t - t_fim) / 1.2))
    k = k * k * (3 - 2 * k)
    f = R._fonte(27)
    antes, depois = info.get("antes", {}), info.get("depois", info.get("antes", {}))
    for i, (ch, rot, cor, un) in enumerate(_HUD_ROT):
        a0, a1 = float(antes.get(ch, 0)), float(depois.get(ch, antes.get(ch, 0)))
        v = a0 + (a1 - a0) * k
        y = 70 + i * lin
        d.text((16, y), rot, font=f, fill=(255, 255, 255, 255))
        val = (f"R$ {int(round(v))}" if un == "R$" else f"{int(round(v))}%")
        bb = f.getbbox(val)
        d.text((w - 16 - (bb[2] - bb[0]), y), val, font=f, fill=(255, 255, 255, 255))
        d.rounded_rectangle([16, y + 33, w - 16, y + 47], radius=7, fill=(255, 255, 255, 50))
        frac = max(0.0, min(1.0, v / (1000.0 if un == "R$" else 100.0)))
        if frac > 0:
            d.rounded_rectangle([16, y + 33, 16 + int((w - 32) * frac), y + 47], radius=7, fill=cor + (255,))
        if k > 0.05 and abs(a1 - a0) >= 0.5:
            dif = a1 - a0
            txt = (f"{'+' if dif > 0 else '-'}R$ {int(abs(dif))}" if un == "R$" else f"{'+' if dif > 0 else ''}{int(dif)}")
            sp = R._texto_contorno(txt, 32, (90, 230, 120) if dif > 0 else (255, 80, 80), 5)
            im.alpha_composite(sp, (w - sp.width - 110, y - 2))
    return im


def _celular_plano(conteudo, tempos_cena, dur_voz):
    """conteudo["celular"] = [{"quando": 0.2 | "fim" | "cena:N", "de": "B.", "msgs": ["oi", "..."], "eu": [indices do Ze]}].
    Cada mensagem chega com "digitando..." antes (0.7 s) e fica na tela; o bloco some 1.2 s depois da ultima."""
    out = []
    for c in conteudo.get("celular") or []:
        q = c.get("quando", 0.2)
        if q == "fim":
            t0 = tempos_cena[-1][0] if tempos_cena else max(0.0, dur_voz - 4)
        elif isinstance(q, str) and q.startswith("cena:"):
            i = int(q.split(":")[1])
            t0 = tempos_cena[min(i, len(tempos_cena) - 1)][0] if tempos_cena else 0.2
        else:
            t0 = float(q)
        msgs = c.get("msgs") or []
        passo = float(c.get("passo", 1.15))
        tempos = [(t0 + 0.7 + i * passo, m) for i, m in enumerate(msgs)]
        t1 = float(c.get("ate", (tempos[-1][0] if tempos else t0) + float(c.get("fica", 2.4 if q == "fim" else 1.6))))
        out.append({"t0": t0, "t1": t1, "de": c.get("de", "B."), "tempos": tempos, "eu": set(c.get("eu") or []),
                    "status": c.get("status", "online"), "revelado": c.get("revelado", "")})
    return out


def _celular_quadro(c, t):
    """Celular (mockup generico, sem marca) com o chat. Retorna (imagem RGBA, entrada 0..1)."""
    w, h = 700, 860
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=64, fill=(18, 18, 22, 255))
    d.rounded_rectangle([14, 14, w - 15, h - 15], radius=52, fill=(236, 229, 221, 255))
    d.rounded_rectangle([14, 14, w - 15, 150], radius=52, fill=(42, 40, 64, 255))
    d.rectangle([14, 100, w - 15, 150], fill=(42, 40, 64, 255))
    d.rounded_rectangle([w // 2 - 70, 26, w // 2 + 70, 44], radius=9, fill=(8, 8, 10, 255))
    # foto do contato: silhueta com "?"
    d.ellipse([40, 64, 112, 136], fill=(90, 40, 110, 255))
    d.ellipse([60, 74, 92, 106], fill=(20, 10, 30, 255))
    d.pieslice([48, 100, 104, 156], 180, 360, fill=(20, 10, 30, 255))
    q = R._texto_contorno("?", 40, (255, 122, 192), 4)
    im.alpha_composite(q, (76 - q.width // 2, 70))
    f_nome, f_st, f_msg = R._fonte(48), R._fonte(30), R._fonte(46)
    d.text((130, 66), c["de"], font=f_nome, fill=(255, 255, 255, 255))
    chegou = [(tm, m) for tm, m in c["tempos"] if t >= tm]
    digitando = any(tm - 0.7 <= t < tm for tm, _ in c["tempos"])
    st = "digitando..." if digitando else c["status"]
    d.text((130, 112), st, font=f_st, fill=(140, 230, 160, 255) if digitando else (200, 200, 220, 255))
    # baloes (de baixo pra cima: o mais novo embaixo)
    y = h - 60
    blocos = []
    for i, (tm, m) in reversed(list(enumerate(chegou))):
        linhas = _quebra(m, f_msg, 520)
        bh = 26 + 56 * len(linhas)
        bw = max(f_msg.getbbox(l)[2] for l in linhas) + 44
        eu = i in c["eu"]
        y -= bh + 16
        if y < 170:
            break
        pop = min(1.0, (t - tm) / 0.18)
        blocos.append((y, bh, bw, linhas, eu, pop))
    if digitando:
        y -= 76
        blocos.append((y, 60, 120, None, False, 1.0))
    for (y, bh, bw, linhas, eu, pop) in blocos:
        x0 = w - 40 - bw if eu else 40
        cor = (210, 248, 196, 255) if eu else (255, 255, 255, 255)
        d.rounded_rectangle([x0, y, x0 + bw, y + bh], radius=24, fill=cor)
        if linhas is None:
            for k in range(3):
                a = 0.4 + 0.6 * abs(((t * 3 + k * 0.33) % 1) - 0.5) * 2
                d.ellipse([x0 + 22 + k * 30, y + 20, x0 + 42 + k * 30, y + 40], fill=(120, 120, 130, int(255 * a)))
            continue
        for j, l in enumerate(linhas):
            d.text((x0 + 22, y + 10 + j * 56), l, font=f_msg, fill=(20, 20, 24, int(255 * pop)))
    ent = min(1.0, (t - c["t0"]) / 0.35)
    ent = 1 - (1 - ent) ** 3
    sai = min(1.0, max(0.0, (c["t1"] - t) / 0.3))
    return im, min(ent, sai)


def _quebra(txt, fonte, larg):
    pal, linhas, cur = txt.split(), [], ""
    for p in pal:
        tst = (cur + " " + p).strip()
        if fonte.getbbox(tst)[2] > larg and cur:
            linhas.append(cur)
            cur = p
        else:
            cur = tst
    if cur:
        linhas.append(cur)
    return linhas or [""]
