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
    tipo: Literal["ferramenta", "passo", "prompt", "dica", "erro", "comparacao", "dado"]
    titulo: str = Field(description="máx. 45 caracteres")
    texto: str = Field(description="máx. 170 caracteres")
    extra: str = Field(default="", description="ferramenta: plano grátis e preço confirmados, curto (máx. 50 car., ex.: 'Grátis · Pro 16 $/mês'); prompt: o prompt completo a copiar (máx. 260 car.); "
                       "comparacao: 'RÓTULO A::texto|RÓTULO B::texto' (ex.: '1999::fora das tecnológicas|2026::Apple é a maior posição'); "
                       "dado: o número em destaque, CONFIRMADO (máx. 8 car., ex.: '512 mil', '73%', '3x'); outros: vazio")
    url: str = Field(default="", description="ferramenta: URL do site oficial (ex.: https://www.glideapps.com); outros: vazio")
    chip: str = Field(default="", description="ferramenta: 'Melhor para: …' (máx. 32 car.); dica/passo: tempo, ex.: '15 min'; outros: vazio")
    resultado: str = Field(default="", description="prompt: exemplo CURTO e realista do que a IA responde (máx. 150 car.); "
                           "dica/erro/passo: o resultado que a pessoa ganha (máx. 60 car.); dado: nome curto da fonte; outros: vazio")
    icone: str = Field(default="", description="um emoji que represente o slide")


class Carousel2(BaseModel):
    formato: str = Field(description="ex.: ferramentas, passo-a-passo, prompts, erros-a-evitar, checklist")
    tema: str
    capa_titulo: str = Field(description="gancho forte, máx. 55 caracteres, com palavra-chave pesquisável")
    capa_sub: str = Field(description="máx. 70 caracteres — a promessa do carrossel")
    slides: list[Slide2] = Field(description="slides de conteúdo (o número exato vem nas regras do formato)")
    cta_titulo: str = Field(description="ação concreta, máx. 50 caracteres (ex.: 'Guarda para quando criares a tua app')")
    cta_comentario: str = Field(description="palavra para comentar, ex.: 'APP' (uma palavra, maiúsculas)")
    legenda: str
    hashtags: list[str]
    fontes: list[str]
    pilar: str = Field(default="", description="deixa vazio")


RULES = """Cria um CARROSSEL de Instagram do Erikson que ensina algo prático que a pessoa quer GUARDAR e PARTILHAR.
- Português de Portugal, tu, frases curtas. Público: empreendedores PALOP + Portugal, sem conhecimentos técnicos.
- Ferramentas, preços e factos REAIS e CONFIRMADOS na internet. Nada inventado: pesquisa antes.
- ferramenta: titulo = SÓ o nome da ferramenta; url = site oficial. Preenche chip, resultado e icone conforme a descrição dos campos.
- capa_titulo com a palavra-chave que as pessoas pesquisam no início (ex.: "Criar uma app com IA:").
- legenda: 1.ª linha com a palavra-chave + gancho; corpo com valor extra; termina a pedir para guardar e a comentar
  a palavra do cta_comentario. Sem hashtags na legenda. hashtags: 5 específicas e pesquisáveis.
- fontes: URLs onde confirmaste as ferramentas/factos."""


