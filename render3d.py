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
import config   # NFI:config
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
           "futuro": "TODO DIA UM FUTURO NOVO", "serie": "A MAIS VOTADA É O DIA DE AMANHÃ"}   # SERIE:cta.get(formato, "TODO DIA UMA HISTÓRIA NOVA")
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
    estilo = estilos.ESTILOS.get(estilo_nome or conteudo.get("estilo") or "sepia") or estilos.ESTILOS["sepia"]
    conteudo = cenografo.preparar(conteudo)
    cenas = conteudo["cenas"]

    sintetizar = tts.synthesize_sentences
    if fake_tts or os.environ.get("PLANOB_FAKE_TTS") == "1":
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
    lim = getattr(config, "DURACAO_MAX_SHORT", 0)
    if lim and conteudo.get("formato") != "longo" and P["dur_voz"] > lim + 1.0 and sintetizar is tts.synthesize_sentences:
        # Short de 30 a 40 s DE VERDADE (medido no audio pronto): passou, a voz inteira fala mais rapido e refaz o plano
        extra = min(22, int((P["dur_voz"] / (lim - 1.0) - 1) * 100) + 2)
        print(f"[render3d] fala com {P['dur_voz']:.1f}s (limite {lim:.0f}s): refazendo a voz {extra}% mais rapida", flush=True)
        tts.RATE_EXTRA = extra
        try:
            P = diretor.planejar(conteudo, sintetizar, elenco_vozes, work)
        finally:
            tts.RATE_EXTRA = 0
        print(f"[render3d] fala agora com {P['dur_voz']:.1f}s", flush=True)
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
                                       "pov": "POV", "escolha": "VOCÊ ESCOLHE", "futuro": "VOCÊ ACORDA NO FUTURO", "nao-faca": "NÃO FAÇA ISSO"}.get(conteudo.get("formato", "e-se"), "PLANO B")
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

            # NFI:overlay - humor: faixa "REGRA No 1", carimbo "NAO FACA ISSO" e tarja "CENSURADO", por batida
            if getattr(config, "CANAL_HUMOR", False):
                frame = _humor_overlay(frame, t, P["beats"])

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

            if conteudo.get("serie"):      # SERIE:hud - dia + barras que mudam no fim do episodio
                hud = _hud_serie(conteudo["serie"], t, tempos_cena[-1][0] if tempos_cena else dur_voz)
                R._blit(frame, hud, W - hud.width - 18, int(H * 0.30), opac=min(1.0, max(0.0, (t - 0.4) / 0.4)))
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

# NFI: sprites do canal de humor
from functools import lru_cache as _lru


@_lru(maxsize=16)
def _faixa_regra(texto):
    f = R._fonte(86)
    bb = f.getbbox(texto)
    w, h = bb[2] - bb[0] + 90, 150
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(18, 10), (w - 1, 0), (w - 18, h - 12), (0, h - 1)], fill=(255, 214, 10, 250), outline=(10, 8, 20, 255))
    for x in range(-h, w, 46):
        d.line([(x, h - 6), (x + 24, h - 6)], fill=(10, 8, 20, 255), width=8)
    d.text((45 - bb[0], 22 - bb[1]), texto, font=f, fill=(15, 10, 30, 255))
    return im.rotate(-3, expand=True, resample=Image.BICUBIC)


