"""Gera as imagens do carrossel (1080x1350) a partir do template HTML."""
from html import escape
from pathlib import Path

from .brain import PILL_TIPOS, PROX_TIPOS, Post, StoryPill
from .config import IG_HANDLE, TEMPLATES

ACCENTS = {"ia": "#A78BFA", "tecnologia": "#2DD4BF", "negocios": "#F5B83D"}
LABELS = {"ia": "Inteligência Artificial", "tecnologia": "Tecnologia", "negocios": "Negócios"}


def _footer(i: int, n: int) -> str:
    dots = "".join(f'<i class="{"on" if j <= i else ""}"></i>' for j in range(n))
    return f'<footer><span class="handle">{escape(IG_HANDLE)}</span><span class="progress">{dots}</span></footer>'


def _cover_title(t: str) -> str:
    """Pinta a última palavra do título com a cor do pilar."""
    words = escape(t).split(" ")
    if len(words) > 2:
        words[-1] = f"<em>{words[-1]}</em>"
    return " ".join(words)


def build_html(post: Post) -> str:
    n = len(post.slides) + 2
    parts = [
        f'<section class="slide cover"><div class="chip">{LABELS[post.pilar]}</div>'
        f"<h1>{_cover_title(post.capa_titulo)}</h1>"
        f'<p class="sub">{escape(post.capa_subtitulo)}</p>'
        f'<div class="swipe">Desliza <span>→</span></div>{_footer(0, n)}</section>'
    ]
    for i, s in enumerate(post.slides, start=1):
        big = ""
        if s.destaque:
            cls = "big small" if len(s.destaque) > 7 else "big"
            big = f'<div class="{cls}">{escape(s.destaque)}</div>'
        parts.append(
            f'<section class="slide content"><div class="num">{i:02d} / {len(post.slides):02d}</div>'
            f"<h2>{escape(s.titulo)}</h2>{big}"
            f'<p class="body{"" if big else " solo"}">{escape(s.texto)}</p>{_footer(i, n)}</section>'
        )
    parts.append(
        f'<section class="slide cta"><div class="chip">Resumo</div><h2>{escape(post.cta_titulo)}</h2>'
        '<div class="actions">'
        '<div class="act"><b>↓</b>Guarda para rever depois</div>'
        '<div class="act"><b>↗</b>Partilha com quem precisa</div>'
        f'<div class="act"><b>+</b>{escape(post.convite_seguir or "Segue " + IG_HANDLE)}</div>'
        f"</div>{_footer(n - 1, n)}</section>"
    )
    tpl = (TEMPLATES / "carousel.html").read_text()
    return tpl.replace("__ACCENT__", ACCENTS[post.pilar]).replace("__SLIDES__", "\n".join(parts))


def build_story_html(post: Post) -> str:
    """Story 1080x1920: título + dado principal + chamada para o post. Respeita as zonas seguras (topo/fundo)."""
    big = ""
    if post.story_gancho:
        big = f'<div class="story-fact"><p class="hook">{escape(post.story_gancho)}</p></div>'

    section = (
        f'<section class="slide story"><div class="chip">{LABELS[post.pilar]}</div>'
        f"<h1>{_cover_title(post.capa_titulo)}</h1>"
        f'<p class="sub">{escape(post.capa_subtitulo)}</p>{big}'
        f'<div class="story-cta"><span>Novo post no meu perfil</span><b>→</b></div>'
        f'<div class="story-handle">{escape(IG_HANDLE)}</div></section>'
    )
    extra = """<style>
  .slide.story { height: 1920px; padding: 250px 88px 340px; }
  .slide.story h1 { margin-top: 64px; font-size: 118px; }
  .slide.story .sub { font-size: 44px; }
  .story-fact { margin-top: 80px; padding-top: 48px; border-top: 2px solid rgba(244,241,234,.12); }
  .story-fact .big { margin: 0; }
  .hook { font: 600 54px/1.25 "Space Grotesk", sans-serif; color: var(--ink); letter-spacing: -.01em; text-wrap: balance; }
  .fact-label { font: 500 38px/1.3 Inter, sans-serif; color: var(--muted); margin-top: 16px; }
  .story-cta { margin-top: auto;
    display: flex; justify-content: space-between; align-items: center;
    background: var(--accent); color: #0A0E1A; border-radius: 28px; padding: 36px 44px;
    font: 700 46px/1 "Space Grotesk", sans-serif; }
  .story-cta b { font-size: 60px; }
  .story-handle { margin-top: 28px; text-align: center; font: 600 32px/1 Inter, sans-serif; color: var(--muted); }
</style>"""
    tpl = (TEMPLATES / "carousel.html").read_text()
    return tpl.replace("__ACCENT__", ACCENTS[post.pilar]).replace("</head>", extra + "</head>").replace("__SLIDES__", section)


