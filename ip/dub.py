"""Dobragem: gera uma faixa de voz (Gemini TTS, a mesma voz dos Reels) por frase, a partir de um JSON [{"s":..,"t":..}]."""
import json
import sys
from pathlib import Path

from . import reel

STYLE = "Diz em português de Lisboa, como narrador de um documentário de tecnologia: tom inspirador, calmo e confiante:\n\n"


def main(src: str, out: str) -> None:
    lines = json.loads(Path(src).read_text())
    o = Path(out)
    o.mkdir(parents=True, exist_ok=True)
    reel.GEMINI_STYLE = STYLE
    for i, l in enumerate(lines):
        reel._gemini_tts(l["t"], o / f"{i:02d}.wav")
        print(f"[dub] {i:02d} {l['t']}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
