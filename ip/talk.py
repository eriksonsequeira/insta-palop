"""Reels pessoais (pessoa a falar): corta pausas/respirações, corrige cor e som, e devolve as palavras com os
novos tempos para o Remotion pôr legendas, zooms e grafismos."""
import json
import subprocess
from pathlib import Path

GAP_KEEP = 0.12      # pausa que fica entre frases depois do corte
MAX_GAP = 0.35       # pausas maiores do que isto são encurtadas
PAD = 0.06           # margem antes/depois de cada bloco de fala


def segments(words: list[dict], total: float) -> list[tuple[float, float]]:
    segs = []
    cur_s = max(0.0, words[0]["s"] - PAD)
    cur_e = words[0]["e"]
    for w in words[1:]:
        if w["s"] - cur_e > MAX_GAP:
            segs.append((cur_s, min(total, cur_e + PAD)))
            cur_s = max(0.0, w["s"] - PAD)
        cur_e = w["e"]
    segs.append((cur_s, min(total, cur_e + 0.35)))
    return segs


def remap(words: list[dict], segs: list[tuple[float, float]]) -> tuple[list[dict], list[float]]:
    """Novos tempos das palavras e início de cada bloco (para os cortes/zooms)."""
    out, starts, offset = [], [], 0.0
    for a, b in segs:
        starts.append(round(offset, 3))
        for w in words:
            if a <= w["s"] < b:
                out.append({"text": w["w"], "start": round(w["s"] - a + offset, 3), "end": round(min(w["e"], b) - a + offset, 3)})
        offset += (b - a)
    return out, starts


def cut(src: Path, segs: list[tuple[float, float]], out: Path) -> float:
    parts, inputs = [], []
    for i, (a, b) in enumerate(segs):
        parts.append(f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{i}];"
                     f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={max(0, b - a - 0.03):.3f}:d=0.03[a{i}];")
        inputs.append(f"[v{i}][a{i}]")
    n = len(segs)
    # cor: mais luz e contraste, menos amarelo; som: limpar graves, comprimir e normalizar para Reels
    fc = "".join(parts) + "".join(inputs) + f"concat=n={n}:v=1:a=1[vc][ac];" \
        "[vc]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920," \
        "eq=brightness=0.05:contrast=1.08:saturation=1.05:gamma=1.08,colorbalance=rs=-0.04:bs=0.05:rm=-0.03:bm=0.03," \
        "unsharp=5:5:0.5,fps=30,format=yuv420p[vo];" \
        "[ac]highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-15:TP=-1.5:LRA=9[ao]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-filter_complex", fc, "-map", "[vo]", "-map", "[ao]",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    str(out)], check=True)
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout)


def prepare(src: Path, words_json: Path, out_dir: Path) -> dict:
    words = json.loads(words_json.read_text())
    total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
                                 capture_output=True, text=True).stdout)
    segs = segments(words, total)
    new_words, starts = remap(words, segs)
    dur = cut(src, segs, out_dir / "talk.mp4")
    print(f"[talk] {total:.1f}s → {dur:.1f}s ({len(segs)} blocos, {total - dur:.1f}s de pausas cortadas)")
    return {"duration": round(dur, 3), "words": new_words, "cuts": starts}


# ---------------- plano de edição (o Claude como editor) ----------------
from pydantic import BaseModel, Field  # noqa: E402

from . import brain  # noqa: E402


class Cena(BaseModel):
    de: int = Field(description="índice da 1.ª palavra da cena")
    ate: int = Field(description="índice da última palavra da cena (inclusive)")
    layout: str = Field(description="'cara' (pessoa a falar), 'dividido' (imagem em cima, pessoa em baixo), "
                        "'imagem' (imagem em ecrã inteiro, só voz), 'texto' (frase-chave em letras gigantes)")
    imagem_busca: str = Field(default="", description="para 'dividido'/'imagem': 2–4 palavras EM INGLÊS de uma FOTO "
                              "REAL e concreta que ilustre o exemplo (ex.: 'humanoid robot', 'call center agents', "
                              "'small business owner laptop'); vazio nos outros")
    texto: str = Field(default="", description="para 'texto': a frase-chave curta (máx. 7 palavras) a mostrar")
    destaque: str | None = Field(default=None, description="número ou palavra curta para mostrar em grande, ou null")


class Plano(BaseModel):
    cenas: list[Cena]


EDIT_RULES = """És um editor de Reels de alta retenção (estilo criadores de tecnologia e negócios).
Recebes a transcrição de uma pessoa a falar para a câmara, palavra a palavra com índice e tempo (segundos).
Divide o vídeo em cenas que cobrem TODAS as palavras, por ordem, sem buracos nem sobreposições.
Regras:
- Cada cena dura 1,5 a 3,5 s (muda de cena a cada frase ou meia frase). Corta sempre em fim de palavra.
- Primeiras 3 s: 'cara' (a pessoa a dizer o gancho). Última cena: 'cara'.
- Mistura: cerca de 40% 'cara', 30% 'dividido', 15% 'imagem', 15% 'texto'. Nunca dois 'texto' seguidos.
- 'dividido' e 'imagem' quando a fala dá um EXEMPLO concreto (algo que se pode mostrar numa foto real).
- 'texto' nas frases-chave, viragens e números (com 'destaque' para números: ex. '2h vs 2 dias').
- As imagens têm de ser coisas reais e reconhecíveis (sem conceitos abstratos que não se fotografam)."""


def plan(words: list[dict]) -> Plano:
    listing = "\n".join(f"{i}: {w['text']} ({w['start']:.1f}s)" for i, w in enumerate(words))
    res = brain._parse_cli(f"{EDIT_RULES}\n\nTRANSCRIÇÃO:\n{listing}", Plano, tools="", system=False)
    # garantir cobertura contínua
    cen = sorted(res.cenas, key=lambda c: c.de)
    for i, c in enumerate(cen):
        c.de = 0 if i == 0 else cen[i - 1].ate + 1
        if i == len(cen) - 1:
            c.ate = len(words) - 1
    return Plano(cenas=[c for c in cen if c.de <= c.ate])
