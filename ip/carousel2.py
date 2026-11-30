"""Carrosséis v2: aprofundam o tema do último Reel pessoal, com formatos que se guardam/partilham
e um visual próprio por tipo de slide (capa com a cara do Erikson, ferramentas, passos, prompt, dicas, erros, CTA)."""
import json
from html import escape
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from . import brain
from .config import IG_HANDLE, MEDIA, TEMPLATES


class Slide2(BaseModel):
    tipo: Literal["ferramenta", "passo", "prompt", "dica", "erro", "comparacao"]
    titulo: str = Field(description="máx. 45 caracteres")
    texto: str = Field(description="máx. 170 caracteres")
    extra: str = Field(default="", description="ferramenta: plano grátis e preço confirmados, curto (máx. 50 car., ex.: 'Grátis · Pro 16 $/mês'); prompt: o prompt completo a copiar (máx. 260 car.); "
                       "comparacao: 'antes|depois' separados por |; outros: vazio")


class Carousel2(BaseModel):
    formato: str = Field(description="ex.: ferramentas, passo-a-passo, prompts, erros-a-evitar, checklist")
    tema: str
    capa_titulo: str = Field(description="gancho forte, máx. 55 caracteres, com palavra-chave pesquisável")
    capa_sub: str = Field(description="máx. 70 caracteres — a promessa do carrossel")
    slides: list[Slide2] = Field(description="5 a 7 slides de conteúdo")
    cta_titulo: str = Field(description="ação concreta, máx. 50 caracteres (ex.: 'Guarda para quando criares a tua app')")
    cta_comentario: str = Field(description="palavra para comentar, ex.: 'APP' (uma palavra, maiúsculas)")
    legenda: str
    hashtags: list[str]
    fontes: list[str]


RULES = """Cria um CARROSSEL de Instagram do Erikson que ensina algo prático que a pessoa quer GUARDAR e PARTILHAR.
- Português de Portugal, tu, frases curtas. Público: empreendedores PALOP + Portugal, sem conhecimentos técnicos.
- Ferramentas, preços e factos REAIS e CONFIRMADOS na internet. Nada inventado: pesquisa antes.
- capa_titulo com a palavra-chave que as pessoas pesquisam no início (ex.: "Criar uma app com IA:").
- legenda: 1.ª linha com a palavra-chave + gancho; corpo com valor extra; termina a pedir para guardar e a comentar
  a palavra do cta_comentario. Sem hashtags na legenda. hashtags: 5 específicas e pesquisáveis.
- fontes: URLs onde confirmaste as ferramentas/factos."""


FORMATOS = {
    "ferramentas": dict(chip="🛠️ FERRAMENTAS GRÁTIS", regra=
        "FORMATO FERRAMENTAS: 5 slides 'ferramenta' com ferramentas REAIS e úteis para um pequeno negócio "
        "(nome exato; o que faz em 1 frase; um exemplo de uso concreto; preço/plano grátis CONFIRMADO no site oficial em extra), "
        "+ 1 slide 'dica' sobre como escolher/começar. Prefere ferramentas com plano grátis e que funcionem em português."),
    "prompts": dict(chip="💬 PROMPTS PRONTOS", regra=
        "FORMATO PROMPTS: 5 slides 'prompt', cada um com um prompt completo pronto a copiar em extra (máx. 260 car., "
        "com [campos] a trocar), titulo = para que serve (ex.: 'Responder a um cliente zangado'), texto = onde usar e o que trocar. "
        "Situações reais de um pequeno negócio (vendas, clientes, redes sociais, finanças, organização). "
        "+ 1 slide 'dica' sobre como escrever bons prompts."),
    "dicas": dict(chip="💡 DICAS PRÁTICAS", regra=
        "FORMATO DICAS: 5 slides 'dica' (ou 4 dicas + 1 'erro'), cada uma uma ação concreta que se faz HOJE em menos de 30 min, "
        "com exemplo real. Nada genérico ('sê consistente' é proibido)."),
    "aprofundar": dict(chip="GUARDA ESTE POST", regra=
        "FORMATO LIVRE: mistura ferramentas reais, um passo, UM prompt pronto a copiar e um erro a evitar."),
}
DIA_FORMATO = {1: "ferramentas", 3: "prompts", 5: "dicas"}  # terça, quinta, sábado


