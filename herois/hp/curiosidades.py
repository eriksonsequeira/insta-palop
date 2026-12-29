"""Stories "Sabias que…?" com curiosidades sobre África (@herois_africanos).

  python -m hp.main story_criar     → pesquisa e verifica um lote de curiosidades, desenha os stories (Remotion)
  python -m hp.main story           → publica o próximo story da reserva (sem gastar créditos do Claude)

Para poupar créditos: UMA pesquisa faz um lote de LOTE curiosidades e UMA verificação confirma o lote inteiro.
"""
import json
import subprocess
from pathlib import Path

from pydantic import BaseModel, Field

HERE = Path(__file__).resolve().parents[1]
FICH = HERE / "curiosidades.json"
PASTA = HERE / "stories"
REPO = "eriksonsequeira/insta-palop"
LOTE = 4


class Curiosidade(BaseModel):
    titulo: str = Field(description="Gancho curto e surpreendente, 3-6 palavras, sem ponto final")
    texto: str = Field(description="O facto explicado em 25-50 palavras, português de Portugal, frases curtas")
    emoji: str = Field(description="UM emoji que ilustre o facto (nunca bandeiras)")
    pais: str = Field(description="País ou região (ex.: 'Cabo Verde', 'Mali', 'África Ocidental')")
    fonte: str = Field(description="Nome curto da fonte principal (ex.: 'UNESCO', 'BBC', 'National Geographic')")
    fontes: list[str] = Field(description="URLs de pelo menos 2 fontes fiáveis e independentes que confirmam o facto")


class Lote(BaseModel):
    curiosidades: list[Curiosidade]


class Revisao(BaseModel):
    aprovadas: list[int] = Field(description="Índices (a começar em 0) das curiosidades confirmadas sem erros")
    corrigidas: list[Curiosidade] = Field(default_factory=list,
                                          description="Versões corrigidas (mesma ordem dos índices em 'indices_corrigidos')")
    indices_corrigidos: list[int] = Field(default_factory=list)
    problemas: list[str] = Field(default_factory=list)


def _estado() -> dict:
    return json.loads(FICH.read_text()) if FICH.exists() else {"publicadas": [], "pendentes": [], "n": 0}


def _gravar(st: dict) -> None:
    FICH.write_text(json.dumps(st, ensure_ascii=False, indent=1))


def criar() -> None:
    from .brain import _claude
    st = _estado()
    if len(st["pendentes"]) >= LOTE:
        print(f"[story] reserva cheia ({len(st['pendentes'])})")
        return
    usados = [c["titulo"] + " — " + c["texto"][:80] for c in st["publicadas"] + st["pendentes"]][-120:]
    from .main import load
    herois = [p["heroi"] for p in load()["publicados"]]
    p = (f"Pesquisa na web e escreve {LOTE} curiosidades VERDADEIRAS e surpreendentes sobre África para Stories do "
         "Instagram @herois_africanos (público dos PALOP e da diáspora, em português de Portugal — nunca do Brasil).\n"
         "Varia os temas no lote: história e reinos antigos, ciência e invenções, geografia e natureza, línguas e "
         "culturas, desporto, recordes, arqueologia. Pelo menos uma por lote sobre um país lusófono (Angola, Cabo "
         "Verde, Guiné-Bissau, Moçambique, São Tomé e Príncipe) e várias regiões de África.\n"
         "Regras: cada facto confirmado em pelo menos 2 fontes fiáveis e independentes (indica os URLs); números e "
         "datas exatos como nas fontes; nada de mitos, lendas apresentadas como factos, exageros ou temas em que as "
         "fontes divergem; «o primeiro», «o maior», «o único» e recordes só com a formulação EXATA das fontes (ex.: «primeiro africano negro», não «primeiro africano»); tom positivo e respeitoso, nada de violência gráfica, nada de política atual.\n"
         "O título é um gancho curto que dá vontade de ler (ex.: 'O deserto que já foi verde').\n"
         f"NÃO repitas nenhuma destas já usadas: {json.dumps(usados, ensure_ascii=False)}\n"
         f"Evita repetir os heróis dos episódios (já contados): {', '.join(herois)}.")
    lote = _claude(p, Lote, timeout=1500).curiosidades[:LOTE]
    v = (_claude(
        "És o verificador de factos dos Stories 'Sabias que…?' da conta @herois_africanos. Para CADA curiosidade "
        "abaixo, pesquisa na web e confirma cada número, data, nome e lugar em pelo menos 2 fontes fiáveis e "
        "independentes. Atenção redobrada a «o primeiro/o maior/o único/recorde»: têm de dizer exatamente o que as fontes dizem, senão corrige. Confirma também que é português de Portugal. Aprova (índice em 'aprovadas') só o que está "
        "certo; se um erro for pequeno e corrigível, põe a versão corrigida em 'corrigidas' e o índice em "
        "'indices_corrigidos'; o resto rejeita e explica em 'problemas'.\n\n"
        + json.dumps([c.model_dump() for c in lote], ensure_ascii=False, indent=1), Revisao, timeout=1500))
    boas = [lote[i] for i in v.aprovadas if 0 <= i < len(lote)]
    boas += [c for i, c in zip(v.indices_corrigidos, v.corrigidas) if i not in v.aprovadas]
    for prob in v.problemas:
        print(f"[story] verificação: {prob}")
    PASTA.mkdir(exist_ok=True)
    studio = HERE / "studio"
    for c in boas:
        st["n"] += 1
        nome = f"c{st['n']:04d}.jpg"
        props = studio / "props-story.json"
        props.write_text(json.dumps({**c.model_dump(exclude={"fontes"}), "numero": st["n"]}, ensure_ascii=False))
        subprocess.run(["npx", "remotion", "still", "src/index.ts", "Curiosidade", str(PASTA / nome),
                        f"--props={props.name}", "--jpeg-quality=92"], cwd=studio, check=True)
        props.unlink()
        st["pendentes"].append({**c.model_dump(), "numero": st["n"], "img": nome})
        print(f"[story] pronta #{st['n']}: {c.titulo}")
    _gravar(st)


def publicar() -> None:
    from . import ig
    st = _estado()
    if not st["pendentes"]:
        print("[story] nenhuma curiosidade pronta")
        return
    c = st["pendentes"][0]
    url = f"https://raw.githubusercontent.com/{REPO}/main/herois/stories/{c['img']}"
    mid = ig.publicar_story(url)
    st["pendentes"].pop(0)
    st["publicadas"].append({k: c[k] for k in ("numero", "titulo", "texto", "pais", "fontes")} | {"ig": mid})
    _gravar(st)
    (PASTA / c["img"]).unlink(missing_ok=True)  # já está no Instagram; não acumula imagens no repositório
    print(f"[story] publicada #{c['numero']}: {c['titulo']}")