FORMATOS = {
    "ferramentas": dict(chip="🛠️ FERRAMENTAS GRÁTIS", n=(3, 6), regra=
        "FORMATO FERRAMENTAS: {n} slides de conteúdo: {n1} slides 'ferramenta' com ferramentas REAIS e úteis "
        "(nome exato; o que faz em 1 frase; um exemplo de uso concreto; preço/plano grátis CONFIRMADO no site oficial em extra), "
        "+ 1 slide 'dica' sobre como escolher/começar. Prefere ferramentas com plano grátis e que funcionem em português."),
    "prompts": dict(chip="💬 PROMPTS PRONTOS", n=(3, 5), regra=
        "FORMATO PROMPTS: {n} slides de conteúdo: {n1} slides 'prompt', cada um com um prompt completo pronto a copiar em extra "
        "(máx. 260 car., com [campos] a trocar), titulo = para que serve, texto = onde usar e o que trocar; + 1 slide 'dica'."),
    "dicas": dict(chip="💡 DICAS PRÁTICAS", n=(3, 6), regra=
        "FORMATO DICAS: {n} slides 'dica' (pode haver 1 'erro'), cada uma uma ação concreta que se faz HOJE em menos de 30 min, "
        "com exemplo real. Nada genérico ('sê consistente' é proibido)."),
    "mito-realidade": dict(chip="🤔 MITO OU REALIDADE?", n=(3, 5), regra=
        "FORMATO MITO VS REALIDADE: {n} slides 'comparacao', cada um desmonta uma crença comum com um facto verificado: "
        "extra = 'MITO::a crença em poucas palavras|REALIDADE::o facto com número ou fonte'. titulo = a pergunta/crença."),
    "caso-real": dict(chip="📈 CASO REAL", n=(4, 6), regra=
        "FORMATO CASO REAL: a história verdadeira e verificada de UMA empresa/empreendedor (de preferência africano, PALOP "
        "ou lusófono; se não houver, global): {n} slides: 1 'dado' com o número que impressiona, depois 'passo' com o que "
        "fizeram por ordem (origem, problema, decisão, resultado) e 1 'dica' final com a lição que qualquer um pode aplicar."),
    "noticia-explicada": dict(chip="🗞️ NOTÍCIA EXPLICADA", n=(3, 5), regra=
        "FORMATO NOTÍCIA EXPLICADA: uma notícia dos últimos 7 dias (tecnologia, IA ou negócios) explicada a quem não é da área: "
        "{n} slides: 1 'dado' (o número da notícia), 1-2 'dica' com o que aconteceu e porque importa, e 1 'passo' com "
        "o que isto muda para quem vive/empreende nos PALOP ou em Portugal."),
    "erros": dict(chip="⚠️ ERROS A EVITAR", n=(3, 5), regra=
        "FORMATO ERROS: {n} slides 'erro', cada um um erro real e comum (com exemplo concreto) e, em resultado, o que fazer em vez disso."),
    "passo-a-passo": dict(chip="🧭 PASSO A PASSO", n=(4, 7), regra=
        "FORMATO PASSO A PASSO: um guia para conseguir UMA coisa concreta (ex.: abrir uma conta, criar algo, pôr algo a funcionar): "
        "{n} slides 'passo' por ordem, cada um com o que clicar/fazer e o tempo em chip."),
    "numeros": dict(chip="📊 EM NÚMEROS", n=(3, 5), regra=
        "FORMATO EM NÚMEROS: um tema contado em {n} slides 'dado', cada um com um número verificado e recente em extra, "
        "o que significa em texto, e a fonte em resultado. Os números contam uma história do 1.º ao último."),
    "antes-depois": dict(chip="🔁 ANTES E DEPOIS", n=(3, 5), regra=
        "FORMATO ANTES E DEPOIS: {n} slides 'comparacao' que mostram como uma tarefa concreta era feita e como se faz hoje "
        "(com tecnologia/IA), extra = 'ANTES::...|DEPOIS::...', com tempos ou custos reais quando houver."),
    "curiosidades": dict(chip="🤯 SABIAS QUE…", n=(4, 6), regra=
        "FORMATO CURIOSIDADES: {n} slides 'dica' (ou 'dado' quando houver um número), cada um uma curiosidade surpreendente "
        "e VERIFICADA de tecnologia ou IA (invenções, recordes, histórias por trás de produtos famosos, ciência aplicada), "
        "todas à volta de um fio condutor (ex.: 'coisas que o teu telemóvel faz e não sabias'). titulo = o facto em poucas "
        "palavras; texto = a explicação; resultado = porque é que isto importa."),
    "ideias-negocio": dict(chip="💡 IDEIAS DE NEGÓCIO", n=(3, 5), regra=
        "FORMATO IDEIAS DE NEGÓCIO: {n} slides 'dica', cada um uma ideia de negócio CONCRETA que usa tecnologia ou IA e que se "
        "pode começar nos PALOP ou em Portugal com pouco dinheiro. titulo = a ideia; texto = para quem é e como ganha dinheiro "
        "(com um exemplo real que existe noutro país, verificado); chip = o que é preciso para começar; resultado = primeiro passo."),
    "homenagem": dict(chip="EM MEMÓRIA", n=(4, 6), regra="FORMATO HOMENAGEM: tom respeitoso e sóbrio; factos verificados; lições práticas."),
    "aprofundar": dict(chip="GUARDA ESTE POST", n=(4, 6), regra=
        "FORMATO LIVRE: mistura ferramentas reais, um passo, UM prompt pronto a copiar e um erro a evitar."),
}
ROTACAO_V2 = ["curiosidades", "ideias-negocio", "ferramentas", "noticia-explicada", "prompts", "dicas", "mito-realidade",
              "caso-real", "erros", "passo-a-passo", "numeros", "antes-depois"]
# o que o Erikson quer mais: curiosidades, ideias de negócio, tecnologia e IA
PESOS_V2 = {"curiosidades": 2, "ideias-negocio": 2, "ferramentas": 1.5, "noticia-explicada": 1.5}
PESOS_PILAR = {"tecnologia": 2, "ia": 2, "negocios": 1}
PILARES_V2 = {"ia": "Inteligência Artificial", "tecnologia": "Tecnologia (gadgets, internet, apps, telemóveis, segurança "
              "digital, inovação)", "negocios": "Negócios e empreendedorismo (vendas, dinheiro, marketing, gestão, casos reais)"}
# formatos que não combinam com um pilar
NAO_COMBINA = {"prompts": {"tecnologia"}}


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


def _v2_drafts(n: int = 15) -> list[dict]:
    from .config import ROOT
    out = []
    for f in sorted((ROOT / "drafts").glob("*.json"))[-40:]:
        d = json.loads(f.read_text())
        if d.get("v2"):
            out.append(d)
    return out[-n:]


def history() -> str:
    """Temas, ferramentas e prompts já usados, para não repetir."""
    return "\n".join(f"- {d['v2']['formato']}: {d['v2']['tema']} | capa: {d['v2']['capa_titulo']} "
                     f"({', '.join(s['titulo'] for s in d['v2']['slides'])})" for d in _v2_drafts())


def pick_format() -> str:
    import os
    from . import variedade
    f = os.environ.get("CAROUSEL_FORMAT", "").strip()
    if f in FORMATOS:
        return f
    recentes = [d["v2"]["formato"] for d in _v2_drafts(12)]
    return variedade.escolher(ROTACAO_V2, recentes, janela=10, evitar_ultimos=3, pesos=PESOS_V2)


def pick_pilar(formato: str) -> str:
    from . import variedade
    recentes = [d.get("pilar", "ia") for d in _v2_drafts(6)]
    if formato == "ideias-negocio":
        return "negocios"
    if formato == "curiosidades":
        return variedade.escolher(["tecnologia", "ia"], recentes, janela=6)
    return variedade.escolher(list(PILARES_V2), recentes, janela=6, evitar_ultimos=1,
                              proibidos=NAO_COMBINA.get(formato), pesos=PESOS_PILAR)


