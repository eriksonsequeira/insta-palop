"""Relatório semanal (segunda-feira): seguidores, visualizações e o melhor episódio no Instagram e no YouTube.
Abre um aviso no GitHub (chega por e-mail) e guarda o histórico em relatorios.json para comparar semana a semana.

  python -m hp.main relatorio
"""
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import requests

G = "https://graph.facebook.com/v23.0"
ROTULO = "herois-relatorio"


def _ig(path: str, **params) -> dict:
    params["access_token"] = os.environ.get("IG_ACCESS_TOKEN", "")
    d = requests.get(f"{G}/{path}", params=params, timeout=60).json()
    if "error" in d:
        raise RuntimeError(d["error"].get("message"))
    return d


def instagram() -> dict:
    user = os.environ.get("HEROIS_IG_USER_ID", "")
    conta = _ig(user, fields="followers_count,media_count")
    media = _ig(f"{user}/media", fields="id,permalink,timestamp,like_count,comments_count", limit=50).get("data", [])
    posts = {}
    for m in media:
        ins = {}
        try:
            for x in _ig(f"{m['id']}/insights", metric="views,reach,saved,shares").get("data", []):
                ins[x["name"]] = (x.get("values") or [{}])[0].get("value", x.get("total_value", {}).get("value", 0))
        except Exception as e:  # noqa: BLE001 — algumas métricas não existem para todos os tipos
            print(f"[relatorio] insights {m['id']}: {e}")
        posts[m["permalink"]] = {"views": ins.get("views", 0), "alcance": ins.get("reach", 0),
                                 "gostos": m.get("like_count", 0), "comentarios": m.get("comments_count", 0),
                                 "guardados": ins.get("saved", 0), "partilhas": ins.get("shares", 0)}
    return {"seguidores": conta.get("followers_count", 0), "posts": posts}


def youtube(st: dict) -> dict:
    from . import yt
    if not yt.ativo():
        return {}
    api = yt._yt()
    canal = api.channels().list(part="statistics", mine=True).execute()["items"][0]["statistics"]
    ids = {p["youtube"].rstrip("/").rsplit("/", 1)[-1]: p["heroi"] for p in st["publicados"] if p.get("youtube")}
    videos = {}
    lista = list(ids)
    for i in range(0, len(lista), 50):
        for v in api.videos().list(part="statistics", id=",".join(lista[i:i + 50])).execute().get("items", []):
            s = v["statistics"]
            videos[ids[v["id"]]] = {"views": int(s.get("viewCount", 0)), "gostos": int(s.get("likeCount", 0)),
                                    "comentarios": int(s.get("commentCount", 0))}
    return {"subscritores": int(canal.get("subscriberCount", 0)), "views_total": int(canal.get("viewCount", 0)),
            "videos": videos}


def _delta(agora: int, antes) -> str:
    if antes is None:
        return ""
    d = agora - antes
    return f" ({'+' if d >= 0 else ''}{d} na semana)"


def correr(st: dict, here: Path, fila_restante: int) -> None:
    hist_f = here / "relatorios.json"
    hist = json.loads(hist_f.read_text()) if hist_f.exists() else []
    antes = hist[-1] if hist else {}
    ig, ytd = {}, {}
    try:
        ig = instagram()
    except Exception as e:  # noqa: BLE001
        print(f"[relatorio] Instagram falhou: {e}")
    try:
        ytd = youtube(st)
    except Exception as e:  # noqa: BLE001
        print(f"[relatorio] YouTube falhou: {e}")

    por_ep = []
    for p in st["publicados"]:
        i = ig.get("posts", {}).get(p.get("permalink"), {})
        y = ytd.get("videos", {}).get(p["heroi"], {})
        por_ep.append({"n": p["numero"], "heroi": p["heroi"], "ig_views": i.get("views", 0), "ig_gostos": i.get("gostos", 0),
                       "ig_guardados": i.get("guardados", 0), "ig_partilhas": i.get("partilhas", 0),
                       "ig_coment": i.get("comentarios", 0), "yt_views": y.get("views", 0)})
    top = sorted(por_ep, key=lambda e: e["ig_views"] + e["yt_views"], reverse=True)

    hoje = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    snap = {"data": hoje, "ig_seguidores": ig.get("seguidores"), "yt_subscritores": ytd.get("subscritores"),
            "yt_views": ytd.get("views_total"), "episodios": len(st["publicados"])}
    linhas = [f"@eriksonsequeira — resumo da semana até {hoje}.", "",
              "| | Agora |", "|---|---|"]
    if ig:
        linhas.append(f"| Instagram — seguidores | **{ig['seguidores']}**{_delta(ig['seguidores'], antes.get('ig_seguidores'))} |")
    if ytd:
        linhas.append(f"| YouTube — subscritores | **{ytd['subscritores']}**{_delta(ytd['subscritores'], antes.get('yt_subscritores'))} |")
        linhas.append(f"| YouTube — visualizações (total) | **{ytd['views_total']}**{_delta(ytd['views_total'], antes.get('yt_views'))} |")
    linhas.append(f"| Episódios publicados | **{len(st['publicados'])}** ({len(st['pendentes'])} prontos na reserva) |")
    linhas.append(f"| Heróis ainda na fila | **{fila_restante}**{' ⚠️ acrescentar mais' if fila_restante < 15 else ''} |")
    linhas += ["", "**Episódios (do melhor para o pior):**", "",
               "| # | Herói | IG views | IG gostos | IG guardados | IG partilhas | YT views |", "|---|---|---|---|---|---|---|"]
    for e in top[:15]:
        linhas.append(f"| {e['n']} | {e['heroi']} | {e['ig_views']} | {e['ig_gostos']} | {e['ig_guardados']} | "
                      f"{e['ig_partilhas']} | {e['yt_views']} |")
    if top:
        linhas += ["", f"🏆 Melhor episódio: **{top[0]['heroi']}**."]
    if not ig:
        linhas += ["", "⚠️ Não consegui ler o Instagram (token?)."]
    corpo = "\n".join(linhas)
    print(corpo)

    hist.append(snap)
    hist_f.write_text(json.dumps(hist, ensure_ascii=False, indent=1))
    titulo = f"📊 Heróis de África — relatório semanal ({hoje})"
    subprocess.run(["gh", "label", "create", ROTULO, "--color", "1D76DB"], capture_output=True)
    abertos = subprocess.run(["gh", "issue", "list", "--label", ROTULO, "--state", "open", "--json", "number"],
                             capture_output=True, text=True).stdout
    for i in json.loads(abertos or "[]"):  # só fica aberto o relatório mais recente
        subprocess.run(["gh", "issue", "close", str(i["number"])], capture_output=True)
    subprocess.run(["gh", "issue", "create", "--label", ROTULO, "--title", titulo, "--body", corpo], check=True)
