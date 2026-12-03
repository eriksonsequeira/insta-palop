"""Guião do episódio (Claude + pesquisa na web), verificação de factos por um 2.º Claude e revisão das ilustrações."""
import json
import os
import re
import subprocess
from datetime import datetime, timezone

from pydantic import BaseModel, Field

MODEL = os.environ.get("CLAUDE_MODEL", "claude-opus-5-5")


class Cena(BaseModel):
    texto: str = Field(description="Narração desta cena em português de Portugal (1-2 frases curtas)")
    ano: str | None = Field(default=None, description="Ano a carimbar no ecrã (ex.: '1924') só quando a cena o menciona; senão null")
    prompt: str = Field(description="Descrição da ilustração em INGLÊS (sem estilo). Usa a palavra HERO onde o herói aparece")


class Episodio(BaseModel):
    heroi: str = Field(description="Nome do herói como aparece no ecrã (curto, ex.: 'Rainha Nzinga')")
    datas: str = Field(description="Ex.: '1583 – 1663' (ou 'c. 1280 – 1337')")
    paises: str = Field(description="País(es) atuais ou reino, curto, ex.: 'Angola'")
    personagem: str = Field(description="Descrição visual em INGLÊS do herói adulto, para manter a mesma cara em todas as cenas: "
                                        "idade, tom de pele, cabelo, traços, roupa e acessórios icónicos da época")
    titulo_ecra: str = Field(default="", description="Frase de choque que aparece ENORME no ecrã nos primeiros 4 segundos: 3 a 6 "
                             "palavras, verdadeira, sem o nome do herói. Ex.: 'O HOMEM MAIS RICO DA HISTÓRIA', "
                             "'ELA DERROTOU UM IMPÉRIO', 'PRESO 27 ANOS. NÃO DESISTIU.'")
    cenas: list[Cena] = Field(description="9 a 10 cenas, 120-145 palavras no total")
    legenda: str = Field(description="Legenda do Reel em PT-PT: 1.ª linha gancho, 2-4 linhas com o essencial, pergunta para comentar, "
                                     "convite a seguir @herois_africanos. Sem hashtags.")
    hashtags: list[str] = Field(description="5 a 8 hashtags sem #")
    fontes: list[str] = Field(description="URLs das fontes usadas")


class Correcao(BaseModel):
    onde: str = Field(description="'cena N' (N a partir de 1), 'titulo' (titulo_ecra), 'legenda' ou 'gancho'")
    texto: str = Field(description="O texto COMPLETO corrigido desse sítio (para 'gancho': 'TÍTULO|subtítulo')")


class Verdict(BaseModel):
    aprovado: bool = Field(description="true se, depois de aplicadas as correções, o episódio pode ser publicado")
    problemas: list[str] = Field(description="Só os problemas GRAVES que obrigam a reescrever o episódio")
    correcoes: list[Correcao] = Field(default_factory=list,
                                      description="Ajustes de redação que resolvem imprecisões (forma prudente)")


class RevisaoImagens(BaseModel):
    refazer: list[str] = Field(description="Nomes dos ficheiros (ex.: 'c03') com problemas graves")
    motivos: list[str] = Field(description="Para cada ficheiro a refazer, o problema e como corrigir o prompt (em inglês)")


