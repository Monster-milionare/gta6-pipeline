#!/usr/bin/env python3
"""Serie interativa "30 Dias Pra Mudar" em 2D (motor do Mata Adentro). Roda depois de copiar o motor do
mata-adentro-pipeline por cima do repo (workflow 'Importar motor 2D do Mata Adentro (serie 30 dias)').
Idempotente (marca "SERIE2D:" em cada troca). Acrescenta:
  - cenarios urbanos 2D (quarto, rua, praca, academia, predio) + elenco (Ze, Bia misteriosa, Tiao, Dona Cida, Rafa...)
  - HUD do episodio: DIA X/30 + barras (BIA, FORMA, MORAL, GRANA) que mudam no fim
  - CELULAR na tela: mensagens da Bia (numero desconhecido "B.") com "digitando..." e som de notificacao
  - identidade do canal (nome, @, descricao, hashtags), vozes fixas por personagem, 1 episodio por dia, sem longos
  - fila em ordem de dia; o roteirista automatico fica desligado (o supervisor escreve cada dia pelo voto)
Roteiro de cada dia: conteudo/NN-dia-NN-*.json com "motor": "2d", "formato": "serie", bloco "serie" e "celular".
"""
from pathlib import Path

BASE = Path(__file__).resolve().parent
NOME = "30 Dias Pra Mudar"
HANDLE = "@30diaspramudaroficial"


def troca(arq, velho, novo, marca, obrigatorio=True):
    p = BASE / arq
    s = p.read_text(encoding="utf-8")
    if marca in s:
        return
    if velho not in s:
        if obrigatorio:
            raise SystemExit(f"[serie2d_patch] {arq}: trecho nao encontrado ({velho[:70]!r})")
        print(f"[serie2d_patch] {arq}: trecho opcional nao encontrado, pulando")
        return
    p.write_text(s.replace(velho, novo, 1), encoding="utf-8")
    print(f"[serie2d_patch] {arq}: ok ({marca})")


def anexar(arq, bloco, marca):
    p = BASE / arq
    s = p.read_text(encoding="utf-8")
    if marca in s:
        return
    p.write_text(s.rstrip("\n") + "\n\n\n" + bloco.strip("\n") + "\n", encoding="utf-8")
    print(f"[serie2d_patch] {arq}: anexado ({marca})")


# ---------------------------------------------------------------- motor 2D: cenarios e elenco da serie
troca("pov3d/engine2d.html", '<script src="cena2d_rio.js"></script>',
      '<script src="cena2d_rio.js"></script>\n<script src="cena2d_cidade.js"></script><!-- SERIE2D:cenarios -->', "SERIE2D:cenarios")
anexar("catalogo_cenas.py", '''# SERIE2D: cenarios urbanos da serie 30 Dias Pra Mudar (pov3d/cena2d_cidade.js)
_HORAS_SERIE = ["manha", "dia", "tarde", "entardecer", "noite"]
AMB_2D.update({
    "quarto": dict(mostra="quarto baguncado do Ze: cama desarrumada, PC gamer com teclado colorido, poster, caixas de pizza no chao, janela com a cidade", formato="vertical", ceu=False, fx=[""], max_f=3, horas=_HORAS_SERIE),
    "rua": dict(mostra="rua da cidade: predios, calcada, ponto de onibus, poste, arvore, carrinho vermelho estacionado", formato="vertical", ceu=True, fx=[""], max_f=3, horas=_HORAS_SERIE),
    "praca": dict(mostra="praca: arvores, banco de madeira, fonte, carrinho de sorvete com guarda-sol, pombos, predios ao fundo", formato="vertical", ceu=True, fx=[""], max_f=3, horas=_HORAS_SERIE),
    "academia": dict(mostra="academia de bairro: espelho grande, halteres, esteira, supino, 'NO PAIN NO GAIN' na parede", formato="vertical", ceu=False, fx=[""], max_f=3, horas=_HORAS_SERIE),
    "predio": dict(mostra="hall do predio: elevador de inox, caixas de correio, portaria, quadro de avisos, planta", formato="vertical", ceu=False, fx=[""], max_f=3, horas=_HORAS_SERIE),
})''', "SERIE2D: cenarios urbanos")