def latest_theme(max_dias: int = 5) -> str:
    """Legenda do último Reel pessoal, se for recente."""
    from datetime import date
    ps = sorted(MEDIA.glob("pessoal-*/reel.json"))
    if not ps:
        return ""
    n = ps[-1].parent.name.removeprefix("pessoal-")[:8]
    try:
        if (date.today() - date(int(n[:4]), int(n[4:6]), int(n[6:8]))).days > max_dias:
            return ""
    except ValueError:
        pass
    return json.loads(ps[-1].read_text())["legenda"]


def history() -> str:
    """Temas, ferramentas e prompts já usados, para não repetir."""
    from .config import ROOT
    out = []
    for f in sorted((ROOT / "drafts").glob("*.json"))[-15:]:
        v2 = json.loads(f.read_text()).get("v2")
        if v2:
            out.append(f"- {v2['formato']}: {v2['tema']} ({', '.join(s['titulo'] for s in v2['slides'])})")
    return "\n".join(out)


def pick_format() -> str:
    import os
    from datetime import datetime
    from zoneinfo import ZoneInfo
    f = os.environ.get("CAROUSEL_FORMAT", "").strip()
    return f if f in FORMATOS else DIA_FORMATO.get(datetime.now(ZoneInfo("Europe/Lisbon")).weekday(), "ferramentas")


def write(hint: str = "", formato: str = "") -> Carousel2:
    formato = formato or pick_format()
    tema = latest_theme()
    livre = "Escolhe um tema útil e pesquisado de IA, negócios ou tecnologia para empreendedores PALOP/Portugal."
    if tema and formato == "aprofundar":
        ctx = f"TEMA DO ÚLTIMO VÍDEO DO ERIKSON (aprofunda este tema):\n{tema}"
    elif tema:
        ctx = (f"{livre}\nO último vídeo do Erikson foi sobre o tema abaixo: podes ligar-te a ele com um ÂNGULO DIFERENTE, "
               f"mas NÃO repitas um tema/título que já esteja em JÁ PUBLICADOS.\n{tema[:400]}")
    else:
        ctx = livre
    prompt = (f"{RULES}\n\n{FORMATOS[formato]['regra']}\nformato = '{formato}'.\n\n{ctx}\n\n"
              f"JÁ PUBLICADOS (não repitas temas, ferramentas nem prompts):\n{history() or '-'}"
              + (f"\n\nIndicação: {hint}" if hint else ""))
    fix = ""
    for _ in range(2):
        c = brain._parse_cli(prompt + (f"\n\nCorrige: {fix}" if fix else ""), Carousel2)
        c.formato = formato
        v = brain.verify(c)
        if v.aprovado:
            print(f"[carrossel] verificação aprovada ({formato})")
            return c
        fix = "; ".join(v.problemas)
        print(f"[carrossel] reprovado: {fix}")
    raise SystemExit("Carrossel reprovado duas vezes")


# ---------------- visual ----------------