STORY_CSS = """<style>
  .slide.story { height: 1920px; padding: 250px 88px 340px; }
  .slide.story h1 { margin-top: 64px; font-size: 118px; }
  .slide.story .sub { font-size: 44px; }
  .story-fact { margin-top: 80px; padding-top: 48px; border-top: 2px solid rgba(244,241,234,.12); }
  .story-fact .big { margin: 0; }
  .hook { font: 600 54px/1.25 "Space Grotesk", sans-serif; color: var(--ink); letter-spacing: -.01em; text-wrap: balance; }
  .story-cta { margin-top: auto; display: flex; justify-content: space-between; align-items: center;
    background: var(--accent); color: #0A0E1A; border-radius: 28px; padding: 36px 44px;
    font: 700 46px/1 "Space Grotesk", sans-serif; }
  .story-cta b { font-size: 60px; }
  .story-handle { margin-top: 28px; text-align: center; font: 600 32px/1 Inter, sans-serif; color: var(--muted); }
  .pill .big { margin-top: auto; font-size: 230px; }
  .pill .big.small { font-size: 150px; }
  .pill h2 { font-size: 92px; margin-top: 48px; }
  .pill .big + h2 { margin-top: 28px; }
  .pill .chip + h2 { margin-top: auto; }
  .pill .body { margin-top: 44px; font-size: 48px; line-height: 1.4; color: #D9DCE5; }
  .pill .src { margin-top: 36px; font: 500 30px/1 Inter, sans-serif; color: var(--muted); }
  .pill .follow { margin-top: 72px; border: 2px solid var(--accent); color: var(--ink); border-radius: 28px;
    padding: 32px 44px; font: 600 40px/1.2 Inter, sans-serif; text-align: center; }
  .pill .follow b { color: var(--accent); }
</style>"""


def _avatar_uri() -> str:
    """Foto de perfil do Instagram (escolhida pelo Erikson), em cache; vazio se não houver token."""
    import base64
    import requests
    cache = TEMPLATES.parent / "assets" / "perfil.jpg"
    if not cache.exists():
        try:
            from . import instagram
            from .config import IG_USER_ID
            url = instagram._req("GET", IG_USER_ID, fields="profile_picture_url").get("profile_picture_url")
            if url:
                cache.parent.mkdir(exist_ok=True)
                data = requests.get(url, timeout=30).content
                if data[:3] == b"\xff\xd8\xff":  # só guarda se for mesmo um JPEG (senão ficava um círculo vazio)
                    cache.write_bytes(data)
                else:
                    print("[story] foto de perfil inválida (não é JPEG)")
        except Exception as e:  # noqa: BLE001
            print(f"[story] sem foto de perfil: {e}")
    return "data:image/jpeg;base64," + base64.b64encode(cache.read_bytes()).decode() if cache.exists() else ""


PROX_CSS = """<style>
  .prox { justify-content: center; }
  .prox .who { display: flex; align-items: center; gap: 26px; margin-bottom: 70px; }
  .prox .who img, .prox .who .ini { width: 130px; height: 130px; border-radius: 50%; object-fit: cover; border: 5px solid var(--accent); }
  .prox .who .ini { display: flex; align-items: center; justify-content: center; background: #1B1F2E; font: 800 54px/1 Inter; color: var(--ink); }
  .prox .who .nm { font: 800 44px/1.1 Inter, sans-serif; color: var(--ink); }
  .prox .who .tp { font: 600 30px/1.2 Inter, sans-serif; color: var(--accent); margin-top: 6px; }
  .prox h2 { font-size: 96px; line-height: 1.05; }
  .prox .body { margin-top: 48px; font-size: 52px; line-height: 1.35; color: #DDE1EA; }
  .prox .reply { margin-top: 80px; display: inline-flex; align-items: center; gap: 18px; padding: 30px 44px; border-radius: 999px;
    background: rgba(255,255,255,.08); border: 2px solid rgba(255,255,255,.25); font: 700 40px/1 Inter; color: var(--ink); }
</style>"""