def write(hint: str = "", formato: str = "") -> Carousel2:
    import random
    from . import variedade
    formato = formato or pick_format()
    pilar = pick_pilar(formato)
    from .config import ROOT
    n_v2 = sum(1 for f in (ROOT / "drafts").glob("*.json") if '"v2"' in f.read_text())
    foco = brain.FOCO_CICLO[n_v2 % len(brain.FOCO_CICLO)]
    lo, hi = FORMATOS[formato]["n"]
    n = random.randint(lo, hi)
    tema = latest_theme()
    livre = (f"PILAR DESTE POST: {PILARES_V2[pilar]}. FOCO: {brain.FOCOS[foco]}\n"
             "Público: empreendedores e curiosos dos PALOP e de Portugal. NÃO tem de ser sobre 'pequenos negócios' "
             "nem sobre IA: segue o pilar e o foco.")
    if tema and formato == "aprofundar":
        ctx = f"TEMA DO ÚLTIMO VÍDEO DO ERIKSON (aprofunda este tema):\n{tema}"
    else:
        ctx = livre
    anteriores = [d["v2"]["tema"] + " " + d["v2"]["capa_titulo"] for d in _v2_drafts(15)]
    marcas = variedade.marcas_recentes(anteriores, 4)
    regra = FORMATOS[formato]["regra"].format(n=n, n1=max(n - 1, 1))
    prompt = (f"{RULES}\n\n{regra}\nformato = '{formato}'.\n\n{ctx}\n\n"
              "VARIEDADE (obrigatório): o tema, o ângulo, a capa e as palavras da capa têm de ser claramente diferentes "
              "de TODOS os já publicados abaixo. Não comeces a capa com um número se as últimas capas começaram assim. "
              + (f"Não uses como tema principal: {', '.join(marcas)}.\n" if marcas else "\n")
              + f"JÁ PUBLICADOS (não repitas temas, ferramentas, prompts nem capas):\n{history() or '-'}"
              + brain._radar()
              + (f"\n\nIndicação: {hint}" if hint else ""))
    fix = ""
    for _ in range(3):
        c = brain._parse_cli(prompt + (f"\n\nCorrige: {fix}" if fix else ""), Carousel2)
        c.formato, c.pilar = formato, pilar
        rep = variedade.problemas(f"{c.tema} {c.capa_titulo}", anteriores, n_sim=15, n_marca=3, limiar=0.34)
        if rep:
            fix = "; ".join(rep)
            print(f"[variedade] repetido: {fix}")
            continue
        v = brain.verify(c)
        if v.aprovado:
            print(f"[carrossel] verificação aprovada ({formato}, {pilar}, {foco}, {n} slides)")
            return c
        fix = "; ".join(v.problemas)
        print(f"[carrossel] reprovado: {fix}")
    raise SystemExit("Carrossel reprovado três vezes")


# ---------------- visual ----------------