CSS = """<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { background: #000; }
  .s { width: 1080px; height: 1350px; position: relative; overflow: hidden; font-family: Inter, sans-serif; color: #fff; }
  .num { position: absolute; right: 70px; top: 64px; font: 700 28px/1 Inter; opacity: .6; }
  .hd { position: absolute; left: 70px; bottom: 56px; font: 600 26px/1 Inter; opacity: .7; }
  h1, h2 { font-family: "Space Grotesk", Inter, sans-serif; letter-spacing: -.03em; }
  /* capa com a cara */
  .cover { background: #0A0A0F; }
  .cover .face { position: absolute; inset: 0; background-size: cover; background-position: center 25%; filter: brightness(.55) contrast(1.05); }
  .cover .grad { position: absolute; inset: 0; background: linear-gradient(180deg, rgba(10,10,15,.0) 25%, rgba(10,10,15,.92) 72%); }
  .cover .chip { position: absolute; left: 70px; top: 70px; background: #C8FF4D; color: #0A1020; font: 900 30px/1 Inter; padding: 14px 24px; border-radius: 12px; letter-spacing: .04em; }
  .cover h1 { position: absolute; left: 70px; right: 70px; bottom: 300px; font-size: 104px; line-height: 1.02; font-weight: 800; }
  .cover h1 em { font-style: normal; color: #C8FF4D; }
  .cover .sub { position: absolute; left: 70px; right: 70px; bottom: 190px; font: 500 40px/1.3 Inter; color: #E5E7EB; }
  .cover .swipe { position: absolute; right: 70px; bottom: 60px; font: 800 32px/1 Inter; color: #C8FF4D; }
  /* ferramenta: cartão de loja de apps */
  .tool { background: linear-gradient(180deg, #EEF2FF, #E0E7FF); color: #111827; }
  .tool .card { position: absolute; left: 70px; right: 70px; top: 50%; transform: translateY(-46%); background: #fff; border-radius: 48px; padding: 56px; box-shadow: 0 30px 80px rgba(79,70,229,.18); }
  .tool .row { display: flex; gap: 36px; align-items: center; }
  .tool .ico { flex-shrink: 0; width: 180px; height: 180px; border-radius: 44px; display: flex; align-items: center; justify-content: center; font: 800 90px/1 "Space Grotesk"; color: #fff; }
  .tool h2 { font-size: 72px; font-weight: 800; }
  .tool .tag { display: inline-block; margin-top: 16px; font: 700 28px/1.3 Inter; padding: 12px 22px; border-radius: 18px; background: #DCFCE7; color: #166534; }
  .tool .x { margin-top: 48px; font: 500 46px/1.42 Inter; color: #374151; }
  .tool .lbl { position: absolute; left: 70px; top: 150px; font: 800 30px/1 Inter; color: #4F46E5; letter-spacing: .08em; }
  .tool .num, .tool .hd { color: #4F46E5; }
  /* passo: planta */
  .step { background: #0A1020; }
  .step .grid { position: absolute; inset: 0; background-image: radial-gradient(rgba(140,180,255,.2) 1.6px, transparent 1.6px); background-size: 36px 36px; }
  .step .n { position: absolute; left: 70px; top: 190px; font: 900 230px/1 "Space Grotesk"; color: transparent; -webkit-text-stroke: 4px #C8FF4D; }
  .step .lbl2 { position: absolute; left: 76px; top: 140px; font: 900 34px/1 Inter; color: #C8FF4D; letter-spacing: .12em; }
  .step h2 { position: absolute; left: 70px; right: 70px; top: 470px; font-size: 82px; font-weight: 800; }
  .step .x { position: absolute; left: 70px; right: 70px; top: 760px; padding: 40px; border: 3px dashed rgba(92,225,255,.6); border-radius: 28px; font: 500 42px/1.4 Inter; color: #DDE6FF; }
  /* prompt: ecrã de chat */
  .prompt { background: #F7F7F8; color: #111; }
  .prompt .lbl { position: absolute; left: 70px; top: 120px; font: 800 30px/1 Inter; color: #10A37F; letter-spacing: .08em; }
  .prompt h2 { position: absolute; left: 70px; right: 70px; top: 180px; font-size: 64px; font-weight: 800; }
  .prompt .bub { position: absolute; right: 70px; left: 170px; top: 400px; background: #2F2F2F; color: #fff; border-radius: 40px 40px 8px 40px; padding: 44px; font: 500 38px/1.45 Inter; }
  .prompt .copy { position: absolute; right: 70px; top: 1060px; background: #10A37F; color: #fff; font: 800 32px/1 Inter; padding: 20px 30px; border-radius: 999px; }
  .prompt .x { position: absolute; left: 70px; right: 330px; top: 1050px; font: 500 32px/1.35 Inter; color: #4B5563; }
  .prompt .num, .prompt .hd { color: #111; }
  /* dica: caderno */
  .tip { background: #FFF7CC; color: #2B2410; background-image: repeating-linear-gradient(180deg, transparent 0 70px, rgba(59,130,246,.22) 70px 72px); }
  .tip .mg { position: absolute; left: 140px; top: 0; bottom: 0; width: 4px; background: rgba(239,68,68,.45); }
  .tip .lbl { position: absolute; left: 180px; top: 160px; font: 700 64px/1 Caveat, cursive; color: #DC2626; }
  .tip h2 { position: absolute; left: 180px; right: 70px; top: 260px; font-size: 78px; font-weight: 800; color: #1F2937; }
  .tip .x { position: absolute; left: 180px; right: 70px; top: 620px; font: 700 58px/1.22 Caveat, cursive; color: #1E3A8A; }
  /* erro */
  .err { background: linear-gradient(160deg, #450A0A, #7F1D1D); }
  .err .lbl { position: absolute; left: 70px; top: 170px; font: 900 36px/1 Inter; background: #EF4444; padding: 14px 24px; border-radius: 12px; }
  .err h2 { position: absolute; left: 70px; right: 70px; top: 300px; font-size: 84px; font-weight: 800; }
  .err .x { position: absolute; left: 70px; right: 70px; top: 560px; font: 500 44px/1.4 Inter; color: #FECACA; }
  .err .ok { position: absolute; left: 70px; right: 70px; top: 1020px; font: 800 40px/1.3 Inter; color: #BBF7D0; }
  /* comparação */
  .cmp { background: #111827; }
  .cmp h2 { position: absolute; left: 70px; right: 70px; top: 150px; font-size: 72px; font-weight: 800; }
  .cmp .col { position: absolute; top: 400px; width: 450px; height: 640px; border-radius: 32px; padding: 40px; font: 500 40px/1.4 Inter; }
  .cmp .a { left: 70px; background: #1F2937; color: #9CA3AF; } .cmp .b { right: 70px; background: #C8FF4D; color: #0A1020; font-weight: 700; }
  .cmp .col b { display: block; font: 900 34px/1 Inter; margin-bottom: 26px; letter-spacing: .06em; }
  /* CTA */
  .cta { background: radial-gradient(120% 80% at 50% 0%, #4C1D95, #0A0A0F 70%); text-align: center; }
  .cta .av { width: 220px; height: 220px; border-radius: 50%; margin: 170px auto 0; background-size: cover; background-position: center; border: 6px solid #C8FF4D; }
  .cta h2 { margin: 60px 90px 0; font-size: 76px; font-weight: 800; }
  .cta .btns { margin-top: 70px; display: grid; gap: 26px; padding: 0 140px; }
  .cta .btn { padding: 34px; border-radius: 26px; font: 800 40px/1 Inter; background: rgba(255,255,255,.1); border: 2px solid rgba(255,255,255,.25); }
  .cta .btn.hi { background: #C8FF4D; color: #0A1020; border: none; }
</style>"""

