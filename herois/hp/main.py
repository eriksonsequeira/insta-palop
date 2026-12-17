"""Heróis de África — um Reel por dia, 100% automático.

  python -m hp.main criar      → escreve, verifica, ilustra, narra e faz o render do próximo episódio (vai para a reserva "pendentes")
  python -m hp.main publicar   → publica o 1.º episódio da reserva no Instagram e no YouTube
  python -m hp.main youtube    → envia para o YouTube os episódios publicados que ainda lá não estão
  python -m hp.main legendas   → gera as legendas em falta
  python -m hp.main semanal    → compilação semanal (vídeo longo) no YouTube
  python -m hp.main relatorio  → relatório semanal (aviso no GitHub)
  python -m hp.main story_criar / story → curiosidades "Sabias que…?" nos Stories (hp/curiosidades.py)
"""
import json
import re
import sys
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path



HERE = Path(__file__).resolve().parents[1]
STATE = HERE / "state.json"
FILA = json.loads((HERE / "fila.json").read_text())
REPO = "eriksonsequeira/insta-palop"


RESERVA = 5  # episódios prontos (e revistos) à espera de publicação


def load() -> dict:
    st = json.loads(STATE.read_text()) if STATE.exists() else {"publicados": [], "pendentes": []}
    if "pendentes" not in st:  # formato antigo: um só "pendente"
        st["pendentes"] = [st["pendente"]] if st.get("pendente") else []
    st.pop("pendente", None)
    st["pendentes"].sort(key=lambda p: p["numero"])
    return st


def save(st: dict) -> None:
    STATE.write_text(json.dumps(st, ensure_ascii=False, indent=1))


def slug(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:40]


def proximo_da_fila(st: dict, saltar: int = 0) -> dict | None:
    feitos = {p["fila"] for p in st["publicados"]} | {p["fila"] for p in st["pendentes"]}
    livres = [h for h in FILA if h["nome"] not in feitos]
    return livres[saltar] if len(livres) > saltar else None


def numero_de(st: dict, nome: str) -> int:
    """Nº do episódio = posição na fila entre os ainda não publicados (um episódio refeito mantém o seu lugar)."""
    publicados = {p["fila"] for p in st["publicados"]}
    por_publicar = [h["nome"] for h in FILA if h["nome"] not in publicados]
    return len(st["publicados"]) + 1 + por_publicar.index(nome)


def seguinte_de(nome: str) -> dict | None:
    nomes = [h["nome"] for h in FILA]
    i = nomes.index(nome)
    return FILA[i + 1] if i + 1 < len(FILA) else None