# ---------------------------------------------------------------- canal, ritmo e fila
anexar("config.py", f'''# SERIE2D: canal "{NOME}" (antigo GTA VI Brasil) - serie interativa, 1 episodio por dia
SERIE_NOME = "{NOME}"
CANAL_NOME = "{NOME}"
SHORTS_POR_DIA = 1
LONGOS_PAUSADOS = True
DURACAO_MAX_SHORT = 58.0''', "SERIE2D: canal")
troca("meta_dia.py", 'META = int(os.environ.get("META_SHORTS", "6"))   # 06/12: 6 por dia (pedido do Andre)',
      'META = int(os.environ.get("META_SHORTS", "1"))   # SERIE2D:meta', "SERIE2D:meta", obrigatorio=False)   # o Mata Adentro passou a 6/dia em 06/12
troca("meta_dia.py", 'META = int(os.environ.get("META_SHORTS", "4"))', 'META = int(os.environ.get("META_SHORTS", "1"))   # SERIE2D:meta', "SERIE2D:meta")
troca("programador.py", "    horas = horas_do_dia(d)\n", "    horas = horas_do_dia(d, qtd=1)   # SERIE2D:1-por-dia\n", "SERIE2D:1-por-dia")
troca("programador.py", '    horas = horas_do_dia(d, qtd=1)   # SERIE2D:1-por-dia\n',
      '    horas = horas_do_dia(d, qtd=1)   # SERIE2D:1-por-dia\n    # SERIE2D:horario-reserva - o cron do GitHub atrasa: se as 07h ja passaram e nada saiu hoje, agenda mais tarde\n    if any(datetime.fromisoformat(x["publicado_em"]).astimezone(BRT).date() == d for x in pubs.values() if x.get("publicado_em")):\n        horas = []\n    else:\n        horas = [(h, m) for h, m in horas + [(12, 0), (18, 0), (20, 0)]\n                 if datetime(d.year, d.month, d.day, h, m, tzinfo=BRT).astimezone(timezone.utc) >= agora + MIN_ANTECEDENCIA][:1]\n',
      "SERIE2D:horario-reserva")
troca("longo_diario.py", "def escolher():\n", "def escolher():\n    return \"\"   # SERIE2D:sem-longos\n", "SERIE2D:sem-longos")
troca("diversidade.py", '''    cont = [c for c in fila if c.get("continuacao_de")]      # parte 2 pedida nos comentarios: sempre primeiro''',
      '''    if any(c.get("formato") == "serie" for c in fila):        # SERIE2D:ordem - a serie sai em ordem de dia, sempre
        return sorted(fila, key=lambda c: ((c.get("serie") or {}).get("dia", 999), c.get("id", "")))
    cont = [c for c in fila if c.get("continuacao_de")]      # parte 2 pedida nos comentarios: sempre primeiro''', "SERIE2D:ordem")
troca("roteirista.py", "def main() -> int:\n", "def main() -> int:\n    print(\"[roteirista] serie 30 Dias: cada dia e escrito pelo supervisor a partir do voto\"); return 0   # SERIE2D:roteirista\n",
      "SERIE2D:roteirista")
troca("render.py", 'HANDLE = "@mataadentrobr"', f'HANDLE = "{HANDLE}"   # SERIE2D:handle', "SERIE2D:handle")
troca("render.py", '"MATA ADENTRO")', '"30 DIAS PRA MUDAR")   # SERIE2D:chip', "SERIE2D:chip", obrigatorio=False)
troca("render3d.py", '.get(conteudo.get("formato", "e-se"), "MATA ADENTRO")', '.get(conteudo.get("formato", "e-se"), "30 DIAS PRA MUDAR")   # SERIE2D:chip3d', "SERIE2D:chip3d",
      obrigatorio=False)
