"""Pré-visualização de Stories de proximidade (não publica): um de cada tipo, em preview/."""
import json
from pathlib import Path

from . import brain
from .config import MEDIA
from .render import render_pill
from .storyvideo import render_video

ps = sorted(MEDIA.glob("pessoal-*/reel.json"))
ctx = "\n\n".join(json.loads(p.read_text())["legenda"][:600] for p in ps[-2:])
for tipo in ["pergunta", "dica", "bastidores", "reflexao", "lembrete"]:
    p = brain.write_prox(tipo, ctx, [])
    p.tipo = tipo
    print(f"[preview] {tipo}: {p.titulo} | {p.texto}")
    render_pill(p, Path("preview") / tipo)
    render_video(p, Path("preview") / tipo)