CSS = """<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { background: #000; }
  :root { __VARS__ --line: color-mix(in srgb, var(--ink) 9%, transparent); --ok: #3DDC84; }
  .s { width: 1080px; height: 1350px; position: relative; overflow: hidden; font-family: Inter, sans-serif; color: var(--ink); background: var(--bg); }
  .s::before { content: ""; position: absolute; inset: 0; pointer-events: none;
    background: radial-gradient(700px 500px at 100% 0%, color-mix(in srgb, var(--vio) 22%, transparent), transparent 70%),
                radial-gradient(600px 500px at 0% 100%, color-mix(in srgb, var(--lime) 10%, transparent), transparent 70%); }
  .s::after { content: ""; position: absolute; inset: 0; pointer-events: none; opacity: .5;
    background-image: radial-gradient(color-mix(in srgb, var(--ink) 7%, transparent) 1.4px, transparent 1.4px); background-size: 34px 34px;
    -webkit-mask-image: linear-gradient(180deg, #000, transparent 60%); }
  .s > * { z-index: 1; }
  h1, h2, .disp { font-family: var(--disp); letter-spacing: -.035em; }
  hl { color: var(--lime); }
  /* topo e fundo comuns */
  .top { position: absolute; left: 70px; right: 70px; top: 60px; display: flex; align-items: center; gap: 18px; }
  .top .av { width: 64px; height: 64px; border-radius: 50%; background-size: cover; background-position: center; border: 3px solid var(--lime); }
  .top .nm { font: 800 28px/1.1 Inter; } .top .nm small { display: block; font: 600 22px/1.2 Inter; color: var(--mut); }
  .top .pg { margin-left: auto; font: 800 26px/1 var(--disp); color: var(--mut); }
  .top .pg b { color: var(--lime); }
  .track { position: absolute; left: 70px; right: 70px; bottom: 60px; display: flex; gap: 10px; align-items: center; }
  .track i { height: 8px; flex: 1; border-radius: 9px; background: color-mix(in srgb, var(--ink) 12%, transparent); }
  .track i.on { background: var(--lime); flex: 2.2; box-shadow: 0 0 24px color-mix(in srgb, var(--lime) 60%, transparent); }
  .tag { display: inline-flex; align-items: center; gap: 12px; font: 900 26px/1 Inter; letter-spacing: .12em; color: var(--lime);
    padding: 14px 22px; border: 2px solid color-mix(in srgb, var(--lime) 45%, transparent); border-radius: 999px; background: color-mix(in srgb, var(--lime) 6%, transparent); }
  .pill { display: inline-flex; align-items: center; gap: 12px; padding: 18px 26px; border-radius: 22px; font: 700 32px/1.2 Inter;
    background: color-mix(in srgb, var(--ink) 6%, transparent); border: 1.5px solid var(--line); }
  .pill.lime { background: var(--lime); color: var(--on); border: none; }

  /* ---------- capa ---------- */
  .cover .ph { position: absolute; right: -60px; top: 0; bottom: 0; width: 720px; background-size: cover; background-position: center 20%;
    -webkit-mask-image: linear-gradient(90deg, transparent 0%, #000 45%); filter: saturate(1.05) contrast(1.05); }
  .cover .shade { position: absolute; inset: 0; background: linear-gradient(180deg, color-mix(in srgb, var(--bg) 0%, transparent) 35%, color-mix(in srgb, var(--bg) 95%, transparent) 75%); }
  .cover .big { position: absolute; left: 40px; top: 150px; font: 800 560px/0.8 var(--disp); letter-spacing: -.06em;
    color: transparent; -webkit-text-stroke: 5px color-mix(in srgb, var(--lime) 90%, transparent); text-shadow: 0 0 80px color-mix(in srgb, var(--lime) 25%, transparent); }
  .cover .tag { position: absolute; left: 70px; top: 70px; }
  .cover h1 { position: absolute; left: 70px; right: 70px; bottom: 330px; font-size: 104px; line-height: .98; font-weight: 800; }
  .cover h1 hl { background: var(--lime); color: var(--on); padding: 0 14px; border-radius: 12px; box-decoration-break: clone; -webkit-box-decoration-break: clone; }
  .cover .sub { position: absolute; left: 70px; right: 140px; bottom: 210px; font: 500 38px/1.3 Inter; color: var(--ink2); }
  .cover .logos { position: absolute; left: 70px; bottom: 100px; display: flex; gap: 16px; }
  .cover .logos div { width: 84px; height: 84px; border-radius: 22px; background: #fff center/62% no-repeat; box-shadow: 0 10px 30px rgba(0,0,0,.4); }
  .cover.memo .ph { right: -40px; width: 820px; height: 1010px; bottom: auto; filter: grayscale(1) contrast(1.08) brightness(.92); background-size: auto 100%; background-repeat: no-repeat; background-position: 55% 0; -webkit-mask-image: linear-gradient(90deg, transparent 0%, #000 40%); }
  .cover.memo .shade { background: linear-gradient(180deg, color-mix(in srgb, var(--bg) 0%, transparent) 25%, color-mix(in srgb, var(--bg) 96%, transparent) 64%); }
  .cover .cred { position: absolute; left: 70px; bottom: 120px; font: 500 20px/1 Inter; color: color-mix(in srgb, var(--ink) 45%, transparent); }
  .cover.memo h1 { bottom: 400px; font-size: 104px; }
  .cover.memo h1 hl { background: none; color: var(--lime); padding: 0; }
  .cover.memo .sub { bottom: 250px; font-size: 40px; }
  .cover.memo .tag { color: var(--ink2); border-color: color-mix(in srgb, var(--ink) 35%, transparent); background: color-mix(in srgb, var(--ink) 5%, transparent); }
  .cover .swipe { position: absolute; right: 70px; bottom: 120px; font: 800 32px/1 Inter; color: var(--lime); }

  /* ---------- ferramenta ---------- */
  .tool .head { position: absolute; left: 70px; right: 70px; top: 170px; display: flex; align-items: center; gap: 30px; }
  .tool .logo { width: 150px; height: 150px; border-radius: 38px; background: #fff center/64% no-repeat; flex-shrink: 0;
    box-shadow: 0 20px 50px rgba(0,0,0,.45), 0 0 0 6px color-mix(in srgb, var(--ink) 6%, transparent); display: flex; align-items: center; justify-content: center;
    font: 800 80px/1 var(--disp); color: var(--on); }
  .tool .rk { font: 800 30px/1 var(--disp); color: var(--lime); letter-spacing: .06em; }
  .tool h2 { font-size: 92px; line-height: 1; font-weight: 800; margin-top: 10px; }
  .tool .web { position: absolute; left: 70px; right: 70px; top: 380px; height: 520px; border-radius: 30px; overflow: hidden; background: var(--card);
    box-shadow: 0 40px 90px rgba(0,0,0,.55), 0 0 0 1.5px color-mix(in srgb, var(--ink) 10%, transparent); transform: perspective(1800px) rotateX(6deg); transform-origin: top; }
  .tool .bar { height: 58px; background: var(--card2); display: flex; align-items: center; gap: 10px; padding: 0 22px; }
  .tool .bar i { width: 16px; height: 16px; border-radius: 50%; background: #FF5F57; } .tool .bar i:nth-child(2) { background: #FEBC2E; } .tool .bar i:nth-child(3) { background: #28C840; }
  .tool .bar span { margin-left: 18px; flex: 1; background: var(--bg); border-radius: 12px; padding: 10px 18px; font: 600 22px/1 Inter; color: var(--mut); }
  .tool .shot { height: 462px; background-size: cover; background-position: center top; }
  .tool .noshot { height: 462px; display: flex; align-items: center; justify-content: center; background: radial-gradient(circle, var(--card2), var(--card)); }
  .tool .noshot div { width: 220px; height: 220px; border-radius: 56px; background: #fff center/64% no-repeat; }
  .tool .info { position: absolute; left: 70px; right: 70px; top: 945px; display: flex; flex-direction: column; gap: 26px; }
  .tool .pills { display: flex; flex-wrap: wrap; gap: 14px; }
  .tool .pill { font-size: 29px; padding: 14px 22px; }
  .tool .x { font: 500 36px/1.38 Inter; color: var(--ink2); }

  /* ---------- prompt ---------- */
  .prompt .tag { position: absolute; left: 70px; top: 165px; }
  .prompt h2 { position: absolute; left: 70px; right: 70px; top: 245px; font-size: 76px; line-height: 1.02; font-weight: 800; }
  .prompt .chat { position: absolute; left: 70px; right: 70px; top: 450px; bottom: 210px; border-radius: 36px; background: var(--card);
    border: 1.5px solid var(--line); box-shadow: 0 40px 90px rgba(0,0,0,.45); padding: 34px; overflow: hidden; }
  .prompt .me { margin-left: 70px; background: var(--card2); border-radius: 30px 30px 8px 30px; padding: 30px 32px; font: 500 33px/1.42 Inter; }
  .prompt .me b { color: var(--lime); font-weight: 700; }
  .prompt .ai { display: flex; gap: 20px; margin-top: 30px; }
  .prompt .ai .dot { width: 58px; height: 58px; border-radius: 50%; flex-shrink: 0; background: conic-gradient(from 0deg, var(--lime), var(--vio), var(--lime)); }
  .prompt .ai p { font: 500 31px/1.45 Inter; color: var(--ink2); -webkit-mask-image: linear-gradient(180deg, #000 55%, transparent); }
  .prompt .foot { position: absolute; left: 70px; right: 70px; bottom: 105px; display: flex; align-items: center; gap: 20px; }
  .prompt .foot .x { flex: 1; font: 500 28px/1.3 Inter; color: var(--mut); }

  /* ---------- dica / passo / erro ---------- */
  .tip .n { position: absolute; right: 40px; top: 120px; font: 800 440px/0.8 var(--disp); letter-spacing: -.06em;
    color: transparent; -webkit-text-stroke: 4px color-mix(in srgb, var(--lime) 35%, transparent); }
  .tip .ico { position: absolute; left: 70px; top: 200px; width: 170px; height: 170px; border-radius: 44px; display: flex; align-items: center; justify-content: center;
    font-size: 96px; background: linear-gradient(145deg, var(--card2), var(--card)); box-shadow: 0 30px 60px rgba(0,0,0,.45), inset 0 0 0 2px color-mix(in srgb, var(--lime) 35%, transparent); }
  .tip .tag { position: absolute; left: 70px; top: 430px; }
  .tip h2 { position: absolute; left: 70px; right: 70px; top: 520px; font-size: 90px; line-height: 1.0; font-weight: 800; }
  .tip .x { position: absolute; left: 70px; right: 90px; top: 830px; font: 500 40px/1.42 Inter; color: var(--ink2);
    display: -webkit-box; -webkit-line-clamp: 4; -webkit-box-orient: vertical; overflow: hidden; }
  .tip .pills { position: absolute; left: 70px; right: 70px; bottom: 120px; display: flex; flex-wrap: wrap; gap: 16px; }
  .tip.err { --lime: #FF5A5F; --on: #fff; }
  .tip.err .pill.ok { background: color-mix(in srgb, var(--ok) 14%, transparent); border-color: color-mix(in srgb, var(--ok) 45%, transparent); color: var(--ok); }
  .tip.err h2 { text-decoration: none; }

  /* ---------- comparação ---------- */
  .cmp h2 { position: absolute; left: 70px; right: 70px; top: 170px; font-size: 80px; font-weight: 800; line-height: 1.02; }
  .cmp .cx { position: absolute; left: 70px; right: 70px; top: 390px; font: 500 36px/1.4 Inter; color: var(--ink2); }
  .cmp .col { position: absolute; top: 720px; width: 455px; height: 470px; border-radius: 34px; padding: 40px; font: 700 46px/1.25 var(--disp); }
  .cmp .a { left: 70px; background: var(--card); color: var(--mut); border: 1.5px solid var(--line); }
  .cmp .b { right: 70px; background: var(--lime); color: var(--on); font-weight: 700; }
  .cmp .col b { display: block; font: 900 30px/1 Inter; margin-bottom: 26px; letter-spacing: .1em; }

  /* ---------- CTA ---------- */
  .cta { text-align: center; }
  .cta .av { width: 230px; height: 230px; border-radius: 50%; margin: 190px auto 0; background-size: cover; background-position: center;
    border: 6px solid var(--lime); box-shadow: 0 0 0 14px color-mix(in srgb, var(--lime) 12%, transparent), 0 0 80px color-mix(in srgb, var(--lime) 35%, transparent); }
  .cta .nm { margin-top: 30px; font: 800 34px/1 Inter; } .cta .nm small { display: block; margin-top: 10px; font: 600 26px/1 Inter; color: var(--mut); }
  .cta h2 { margin: 60px 90px 0; font-size: 76px; line-height: 1.04; font-weight: 800; }
  .cta .btns { margin-top: 60px; display: grid; gap: 22px; padding: 0 130px; }
  .cta .btn { padding: 32px; border-radius: 26px; font: 800 38px/1 Inter; background: color-mix(in srgb, var(--ink) 6%, transparent); border: 1.5px solid var(--line); }
  .cta .btn.hi { background: var(--lime); color: var(--on); border: none; box-shadow: 0 20px 50px color-mix(in srgb, var(--lime) 30%, transparent); }

  /* ---------- dado ---------- */
  .dado .tag { position: absolute; left: 70px; top: 175px; }
  .dado .num { position: absolute; left: 60px; right: 60px; top: 270px; font: 800 300px/1 var(--disp); letter-spacing: -.05em; color: var(--lime); white-space: nowrap; }
  .dado .num.m { font-size: 220px; top: 300px; } .dado .num.l { font-size: 160px; top: 330px; }
  .dado h2 { position: absolute; left: 70px; right: 70px; top: 640px; font-size: 76px; line-height: 1.02; font-weight: 800; }
  .dado .x { position: absolute; left: 70px; right: 90px; top: 900px; font: 500 38px/1.42 Inter; color: var(--ink2);
    display: -webkit-box; -webkit-line-clamp: 4; -webkit-box-orient: vertical; overflow: hidden; }
  .dado .src { position: absolute; left: 70px; bottom: 120px; font: 600 26px/1 Inter; color: var(--mut); }

  /* ---------- capa sem foto: número gigante ---------- */
  .cover.numero .ph, .cover.numero .shade { display: none; }
  .cover.numero .big { left: 0; right: 0; top: 190px; text-align: center; font-size: 620px; color: var(--lime); -webkit-text-stroke: 0;
    text-shadow: 0 30px 120px color-mix(in srgb, var(--lime) 35%, transparent); }
  .cover.numero .big.emo { font-size: 380px; top: 260px; }
  .cover.numero h1 { bottom: 300px; }
  .cover.numero .face { position: absolute; right: 70px; top: 60px; width: 120px; height: 120px; border-radius: 50%;
    background-size: cover; background-position: center 20%; border: 4px solid var(--lime); }

  /* ---------- capa em bloco de cor ---------- */
  .cover.bloco { background: var(--lime); color: var(--on); }
  .cover.bloco::before, .cover.bloco::after { display: none; }
  .cover.bloco .shade, .cover.bloco .big { display: none; }
  .cover.bloco .ph { left: auto; right: 70px; top: 170px; bottom: auto; width: 330px; height: 330px; border-radius: 50%;
    -webkit-mask-image: none; background-position: center 20%; box-shadow: 0 0 0 10px var(--on); }
  .cover.bloco .tag { color: var(--on); border-color: var(--on); background: transparent; }
  .cover.bloco h1 { top: 560px; bottom: auto; font-size: 112px; }
  .cover.bloco h1 hl { background: var(--on); color: var(--lime); }
  .cover.bloco .sub { color: var(--on); opacity: .85; bottom: 200px; }
  .cover.bloco .swipe { color: var(--on); }
  .cover.bloco .track i { background: color-mix(in srgb, var(--on) 20%, transparent); }
  .cover.bloco .track i.on { background: var(--on); box-shadow: none; }

  /* ---------- layout B: números cheios à esquerda, fundo em diagonal, sem grelha ---------- */
  .lay-b .s::after { display: none; }
  .lay-b .s::before { background: linear-gradient(135deg, color-mix(in srgb, var(--lime) 12%, transparent) 0 28%, transparent 28%); }
  .lay-b .tip .n { left: 70px; right: auto; top: 170px; font-size: 230px; color: var(--lime); -webkit-text-stroke: 0; }
  .lay-b .tip .ico { left: auto; right: 70px; top: 190px; border-radius: 50%; }
  .lay-b .tip h2 { font-size: 84px; }
  .lay-b .track i { height: 14px; flex: 0 0 14px; } .lay-b .track i.on { flex: 0 0 60px; }

  /* ---------- layout C: moldura e texto centrado ---------- */
  .lay-c .s { border: 16px solid var(--lime); }
  .lay-c .s::after { opacity: .25; }
  .lay-c .tip { text-align: center; }
  .lay-c .tip .n { display: none; }
  .lay-c .tip .ico { left: 50%; transform: translateX(-50%); top: 190px; }
  .lay-c .tip .tag { left: 50%; transform: translateX(-50%); }
  .lay-c .tip .pills { justify-content: center; }
  .lay-c .top { top: 52px; }
</style>"""