ICO_COLORS = ["#6366F1", "#EC4899", "#F59E0B", "#10B981", "#0EA5E9", "#8B5CF6"]


def _slide_html(s: Slide2, i: int, n: int, passo: int = 1) -> str:
    T, X, E = escape(s.titulo), escape(s.texto), escape(s.extra)
    num = f'<div class="num">{i:02d}/{n:02d}</div><div class="hd">{escape(IG_HANDLE)}</div>'
    if s.tipo == "ferramenta":
        col = ICO_COLORS[i % len(ICO_COLORS)]
        tag = f'<div class="tag">{E}</div>' if E else ""
        return (f'<section class="s tool"><div class="lbl">🛠️ FERRAMENTA</div><div class="card"><div class="row">'
                f'<div class="ico" style="background:linear-gradient(135deg,{col},#111827)">{T[:1]}</div><div><h2>{T}</h2>{tag}</div></div>'
                f'<div class="x">{X}</div></div>{num}</section>')
    if s.tipo == "passo":
        return f'<section class="s step"><div class="grid"></div><div class="lbl2">PASSO</div><div class="n">{passo}</div><h2>{T}</h2><div class="x">{X}</div>{num}</section>'
    if s.tipo == "prompt":
        return (f'<section class="s prompt"><div class="lbl">💬 PROMPT PRONTO A COPIAR</div><h2>{T}</h2><div class="bub">{E or X}</div>'
                f'<div class="x">{X if E else ""}</div><div class="copy">📋 Copia</div>{num}</section>')
    if s.tipo == "erro":
        return f'<section class="s err"><div class="lbl">⚠️ ERRO A EVITAR</div><h2>❌ {T}</h2><div class="x">{X}</div>{num}</section>'
    if s.tipo == "comparacao":
        a, _, b = (s.extra or "Antes|Depois").partition("|")
        return (f'<section class="s cmp"><h2>{T}</h2><div class="col a"><b>ANTES</b>{escape(a)}</div><div class="col b"><b>COM IA</b>{escape(b)}</div>{num}</section>')
    return f'<section class="s tip"><div class="mg"></div><div class="lbl">dica ✓</div><h2>{T}</h2><div class="x">{X}</div>{num}</section>'


