"""Stories animados (vídeo 7 s) com o Remotion: StoryInfo (notícias/curiosidades) e StoryProx (proximidade)."""
import json
import shutil
import subprocess
from pathlib import Path

from .brain import PROX_TIPOS, StoryPill
from .config import IG_HANDLE, ROOT

STUDIO = ROOT / "reel-studio"
INFO = {"noticia", "hype", "curiosidade", "ferramenta", "dado", "dica", "ideia"}


def render_video(p: StoryPill, out_dir: Path) -> Path | None:
    from .render import _avatar_uri, _reel_frame  # garantem os ficheiros em cache

    pub = STUDIO / "public"
    assets = pub / "story_assets"
    assets.mkdir(parents=True, exist_ok=True)
    if (p.modo or ("prox" if p.tipo in PROX_TIPOS else "info")) == "prox":
        comp = "StoryProx"
        _avatar_uri()
        avatar = ""
        perfil = ROOT / "assets" / "perfil.jpg"
        if perfil.exists():
            shutil.copy(perfil, assets / "perfil.jpg")
            avatar = "story_assets/perfil.jpg"
        frame = ""
        if p.tipo in ("bastidores", "lembrete"):
            _reel_frame(0.15 if p.tipo == "bastidores" else 0.45)
            frames = sorted((ROOT / "media").glob("pessoal-*/frame*.jpg"))
            want = "frame15.jpg" if p.tipo == "bastidores" else "frame45.jpg"
            pick = [f for f in frames if f.name == want]
            if pick:
                shutil.copy(pick[-1], assets / want)
                frame = f"story_assets/{want}"
        props = {"tipo": p.tipo, "titulo": p.titulo, "texto": p.texto, "avatar": avatar, "frame": frame, "nome": "Erikson Sequeira"}
    elif p.tipo in INFO:
        comp = "StoryInfo"
        props = {"tipo": p.tipo, "titulo": p.titulo, "texto": p.texto, "destaque": p.destaque, "fonte": p.fonte_nome or "",
                 "handle": IG_HANDLE, "cta": p.convite_seguir or f"Segue {IG_HANDLE} para mais"}
    else:
        return None
    pf = pub / "_story_props.json"
    pf.write_text(json.dumps(props, ensure_ascii=False))
    out = (out_dir / "story.mp4").resolve()
    try:
        subprocess.run(["npx", "remotion", "render", "src/index.ts", comp, str(out), '--props=public/_story_props.json',
                        "--log=error", "--crf=20"], cwd=STUDIO, check=True, timeout=600)
        print(f"[story] vídeo animado: {out.name} ({comp}/{p.tipo})")
        return out
    except Exception as e:  # noqa: BLE001 — sem vídeo, publica-se a imagem
        print(f"[story] vídeo falhou ({e}); fica a imagem")
        return None
    finally:
        pf.unlink(missing_ok=True)
