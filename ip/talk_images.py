"""Procura imagens para um Reel pessoal (corre no GitHub, onde estão as chaves Pixabay/Pexels)."""
import json
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

from . import refimages

d = Path(sys.argv[1])
words = json.loads((d / "words.json").read_text())
cenas = json.loads((d / "plano.json").read_text())["cenas"]
objs = [SimpleNamespace(imagem_busca=c["imagem_busca"] if c["layout"] in ("dividido", "imagem") else "",
                        fala=" ".join(w["text"] for w in words[c["de"]:c["ate"] + 1])) for c in cenas]
work = d / "_work"
chosen = refimages.pick(objs, work, illustrative=True)
out = d / "img"
out.mkdir(exist_ok=True)
meta = {}
for ci, info in chosen.items():
    shutil.copy(info["path"], out / f"c{ci}.jpg")
    meta[ci] = {k: v for k, v in info.items() if k != "path"}
(d / "imagens.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
shutil.rmtree(work, ignore_errors=True)