def _reel_frame(at: float = 0.35) -> str:
    """Imagem do último Reel pessoal (para Bastidores / Vídeo novo), como data URI; vazio se não houver."""
    import base64
    import subprocess
    vids = sorted((TEMPLATES.parent / "media").glob("pessoal-*/reel.mp4"))
    if not vids:
        return ""
    v = vids[-1]
    out = v.parent / f"frame{int(at * 100)}.jpg"
    if not out.exists():
        try:
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(v)],
                                       capture_output=True, text=True, check=True).stdout)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{dur * at:.2f}", "-i", str(v), "-frames:v", "1", "-vf", "scale=540:-1", str(out)], check=True)
        except Exception as e:  # noqa: BLE001
            print(f"[story] sem imagem do Reel: {e}")
            return ""
    return "data:image/jpeg;base64," + base64.b64encode(out.read_bytes()).decode()


PROX_VARIANTS = """<style>
  .px { width: 1080px; height: 1920px; position: relative; overflow: hidden; font-family: Inter, sans-serif; color: #fff; box-sizing: border-box; }
  .px .who { position: absolute; left: 80px; top: 250px; display: flex; align-items: center; gap: 22px; }
  .px .who img, .px .who .ini { width: 110px; height: 110px; border-radius: 50%; object-fit: cover; border: 4px solid rgba(255,255,255,.9); }
  .px .who .ini { display: flex; align-items: center; justify-content: center; background: #222; font: 800 48px/1 Inter; }
  .px .who .nm { font: 800 40px/1.1 Inter; } .px .who .tp { font: 600 28px/1.2 Inter; opacity: .85; margin-top: 4px; }
  .px .reply { position: absolute; left: 80px; right: 80px; bottom: 300px; text-align: center; padding: 30px; border-radius: 999px;
    background: rgba(255,255,255,.14); border: 2px solid rgba(255,255,255,.35); font: 700 38px/1 Inter; }
  /* pergunta: sticker de pergunta do Instagram */
  .px.q { background: radial-gradient(120% 80% at 20% 10%, #8B5CF6 0%, #6D28D9 40%, #1E0B4B 100%); }
  .px.q .stk { position: absolute; left: 110px; right: 110px; top: 560px; background: #fff; border-radius: 44px; overflow: hidden; box-shadow: 0 40px 90px rgba(0,0,0,.45); transform: rotate(-2deg); }
  .px.q .stk .hd { background: linear-gradient(90deg, #F58529, #DD2A7B, #8134AF); padding: 26px 40px; font: 800 34px/1 Inter; letter-spacing: .06em; }
  .px.q .stk .qq { color: #111; padding: 40px 44px 20px; font: 800 66px/1.12 "Space Grotesk", Inter; letter-spacing: -.02em; }
  .px.q .stk .in { margin: 10px 44px 44px; padding: 28px 30px; border-radius: 22px; background: #F1F1F4; color: #8E8E93; font: 500 34px/1 Inter; }
  .px.q .sub { position: absolute; left: 110px; right: 110px; top: 1150px; font: 500 40px/1.35 Inter; color: #fff; opacity: .95; }
  /* dica: ficha verde-lima em planta */
  .px.d { background: #0A1020; }
  .px.d .grid { position: absolute; inset: 0; background-image: radial-gradient(rgba(140,180,255,.22) 1.6px, transparent 1.6px); background-size: 36px 36px; }
  .px.d .tag { position: absolute; left: 80px; top: 470px; background: #C8FF4D; color: #0A1020; font: 900 44px/1 Inter; padding: 18px 30px; border-radius: 16px; letter-spacing: .04em; }
  .px.d h2 { position: absolute; left: 80px; right: 80px; top: 580px; font: 800 88px/1.05 "Space Grotesk", Inter; letter-spacing: -.03em; }
  .px.d .card { position: absolute; left: 80px; right: 80px; top: 920px; padding: 40px 44px; border-radius: 30px; border: 3px solid #C8FF4D; background: rgba(200,255,77,.06); font: 500 44px/1.4 Inter; }
  /* bastidores: polaroid + nota manuscrita */
  .px.b { background: #EFE7DA; color: #2A2418; }
  .px.b .who .nm, .px.b .who .tp { color: #2A2418; } .px.b .who img { border-color: #2A2418; }
  .px.b .pol { position: absolute; left: 190px; top: 410px; width: 740px; padding: 30px 30px 120px; background: #fff; box-shadow: 0 30px 70px rgba(0,0,0,.25); transform: rotate(-4deg); }
  .px.b .pol img { width: 100%; height: 600px; object-fit: cover; display: block; }
  .px.b .pol .cap { position: absolute; left: 40px; right: 40px; bottom: 30px; font: 700 54px/1 Caveat, cursive; color: #2A2418; }
  .px.b .note { position: absolute; left: 110px; right: 110px; top: 1190px; font: 700 50px/1.15 Caveat, cursive; color: #2A2418; }
  .px.b .reply { background: rgba(0,0,0,.08); border-color: rgba(0,0,0,.25); color: #2A2418; }
  /* reflexão: citação gigante */
  .px.r { background: linear-gradient(160deg, #F59E0B 0%, #EA580C 55%, #7C2D12 100%); }
  .px.r .qm { position: absolute; left: 60px; top: 340px; font: 900 420px/1 Georgia, serif; opacity: .25; }
  .px.r h2 { position: absolute; left: 90px; right: 90px; top: 580px; font: 800 92px/1.08 "Space Grotesk", Inter; letter-spacing: -.03em; }
  .px.r .sub { position: absolute; left: 90px; right: 90px; top: 1000px; font: 500 44px/1.35 Inter; color: #fff; opacity: .97; }
  .px.r .sig2 { margin-top: 28px; font: 700 54px/1 Caveat, cursive; opacity: 1; }
  /* vídeo novo: capa do Reel num telemóvel */
  .px.v { background: radial-gradient(120% 80% at 80% 0%, #DB2777 0%, #7E22CE 45%, #120826 100%); }
  .px.v .ph { position: absolute; left: 280px; top: 600px; width: 520px; height: 900px; border-radius: 70px; background: #000; padding: 16px; box-shadow: 0 40px 100px rgba(0,0,0,.5); }
  .px.v .ph img { width: 100%; height: 100%; object-fit: cover; border-radius: 56px; filter: brightness(.85); }
  .px.v .play { position: absolute; left: 470px; top: 980px; width: 140px; height: 140px; border-radius: 50%; background: rgba(255,255,255,.92); display: flex; align-items: center; justify-content: center; }
  .px.v .play:after { content: ""; border-left: 52px solid #111; border-top: 32px solid transparent; border-bottom: 32px solid transparent; margin-left: 14px; }
  .px.v .ttl { position: absolute; left: 80px; right: 80px; top: 410px; text-align: left; font: 800 54px/1.15 "Space Grotesk", Inter; }
  .px.v .badge { position: absolute; left: 320px; top: 640px; background: #fff; color: #111; font: 800 34px/1 Inter; padding: 16px 28px; border-radius: 999px; }
</style>"""