def build_html(c: Carousel2, face_uri: str, avatar_uri: str) -> str:
    words = escape(c.capa_titulo).split(" ")
    if len(words) > 2:
        words[-1] = f"<em>{words[-1]}</em>"
    n = len(c.slides)
    parts = [f'<section class="s cover"><div class="face" style="background-image:url({face_uri})"></div><div class="grad"></div>'
             f'<div class="chip">{escape(FORMATOS.get(c.formato, FORMATOS["aprofundar"])["chip"])}</div><h1>{" ".join(words)}</h1><div class="sub">{escape(c.capa_sub)}</div>'
             f'<div class="swipe">Desliza →</div></section>']
    pc = 0
    for i, s in enumerate(c.slides, start=1):
        pc += s.tipo == "passo"
        parts.append(_slide_html(s, i, n, pc))
    parts.append(f'<section class="s cta"><div class="av" style="background-image:url({avatar_uri})"></div><h2>{escape(c.cta_titulo)}</h2>'
                 f'<div class="btns"><div class="btn hi">🔖 Guarda este post</div><div class="btn">💬 Comenta “{escape(c.cta_comentario)}”</div>'
                 f'<div class="btn">↗ Partilha com quem precisa</div></div></section>')
    fonts = ('<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@700&family=Inter:wght@500;600;700;800;900'
             '&family=Caveat:wght@700&display=block" rel="stylesheet">')
    return f"<!doctype html><html><head><meta charset='utf-8'>{fonts}{CSS}</head><body>{''.join(parts)}</body></html>"


def render(c: Carousel2, out_dir: Path) -> list[Path]:
    from playwright.sync_api import sync_playwright

    from .render import _avatar_uri, _reel_frame
    import base64
    import random
    from .config import ROOT
    avatar = _avatar_uri()
    capas = sorted((ROOT / "assets" / "capas").glob("*.jpg"))  # fotos do Erikson para as capas
    face = (f"data:image/jpeg;base64,{base64.b64encode(random.choice(capas).read_bytes()).decode()}" if capas
            else avatar or _reel_frame(0.08))
    out_dir.mkdir(parents=True, exist_ok=True)
    html = out_dir / "_c.html"
    html.write_text(build_html(c, face, avatar))
    files = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.goto(html.resolve().as_uri(), wait_until="networkidle")
        pg.evaluate("document.fonts.ready")
        for i, el in enumerate(pg.query_selector_all("section.s"), start=1):
            f = out_dir / f"{i:02d}.jpg"
            el.screenshot(path=str(f), type="jpeg", quality=92)
            files.append(f)
        b.close()
    html.unlink()
    return files


if __name__ == "__main__":
    import os
    import sys
    src = os.environ.get("CAROUSEL_JSON")
    c = Carousel2.model_validate_json(Path(src).read_text()) if src else write(sys.argv[1] if len(sys.argv) > 1 else "")
    print(f"[formato] {c.formato}")
    out = Path("preview_carrossel")
    (out).mkdir(exist_ok=True)
    (out / "carrossel.json").write_text(c.model_dump_json(indent=2))
    print("\n".join(f"[slide] {s.tipo}: {s.titulo} | {s.extra[:60]}" for s in c.slides))
    print(f"[capa] {c.capa_titulo} — {c.capa_sub}")
    render(c, out)
