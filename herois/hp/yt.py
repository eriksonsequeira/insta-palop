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


SEO = 2  # versão dos metadados; ao subir, os vídeos antigos são atualizados
PLAYLIST = "Heróis de África — todos os episódios"
PLAYLIST_DESC = ("Todos os episódios de Heróis de África, por ordem: rainhas, imperadores, libertadores, cientistas e "
                 "artistas de África, em desenho animado e em português.")
COMPILACOES = "Heróis de África — compilações (vídeos longos)"
COMPILACOES_DESC = "Vários heróis e heroínas de África num só vídeo, com capítulos. Uma compilação nova todas as semanas."


def _heroina(d: dict) -> bool:
    return d["cenas"][-1]["texto"].lower().rstrip(".").endswith("heroína de áfrica")


def titulo(d: dict) -> str:
    """Gancho primeiro (é o que faz clicar), depois o nome (o que as pessoas pesquisam)."""
    gancho = d["legenda"].strip().splitlines()[0]
    gancho = "".join(c for c in gancho if c.isalnum() or c in " ,.!?¿¡'«»-–—:").strip().rstrip(".")
    fim = f" | {d['heroi']} #shorts"
    if len(gancho) + len(fim) > 100:
        gancho = gancho[:100 - len(fim) - 1].rsplit(" ", 1)[0] + "…"
    return gancho + fim


def tags(d: dict) -> list[str]:
    import unicodedata
    sem = lambda x: "".join(c for c in unicodedata.normalize("NFKD", x) if not unicodedata.combining(c))
    base = [d["heroi"], sem(d["heroi"]), f"{d['heroi']} história", f"quem foi {d['heroi']}",
            "heroína africana" if _heroina(d) else "herói africano", "heróis de África", "história de África",
            "história africana", "PALOP", "desenho animado", "história em português", "shorts de história"]
    base += [t.replace("_", " ") for t in d.get("hashtags", [])]
    out, total = [], 0
    for t in base:  # limite do YouTube: 500 caracteres no total
        if t.lower() not in {x.lower() for x in out} and total + len(t) + 1 <= 480:
            out.append(t); total += len(t) + 1
    return out


def descricao(d: dict) -> str:
    leg = "\n".join(l for l in d["legenda"].strip().splitlines() if not l.strip().lower().startswith("segue @")).strip()
    vistos, hs = set(), []
    for t in ["heroisdeafrica", "historiadeafrica", "shorts"] + d.get("hashtags", []):
        t = t.lstrip("#")
        if t.lower() not in vistos:
            vistos.add(t.lower()); hs.append("#" + t)
    tags_ = " ".join(hs[:10])
    fontes = "\n".join(f"• {u}" for u in d.get("fontes", [])[:5])
    return (f"Quem foi {d['heroi']}? A história em menos de 2 minutos, em desenho animado e em português.\n\n"
            f"{leg}\n\n"
            "🔔 Subscreve: https://www.youtube.com/@herois_africanos?sub_confirmation=1\n"
            "📸 Instagram: https://www.instagram.com/herois_africanos/\n\n"
            + (f"📚 Fontes:\n{fontes}\n\n" if fontes else "") +
            "🎨 Ilustrações e voz criadas com IA; factos verificados em várias fontes.\n\n"
            f"{tags_}")[:4900]


def _snippet(d: dict) -> dict:
    return {"title": titulo(d), "description": descricao(d), "categoryId": "27", "tags": tags(d),
            "defaultLanguage": "pt-PT", "defaultAudioLanguage": "pt-PT"}


def _playlist(yt, nome: str = PLAYLIST, desc: str = PLAYLIST_DESC) -> str:
    r = yt.playlists().list(part="snippet", mine=True, maxResults=50).execute()
    for p in r.get("items", []):
        if p["snippet"]["title"] == nome:
            return p["id"]
    return yt.playlists().insert(part="snippet,status", body={
        "snippet": {"title": nome, "defaultLanguage": "pt-PT", "description": desc},
        "status": {"privacyStatus": "public"}}).execute()["id"]


def na_playlist(vid: str, nome: str = PLAYLIST, desc: str = PLAYLIST_DESC) -> None:
    yt = _yt()
    pl = _playlist(yt, nome, desc)
    yt.playlistItems().insert(part="snippet", body={"snippet": {"playlistId": pl,
                              "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute()


def legendar(vid: str, srt) -> None:
    _yt().captions().insert(part="snippet", body={"snippet": {"videoId": vid, "language": "pt-PT", "name": "Português",
                                                              "isDraft": False}},
                            media_body=MediaFileUpload(str(srt), mimetype="application/octet-stream")).execute()


def atualizar(link: str, d: dict) -> None:
    """Reaplica título/descrição/tags a um vídeo já publicado."""
    vid = link.rstrip("/").rsplit("/", 1)[-1]
    _yt().videos().update(part="snippet", body={"id": vid, "snippet": _snippet(d)}).execute()


def _enviar(video: str, snippet: dict, publicar_em: str | None = None) -> str:
    status = {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "embeddable": True,
              "containsSyntheticMedia": False}  # desenho animado estilizado (não realista)
    if publicar_em:  # agendado: fica privado e o YouTube torna-o público à hora certa (ISO 8601 UTC)
        status |= {"privacyStatus": "private", "publishAt": publicar_em}
    body = {"snippet": snippet, "status": status}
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
    return resp["id"]


def publicar(video: str, d: dict, publicar_em: str | None = None) -> str:
    vid = _enviar(video, _snippet(d), publicar_em)  # categoria 27 = Educação
    srt = os.path.join(os.path.dirname(video), "legendas.srt")
    if os.path.exists(srt):
        try:
            legendar(vid, srt)
        except Exception as e:  # noqa: BLE001
            print(f"[yt] legendas falharam: {e}")
    try:
        na_playlist(vid)
    except Exception as e:  # noqa: BLE001
        print(f"[yt] playlist falhou: {e}")
    return f"https://youtube.com/shorts/{vid}"


def publicar_longo(video: str, meta: dict) -> str:
    """Compilação semanal (16:9, com capítulos na descrição)."""
    vid = _enviar(video, {"title": meta["title"], "description": meta["description"], "tags": meta["tags"],
                          "categoryId": "27", "defaultLanguage": "pt-PT", "defaultAudioLanguage": "pt-PT"})
    try:
        na_playlist(vid, COMPILACOES, COMPILACOES_DESC)
    except Exception as e:  # noqa: BLE001
        print(f"[yt] playlist falhou: {e}")
    return f"https://youtu.be/{vid}"