def build_prox_html(p: StoryPill) -> str:
    av = _avatar_uri()
    face = f'<img src="{av}"/>' if av else '<div class="ini">E</div>'
    label = escape(PROX_TIPOS.get(p.tipo, ("",))[0])
    who = f'<div class="who">{face}<div><div class="nm">Erikson Sequeira</div><div class="tp">{label}</div></div></div>'
    reply = '<div class="reply">💬 Responde a este story</div>'
    T, X = escape(p.titulo), escape(p.texto)
    if p.tipo == "pergunta":
        body = f'<div class="stk"><div class="hd">UMA PERGUNTA PARA TI</div><div class="qq">{T}</div><div class="in">Escreve a tua resposta…</div></div><div class="sub">{X}</div>'
        cls = "q"
    elif p.tipo == "dica":
        body = f'<div class="grid"></div><div class="tag">💡 DICA</div><h2>{T}</h2><div class="card">{X}</div>'
        cls = "d"
    elif p.tipo == "bastidores":
        fr = _reel_frame(0.15) or av
        img = f'<img src="{fr}"/>' if fr else ""
        body = f'<div class="pol">{img}<div class="cap">bastidores ✍️</div></div><div class="note">{T} — {X}</div>'
        cls = "b"
    elif p.tipo == "reflexao":
        body = f'<div class="qm">“</div><h2>{T}</h2><div class="sub">{X}<div class="sig2">— Erikson</div></div>'
        cls = "r"
    else:  # lembrete / vídeo novo
        fr = _reel_frame(0.45) or av
        img = f'<img src="{fr}"/>' if fr else ""
        body = f'<div class="badge">● NOVO REEL</div><div class="ph">{img}</div><div class="play"></div><div class="ttl">{T}</div>'
        cls = "v"
    section = f'<section class="slide px {cls}">{body}{who}{reply}</section>'
    tpl = (TEMPLATES / "carousel.html").read_text()
    fonts = '<link href="https://fonts.googleapis.com/css2?family=Caveat:wght@700&display=block" rel="stylesheet">'
    return tpl.replace("__ACCENT__", "#A78BFA").replace("</head>", fonts + STORY_CSS + PROX_VARIANTS + "</head>").replace("__SLIDES__", section)