REGRAS = """Escreves episódios da série de Instagram "Heróis de África" (@herois_africanos): Reels de desenho animado, narrados em
português de Portugal com sotaque cabo-verdiano, para público dos PALOP e da diáspora. Tom: épico, emocionante, orgulhoso, rigoroso.

GUIÃO (campo cenas):
- 9 a 10 cenas, 120 a 145 palavras no total (a voz é lenta e solene: ≈75-85 s). NUNCA mais de 145 palavras. Frases curtas, fáceis de dizer em voz alta.
- Cena 1 = GANCHO (decide se a pessoa fica ou passa à frente — tem só 3 segundos): no máximo 18 palavras, SEM dizer ainda o nome.
  A PRIMEIRA FRASE (máx. 10 palavras) é a afirmação mais chocante, surpreendente ou contraintuitiva da vida do herói, dita
  logo — NUNCA começar por uma data, por "Era uma vez", "Nasceu" ou contexto. Abre uma pergunta na cabeça de quem vê
  ("como?", "porquê?") que só se responde mais à frente. Pode falar diretamente com quem vê ("Sabias que…", "Imagina…").
  Bons exemplos: "Este rei deu tanto ouro que arruinou a economia do Egito." / "Uma mulher enfrentou o exército português
  durante 40 anos. E nunca se rendeu." / "Prenderam-no 27 anos para o calar. Saiu e tornou-se presidente."
- titulo_ecra = a ideia da primeira frase, em 3-6 palavras de impacto (aparece em grande no ecrã).
- Cena 2 = apresenta o herói PELO NOME, com o ano e o lugar de nascimento (ou da origem).
- Depois: infância/contexto → o que o tornou herói → o momento decisivo → o legado.
- Penúltima cena: o legado / porque é que importa hoje.
- Última cena = EXATAMENTE "<Nome>. Herói de África." (ou "Heroína de África." se for mulher). Nada mais.
- Números por extenso só se forem pequenos; anos em algarismos.
- Português de PORTUGAL (tu, "a fazer", "facto", "equipa"), nunca do Brasil.
- Evita palavras gráficas de violência (sangue, massacre detalhado, decapitar): diz "foi morto", "caiu", "enfrentou".
- MORTES: nunca digas a arma ou o método (bomba, tiro, balas, veneno, explosão, faca, emboscada armada) — só "perdeu a
  vida", "foi morto", "tiraram-lhe a vida", "foi assassinado". O gerador de voz recusa textos com detalhes violentos.
- Só factos confirmados em fontes fiáveis (pesquisa SEMPRE na web). Se uma data é incerta usa "por volta de".

ILUSTRAÇÕES (campo prompt de cada cena, em INGLÊS, só o conteúdo, sem estilo):
- Uma cena clara e cinematográfica por prompt, coerente com a época e o lugar.
- Onde o herói aparece escreve HERO (o sistema troca pela descrição do campo personagem). Para o herói em criança descreve-o à parte.
- TODAS as pessoas africanas descritas explicitamente como "Black African, dark brown skin". Europeus coloniais só se a cena o exigir.
- NUNCA bandeiras, mapas com texto, letras, placas, livros com texto legível, nem armas apontadas a pessoas, sangue ou mortos.
- NUNCA pessoas humilhadas, escravizadas, acorrentadas, ajoelhadas a servir de assento/mobília ou em sofrimento; NUNCA nudez — toda a gente vestida com roupa da época. Em cenas de confronto mostra a DIGNIDADE do herói (de pé, olhar firme), não a humilhação de ninguém.
- A cena 1 (gancho) é a capa do vídeo: tem de ser a imagem mais forte e mais segura — o herói em destaque, sem figurantes problemáticos.
- Deixa espaço livre no terço de baixo (legendas).
- Símbolos religiosos e arquitetura CERTOS para a época e o lugar: mesquitas e minaretes (Cairo, Meca, Tombuctu, Djenné,
  costa suaíli…) descritos SEMPRE como "Islamic mosque with domes and minarets topped with crescent finials, no crosses".
  Nunca cruzes em mesquitas nem crescentes em igrejas. Na dúvida, tira as cúpulas do fundo.
"""


def _claude(prompt: str, schema: type[BaseModel], tools: str = "WebSearch,WebFetch", timeout: int = 1500) -> BaseModel:
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
    cmd = ["claude", "-p", prompt, "--model", MODEL, "--output-format", "json", "--tools", tools,
           "--allowedTools", tools, "--json-schema", json.dumps(schema.model_json_schema())]
    last = None
    for attempt in range(3):
        r = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=timeout)
        try:
            data = json.loads(r.stdout)
            if not data.get("is_error") and data.get("structured_output"):
                return schema.model_validate(data["structured_output"])
            last = data.get("result") or data.get("subtype")
        except json.JSONDecodeError:
            last = (r.stderr or r.stdout)[-600:]
        print(f"[claude] tentativa {attempt + 1} falhou: {str(last)[:300]}")
    raise RuntimeError(f"Claude falhou: {last}")


def escrever(heroi: dict, proximo: dict | None, publicados: list[str], problemas: list[str] | None = None) -> Episodio:
    hoje = datetime.now(timezone.utc).strftime("%d/%m/%Y")
    p = (f"{REGRAS}\nHoje é {hoje}.\n\nEPISÓDIO DE HOJE: {heroi['nome']} ({heroi['pais']}).\n"
         f"Episódios já publicados (não repetir conteúdo): {', '.join(publicados) or 'nenhum'}.\n")
    if problemas:
        p += ("\nVersões anteriores foram REPROVADAS pelo verificador de factos por isto — corrige TUDO; na dúvida, corta a afirmação ou usa a forma mais prudente e consensual:\n- "
              + "\n- ".join(problemas) + "\n")
    p += "\nPesquisa na web, confirma cada facto e devolve o episódio no schema pedido."
    ep = _claude(p, Episodio)
    if not ep.cenas[-1].texto.strip().lower().endswith(("de áfrica.", "de africa.")):
        raise RuntimeError("a última cena não termina em 'Herói/Heroína de África.'")
    return ep


