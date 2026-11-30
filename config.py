"""Configuracao central do pipeline do canal PLANO B DA HISTORIA. R$0."""
import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

BASE_DIR = Path(__file__).resolve().parent
CONTEUDO_DIR = BASE_DIR / "conteudo"
STATE_DIR = BASE_DIR / "state"
ASSETS_DIR = BASE_DIR / "assets"
OUT_DIR = BASE_DIR / "out"
CACHE_DIR = BASE_DIR / "cache"
for _d in (CONTEUDO_DIR, STATE_DIR, ASSETS_DIR, OUT_DIR, CACHE_DIR):
    _d.mkdir(exist_ok=True)

# Video vertical (Shorts / Reels)
W, H, FPS = 1080, 1920, 30

# Voz (edge-tts, gratis). tts.py tem fallback automatico.
EDGE_TTS_VOICE = os.getenv("EDGE_TTS_VOICE", "pt-BR-MacerioMultilingualNeural")

# Roteiros automaticos (Groq, gratis, sem cartao)
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# TESTE DE 3 SEMANAS (30/11 a 21/12/2026, decisao do Andre): menos e melhor.
SHORTS_POR_DIA = int(os.getenv("SHORTS_POR_DIA", "2"))       # antes 4
LONGOS_PAUSADOS = os.getenv("LONGOS_PAUSADOS", "1") == "1"    # nenhum longo passou de 17 views: pausados no teste
DURACAO_MAX_SHORT = 40.0                                      # segundos de fala medidos no video pronto
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

# YouTube
YOUTUBE_CLIENT_SECRETS_FILE = os.getenv("YOUTUBE_CLIENT_SECRETS_FILE", "client_secret.json")
YOUTUBE_TOKEN_FILE = os.getenv("YOUTUBE_TOKEN_FILE", "token.json")

# Profundidade por IA (Depth Anything). "1" = tenta usar; sem isso, heuristica.
USAR_DEPTH_IA = os.getenv("PLANOB_DEPTH", "1") == "1"

# E-mail (opcional)
SMTP_HOST = os.getenv("SMTP_HOST")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
NOTIFY_TO_EMAIL = os.getenv("NOTIFY_TO_EMAIL")

# NFI: canal de humor "30 Dias Pra Mudar" (antigo Zero Gravidade BR). Liga o modo humor no motor do Plano B.
CANAL_NOME = "30 Dias Pra Mudar"
CANAL_HUMOR = True
SEM_LONGO = True
SHORTS_POR_DIA = int(os.getenv("SHORTS_POR_DIA", "4"))   # o teste de 2/dia e so do Plano B
LONGOS_PAUSADOS = True
DURACAO_MAX_SHORT = 52.0                                   # comedia respira um pouco mais que o Plano B


# SERIE: "30 Dias Pra Mudar" - 1 episodio por dia (o dia seguinte depende do voto nos comentarios)
SERIE_NOME = "30 Dias Pra Mudar"
SHORTS_POR_DIA = 1
DURACAO_MAX_SHORT = 55.0