INFO_VARIANTS = """<style>
  .ix { width: 1080px; height: 1920px; position: relative; overflow: hidden; font-family: Inter, sans-serif; color: #fff; box-sizing: border-box; }
  .ix .h { position: absolute; left: 80px; right: 80px; font: 800 86px/1.06 "Space Grotesk", Inter; letter-spacing: -.03em; }
  .ix .x { position: absolute; left: 80px; right: 80px; font: 500 44px/1.38 Inter; }
  .ix .src { position: absolute; left: 80px; font: 600 28px/1 Inter; opacity: .75; }
  .ix .foot { position: absolute; left: 80px; right: 80px; bottom: 300px; text-align: center; padding: 28px; border-radius: 999px; font: 700 36px/1.2 Inter;
    background: rgba(255,255,255,.12); border: 2px solid rgba(255,255,255,.3); }
  /* Última hora: noticiário */
  .ix.n { background: linear-gradient(180deg, #0B1220 0%, #111A2E 100%); }
  .ix.n .nbar { position: absolute; left: 0; right: 0; top: 330px; height: 120px; background: #E11D2E; display: flex; align-items: center; padding: 0 80px; gap: 26px; font: 900 56px/1 Inter; letter-spacing: .04em; }
  .ix.n .nbar .live { margin-left: auto; font: 800 32px/1 Inter; display: flex; align-items: center; gap: 12px; } .ix.n .nbar .live i { width: 22px; height: 22px; border-radius: 50%; background: #fff; display: inline-block; }
  .ix.n .h { top: 520px; } .ix.n .x { top: 960px; color: #C9D3E6; }
  .ix.n .tick { position: absolute; left: 0; right: 0; top: 1310px; height: 76px; background: #fff; color: #0B1220; display: flex; align-items: center; padding: 0 80px; font: 700 30px/1 Inter; gap: 20px; }
  .ix.n .tick b { background: #E11D2E; color: #fff; padding: 10px 16px; border-radius: 8px; }
  /* Em alta */
  .ix.t { background: linear-gradient(160deg, #DB2777 0%, #F97316 70%, #FDBA74 100%); }
  .ix.t .pill { position: absolute; left: 80px; top: 330px; background: #fff; color: #DB2777; font: 900 40px/1 Inter; padding: 20px 30px; border-radius: 999px; }
  .ix.t svg { position: absolute; left: 60px; top: 430px; }
  .ix.t .h { top: 820px; } .ix.t .x { top: 1150px; } .ix.t .src { top: 1430px; }
  /* Sabias que? */
  .ix.c { background: radial-gradient(120% 80% at 70% 10%, #0E7490 0%, #083344 55%, #021820 100%); }
  .ix.c .qm { position: absolute; right: -40px; top: 180px; font: 900 900px/1 "Space Grotesk"; color: transparent; -webkit-text-stroke: 6px rgba(103,232,249,.35); }
  .ix.c .tag { position: absolute; left: 80px; top: 350px; font: 900 46px/1 Inter; color: #67E8F9; letter-spacing: .02em; }
  .ix.c .h { top: 450px; right: 200px; } .ix.c .x { top: 900px; color: #CFFAFE; } .ix.c .src { top: 1250px; }
  /* Ferramenta do dia: cartão tipo loja de apps */
  .ix.f { background: linear-gradient(180deg, #EEF2FF 0%, #E0E7FF 100%); color: #111827; }
  .ix.f .lbl { position: absolute; left: 80px; top: 320px; font: 800 36px/1 Inter; color: #4F46E5; letter-spacing: .06em; }
  .ix.f .card { position: absolute; left: 80px; right: 80px; top: 400px; background: #fff; border-radius: 48px; padding: 50px; box-shadow: 0 30px 80px rgba(79,70,229,.18); }
  .ix.f .row { display: flex; align-items: center; gap: 34px; }
  .ix.f .ico { width: 190px; height: 190px; border-radius: 46px; background: linear-gradient(135deg, #6366F1, #EC4899); display: flex; align-items: center; justify-content: center; font-size: 110px; }
  .ix.f .nm { font: 800 64px/1.05 "Space Grotesk", Inter; letter-spacing: -.02em; }
  .ix.f .st { margin-top: 12px; font: 700 34px/1 Inter; color: #F59E0B; } .ix.f .st span { color: #6B7280; font-weight: 500; margin-left: 10px; }
  .ix.f .get { margin-top: 18px; display: inline-block; background: #4F46E5; color: #fff; font: 800 32px/1 Inter; padding: 16px 34px; border-radius: 999px; }
  .ix.f .x { position: static; margin-top: 44px; color: #374151; font-size: 42px; } .ix.f .src { top: 1250px; color: #4B5563; }
  .ix.f .foot { background: #4F46E5; color: #fff; border: none; }
  /* Dado do dia */
  .ix.d { background: #050505; }
  .ix.d .lbl { position: absolute; left: 80px; top: 330px; font: 800 36px/1 Inter; color: #A3E635; letter-spacing: .08em; }
  .ix.d .big { position: absolute; left: 70px; right: 60px; top: 400px; font: 900 260px/1 "Space Grotesk"; letter-spacing: -.05em; color: #A3E635; text-shadow: 0 0 60px rgba(163,230,53,.45); }
  .ix.d .big.s { font-size: 180px; }
  .ix.d .meter { position: absolute; left: 80px; right: 80px; top: 720px; height: 26px; border-radius: 13px; background: #1F1F1F; overflow: hidden; }
  .ix.d .meter i { display: block; height: 100%; background: #A3E635; }
  .ix.d .h { top: 800px; font-size: 70px; } .ix.d .x { top: 1080px; color: #D4D4D4; } .ix.d .src { top: 1350px; }
  /* Dica rápida: página de caderno */
  .ix.k { background: #FFF7CC; color: #2B2410;
    background-image: linear-gradient(#FFF7CC 0, #FFF7CC 0), repeating-linear-gradient(180deg, transparent 0 68px, rgba(59,130,246,.25) 68px 70px); }
  .ix.k .mg { position: absolute; left: 150px; top: 0; bottom: 0; width: 4px; background: rgba(239,68,68,.45); }
  .ix.k .lbl { position: absolute; left: 190px; top: 320px; font: 700 64px/1 Caveat, cursive; color: #DC2626; }
  .ix.k .h { left: 190px; top: 420px; color: #1F2937; font-size: 80px; }
  .ix.k .x { left: 190px; top: 840px; font: 700 58px/1.2 Caveat, cursive; color: #1E3A8A; }
  .ix.k .src { left: 190px; top: 1280px; color: #6B7280; }
  .ix.k .foot { background: #2B2410; color: #FFF7CC; border: none; }
</style>"""