PALETAS = {
    "noite-lima": dict(bg="#0A0E1A", card="#121829", card2="#232B44", ink="#F4F6FB", ink2="#D5DBEA", mut="#9AA4BF",
                       lime="#C8FF4D", vio="#8B7CFF", on="#0A0E1A"),
    "creme-coral": dict(bg="#F6F1E7", card="#FFFFFF", card2="#EDE5D6", ink="#17140F", ink2="#3A342B", mut="#7A715F",
                        lime="#FF5A36", vio="#2B59FF", on="#FFFFFF"),
    "oceano": dict(bg="#062A4A", card="#0B3A63", card2="#134C7D", ink="#F2F7FF", ink2="#CFE0F5", mut="#8FB0D3",
                   lime="#FFC93C", vio="#34D1BF", on="#062A4A"),
    "terra": dict(bg="#2A1610", card="#3A2017", card2="#4E2C1F", ink="#FFF4EA", ink2="#F0D9C6", mut="#C39D85",
                  lime="#FF9F1C", vio="#E4572E", on="#2A1610"),
    "papel-verde": dict(bg="#EEF5EE", card="#FFFFFF", card2="#DCEADD", ink="#0F1F17", ink2="#2C3E33", mut="#61786A",
                        lime="#0F9D58", vio="#FFB400", on="#FFFFFF"),
    "roxo-rosa": dict(bg="#160B2E", card="#22123F", card2="#33205A", ink="#FBF7FF", ink2="#E1D5F5", mut="#A895C9",
                      lime="#FF4FA3", vio="#59D2FE", on="#160B2E"),
}
FONTES = {
    "space": ("Space Grotesk:wght@600;700", '"Space Grotesk", Inter, sans-serif'),
    "sora": ("Sora:wght@600;700;800", "Sora, Inter, sans-serif"),
    "bricolage": ("Bricolage Grotesque:opsz,wght@12..96,600..800", '"Bricolage Grotesque", Inter, sans-serif'),
    "serif": ("DM Serif Display", '"DM Serif Display", Georgia, serif'),
}
CAPAS = ["rosto", "numero", "bloco"]
LAYOUTS = ["a", "b", "c"]
LAST_DESIGN: dict = {}


