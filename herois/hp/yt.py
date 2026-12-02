"""Publicação no canal de YouTube "Heróis de África" (@herois_africanos) como Short (vídeo vertical ≤ 3 min)."""
import os
import time

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload


def ativo() -> bool:
    return all(os.environ.get(k) for k in ("HEROIS_YT_CLIENT_ID", "HEROIS_YT_CLIENT_SECRET", "HEROIS_YT_REFRESH_TOKEN"))


def _yt():
    creds = Credentials(None, refresh_token=os.environ["HEROIS_YT_REFRESH_TOKEN"],
                        token_uri="https://oauth2.googleapis.com/token",
                        client_id=os.environ["HEROIS_YT_CLIENT_ID"], client_secret=os.environ["HEROIS_YT_CLIENT_SECRET"])
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def titulo(d: dict) -> str:
    heroina = d["cenas"][-1]["texto"].lower().rstrip(".").endswith("heroína de áfrica")
    t = f"{d['heroi']} — {'Heroína' if heroina else 'Herói'} de África #shorts"
    return t[:100]


def descricao(d: dict) -> str:
    tags = " ".join("#" + t.lstrip("#") for t in (["heroisdeafrica", "historiadeafrica"] + d.get("hashtags", []))[:10])
    fontes = "\n".join(f"• {u}" for u in d.get("fontes", [])[:5])
    return (f"{d['legenda'].strip()}\n\n"
            f"📚 Fontes:\n{fontes}\n\n"
            "🎨 Ilustrações e voz criadas com IA; factos verificados em várias fontes.\n"
            "🌍 Um herói africano por dia, em desenho animado. Subscreve para não perderes nenhum!\n\n"
            f"{tags}")[:4900]


def publicar(video: str, d: dict) -> str:
    body = {
        "snippet": {"title": titulo(d), "description": descricao(d), "categoryId": "27",  # Educação
                    "tags": ["heróis de África", "história de África", d["heroi"], "PALOP", "desenho animado"]
                            + d.get("hashtags", [])[:10],
                    "defaultLanguage": "pt-PT", "defaultAudioLanguage": "pt-PT"},
        "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "embeddable": True,
                   "containsSyntheticMedia": False},  # desenho animado estilizado (não realista)
    }
    req = _yt().videos().insert(part="snippet,status", body=body,
                                media_body=MediaFileUpload(video, chunksize=16 * 1024 * 1024, resumable=True,
                                                           mimetype="video/mp4"))
    resp, erros = None, 0
    while resp is None:
        try:
            _, resp = req.next_chunk()
        except HttpError as e:
            if e.resp.status in (500, 502, 503, 504) and erros < 5:
                erros += 1
                time.sleep(5 * erros)
                continue
            raise
    return f"https://youtube.com/shorts/{resp['id']}"
