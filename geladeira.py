"""Barraco na Geladeira: baixa o video pronto da fabrica 3D (release prontos3d do plano-b-pipeline) e agenda no YouTube.
python geladeira.py                      -> completa a agenda de hoje (12h barraco, 18h30 reality)
python geladeira.py --id X --quando HH:MM -> agenda um episodio especifico hoje
Pode rodar varias vezes: so faz o que falta. O que ja foi fica em state/geladeira.json"""
import argparse, json, os, re, sys, tempfile
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import requests

FONTE = "Monster-milionare/plano-b-pipeline"
BR = ZoneInfo("America/Sao_Paulo")
ESTADO = Path(__file__).resolve().parent / "state" / "geladeira.json"
HORARIOS = [("12:00", "barraco"), ("18:30", "reality")]
VOZES_NOVAS = "2026-12-28T06:00:00Z"      # render mais velho que isso ainda tem as vozes antigas: a fabrica esta refazendo, espera
CANAL = "UC-Z7zfatKJXqgNS3NOhdoRA"
TAGS = ["barraco na geladeira", "festa das comidas", "comidas falantes", "animação 3d", "humor", "comédia brasileira", "reality", "desenho engraçado", "shorts"]


def ler():
    try: return json.loads(ESTADO.read_text(encoding="utf-8"))
    except FileNotFoundError: return {"usados": {}}


def prontos():
    h = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GH_TOKEN"): h["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    r = requests.get(f"https://api.github.com/repos/{FONTE}/releases/tags/prontos3d", headers=h, timeout=60); r.raise_for_status()
    n = {a["name"] for a in r.json()["assets"] if a.get("updated_at", "9") >= VOZES_NOVAS}; ids = sorted(x[:-4] for x in n if x.startswith("gel-") and x.endswith(".mp4") and x[:-4] + ".json" in n); L = []
    for i in ids:
        c = requests.get(f"https://github.com/{FONTE}/releases/download/prontos3d/{i}.json", timeout=60); c.raise_for_status(); L.append(json.loads(c.content.decode("utf-8")))
    return sorted(L, key=lambda c: c.get("ordem", 999))


def baixar(url, dst, minimo):
    r = requests.get(url, timeout=300); r.raise_for_status()
    if len(r.content) < minimo: raise RuntimeError(f"arquivo pequeno demais: {url}")
    dst.write_bytes(r.content); return dst


def textos(c, creditos):
    t = c.get("titulo_youtube") or c["titulo"]
    if len(t) > 100: t = t[:100].rsplit(" ", 1)[0]
    p = c.get("pergunta") or []
    d = [c.get("descricao", "").strip(), ""]
    if p: d += ["VOTA NOS COMENTÁRIOS:", *p, "O resultado abre o próximo episódio. Se inscreve pra ver quem vai pra pia!", ""]
    else: d += ["Se inscreve que amanhã tem mais barraco!", ""]
    d += ["Humor para maiores de 16 anos. Personagens originais, animação 3D.", ""]
    if creditos.strip(): d += [creditos.strip(), ""]
    d += ["#shorts #barraconageladeira #humor #animacao3d #comidasfalantes"]
    return t, "\n".join(d).replace("<", "").replace(">", "")[:4900]


def agendar(c, quando):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    cr = Credentials.from_authorized_user_file("token.json")
    if not cr.valid: cr.refresh(Request())
    y = build("youtube", "v3", credentials=cr)
    pasta = Path(tempfile.mkdtemp()); base = f"https://github.com/{FONTE}/releases/download/prontos3d/{c['id']}"
    v = baixar(base + ".mp4", pasta / "v.mp4", 1_000_000); r = requests.get(base + ".txt", timeout=60); t, d = textos(c, r.content.decode("utf-8", "ignore") if r.status_code == 200 else "")
    corpo = {"snippet": {"title": t, "description": d, "tags": TAGS, "categoryId": "23", "defaultLanguage": "pt-BR", "defaultAudioLanguage": "pt-BR"},
             "status": {"privacyStatus": "private", "publishAt": quando.astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:%M:%SZ"), "selfDeclaredMadeForKids": False}}
    vid = y.videos().insert(part="snippet,status", body=corpo, media_body=MediaFileUpload(str(v), chunksize=-1, resumable=True)).execute()
    if vid["snippet"]["channelId"] != CANAL: raise SystemExit(f"ATENCAO: o video {vid['id']} subiu em outro canal ({vid['snippet']['channelId']})")   # a chave so tem permissao de envio, entao a conferencia e na resposta
    vid = vid["id"]
    try: y.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(baixar(base + ".jpg", pasta / "c.jpg", 5000)))).execute()
    except Exception as e: print("capa nao entrou:", str(e)[:120])
    return vid


def marcar(e, c, quando, vid):
    e["usados"][c["id"]] = {"video": vid, "quando": quando.isoformat(timespec="minutes")}
    ESTADO.parent.mkdir(exist_ok=True); ESTADO.write_text(json.dumps(e, ensure_ascii=False, indent=1), encoding="utf-8"); print("agendado:", c["id"], quando, vid)


def main():
    a = argparse.ArgumentParser(); a.add_argument("--id", default=""); a.add_argument("--quando", default=""); a = a.parse_args()
    e = ler(); L = [c for c in prontos() if c["id"] not in e["usados"]]; agora = datetime.now(BR); print("prontos e ineditos:", [c["id"] for c in L])
    hora = lambda h: agora.replace(hour=int(h[:2]), minute=int(h[3:]), second=0, microsecond=0)
    if a.id:
        c = next((c for c in L if c["id"] == a.id), None)
        if not c or not re.fullmatch(r"\d\d:\d\d", a.quando): sys.exit("episodio nao esta pronto, ja foi usado, ou horario invalido (use HH:MM)")
        q = max(hora(a.quando), agora + timedelta(minutes=20)); return marcar(e, c, q, agendar(c, q))
    ocupados = [datetime.fromisoformat(x["quando"]) for x in e["usados"].values()]
    for h, tipo in HORARIOS:
        q = hora(h)
        if q < agora + timedelta(minutes=20) or any(abs((o - q).total_seconds()) < 2.5 * 3600 for o in ocupados): continue
        # reality so sai com o resultado da votacao: se nao houver, vai um barraco normal. O barraco nunca gasta um reality
        c = next((c for c in L if c["tipo"] == tipo), None) or next((c for c in L if c["tipo"] != "reality"), None)
        if not c: print("sem video pronto para", h); continue
        marcar(e, c, q, agendar(c, q)); L.remove(c); ocupados.append(q)


if __name__ == "__main__": main()