def criar() -> None:
    import os
    from . import brain, media
    st = load()
    teste = os.environ.get("DRY") == "1"
    if teste:  # modo de teste: trata os pendentes como publicados e não mexe no estado
        st = {"publicados": st["publicados"] + st["pendentes"], "pendentes": []}
    if len(st["pendentes"]) >= RESERVA:
        print(f"a reserva já está cheia ({RESERVA}): {[p['pasta'] for p in st['pendentes']]}")
        return
    heroi = proximo_da_fila(st)
    if not heroi:
        raise SystemExit("a fila de heróis acabou — acrescentar nomes a herois/fila.json")
    seguinte = seguinte_de(heroi["nome"])  # o gancho anuncia sempre o herói seguinte na fila
    numero = numero_de(st, heroi["nome"])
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
    if v.correcoes:
        gancho = brain.aplicar_correcoes(ep, gancho, v.correcoes)
    print("[verificar] aprovado")
    d = ep.model_dump() | {"numero": numero, "fila": heroi["nome"]}
    # a última cena é só "Nome. Herói de África." (a chamada para seguir é visual + frase gravada)
    d["proximo"] = gancho
    (pasta / "episodio.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))

    # 2) ilustrações + revisão: até 3 rondas (revê de novo as refeitas) — para passar à primeira na revisão das 11:30
    for i, c in enumerate(ep.cenas):
        media.ilustrar(c.prompt, ep.personagem, pasta / "cenas" / f"c{i + 1:02d}.jpg")
    for ronda in range(3):
        try:
            rev = brain.rever_imagens(ep, pasta / "cenas")
        except Exception as e:  # noqa: BLE001
            print(f"[rever] revisão das imagens falhou ({e}); sigo com as que há")
            break
        if not rev.refazer:
            print(f"[rever] imagens aprovadas (ronda {ronda + 1})")
            break
        for nome, motivo in zip(rev.refazer, rev.motivos + [""] * len(rev.refazer)):
            i = int(re.sub(r"\D", "", nome) or 0) - 1
            if 0 <= i < len(ep.cenas):
                print(f"[rever] ronda {ronda + 1}: refazer c{i + 1:02d}: {motivo}")
                media.ilustrar(f"2D cartoon illustration, same flat animated style. {ep.cenas[i].prompt}. Fix: {motivo}",
                               ep.personagem, pasta / "cenas" / f"c{i + 1:02d}.jpg")

    # 3) narração + alinhamento (gera de novo se não corresponder ao texto)
    textos = [c.texto for c in ep.cenas]
    try:  # prepara já as frases sobre mortes para o gerador de voz não recusar (poupa a quota da voz)
        textos = brain.suavizar(textos)
        for c, t in zip(ep.cenas, textos):
            c.texto = t
        d["cenas"] = [c.model_dump() for c in ep.cenas]
    except Exception as e:  # noqa: BLE001
        print(f"[suavizar] falhou ({e}); sigo com o texto original")
    wav = pasta / "narracao.wav"
    for tent in range(2):
        novos = media.narrar(textos, wav)
        if novos != textos:  # frases suavizadas para o gerador de voz → o guião guardado acompanha
            textos = novos
            for c, t in zip(ep.cenas, textos):
                c.texto = t
            d["cenas"] = [c.model_dump() for c in ep.cenas]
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
    try:
        media.legendas(pasta / "reel.mp4", textos, pasta / "legendas.srt")
    except Exception as e:  # noqa: BLE001 — as legendas são um extra, não travam o episódio
        print(f"[legendas] falhou: {e}")
    (pasta / "episodio.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))
    for f in pasta.glob("voz_*.mp3"):
        f.unlink()
    if not teste:
        st = load()  # o estado pode ter mudado durante os ~25 min do render (revisão, publicação)
        if heroi["nome"] in {p["fila"] for p in st["publicados"] + st["pendentes"]}:
            raise SystemExit(f"{heroi['nome']} já foi criado por outra execução entretanto — não gravo o repetido")
        st["pendentes"].append({"numero": numero, "heroi": ep.heroi, "fila": heroi["nome"],
                                "pasta": str(pasta.relative_to(HERE))})
        st["pendentes"].sort(key=lambda p: p["numero"])
        save(st)


HORA_PUBLICAR = (18, 0)  # hora de Lisboa; a Agenda lança às 17:30 e o vídeo fica à espera da hora exata


def _hora_marcada() -> datetime:
    from zoneinfo import ZoneInfo
    return datetime.now(ZoneInfo("Europe/Lisbon")).replace(hour=HORA_PUBLICAR[0], minute=HORA_PUBLICAR[1],
                                                            second=0, microsecond=0)


def publicar() -> None:
    from . import ig, yt
    st = load()
    if not st["pendentes"]:
        print("nada para publicar")
        return
    pend = st["pendentes"][0]
    if pend["numero"] != len(st["publicados"]) + 1:
        raise SystemExit(f"o próximo episódio (nº {len(st['publicados']) + 1}) ainda não está pronto; "
                         f"há {[p['numero'] for p in st['pendentes']]} — não salto episódios")
    pasta = HERE / pend["pasta"]
    d = json.loads((pasta / "episodio.json").read_text())
    tags = " ".join("#" + t.lstrip("#") for t in (["heroisdeafrica"] + d.get("hashtags", []))[:9])
    legenda = f"{d['legenda'].strip()}\n\n{tags}"
    url = f"https://raw.githubusercontent.com/{REPO}/main/herois/{pend['pasta']}/reel.mp4"
    thumb = int(d.get("thumb_ms") or 60000)
    alvo = _hora_marcada()
    agendar = alvo > datetime.now(timezone.utc) + timedelta(minutes=4)
    if agendar and yt.ativo():  # YouTube: envia já e agenda para a hora exata (fica público sozinho)
        try:
            em = alvo.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            pend["youtube"] = yt.publicar(str(pasta / "reel.mp4"), d, publicar_em=em)
            pend["yt_seo"], pend["yt_cc"] = yt.SEO, (pasta / "legendas.srt").exists()
            print(f"[yt] agendado para {alvo:%H:%M}: {pend['youtube']}")
            save(st)  # se o Instagram falhar, não volta a enviar para o YouTube
        except Exception as e:  # noqa: BLE001 — se falhar, segue depois do Instagram como antes
            print(f"[yt] agendamento falhou: {e}")
    link = ig.publicar_reel(url, legenda, thumb, as_=alvo.timestamp() if agendar else None)
    print(f"[ig] publicado: {link}")
    st["publicados"].append(pend | {"permalink": link, "data": datetime.now(timezone.utc).isoformat(timespec="minutes")})
    st["pendentes"].pop(0)
    save(st)
    youtube()


def youtube(maximo: int = 2) -> None:
    """Envia para o YouTube os episódios já publicados no Instagram que ainda lá não estão (o de hoje e atrasados)."""
    from . import yt
    if not yt.ativo():
        print("[yt] canal ainda não autorizado — saltado")
        return
    st = load()
    feitos = 0
    for p in st["publicados"]:
        if p.get("youtube") or feitos >= maximo:
            continue
        pasta = HERE / p["pasta"]
        try:
            link = yt.publicar(str(pasta / "reel.mp4"), json.loads((pasta / "episodio.json").read_text()))
        except Exception as e:  # noqa: BLE001 — o YouTube não pode travar o Instagram; tenta de novo amanhã
            print(f"[yt] falhou {p['heroi']}: {e}")
            break
        print(f"[yt] publicado: {link}")
        p["youtube"] = link
        p["yt_seo"] = yt.SEO
        p["yt_cc"] = (pasta / "legendas.srt").exists()
        feitos += 1
        save(st)
    for p in st["publicados"]:  # metadados de SEO novos → atualiza os vídeos antigos (e põe-nos na playlist)
        if p.get("youtube") and p.get("yt_seo", 1) < yt.SEO:
            d = json.loads((HERE / p["pasta"] / "episodio.json").read_text())
            try:
                yt.atualizar(p["youtube"], d)
                if p.get("yt_seo", 1) < 2:
                    yt.na_playlist(p["youtube"].rstrip("/").rsplit("/", 1)[-1])
            except Exception as e:  # noqa: BLE001
                print(f"[yt] atualizar falhou {p['heroi']}: {e}")
                break
            print(f"[yt] SEO atualizado: {p['heroi']}")
            p["yt_seo"] = yt.SEO
            save(st)
    for p in st["publicados"]:  # legendas em falta (vídeos enviados antes de haver legendas)
        srt = HERE / p["pasta"] / "legendas.srt"
        if p.get("youtube") and not p.get("yt_cc") and srt.exists():
            try:
                yt.legendar(p["youtube"].rstrip("/").rsplit("/", 1)[-1], srt)
            except Exception as e:  # noqa: BLE001
                print(f"[yt] legendas falharam {p['heroi']}: {e}")
                break
            print(f"[yt] legendas: {p['heroi']}")
            p["yt_cc"] = True
            save(st)


def legendas() -> None:
    """Gera legendas.srt para os episódios (publicados e na reserva) que ainda não as têm."""
    from . import media
    st = load()
    for p in st["publicados"] + st["pendentes"]:
        pasta = HERE / p["pasta"]
        if (pasta / "legendas.srt").exists():
            continue
        d = json.loads((pasta / "episodio.json").read_text())
        media.legendas(pasta / "reel.mp4", [c["texto"] for c in d["cenas"]], pasta / "legendas.srt")


def semanal() -> None:
    """Domingo: compilação longa (16:9, capítulos) com os episódios da semana, no YouTube."""
    from . import semanal as sem
    sem.correr(load(), HERE, save)


def story() -> None:
    from . import curiosidades
    curiosidades.publicar()


def story_criar() -> None:
    from . import curiosidades
    curiosidades.criar()


def relatorio() -> None:
    """Segunda-feira: relatório de seguidores/visualizações (aviso no GitHub)."""
    from . import relatorio as rel
    st = load()
    feitos = {p["fila"] for p in st["publicados"] + st["pendentes"]}
    rel.correr(st, HERE, sum(h["nome"] not in feitos for h in FILA))


if __name__ == "__main__":
    {"criar": criar, "publicar": publicar, "youtube": youtube, "legendas": legendas,
     "semanal": semanal, "relatorio": relatorio, "story": story, "story_criar": story_criar}[sys.argv[1]]()