@_lru(maxsize=8)
def _carimbo_nao(texto):
    f = R._fonte(150)
    linhas = texto.split("|") if "|" in texto else ([texto] if len(texto) < 9 else [" ".join(texto.split()[:-1]), texto.split()[-1]])
    larg = max(f.getbbox(x)[2] - f.getbbox(x)[0] for x in linhas)
    w, h = larg + 130, 175 * len(linhas) + 80
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cor = (220, 20, 30, 235)
    d.rounded_rectangle([6, 6, w - 7, h - 7], radius=26, outline=cor, width=14)
    d.rounded_rectangle([22, 22, w - 23, h - 23], radius=18, outline=cor, width=5)
    for i, x in enumerate(linhas):
        bb = f.getbbox(x)
        d.text(((w - (bb[2] - bb[0])) // 2 - bb[0], 42 + i * 175 - bb[1]), x, font=f, fill=cor)
    return im.rotate(12, expand=True, resample=Image.BICUBIC)


def _humor_overlay(frame, t, beats):
    for x in beats:
        b, a, t1 = x["b"], x["a"], x["t1"]
        if b.get("censura") and a <= t < t1 + 0.15:          # tarja pixelada no meio do quadro (onde o Jorginho apronta)
            y0, y1, x0, x1 = int(H * 0.40), int(H * 0.80), int(W * 0.12), int(W * 0.88)
            reg = frame[y0:y1, x0:x1]
            peq = cv2.resize(reg, (max(1, (x1 - x0) // 34), max(1, (y1 - y0) // 34)), interpolation=cv2.INTER_AREA)
            frame[y0:y1, x0:x1] = cv2.resize(peq, (x1 - x0, y1 - y0), interpolation=cv2.INTER_NEAREST)
            tag = R._texto_contorno("CENSURADO", 84, (255, 255, 255), 10)
            fundo = Image.new("RGBA", (tag.width + 50, tag.height + 24), (10, 10, 12, 235))
            fundo.alpha_composite(tag, (25, 12))
            R._blit(frame, fundo, (W - fundo.width) // 2, (y0 + y1) // 2 - fundo.height // 2, opac=1.0)
        if b.get("regra") and a <= t < a + 2.2:
            im = _faixa_regra(str(b["regra"]).upper())
            ent = min(1.0, (t - a) / 0.18)
            sai = min(1.0, (a + 2.2 - t) / 0.25)
            R._blit(frame, im, (W - im.width) // 2 + int((1 - ent) * -W), int(H * 0.30), opac=min(1.0, sai))
        if b.get("carimbo") and a + 0.15 <= t < t1 + 0.6:
            im = _carimbo_nao("NÃO FAÇA ISSO" if b["carimbo"] is True else str(b["carimbo"]).upper())
            u = min(1.0, (t - a - 0.15) / 0.16)
            k = 1.9 - 0.9 * u                                  # bate na tela: comeca grande e "carimba"
            spr = im.resize((max(1, int(im.width * k * 0.92)), max(1, int(im.height * k * 0.92))), Image.BILINEAR)
            R._blit(frame, spr, (W - spr.width) // 2, int(H * 0.5) - spr.height // 2, opac=min(1.0, 0.4 + u))
    return frame


# SERIE: HUD da serie "30 Dias Pra Mudar"
_HUD_ROT = [("chance", "BIA", (255, 92, 140), "%"), ("forma", "FORMA", (90, 210, 120), "%"), ("moral", "MORAL", (255, 196, 40), "%"),
            ("grana", "GRANA", (120, 190, 255), "R$")]


def _hud_serie(info, t, t_fim):
    """Caixa com DIA X/30 e 4 barras. As barras andam de "antes" para "depois" no comeco da ultima cena."""
    w, lin = 330, 64
    im = Image.new("RGBA", (w, 74 + lin * len(_HUD_ROT) + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, im.height - 1], radius=26, fill=(12, 10, 24, 190), outline=(255, 255, 255, 120), width=3)
    tit = R._texto_contorno(f"DIA {info.get('dia', 1)}/30", 56, (255, 214, 10), 6)
    im.alpha_composite(tit, ((w - tit.width) // 2, 6))
    k = min(1.0, max(0.0, (t - t_fim) / 1.2))
    k = k * k * (3 - 2 * k)
    f = R._fonte(30)
    antes, depois = info.get("antes", {}), info.get("depois", info.get("antes", {}))
    for i, (ch, rot, cor, un) in enumerate(_HUD_ROT):
        a0, a1 = float(antes.get(ch, 0)), float(depois.get(ch, antes.get(ch, 0)))
        v = a0 + (a1 - a0) * k
        y = 76 + i * lin
        d.text((18, y), rot, font=f, fill=(255, 255, 255, 255))
        val = (f"R$ {int(round(v))}" if un == "R$" else f"{int(round(v))}%")
        bb = f.getbbox(val)
        d.text((w - 18 - (bb[2] - bb[0]), y), val, font=f, fill=(255, 255, 255, 255))
        d.rounded_rectangle([18, y + 36, w - 18, y + 52], radius=8, fill=(255, 255, 255, 50))
        frac = max(0.0, min(1.0, v / (1000.0 if un == "R$" else 100.0)))
        if frac > 0:
            d.rounded_rectangle([18, y + 36, 18 + int((w - 36) * frac), y + 52], radius=8, fill=cor + (255,))
        if k > 0.05 and abs(a1 - a0) >= 0.5:
            dif = a1 - a0
            txt = (f"{'+' if dif > 0 else '-'}R$ {int(abs(dif))}" if un == "R$" else f"{'+' if dif > 0 else ''}{int(dif)}")
            sp = R._texto_contorno(txt, 34, (90, 230, 120) if dif > 0 else (255, 80, 80), 5)
            im.alpha_composite(sp, (w - sp.width - 120, y - 2))
    return im
