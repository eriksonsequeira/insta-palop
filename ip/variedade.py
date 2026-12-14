"""Anti-repetição: deteta temas parecidos e empresas/produtos usados vezes demais, e escolhe
o próximo tipo/formato/design entre os MENOS usados recentemente (nunca o mesmo duas vezes seguidas)."""
import random
import re
import unicodedata
from collections import Counter
from datetime import datetime, timezone

STOP = set("""
a o as os um uma uns umas de do da dos das em no na nos nas por pelo pela pelos pelas para pra com sem sobre entre
e ou que se ao aos à às mais menos muito muita muitos muitas como quando onde porque já até ser ter fazer pode podes
teu tua teus tuas seu sua seus suas este esta estes estas esse essa isso isto aquele aquela cada todo toda todos todas
novo nova novos novas grátis gratis ia ai the and for with dia hoje negocio negocios pequeno pequenos pequena
""".split())

# palavras com maiúscula que NÃO são marcas/empresas
NAO_MARCA = set("""
ia ai sabias dica dicas pergunta opinião bastidores como porque quando o a os as um uma em de para com sem se e
eua ue áfrica africa europa portugal brasil angola moçambique mocambique cabo verde guiné guine bissau são sao tomé tome
príncipe principe palop lisboa luanda maputo praia black friday natal janeiro fevereiro março abril maio junho julho
agosto setembro outubro novembro dezembro segunda terça quarta quinta sexta sábado domingo
""".split())


def _plain(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")


def tokens(t: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", _plain(t)) if len(w) > 3 and w not in STOP}


def marcas(t: str) -> set[str]:
    """Nomes próprios (empresas, produtos) mencionados: palavras com maiúscula fora do início."""
    out = set()
    ws = re.findall(r"[\wÀ-ÿ\-]+|[.:!?]", t.strip())
    for i, w in enumerate(ws):
        if not w[:1].isupper() or _plain(w) in NAO_MARCA or len(w) < 2:
            continue
        inicio = i == 0 or ws[i - 1] in ".:!?"
        forte = any(c.isupper() for c in w[1:]) or any(c.isdigit() for c in w)
        seguido = i + 1 < len(ws) and ws[i + 1][:1].isupper() and _plain(ws[i + 1]) not in NAO_MARCA
        if not inicio or forte or seguido:
            out.add(_plain(w))
    return out


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def problemas(tema: str, anteriores: list[str], n_sim: int = 30, n_marca: int = 8, limiar: float = 0.38,
              max_marca: int = 1) -> list[str]:
    """Lista de razões para recusar um tema por ser repetitivo (vazia = OK)."""
    out = []
    t = tokens(tema)
    for prev in reversed(anteriores[-n_sim:]):
        if jaccard(t, tokens(prev)) >= limiar:
            out.append(f"tema demasiado parecido com um já publicado («{prev[:90]}»): escolhe um assunto DIFERENTE")
            break
    rec = Counter(m for prev in (anteriores[-n_marca:] if n_marca else []) for m in marcas(prev))
    rep = sorted(m for m in marcas(tema) if rec[m] >= max_marca)
    if rep:
        out.append(f"empresa/produto já usado nos últimos conteúdos ({', '.join(rep)}): fala de OUTRA empresa/produto")
    return out


def marcas_recentes(anteriores: list[str], n: int = 10) -> list[str]:
    c = Counter(m for prev in anteriores[-n:] for m in marcas(prev))
    return [m for m, _ in c.most_common(12)]


def escolher(opcoes: list[str], recentes: list[str], janela: int = 8, evitar_ultimos: int = 1,
             pesos: dict[str, float] | None = None, proibidos: set[str] | None = None) -> str:
    """O menos usado nos últimos `janela` (ajustado ao peso), nunca um dos últimos `evitar_ultimos`; empate ao acaso."""
    pesos = pesos or {}
    proibidos = set(proibidos or ())
    ultimos = set(recentes[-evitar_ultimos:]) if evitar_ultimos else set()
    cand = [o for o in opcoes if o not in ultimos and o not in proibidos] or [o for o in opcoes if o not in proibidos] or opcoes
    c = Counter(recentes[-janela:])
    score = {o: (c[o] + 1) / pesos.get(o, 1.0) for o in cand}
    best = min(score.values())
    return random.choice([o for o in cand if score[o] == best])


def hoje(iso: str) -> bool:
    try:
        return datetime.fromisoformat(iso).astimezone(timezone.utc).date() == datetime.now(timezone.utc).date()
    except ValueError:
        return False
