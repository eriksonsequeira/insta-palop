"""Carrossel "Manchete" (v4): capa com foto a toda a área + manchete gigante em maiúsculas condensadas,
interior preto com texto grande e prova (fonte), CTA com a foto do Erikson.
Inspirado no que funciona nos perfis grandes de IA/negócios (capa lida em 1 segundo, pouco texto por slide).

Entrada: JSON do Carousel2 + campos opcionais:
  capa_manchete  manchete da capa; *palavras* entre asteriscos ficam em lima
  capa_tag       etiqueta vermelha no topo (ex.: "🇵🇹 ALERTA")
  capa_img       caminho da imagem de fundo da capa
Uso: python -m ip.manchete carrossel.json pasta_saida
"""
import base64
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, H = 1080, 1350
LIME = "#C8FF4D"
RED = "#FF3B30"


def _uri(p: Path | str | None) -> str:
    if not p or not Path(p).exists():
        return ""
    p = Path(p)
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def _hl(t: str) -> str:
    """*destaque* → lima; **negrito** → branco forte."""
    t = html.escape(t)
    t = re.sub(r"\*\*(.+?)\*\*", r'<b>\1</b>', t)
    return re.sub(r"\*(.+?)\*", r'<span class="hl">\1</span>', t)


CSS = f"""
@import url('https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@400;500;600;700;800&display=block');
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ background:#000; }}
.s {{ width:{W}px; height:{H}px; position:relative; overflow:hidden; background:#050505; color:#fff;
      font-family:Inter, sans-serif; }}
.hl {{ color:{LIME}; }}
.anton {{ font-family:Anton, Impact, sans-serif; text-transform:uppercase; letter-spacing:.005em; }}

/* ---------- capa ---------- */
.capa .bg {{ position:absolute; inset:0; background-size:cover; background-position:center 38%; background-size:cover;
             filter:saturate(1.15) contrast(1.1) brightness(1.2); }}
.capa .fade {{ position:absolute; inset:0;
  background:linear-gradient(180deg, rgba(0,0,0,.25) 0%, rgba(0,0,0,0) 14%, rgba(0,0,0,0) 44%, rgba(0,0,0,.85) 62%, #000 76%); }}
.capa .tag {{ position:absolute; top:56px; left:56px; background:{RED}; color:#fff; font:800 30px/1 Inter;
  letter-spacing:.08em; padding:16px 22px; border-radius:10px; box-shadow:0 10px 30px rgba(255,59,48,.35); }}
.capa .low {{ position:absolute; left:0; right:0; bottom:58px; padding:0 64px; text-align:center; }}
.author {{ display:inline-flex; align-items:center; gap:16px; }}
.author .av {{ width:64px; height:64px; border-radius:50%; background-size:cover; background-position:center;
  border:3px solid {LIME}; }}
.author .nm {{ font:800 30px/1.05 Inter; text-align:left; }}
.author .hd {{ font:500 23px/1.2 Inter; color:#9A9A9A; text-align:left; }}
.capa h1 {{ font-size:86px; line-height:1.02; margin-top:26px; text-shadow:0 4px 30px rgba(0,0,0,.6); }}
.capa .swipe {{ margin-top:30px; font:800 24px/1 Inter; letter-spacing:.22em; color:#D8D8D8; }}
.capa .swipe b {{ color:{LIME}; }}

/* ---------- interior ---------- */
.in {{ padding:64px 70px; display:flex; flex-direction:column; }}
.in .head {{ display:flex; justify-content:space-between; align-items:center; }}
.in .num {{ font:800 26px/1 Inter; letter-spacing:.14em; color:{LIME}; }}
.in .num span {{ color:#555; }}
.in .author .av {{ width:52px; height:52px; border-width:2px; }}
.in .author .nm {{ font-size:24px; }}
.in .author .hd {{ font-size:19px; }}
.in .body {{ flex:1; display:flex; flex-direction:column; justify-content:center; }}
.in .kick {{ display:inline-block; align-self:flex-start; font:800 28px/1 Inter; letter-spacing:.14em; padding:12px 18px;
  border-radius:8px; margin-bottom:30px; }}
.kick.dado {{ background:{LIME}; color:#000; }}
.kick.dica {{ background:#1E1E1E; color:#fff; border:2px solid #333; }}
.kick.erro {{ background:{RED}; color:#fff; }}
.kick.passo {{ background:{LIME}; color:#000; }}
.in h2 {{ font-size:96px; line-height:1.03; }}
.in .big {{ font-family:Anton, Impact, sans-serif; font-size:310px; line-height:.9; color:{LIME}; letter-spacing:-.01em; }}
.in .big-lbl {{ font:800 48px/1.15 Inter; margin-top:14px; }}
.in p {{ font:500 45px/1.42 Inter; color:#D9D9D9; margin-top:34px; }}
.in p b {{ color:#fff; font-weight:800; }}
.in .src {{ margin-top:40px; display:flex; align-items:center; gap:14px; font:600 28px/1.2 Inter; color:#8C8C8C; }}
.in .src i {{ font-style:normal; display:inline-block; width:10px; height:10px; border-radius:50%; background:{LIME}; }}
.in .chk {{ margin-top:30px; display:flex; flex-direction:column; gap:22px; }}
.in .chk div {{ display:flex; gap:24px; align-items:flex-start; font:600 46px/1.3 Inter; color:#EDEDED; }}
.in .chk div em {{ font-style:normal; flex:none; width:72px; height:72px; border-radius:16px; background:{LIME}; color:#000;
  font:400 46px/72px Anton; text-align:center; }}
.in .foot {{ display:flex; justify-content:space-between; align-items:center; }}
.dots {{ display:flex; gap:8px; }}
.dots i {{ width:34px; height:6px; border-radius:3px; background:#262626; }}
.dots i.on {{ background:{LIME}; }}
.in .next {{ font:800 22px/1 Inter; letter-spacing:.2em; color:#777; }}

/* ---------- CTA ---------- */
.cta {{ display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; padding:0 80px;
  background:radial-gradient(90% 60% at 50% 30%, #17210A 0%, #050505 70%); }}
.cta .big-av {{ width:300px; height:300px; border-radius:50%; background-size:cover; background-position:center;
  border:8px solid {LIME}; box-shadow:0 0 80px rgba(200,255,77,.35); }}
.cta .nm {{ font:800 44px/1 Inter; margin-top:30px; }}
.cta .hd {{ font:500 30px/1 Inter; color:#9A9A9A; margin-top:10px; }}
.cta h2 {{ font-size:80px; line-height:1.03; margin-top:46px; }}
.cta .btns {{ display:flex; flex-direction:column; gap:18px; margin-top:46px; width:760px; }}
.cta .btns div {{ font:800 34px/1 Inter; padding:28px; border-radius:18px; background:#151515; border:2px solid #2A2A2A; }}
.cta .btns div.main {{ background:{LIME}; color:#000; border-color:{LIME}; }}
"""