troca("publish.py", 'HASHTAGS = "#shorts #lendasbrasileiras #folclore #curupira #saci #mitos #brasil #voceDecide"',
      'HASHTAGS = "#shorts #30diaspramudar #serie #vocedecide #romance #humor #brasil"   # SERIE2D:hashtags', "SERIE2D:hashtags")
troca("publish.py", "Se inscreva no Mata Adentro: as lendas do Brasil, e quem decide o caminho é você.\\nComente A ou B: a opção mais votada vira o próximo vídeo!\\n\\nDramatização baseada no folclore brasileiro; as versões das lendas variam de região para região.",
      "30 Dias Pra Mudar: o Zé tem 30 dias pra conquistar a Bia, uma garota que ninguém viu direito ainda. Quem decide o que ele faz é VOCÊ.\\nComente A ou B: a opção mais votada vira o dia de amanhã!\\n\\nSérie de ficção e humor, episódio novo todo dia.",
      "SERIE2D:descricao", obrigatorio=False)   # sem marca no texto: na 2a rodada o texto antigo ja sumiu
troca("publish.py", "Segue @mataadentrobr pra mais lendas do Brasil! Comenta A ou B.\\n\\n#folclore #lendasbrasileiras #curupira #saci #brasil",
      f"Segue {HANDLE} e decide o próximo dia! Comenta A ou B.\\n\\n#30diaspramudar #serie #vocedecide #romance #humor", "SERIE2D:ig", obrigatorio=False)

# o token do canal (gerar_token.py do Andre) so tem o escopo youtube.upload: carregar com os escopos DO PROPRIO token
# (pedir upload+readonly no refresh dava invalid_scope e barrava o upload)
troca("upload.py", "creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)",
      "creds = Credentials.from_authorized_user_file(str(token_path))   # SERIE2D:escopos do token", "SERIE2D:escopos do token")

# ---------------------------------------------------------------- vozes fixas (serie = as mesmas vozes todo dia)
troca("vozes.py", '''             "ribeirinha", "iara", "matinta", "moca"}''', '''             "ribeirinha", "iara", "matinta", "moca", "bia", "cida", "vizinha", "amiga"}   # SERIE2D:fem''', "SERIE2D:fem")
troca("vozes.py", '''        if papel not in self.por_papel:
            if papel in FEMININOS:''', '''        if papel in VOZES_SERIE:                     # SERIE2D:vozes - cada personagem da serie tem SEMPRE a mesma voz
            return VOZES_SERIE[papel]
        if papel not in self.por_papel:
            if papel in FEMININOS:''', "SERIE2D:vozes")
troca("vozes.py", '''        self.narrador = (elenco.get("narrador_voz") and (elenco["narrador_voz"], "+0Hz")) or lista[idx % len(lista)]''',
      '''        self.narrador = (elenco.get("narrador_voz") and (elenco["narrador_voz"], "+0Hz")) or lista[idx % len(lista)]
        self.narrador = NARRADORA_SERIE   # SERIE2D:narradora - a mesma narradora todo episodio (identidade da serie)''', "SERIE2D:narradora")
anexar("vozes.py", '''# SERIE2D: vozes da serie 30 Dias Pra Mudar
NARRADORA_SERIE = ("pt-BR-FranciscaNeural", "~+2Hz@+20%")
VOZES_SERIE = {"ze": ("pt-BR-AntonioNeural", "+4Hz"), "tiao": ("pt-BR-MacerioMultilingualNeural", "+6Hz"),
               "rafa": ("pt-BR-AntonioNeural", "-8Hz"), "bia": ("pt-BR-ThalitaMultilingualNeural", "+3Hz"),
               "cida": ("pt-BR-ThalitaMultilingualNeural", "-6Hz"), "vizinha": ("pt-BR-FranciscaNeural", "+8Hz"),
               "amiga": ("pt-BR-ThalitaMultilingualNeural", "+9Hz"), "sorveteiro": ("pt-BR-MacerioMultilingualNeural", "-4Hz"),
               "personal": ("pt-BR-MacerioMultilingualNeural", "-7Hz"), "porteiro": ("pt-BR-AntonioNeural", "-3Hz")}''', "SERIE2D: vozes da serie")

