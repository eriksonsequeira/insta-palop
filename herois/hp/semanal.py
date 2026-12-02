"""Compilação semanal para o YouTube (vídeo LONGO, 16:9, com capítulos): junta os episódios publicados que ainda não
entraram numa compilação. Os vídeos longos contam para as horas de visualização (monetização) e são vistos durante anos.

  python -m hp.main semanal
"""
import json
import subprocess
import tempfile
from pathlib import Path

MIN_EPISODIOS = 5
MAX_EPISODIOS = 7


def _dur(f: Path) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                capture_output=True, text=True, check=True).stdout.strip())


def _paisagem(src: Path, dst: Path) -> None:
    """Vertical 9:16 → 16:9 1920x1080: o vídeo ao centro sobre uma versão desfocada dele próprio."""
    filtro = ("[0:v]split=2[a][b];"
              "[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=24:4,eq=brightness=-0.12[bg];"
              "[b]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0,fps=30,format=yuv420p[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-filter_complex", filtro, "-map", "[v]", "-map", "0:a",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-ac", "2", str(dst)], check=True)


def _mmss(t: float) -> str:
    t = int(t)
    return f"{t // 3600}:{t // 60 % 60:02d}:{t % 60:02d}" if t >= 3600 else f"{t // 60}:{t % 60:02d}"


def construir(eps: list[dict], here: Path, saida: Path) -> list[tuple[float, str]]:
    capitulos, t = [], 0.0
    with tempfile.TemporaryDirectory() as tmp:
        partes = []
        for i, p in enumerate(eps):
            dst = Path(tmp) / f"p{i:02d}.mp4"
            _paisagem(here / p["pasta"] / "reel.mp4", dst)
            capitulos.append((t, p["heroi"]))
            t += _dur(dst)
            partes.append(dst)
        lista = Path(tmp) / "lista.txt"
        lista.write_text("".join(f"file '{p}'\n" for p in partes))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy",
                        "-movflags", "+faststart", str(saida)], check=True)
    return capitulos


def metadados(eps: list[dict], capitulos: list[tuple[float, str]], n: int) -> dict:
    nomes = [p["heroi"] for p in eps]
    titulo = f"{len(eps)} Heróis de África que tens de conhecer: {', '.join(nomes[:3])} e mais | Compilação #{n}"
    if len(titulo) > 100:
        titulo = f"{len(eps)} Heróis de África que tens de conhecer | {nomes[0]} e mais | Compilação #{n}"[:100]
    caps = "\n".join(f"{_mmss(t)} {nome}" for t, nome in capitulos)
    descricao = (f"{len(eps)} histórias verdadeiras de heróis e heroínas de África, em desenho animado e em português: "
                 f"{', '.join(nomes[:-1])} e {nomes[-1]}.\n\n"
                 f"⏱️ Capítulos:\n{caps}\n\n"
                 "🔔 Subscreve: https://www.youtube.com/@herois_africanos?sub_confirmation=1\n"
                 "📸 Instagram: https://www.instagram.com/herois_africanos/\n\n"
                 "🎨 Ilustrações e voz criadas com IA; factos verificados em várias fontes.\n\n"
                 "#heroisdeafrica #historiadeafrica #historiaafricana #PALOP #africa")
    tags = ["heróis de África", "história de África", "história africana", "heróis africanos", "PALOP",
            "desenho animado", "história em português", "compilação"] + nomes
    out, total = [], 0
    for x in tags:
        if total + len(x) + 1 <= 480:
            out.append(x); total += len(x) + 1
    return {"title": titulo, "description": descricao[:4900], "tags": out}


def correr(st: dict, here: Path, save) -> None:
    from . import yt
    if not yt.ativo():
        print("[semanal] YouTube não autorizado — saltado")
        return
    eps = [p for p in st["publicados"] if not p.get("compilacao")][:MAX_EPISODIOS]
    if len(eps) < MIN_EPISODIOS:
        print(f"[semanal] só {len(eps)} episódios novos (mínimo {MIN_EPISODIOS}) — fica para a próxima semana")
        return
    n = 1 + len({p["compilacao"] for p in st["publicados"] if p.get("compilacao")})
    saida = here / "compilacao.mp4"
    capitulos = construir(eps, here, saida)
    meta = metadados(eps, capitulos, n)
    print(f"[semanal] {meta['title']} ({_dur(saida) / 60:.1f} min)")
    try:
        link = yt.publicar_longo(str(saida), meta)
    finally:
        saida.unlink(missing_ok=True)
    print(f"[semanal] publicado: {link}")
    for p in eps:
        p["compilacao"] = link
    save(st)
    (here / "compilacoes.json").write_text(json.dumps(
        json.loads((here / "compilacoes.json").read_text()) + [{"n": n, "link": link, "herois": [p["heroi"] for p in eps]}]
        if (here / "compilacoes.json").exists() else
        [{"n": n, "link": link, "herois": [p["heroi"] for p in eps]}], ensure_ascii=False, indent=1))