def pick_design() -> dict:
    """Paleta, capa, layout e letra diferentes dos últimos posts."""
    from . import variedade
    prev = [d.get("design") or {} for d in _v2_drafts(8)]
    def ult(k: str, dflt: str) -> list[str]:
        return [p.get(k, dflt) for p in prev]
    return {
        "paleta": variedade.escolher(list(PALETAS), ult("paleta", "noite-lima"), janela=6, evitar_ultimos=3),
        "capa": variedade.escolher(CAPAS, ult("capa", "rosto"), janela=4, evitar_ultimos=1),
        "layout": variedade.escolher(LAYOUTS, ult("layout", "a"), janela=4, evitar_ultimos=1),
        "fonte": variedade.escolher(list(FONTES), ult("fonte", "space"), janela=4, evitar_ultimos=2),
    }


def _vars(d: dict) -> str:
    p = PALETAS.get(d.get("paleta", ""), PALETAS["noite-lima"])
    return " ".join(f"--{k}: {v};" for k, v in p.items()) + f" --disp: {FONTES.get(d.get('fonte', ''), FONTES['space'])[1]};"


def _hl_fields(t: str) -> str:
    """Realça os [campos] dos prompts."""
    import re
    return re.sub(r"\[([^\]]+)\]", r"<b>[\1]</b>", escape(t))