# ---------------------------------------------------------------- som de notificacao do celular
anexar("sfx.py", '''# SERIE2D: "plim" de mensagem chegando no celular
def plim(rng, dur=0.55):
    n = int(SR * dur); t = np.arange(n) / SR
    a = np.sin(2 * np.pi * 1318.5 * t) * np.exp(-t * 10)
    t2 = np.clip(t - 0.11, 0, None)
    b = np.sin(2 * np.pi * 1975.5 * t2) * np.exp(-t2 * 9) * (t > 0.11)
    return (a + 0.8 * b) * 0.55


EFEITOS["plim"] = plim
VOLUME["plim"] = 0.55''', "SERIE2D: \"plim\"")

# ---------------------------------------------------------------- render: CTA, HUD do dia e celular
troca("render3d.py", '"futuro": "TODO DIA UM FUTURO NOVO"}', '"futuro": "TODO DIA UM FUTURO NOVO", "serie": "A MAIS VOTADA É O DIA DE AMANHÃ"}',
      "A MAIS VOTADA É O DIA DE AMANHÃ")     # SERIE2D:cta (sem comentario: a linha continua com .get(...))
troca("render3d.py", "    nframes = int(total * FPS)\n", """    cel = _celular_plano(conteudo, tempos_cena, dur_voz)     # SERIE2D:celular - mensagens da Bia na tela
    for c_ in cel:
        for tm_, _ in c_["tempos"]:
            P["sfx"] = sorted(list(P["sfx"]) + [(tm_, "plim")])
    if cartao_cta is not None and cel:        # o botao de inscricao espera o celular do fim sair da tela
        fim_cel = max((c_["t1"] for c_ in cel if c_["t0"] <= t_cta + 0.5 <= c_["t1"] + 3), default=None)
        if fim_cel and fim_cel > t_cta:
            P["sfx"] = sorted([x for x in P["sfx"] if not (x[1] == "sino" and abs(x[0] - (t_cta + 0.05)) < 0.01)] + [(fim_cel + 0.05, "sino")])
            t_cta = fim_cel
    nframes = int(total * FPS)
""", "SERIE2D:celular")
troca("render3d.py", "            cv2.rectangle(frame, (0, 0), (int(W * fi / nframes), 10), (255, 214, 10), -1)",
      """            cel_on = any(c_["t0"] - 0.1 <= t <= c_["t1"] + 0.2 for c_ in cel)
            if conteudo.get("serie") and not cel_on:      # SERIE2D:hud - dia + barras que mudam no fim do episodio
                hud = _hud_serie(conteudo["serie"], t, tempos_cena[-1][0] if tempos_cena else dur_voz)
                R._blit(frame, hud, W - hud.width - 18, int(H * 0.30), opac=min(1.0, max(0.0, (t - 0.4) / 0.4)))
            for c_ in cel:
                if c_["t0"] <= t <= c_["t1"]:
                    im_, ent_ = _celular_quadro(c_, t)
                    R._blit(frame, im_, (W - im_.width) // 2, int(H * 0.34) + int((1 - ent_) * 700), opac=min(1.0, ent_ * 1.4))
            cv2.rectangle(frame, (0, 0), (int(W * fi / nframes), 10), (255, 214, 10), -1)""", "SERIE2D:hud")
anexar("render3d.py", '''# SERIE2D: HUD e celular da serie "30 Dias Pra Mudar"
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
    return linhas or [""]''', "SERIE2D: HUD e celular")
print("[serie2d_patch] pronto.")