def build_info_html(p: StoryPill) -> str:
    T, X = escape(p.titulo), escape(p.texto)
    D = escape(p.destaque or "")
    src = f'<div class="src">Fonte: {escape(p.fonte_nome)}</div>' if p.fonte_nome else ""
    foot = f'<div class="foot">{escape(p.convite_seguir) if p.convite_seguir else "Segue " + escape(IG_HANDLE) + " para mais"}</div>'
    if p.tipo == "noticia":
        body = (f'<div class="nbar">ÚLTIMA HORA<div class="live"><i></i>AGORA</div></div><div class="h">{T}</div><div class="x">{X}</div>'
                f'<div class="tick"><b>FONTE</b>{escape(p.fonte_nome)}</div>')
        cls = "n"
    elif p.tipo == "hype":
        graph = ('<svg width="960" height="360" viewBox="0 0 960 360"><polyline points="0,320 140,290 260,300 380,240 500,250 620,170 740,120 880,40" '
                 'fill="none" stroke="#fff" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/><circle cx="880" cy="40" r="22" fill="#fff"/></svg>')
        body = f'<div class="pill">🔥 EM ALTA{(" · " + D) if D else ""}</div>{graph}<div class="h">{T}</div><div class="x">{X}</div>{src}'
        cls = "t"
    elif p.tipo == "curiosidade":
        body = f'<div class="qm">?</div><div class="tag">🤯 SABIAS QUE…</div><div class="h">{T}</div><div class="x">{X}</div>{src}'
        cls = "c"
    elif p.tipo == "ferramenta":
        body = (f'<div class="lbl">🛠️ FERRAMENTA DO DIA</div><div class="card"><div class="row"><div class="ico">✨</div><div><div class="nm">{D or T}</div>'
                f'<div class="st">★★★★★<span>Recomendada</span></div><div class="get">Experimenta</div></div></div><div class="x">{X}</div></div>{src}')
        cls = "f"
    elif p.tipo == "dado":
        size = "big s" if len(p.destaque or "") > 6 else "big"
        body = f'<div class="lbl">📊 DADO DO DIA</div><div class="{size}">{D}</div><div class="meter"><i style="width:72%"></i></div><div class="h">{T}</div><div class="x">{X}</div>{src}'
        cls = "d"
    else:  # dica
        body = f'<div class="mg"></div><div class="lbl">dica rápida ✓</div><div class="h">{T}</div><div class="x">{X}</div>{src}'
        cls = "k"
    section = f'<section class="slide ix {cls}">{body}{foot}</section>'
    tpl = (TEMPLATES / "carousel.html").read_text()
    fonts = '<link href="https://fonts.googleapis.com/css2?family=Caveat:wght@700&display=block" rel="stylesheet">'
    return tpl.replace("__ACCENT__", "#A78BFA").replace("</head>", fonts + STORY_CSS + INFO_VARIANTS + "</head>").replace("__SLIDES__", section)