def teaser(proximo: dict) -> str:
    """Gancho do próximo episódio, sem dizer o nome: 'TÍTULO CURTO|subtítulo'."""
    class T(BaseModel):
        titulo: str = Field(description="Máx. 32 caracteres, em MAIÚSCULAS, sem o nome. Ex.: 'A RAINHA GUERREIRA DE ANGOLA'")
        subtitulo: str = Field(description="Máx. 48 caracteres, curiosidade verdadeira. Ex.: 'que enfrentou Portugal durante 40 anos'")
    t = _claude(f"Escreve um gancho em português de Portugal para o próximo episódio da série 'Heróis de África', "
                f"sobre {proximo['nome']} ({proximo['pais']}), SEM revelar o nome. Tem de ser factualmente correto.", T,
                timeout=600)
    return f"{t.titulo.upper()[:40]}|{t.subtitulo[:60]}"


def verificar(ep: Episodio, gancho: str = "") -> Verdict:
    p = ("És um verificador de factos rigoroso, mas prático, de uma série histórica no Instagram (Reels de 80 s). Pesquisa na "
         "web e confirma CADA data, nome, número, lugar e afirmação do episódio abaixo (narração, legenda e gancho do próximo "
         "episódio), em pelo menos DUAS fontes fiáveis e independentes (enciclopédias, universidades, museus, imprensa de "
         "referência).\n\n"
         "Separa o que encontras em dois tipos:\n"
         "1) IMPRECISÕES que se resolvem mudando a redação de uma cena, da legenda ou do gancho — data em que as fontes "
         "variam um ano, número arredondado, 'mais de' vs 'cerca de', história popular contada como facto (resolve-se com "
         "'conta-se que' / 'diz a tradição'), pequeno exagero. NÃO reproves por isto: escreve em `correcoes` o texto "
         "COMPLETO corrigido desse sítio, curto e natural para ser dito em voz alta em português de Portugal, e põe "
         "aprovado=true. Não mexas na última cena ('<Nome>. Herói/Heroína de África.').\n"
         "2) PROBLEMAS GRAVES que exigem reescrever: erro factual que muda a história, afirmação inventada ou sem fonte, "
         "herói errado, conteúdo ofensivo, português do Brasil em muitas frases, ou 'datas'/'paises' errados. Só nestes "
         "casos aprovado=false, com a lista em `problemas`.\n\n"
         f"EPISÓDIO:\n{ep.model_dump_json(indent=2)}"
         + (f"\n\nGANCHO DO PRÓXIMO EPISÓDIO (aparece no ecrã; formato 'TÍTULO|subtítulo'): {gancho}" if gancho else ""))
    return _claude(p, Verdict)


def aplicar_correcoes(ep: Episodio, gancho: str, correcoes: list[Correcao]) -> str:
    """Aplica as correções de redação do verificador; devolve o gancho (eventualmente corrigido)."""
    for c in correcoes:
        onde = c.onde.strip().lower()
        if onde.startswith("cena"):
            i = int(re.sub(r"\D", "", onde) or 0) - 1
            if 0 <= i < len(ep.cenas) - 1 and c.texto.strip():
                print(f"[corrigir] cena {i + 1}: {ep.cenas[i].texto!r} → {c.texto!r}")
                ep.cenas[i].texto = c.texto.strip()
        elif onde.startswith("titulo") and c.texto.strip():
            print(f"[corrigir] titulo_ecra: {c.texto!r}")
            ep.titulo_ecra = c.texto.strip().upper()[:48]
        elif onde.startswith("legenda") and c.texto.strip():
            print("[corrigir] legenda")
            ep.legenda = c.texto.strip()
        elif onde.startswith("gancho") and "|" in c.texto:
            print(f"[corrigir] gancho: {c.texto!r}")
            t, sub = c.texto.split("|", 1)
            gancho = f"{t.strip().upper()[:40]}|{sub.strip()[:60]}"
    return gancho