def _hl_last(t: str, n: int = 2) -> str:
    w = escape(t).split(" ")
    if len(w) <= n + 1:
        return " ".join(w)
    return " ".join(w[:-n]) + " <hl>" + " ".join(w[-n:]) + "</hl>"


def _top(avatar: str, label: str, i: int, n: int) -> str:
    return (f'<div class="top"><div class="av" style="background-image:url({avatar})"></div>'
            f'<div class="nm">Erikson Sequeira<small>{escape(label)}</small></div><div class="pg"><b>{i:02d}</b> / {n:02d}</div></div>')


def _track(i: int, total: int) -> str:
    return '<div class="track">' + "".join(f'<i class="{"on" if k == i else ""}"></i>' for k in range(total)) + "</div>"


def _domain(url: str) -> str:
    from urllib.parse import urlparse
    return urlparse(url).netloc.removeprefix("www.")


def site_assets(url: str) -> dict:
    """Logótipo (favicon grande) e imagem de apresentação (og:image) do site oficial, como data URI."""
    import base64
    import re
    import requests
    out = {"logo": "", "shot": ""}
    ua = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 Chrome/126 Safari/537.36"}

    def uri(u: str) -> str:
        r = requests.get(u, headers=ua, timeout=20)
        r.raise_for_status()
        ct = r.headers.get("content-type", "image/png").split(";")[0]
        return f"data:{ct};base64,{base64.b64encode(r.content).decode()}" if ct.startswith("image/") and len(r.content) > 400 else ""
    try:
        out["logo"] = uri(f"https://www.google.com/s2/favicons?domain={_domain(url)}&sz=256")
    except Exception:  # noqa: BLE001
        pass
    try:
        html = requests.get(url, headers=ua, timeout=20).text
        m = (re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)', html)
             or re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image', html))
        if m:
            from urllib.parse import urljoin
            out["shot"] = uri(urljoin(url, m.group(1).replace("&amp;", "&")))
    except Exception:  # noqa: BLE001
        pass
    print(f"[carrossel] {_domain(url)}: logo={'sim' if out['logo'] else 'não'} imagem={'sim' if out['shot'] else 'não'}")
    return out


LABELS = {"ferramenta": "Ferramenta", "prompt": "Prompt pronto a copiar", "dica": "Dica prática", "passo": "Passo a passo",
          "erro": "Erro a evitar", "comparacao": "Comparação", "dado": "Em números"}


# rótulos próprios dos formatos que usam slides 'dica'
FORMAT_LABEL = {"ideias-negocio": ("Ideia de negócio", "IDEIA"), "curiosidades": ("Sabias que…", "CURIOSIDADE")}


def _slide_html(s: Slide2, i: int, n: int, k: int, avatar: str, assets: dict, formato: str = "") -> str:
    T, X = escape(s.titulo), escape(s.texto)
    total = n + 2
    fl = FORMAT_LABEL.get(formato) if s.tipo == "dica" else None
    head = _top(avatar, fl[0] if fl else LABELS.get(s.tipo, ""), i, n)
    foot = _track(i, total)
    if s.tipo == "ferramenta":
        a = assets.get(s.url, {})
        logo = a.get("logo", "")
        logo_div = (f'<div class="logo" style="background-image:url({logo})"></div>' if logo else f'<div class="logo">{T[:1]}</div>')
        if a.get("shot"):
            web = f'<div class="shot" style="background-image:url({a["shot"]})"></div>'
        else:
            web = f'<div class="noshot"><div style="background-image:url({logo})"></div></div>'
        pills = "".join(p for p in [f'<div class="pill lime">💸 {escape(s.extra)}</div>' if s.extra else "",
                                    f'<div class="pill">🎯 {escape(s.chip)}</div>' if s.chip else ""])
        return (f'<section class="s tool">{head}<div class="head">{logo_div}<div><div class="rk">#{k} · FERRAMENTA</div><h2>{T}</h2></div></div>'
                f'<div class="web"><div class="bar"><i></i><i></i><i></i><span>🔒 {escape(_domain(s.url)) if s.url else T}</span></div>{web}</div>'
                f'<div class="info"><div class="pills">{pills}</div><div class="x">{X}</div></div>{foot}</section>')
    if s.tipo == "prompt":
        res = f'<div class="ai"><div class="dot"></div><p>{escape(s.resultado)}</p></div>' if s.resultado else ""
        return (f'<section class="s prompt">{head}<div class="tag">💬 PROMPT {k:02d}</div><h2>{_hl_last(s.titulo)}</h2>'
                f'<div class="chat"><div class="me">{_hl_fields(s.extra or s.texto)}</div>{res}</div>'
                f'<div class="foot"><div class="pill lime">📋 Copia</div><div class="x">{X if s.extra else "Troca o que está a verde."}</div></div>{foot}</section>')
    if s.tipo == "comparacao":
        a, _, b = (s.extra or "Antes|Depois").partition("|")

        def lab(x: str, dflt: str) -> tuple[str, str]:
            k, sep, v = x.partition("::")  # "RÓTULO::texto" (opcional)
            return (k.strip(), v.strip()) if sep else (dflt, x.strip())
        (la, ta), (lb, tb) = lab(a, "ANTES"), lab(b, "COM IA")
        return (f'<section class="s cmp">{head}<h2>{_hl_last(s.titulo)}</h2><div class="cx">{X}</div>'
                f'<div class="col a"><b>{escape(la)}</b>{escape(ta)}</div><div class="col b"><b>{escape(lb)}</b>{escape(tb)}</div>{foot}</section>')
    if s.tipo == "dado":
        num = escape(s.extra or s.icone or "")
        cls = "num" + (" l" if len(num) > 6 else " m" if len(num) > 4 else "")
        src = f'<div class="src">Fonte: {escape(s.resultado)}</div>' if s.resultado else ""
        return (f'<section class="s dado">{head}<div class="tag">📊 DADO {k:02d}</div><div class="{cls}">{num}</div>'
                f'<h2>{_hl_last(s.titulo)}</h2><div class="x">{X}</div>{src}{foot}</section>')
    err = s.tipo == "erro"
    ico = escape(s.icone or ("⚠️" if err else "💡"))
    lbl = "ERRO A EVITAR" if err else ("PASSO " + str(k) if s.tipo == "passo" else f"{fl[1] if fl else 'DICA'} {k:02d}")
    pills = ""
    if s.chip:
        pills += f'<div class="pill">⏱ {escape(s.chip)}</div>'
    if s.resultado:
        pills += f'<div class="pill {"ok" if err else "lime"}">{"✓ Faz antes:" if err else "✓"} {escape(s.resultado)}</div>'
    return (f'<section class="s tip{" err" if err else ""}">{head}<div class="n">{"!" if err else k}</div><div class="ico">{ico}</div>'
            f'<div class="tag">{lbl}</div><h2>{_hl_last(s.titulo)}</h2><div class="x">{X}</div><div class="pills">{pills}</div>{foot}</section>')