def build_pill_html(p: StoryPill) -> str:
    if (p.modo or ("prox" if p.tipo in PROX_TIPOS else "info")) == "prox":
        return build_prox_html(p)
    big = ""
    if p.destaque:
        cls = "big small" if len(p.destaque) > 6 else "big"
        big = f'<div class="{cls}">{escape(p.destaque)}</div>'
    section = (
        f'<section class="slide story pill"><div class="chip">{escape(PILL_TIPOS.get(p.tipo, ("Tech",))[0])}</div>'
        f"{big}<h2>{escape(p.titulo)}</h2>"
        f'<p class="body">{escape(p.texto)}</p>'
        f'<p class="src">Fonte: {escape(p.fonte_nome)}</p>'
        + (f'<div class="follow">{escape(p.convite_seguir)}</div></section>' if p.convite_seguir else
           f'<div class="follow">Segue <b>{escape(IG_HANDLE)}</b> para mais tecnologia, IA e negócios</div></section>')
    )
    tpl = (TEMPLATES / "carousel.html").read_text()
    return tpl.replace("__ACCENT__", ACCENTS[p.pilar]).replace("</head>", STORY_CSS + "</head>").replace("__SLIDES__", section)


def render_pill(p: StoryPill, out_dir: Path) -> Path:
    from playwright.sync_api import sync_playwright

    out_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        f = _shoot(build_pill_html(p), out_dir, "story", (1080, 1920), browser.new_page())[0]
        browser.close()
    return f


def _shoot(html_text: str, out_dir: Path, name: str, size: tuple[int, int], page) -> list[Path]:
    html = out_dir / f"_{name}.html"
    html.write_text(html_text)
    page.set_viewport_size({"width": size[0], "height": size[1]})
    page.goto(html.resolve().as_uri(), wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    files = []
    els = page.query_selector_all("section.slide")
    for i, el in enumerate(els, start=1):
        f = out_dir / (f"{name}.jpg" if len(els) == 1 and name == "story" else f"{i:02d}.jpg")
        el.screenshot(path=str(f), type="jpeg", quality=92)
        files.append(f)
    html.unlink()
    return files


def render_story(post: Post, out_dir: Path) -> Path:
    from playwright.sync_api import sync_playwright

    out_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        f = _shoot(build_story_html(post), out_dir, "story", (1080, 1920), browser.new_page())[0]
        browser.close()
    return f


def render(post: Post, out_dir: Path) -> list[Path]:
    from playwright.sync_api import sync_playwright

    out_dir.mkdir(parents=True, exist_ok=True)
    html = out_dir / "slides.html"
    html.write_text(build_html(post))
    files = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1350})
        page.goto(html.resolve().as_uri(), wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        for i, el in enumerate(page.query_selector_all("section.slide"), start=1):
            f = out_dir / f"{i:02d}.jpg"
            el.screenshot(path=str(f), type="jpeg", quality=92)
            files.append(f)
        browser.close()
    html.unlink()
    return files
