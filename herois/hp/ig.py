"""Publicação na conta @herois_africanos (Graph API, mesmo utilizador de sistema do Insta PALOP)."""
import os
import time

import requests

G = "https://graph.facebook.com/v23.0"
TOKEN = os.environ.get("IG_ACCESS_TOKEN", "")
USER = os.environ.get("HEROIS_IG_USER_ID", "")


def _req(method: str, path: str, **params) -> dict:
    params["access_token"] = TOKEN
    r = requests.request(method, f"{G}/{path}", params=params if method == "GET" else None,
                         data=params if method != "GET" else None, timeout=120)
    d = r.json()
    if "error" in d:
        raise RuntimeError(f"Graph API: {d['error'].get('message')}")
    return d


def publicar_reel(video_url: str, legenda: str, thumb_ms: int, as_: float | None = None) -> str:
    """Prepara o Reel e, se `as_` (timestamp) for dado, só o publica a essa hora exata."""
    if not USER:
        raise RuntimeError("Falta HEROIS_IG_USER_ID")
    c = _req("POST", f"{USER}/media", media_type="REELS", video_url=video_url, caption=legenda,
             share_to_feed="true", thumb_offset=str(thumb_ms))["id"]
    for _ in range(60):
        st = _req("GET", c, fields="status_code,status").get("status_code")
        if st == "FINISHED":
            break
        if st == "ERROR":
            raise RuntimeError(f"o Instagram recusou o vídeo: {_req('GET', c, fields='status')}")
        time.sleep(10)
    else:
        raise TimeoutError("o Instagram não processou o vídeo a tempo")
    if as_ and as_ > time.time():
        print(f"[ig] pronto; à espera da hora marcada ({(as_ - time.time()) / 60:.1f} min)")
        time.sleep(as_ - time.time())
    mid = _req("POST", f"{USER}/media_publish", creation_id=c)["id"]
    return _req("GET", mid, fields="permalink").get("permalink", mid)


def publicar_story(image_url: str) -> str:
    """Publica uma imagem como Story (fica 24 h)."""
    if not USER:
        raise RuntimeError("Falta HEROIS_IG_USER_ID")
    for tentativa in range(4):  # a imagem acabou de ser enviada para o GitHub: pode demorar a ficar visível
        try:
            c = _req("POST", f"{USER}/media", media_type="STORIES", image_url=image_url)["id"]
            break
        except RuntimeError as e:
            if tentativa == 3:
                raise
            print(f"[ig] story: {e}; nova tentativa")
            time.sleep(30)
    for _ in range(30):
        st = _req("GET", c, fields="status_code").get("status_code")
        if st == "FINISHED":
            break
        if st == "ERROR":
            raise RuntimeError(f"o Instagram recusou o story: {_req('GET', c, fields='status')}")
        time.sleep(5)
    return _req("POST", f"{USER}/media_publish", creation_id=c)["id"]