def build_html(c: Carousel2, face_uri: str, avatar_uri: str, assets: dict | None = None, design: dict | None = None) -> str:
    assets = assets or {}
    design = design or {"paleta": "noite-lima", "capa": "rosto", "layout": "a", "fonte": "space"}
    n = len(c.slides)
    fmt = FORMATOS.get(c.formato, FORMATOS["aprofundar"])
    import re
    from collections import Counter
    m = re.search(r"\b(\d{1,2})\b", c.capa_titulo)
    count = int(m.group(1)) if m else Counter(s.tipo for s in c.slides).most_common(1)[0][1]
    title = escape(c.capa_titulo)
    if ":" in title:  # parte depois dos dois pontos em destaque
        a_, _, b_ = title.partition(":")
        title = f"{a_}: <hl>{b_.strip()}</hl>"
    logos = "".join(f'<div style="background-image:url({assets[s.url]["logo"]})"></div>'
                    for s in c.slides if s.url and assets.get(s.url, {}).get("logo"))
    credito = ""
    if c.formato == "homenagem":
        count = ""
        foto = Path(__file__).resolve().parent.parent / "assets" / "fotos" / "capa_homenagem.jpg"
        if foto.exists():
            import base64
            face_uri = "data:image/jpeg;base64," + base64.b64encode(foto.read_bytes()).decode()
            cred = foto.with_suffix(".txt")
            credito = f'<div class="cred">{escape(cred.read_text().strip())}</div>' if cred.exists() else ""
        else:
            face_uri = ""
    capa = "memo" if c.formato == "homenagem" else design.get("capa", "rosto")
    big_cls = "big"
    if capa == "numero" and not m:
        count = escape(next((s.icone for s in c.slides if s.icone), "✦"))
        big_cls = "big emo"
    face_mini = f'<div class="face" style="background-image:url({face_uri})"></div>' if capa == "numero" else ""
    cover_cls = {"rosto": "", "memo": " memo"}.get(capa, f" {capa}")
    parts = [f'<section class="s cover{cover_cls}"><div class="ph" style="background-image:url({face_uri})"></div><div class="shade"></div>{face_mini}'
             f'<div class="{big_cls}">{count}</div><div class="tag">{escape(fmt["chip"])}</div><h1>{title}</h1>'
             f'<div class="sub">{escape(c.capa_sub)}</div>' + (f'<div class="logos">{logos}</div>' if logos else "")
             + f'<div class="swipe">Desliza →</div>{credito}{_track(0, n + 2)}</section>']
    counters: dict[str, int] = {}
    for i, s in enumerate(c.slides, start=1):
        key = "dica" if s.tipo in ("dica",) else s.tipo
        counters[key] = counters.get(key, 0) + 1
        parts.append(_slide_html(s, i, n, counters[key], avatar_uri, assets, c.formato))
    parts.append(f'<section class="s cta"><div class="av" style="background-image:url({avatar_uri})"></div>'
                 f'<div class="nm">Erikson Sequeira<small>{escape(IG_HANDLE)}</small></div><h2>{_hl_last(c.cta_titulo)}</h2>'
                 f'<div class="btns"><div class="btn hi">🔖 Guarda este post</div><div class="btn">💬 Comenta “{escape(c.cta_comentario)}”</div>'
                 f'<div class="btn">↗ Envia a quem precisa</div></div>{_track(n + 1, n + 2)}</section>')
    fam = FONTES.get(design.get("fonte", ""), FONTES["space"])[0].replace(" ", "+")
    fonts = (f'<link href="https://fonts.googleapis.com/css2?family={fam}&family=Inter:wght@500;600;700;800;900'
             '&display=block" rel="stylesheet">')
    css = CSS.replace("__VARS__", _vars(design))
    return (f"<!doctype html><html><head><meta charset='utf-8'>{fonts}{css}</head>"
            f"<body class=\"lay-{design.get('layout', 'a')}\">{''.join(parts)}</body></html>")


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
    assets = {sl.url: site_assets(sl.url) for sl in c.slides if sl.url}
    import os
    design = json.loads(os.environ["CAROUSEL_DESIGN"]) if os.environ.get("CAROUSEL_DESIGN") else pick_design()
    LAST_DESIGN.clear()
    LAST_DESIGN.update(design)
    print(f"[design] {design}")
    html.write_text(build_html(c, face, avatar, assets, design))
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