def suavizar(textos: list[str], forte: bool = False) -> list[str]:
    """O gerador de voz recusou o guião por 'conteúdo violento': reescreve SÓ as frases com detalhes de violência
    (armas, método da morte), mantendo os factos, o número de cenas e a última cena intacta.
    forte=True: também tira as palavras sobre a morte (matar, executar, assassinar…) — fala do fim de forma indireta.
    Nunca rebenta: se a resposta não servir, devolve os textos como estavam."""
    n = len(textos)

    class S(BaseModel):
        cenas: list[str] = Field(min_length=n, max_length=n, description=f"Exatamente {n} textos, pela mesma ordem")
    numeradas = "\n".join(f"{i + 1}. {t}" for i, t in enumerate(textos))
    pedido = ("Um gerador de voz recusa narrações com detalhes violentos (esta é de uma série histórica educativa). "
              "Reescreve APENAS as frases com armas, explosões, tiros, sangue ou o método de uma morte, de forma sóbria "
              "('perdeu a vida', 'foi morto', 'tiraram-lhe a vida'), em português de Portugal, sem acrescentar nem "
              "inventar factos e com um número de palavras parecido. Todas as outras cenas ficam EXATAMENTE iguais, "
              "incluindo a última.")
    if forte:
        pedido += (" O gerador JÁ RECUSOU a versão sóbria: evita também as palavras morte, morto, matar, assassinar, "
                   "executar, fuzilar, prisão violenta, tortura e corpo. Diz o fim de forma indireta e digna "
                   "('a sua vida foi interrompida', 'não voltou a ser visto', 'partiu cedo demais').")
    pedido += f" Devolve exatamente {n} textos, um por cena, pela mesma ordem.\n\n{numeradas}"
    for tent in range(2):
        try:
            r = _claude(pedido, S, tools="", timeout=300)
        except Exception as e:  # noqa: BLE001
            print(f"[suavizar] falhou ({e})")
            continue
        if len(r.cenas) != n:
            print(f"[suavizar] devolveu {len(r.cenas)} cenas em vez de {n} — tento de novo")
            continue
        r.cenas[-1] = textos[-1]
        for a, b in zip(textos, r.cenas):
            if a != b:
                print(f"[suavizar] {a!r} → {b!r}")
        return [x.strip() or a for x, a in zip(r.cenas, textos)]
    print("[suavizar] sem resultado utilizável — sigo com o texto como estava")
    return textos


def rever_imagens(ep: Episodio, pasta) -> RevisaoImagens:
    lista = "\n".join(f"- {pasta}/c{i + 1:02d}.jpg: {c.prompt}" for i, c in enumerate(ep.cenas))
    p = ("Revês as ilustrações de um Reel de desenho animado sobre " + ep.heroi + " (" + ep.paises + ", " + ep.datas + "). "
         "Abre CADA imagem com a ferramenta Read e compara com o que devia mostrar. Marca para refazer só problemas GRAVES:\n"
         "- pessoas africanas com pele clara/branca ou com aspeto europeu/asiático quando deviam ser africanas;\n"
         "- o herói muito diferente da descrição (" + ep.personagem + ");\n"
         "- bandeiras, texto, letras ou marcas de água visíveis;\n"
         "- violência gráfica, sangue, corpos, armas apontadas a pessoas;\n"
         "- anatomia muito deformada (mãos/caras monstruosas) ou cena que não corresponde de todo ao pedido;\n"
         "- anacronismos gritantes (carros numa cena do séc. XVI, fatos e gravatas modernos, capacetes do séc. XX, etc.);\n"
         "- imagem fotorrealista ou 3D em vez de desenho animado 2D (todas têm de ter o mesmo estilo cartoon);\n"
         "- símbolos religiosos errados para o lugar (cruzes cristãs em mesquitas, cúpulas ou minaretes; Cairo, Tombuctu e "
         "Mali medievais eram muçulmanos) — vê com atenção o TOPO de cúpulas e torres;\n"
         "- nudez ou roupa reveladora;\n"
         "- símbolos religiosos errados: CRUZES em cúpulas/minaretes de mesquitas (ou crescentes em igrejas), templos de "
         "outra religião — verifica com ATENÇÃO o topo de TODAS as cúpulas e torres, mesmo pequenas e ao fundo;\n"
         "- pessoas humilhadas, escravizadas, acorrentadas, a servir de assento/mobília ou ajoelhadas em submissão.\n"
         "Pequenas imperfeições NÃO contam.\n\nIMAGENS E O QUE DEVIAM MOSTRAR:\n" + lista)
    return _claude(p, RevisaoImagens, tools="Read", timeout=900)
