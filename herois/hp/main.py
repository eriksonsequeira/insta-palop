"""Heróis de África — um Reel por dia, 100% automático.

  python -m hp.main criar      → escreve, verifica, ilustra, narra e faz o render do próximo episódio (fica "pendente")
  python -m hp.main publicar   → publica o episódio pendente no Instagram
"""
import json
import re
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path



HERE = Path(__file__).resolve().parents[1]
STATE = HERE / "state.json"
FILA = json.loads((HERE / "fila.json").read_text())
REPO = "eriksonsequeira/insta-palop"


def load() -> dict:
    return json.loads(STATE.read_text()) if STATE.exists() else {"publicados": [], "pendente": None}


def save(st: dict) -> None:
    STATE.write_text(json.dumps(st, ensure_ascii=False, indent=1))


def slug(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:40]


def proximo_da_fila(st: dict, saltar: int = 0) -> dict | None:
    feitos = {p["fila"] for p in st["publicados"]} | ({st["pendente"]["fila"]} if st.get("pendente") else set())
    livres = [h for h in FILA if h["nome"] not in feitos]
    return livres[saltar] if len(livres) > saltar else None


def criar() -> None:
    import os
    from . import brain, media
    st = load()
    teste = os.environ.get("DRY") == "1"
    if teste:  # modo de teste: ignora o pendente e não mexe no estado
        st = {"publicados": st["publicados"] + ([st["pendente"] | {"fila": st["pendente"]["fila"]}] if st.get("pendente") else []),
              "pendente": None}
    if st.get("pendente"):
        print(f"já há um episódio pendente: {st['pendente']['pasta']}")
        return
    heroi = proximo_da_fila(st)
    if not heroi:
        raise SystemExit("a fila de heróis acabou — acrescentar nomes a herois/fila.json")
    seguinte = proximo_da_fila(st, 1)
    numero = len(st["publicados"]) + 1
    pasta = HERE / "media" / f"ep{numero:02d}-{slug(heroi['nome'])}"
    (pasta / "cenas").mkdir(parents=True, exist_ok=True)
    print(f"== Episódio {numero}: {heroi['nome']} ==")

    # 1) guião + verificação de factos (reescreve 1x se reprovado)
    publicados = [p["heroi"] for p in st["publicados"]]
    ep = brain.escrever(heroi, seguinte, publicados)
    gancho = brain.teaser(seguinte) if seguinte else "MAIS HERÓIS EM BREVE|segue a página para não perderes"
    gtxt = f"(sobre {seguinte['nome']}) " + gancho.replace("|", " — ") if seguinte else ""
    v = brain.verificar(ep, gtxt)
    problemas: list[str] = []
    for tent in range(3):  # até 3 reescritas, com TODOS os problemas apontados até aqui
        if v.aprovado:
            break
        print(f"[verificar] reprovado ({tent + 1}):", v.problemas)
        problemas += v.problemas
        if any("gancho" in x.lower() or "próximo" in x.lower() for x in v.problemas) and seguinte:
            gancho = brain.teaser(seguinte)
            gtxt = f"(sobre {seguinte['nome']}) " + gancho.replace("|", " — ")
        ep = brain.escrever(heroi, seguinte, publicados, problemas)
        v = brain.verificar(ep, gtxt)
    if not v.aprovado:
        raise SystemExit(f"episódio reprovado 4x pelo verificador: {v.problemas}")
    print("[verificar] aprovado")
    d = ep.model_dump() | {"numero": numero, "fila": heroi["nome"]}
    # a última cena é só "Nome. Herói de África." (a chamada para seguir é visual + frase gravada)
    d["proximo"] = gancho
    (pasta / "episodio.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))

    # 2) ilustrações + revisão (refaz as más 1x)
    for i, c in enumerate(ep.cenas):
        media.ilustrar(c.prompt, ep.personagem, pasta / "cenas" / f"c{i + 1:02d}.jpg")
    try:
        rev = brain.rever_imagens(ep, pasta / "cenas")
        for nome, motivo in zip(rev.refazer, rev.motivos + [""] * len(rev.refazer)):
            i = int(re.sub(r"\D", "", nome) or 0) - 1
            if 0 <= i < len(ep.cenas):
                print(f"[rever] refazer c{i + 1:02d}: {motivo}")
                media.ilustrar(f"2D cartoon illustration, same flat animated style. {ep.cenas[i].prompt}. Fix: {motivo}", ep.personagem,
                               pasta / "cenas" / f"c{i + 1:02d}.jpg")
    except Exception as e:  # noqa: BLE001
        print(f"[rever] revisão das imagens falhou ({e}); sigo com as que há")

    # 3) narração + alinhamento (gera de novo se não corresponder ao texto)
    textos = [c.texto for c in ep.cenas]
    wav = pasta / "narracao.wav"
    for tent in range(2):
        media.narrar("\n\n".join(textos), wav)
        try:
            tempos = media.alinhar(wav, textos, pasta)
            break
        except RuntimeError as e:
            print(f"[voz] {e}")
            if tent:
                raise
    wav.unlink()

    # 4) render
    media.render(pasta, d, tempos, pasta / "reel.mp4")
    d["thumb_ms"] = int(max(0, media.dur(pasta / "reel.mp4") - 9) * 1000)  # capa = cartão final com o nome
    (pasta / "episodio.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))
    for f in pasta.glob("voz_*.mp3"):
        f.unlink()
    st["pendente"] = {"numero": numero, "heroi": ep.heroi, "fila": heroi["nome"],
                      "pasta": str(pasta.relative_to(HERE))}
    if not teste:
        save(st)


def publicar() -> None:
    from . import ig
    st = load()
    pend = st.get("pendente")
    if not pend:
        print("nada para publicar")
        return
    pasta = HERE / pend["pasta"]
    d = json.loads((pasta / "episodio.json").read_text())
    tags = " ".join("#" + t.lstrip("#") for t in (["heroisdeafrica"] + d.get("hashtags", []))[:9])
    legenda = f"{d['legenda'].strip()}\n\n{tags}"
    url = f"https://raw.githubusercontent.com/{REPO}/main/herois/{pend['pasta']}/reel.mp4"
    thumb = int(d.get("thumb_ms") or 60000)
    link = ig.publicar_reel(url, legenda, thumb)
    print(f"[ig] publicado: {link}")
    st["publicados"].append(pend | {"permalink": link, "data": datetime.now(timezone.utc).isoformat(timespec="minutes")})
    st["pendente"] = None
    save(st)


if __name__ == "__main__":
    {"criar": criar, "publicar": publicar}[sys.argv[1]]()
