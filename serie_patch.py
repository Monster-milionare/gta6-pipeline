#!/usr/bin/env python3
"""Serie interativa "30 Dias Pra Mudar" (o antigo canal GTA VI Brasil, reformulado em 30/11/2026).

Roda DEPOIS do humor_patch.py (que ja transformou o motor 3D do Plano B no modo humor, com cenarios e acoes de comedia).
Idempotente (marca "SERIE:" em cada troca). Acrescenta:
  - cenarios quarto e academia + papeis ze, bia, tiao, cida, rafa (pov3d/ambiente_serie.js)
  - HUD do episodio na tela: DIA X/30 + barras (BIA, FORMA, MORAL, GRANA) que mudam no fim do episodio
  - botao de inscricao: "A MAIS VOTADA E O DIA DE AMANHA"
  - 1 episodio por dia (config)
O roteiro de cada dia esta em conteudo/NN-dia-NN-*.json com o bloco "serie": {"dia", "antes", "depois"}.
"""
from pathlib import Path

BASE = Path(__file__).resolve().parent


def troca(arq, velho, novo, marca, obrigatorio=True):
    p = BASE / arq
    s = p.read_text(encoding="utf-8")
    if marca in s:
        return
    if velho not in s:
        if obrigatorio:
            raise SystemExit(f"[serie_patch] {arq}: trecho nao encontrado ({velho[:60]!r})")
        print(f"[serie_patch] {arq}: trecho opcional nao encontrado, pulando")
        return
    p.write_text(s.replace(velho, novo, 1), encoding="utf-8")
    print(f"[serie_patch] {arq}: ok ({marca})")


def anexar(arq, bloco, marca):
    p = BASE / arq
    s = p.read_text(encoding="utf-8")
    if marca in s:
        return
    p.write_text(s.rstrip("\n") + "\n\n\n" + bloco.strip("\n") + "\n", encoding="utf-8")
    print(f"[serie_patch] {arq}: anexado ({marca})")


troca("pov3d/engine.html", '<script src="ambiente_humor.js"></script>',
      '<script src="ambiente_humor.js"></script>\n<script src="ambiente_serie.js"></script><!-- SERIE:cenarios -->', "SERIE:cenarios")

# cenarios da serie no catalogo (coerencia.py so aceita cenario que esta no AMB_3D)
anexar("catalogo_cenas.py", '''# SERIE: cenarios da serie 30 Dias Pra Mudar
AMB_3D.update({
    "quarto": dict(era="moderno", mostra="quarto bagunçado do Zé: cama desarrumada, PC gamer, pôster, caixas de pizza, janela de noite"),
    "academia": dict(era="moderno", mostra="academia de bairro: esteira, supino, halteres, espelho grande"),
})
PONTOS.update({"quarto": {"cama", "computador", "janela", "pizza"}, "academia": {"esteira", "supino", "halteres", "espelho"}})''', "SERIE: cenarios da serie")
troca("cenografo.py", '''"casamento", "elevador"]   # NFI:cenarios''', '''"casamento", "elevador", "quarto", "academia"]   # NFI:cenarios SERIE:cenarios''', "SERIE:cenarios")

anexar("config.py", '''# SERIE: "30 Dias Pra Mudar" - 1 episodio por dia (o dia seguinte depende do voto nos comentarios)
SERIE_NOME = "30 Dias Pra Mudar"
SHORTS_POR_DIA = 1
DURACAO_MAX_SHORT = 55.0''', "SERIE: \"30 Dias Pra Mudar\"")

troca("render3d.py", '"futuro": "TODO DIA UM FUTURO NOVO"}', '"futuro": "TODO DIA UM FUTURO NOVO", "serie": "A MAIS VOTADA É O DIA DE AMANHÃ"}   # SERIE:cta',
      "SERIE:cta")

troca("render3d.py", "            cv2.rectangle(frame, (0, 0), (int(W * fi / nframes), 10), (255, 214, 10), -1)",
      """            if conteudo.get("serie"):      # SERIE:hud - dia + barras que mudam no fim do episodio
                hud = _hud_serie(conteudo["serie"], t, tempos_cena[-1][0] if tempos_cena else dur_voz)
                R._blit(frame, hud, W - hud.width - 18, int(H * 0.30), opac=min(1.0, max(0.0, (t - 0.4) / 0.4)))
            cv2.rectangle(frame, (0, 0), (int(W * fi / nframes), 10), (255, 214, 10), -1)""", "SERIE:hud")

anexar("render3d.py", '''# SERIE: HUD da serie "30 Dias Pra Mudar"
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
    return im''', "SERIE: HUD da serie")
print("[serie_patch] pronto.")