KICK = {"dado": "EM NÚMEROS", "dica": "O QUE ACONTECEU", "erro": "O ERRO", "passo": "FAZ ISTO HOJE",
        "ferramenta": "FERRAMENTA", "prompt": "PROMPT", "comparacao": "COMPARA"}


def _author(av: str) -> str:
    return (f'<div class="author"><div class="av" style="background-image:url({av})"></div>'
            f'<div><div class="nm">Erikson Sequeira</div><div class="hd">@erikson_sequeira</div></div></div>')


def _dots(i: int, n: int) -> str:
    return '<div class="dots">' + "".join(f'<i class="{"on" if k == i else ""}"></i>' for k in range(n)) + "</div>"


def _slide(s: dict, i: int, n: int, av: str) -> str:
    tipo = s.get("tipo", "dica")
    kick = s.get("kick") or KICK.get(tipo, "")
    body = f'<div class="kick {tipo}">{html.escape(kick)}</div>' if kick else ""
    if tipo == "dado" and s.get("extra"):
        body += f'<div class="big">{html.escape(s["extra"])}</div><div class="big-lbl">{_hl(s.get("titulo", ""))}</div>'
    else:
        body += f'<h2 class="anton">{_hl(s.get("titulo", ""))}</h2>'
    passos = [x.strip() for x in re.split(r"\s*\d\)\s*", s.get("texto", "")) if x.strip()]
    if tipo == "passo" and len(passos) >= 2:
        body += '<div class="chk">' + "".join(f"<div><em>{k}</em><span>{_hl(t)}</span></div>"
                                              for k, t in enumerate(passos, 1)) + "</div>"
    else:
        body += f'<p>{_hl(s.get("texto", ""))}</p>'
    if s.get("fonte"):
        body += f'<div class="src"><i></i>Fonte: {html.escape(s["fonte"])}</div>'
    return (f'<section class="s in"><div class="head"><div class="num">{i:02d}<span> / {n:02d}</span></div>{_author(av)}</div>'
            f'<div class="body">{body}</div>'
            f'<div class="foot">{_dots(i, n + 1)}<div class="next">{"DESLIZA →" if i < n else "ÚLTIMO →"}</div></div></section>')


def build_html(c: dict, av: str, capa_img: str) -> str:
    slides = c["slides"]
    n = len(slides)
    tag = f'<div class="tag">{html.escape(c["capa_tag"])}</div>' if c.get("capa_tag") else ""
    capa = (f'<section class="s capa"><div class="bg" style="background-image:url({capa_img})"></div><div class="fade"></div>{tag}'
            f'<div class="low">{_author(av)}<h1 class="anton">{_hl(c.get("capa_manchete") or c["capa_titulo"])}</h1>'
            f'<div class="swipe">DESLIZA PARA VER MAIS <b>→</b></div></div></section>')
    inner = "".join(_slide(s, i, n, av) for i, s in enumerate(slides, 1))
    btn_c = c.get("cta_comentario", "")
    cta = (f'<section class="s cta"><div class="big-av" style="background-image:url({av})"></div>'
           f'<div class="nm">Erikson Sequeira</div><div class="hd">@erikson_sequeira · IA, tecnologia e negócios</div>'
           f'<h2 class="anton">{_hl(c.get("cta_titulo", ""))}</h2><div class="btns">'
           f'<div class="main">GUARDA ESTE POST</div>'
           + (f'<div>COMENTA “{html.escape(btn_c)}”</div>' if btn_c else "")
           + '<div>ENVIA A QUEM TEM UM NEGÓCIO</div></div></section>')
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{capa}{inner}{cta}</body></html>"


def render(c: dict, out: Path) -> list[Path]:
    from playwright.sync_api import sync_playwright
    out.mkdir(parents=True, exist_ok=True)
    av = _uri(ROOT / "assets" / "perfil.jpg")
    capa = _uri(c.get("capa_img"))
    page_html = build_html(c, av, capa)
    (out / "carrossel.html").write_text(page_html)
    files = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg.set_content(page_html, wait_until="networkidle")
        pg.evaluate("document.fonts.ready")
        for k, el in enumerate(pg.query_selector_all("section.s"), 1):
            f = out / f"{k:02d}.jpg"
            el.screenshot(path=str(f), type="jpeg", quality=93)
            files.append(f)
        b.close()
    return files


if __name__ == "__main__":
    data = json.loads(Path(sys.argv[1]).read_text())
    for f in render(data, Path(sys.argv[2])):
        print(f)
