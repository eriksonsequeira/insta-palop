"""Radar diário: o Claude pesquisa o que está em alta no nicho (tecnologia, IA, negócios) e o que os outros
criadores estão a publicar, e escreve ideias ORIGINAIS para hoje. Os conteúdos inspiram-se no radar
(temas, formatos, ganchos), mas nunca copiam texto, imagens ou vídeos de ninguém."""
import json
from datetime import datetime, timedelta, timezone

from pydantic import BaseModel, Field

from . import brain
from .config import ROOT

FILE = ROOT / "tendencias.md"
DATA = ROOT / "tendencias.json"
REFS = ROOT / "referencias.txt"  # perfis do nicho a acompanhar (um por linha, editável pelo Erikson)


class Tema(BaseModel):
    tema: str = Field(description="o assunto em alta, numa frase")
    porque: str = Field(description="porque está a dar que falar (números, datas, quem)")
    fonte: str = Field(description="URL onde confirmaste")


class Radar(BaseModel):
    temas_em_alta: list[Tema] = Field(description="6 a 10 assuntos de tecnologia, IA, curiosidades e negócios em alta "
                                      "ESTA SEMANA, a nível global e nos PALOP/lusofonia")
    o_que_os_outros_publicam: list[str] = Field(description="5 a 8 padrões observados em criadores do nicho "
                                                "(formato, tipo de gancho, estilo visual, duração, tema), com o @ ou nome "
                                                "do criador onde o viste")
    experiencia_do_dia: str = Field(description="UMA coisa nova a experimentar hoje nesta conta (um formato, gancho ou "
                                    "estilo que ainda não usámos), explicada em 1–2 frases concretas")
    ideias_para_hoje: list[str] = Field(description="6 ideias ORIGINAIS de posts/Stories para esta conta, cada uma com "
                                        "tema + ângulo + formato (curiosidade, ideia de negócio, notícia, ferramenta…)")
    evitar: list[str] = Field(description="2 a 4 coisas que já estão saturadas no nicho e que convém evitar")


def _refs() -> str:
    if REFS.exists():
        r = [x.strip() for x in REFS.read_text().splitlines() if x.strip() and not x.startswith("#")]
        if r:
            return "Começa por estes perfis de referência: " + ", ".join(r) + ". Depois procura outros.\n"
    return ""


def run() -> None:
    from .state import load
    st = load()
    recentes = "\n".join(f"- {x['tema']}" for x in (st["posts"] + st.get("stories", []))[-30:])
    hoje = datetime.now(timezone.utc).strftime("%d/%m/%Y")
    prompt = (
        f"Hoje é {hoje}. És o estratega de conteúdo da conta de Instagram do Erikson Sequeira (empreendedor "
        "cabo-verdiano; fala de tecnologia, IA, curiosidades e ideias de negócio para os PALOP e Portugal).\n\n"
        "1. Pesquisa na internet o que está em alta ESTA SEMANA em tecnologia, IA, curiosidades tech e negócios "
        "(global e lusófono/africano).\n"
        "2. Vê o que os criadores deste nicho estão a publicar: perfis de tecnologia/IA/negócios em português "
        "(Portugal, Brasil, PALOP) e os maiores globais. Usa o que for público (páginas, notícias, YouTube, TikTok, "
        "agregadores, artigos sobre esses perfis). " + _refs() +
        "Regista padrões: formatos, ganchos, estilos e temas que estão a resultar.\n"
        "3. Propõe ideias ORIGINAIS para esta conta. Inspira-te em temas e formatos, mas NUNCA copies textos, "
        "imagens, vídeos ou a estrutura exata de um post de outra pessoa.\n\n"
        f"Temas já usados por esta conta (não repitas):\n{recentes or '-'}"
    )
    r = brain._parse_cli(prompt, Radar, system=False)
    DATA.write_text(json.dumps({"data": datetime.now(timezone.utc).isoformat(timespec="minutes"), **r.model_dump()},
                               ensure_ascii=False, indent=1) + "\n")
    md = (f"# Radar do nicho — {hoje}\n\n## Experiência de hoje\n{r.experiencia_do_dia}\n\n## Em alta\n"
          + "\n".join(f"- {t.tema} — {t.porque} ({t.fonte})" for t in r.temas_em_alta)
          + "\n\n## O que os outros estão a publicar\n" + "\n".join(f"- {x}" for x in r.o_que_os_outros_publicam)
          + "\n\n## Ideias para hoje\n" + "\n".join(f"- {x}" for x in r.ideias_para_hoje)
          + "\n\n## Evitar\n" + "\n".join(f"- {x}" for x in r.evitar) + "\n")
    FILE.write_text(md)
    print(md)


def for_prompt(max_horas: int = 36) -> str:
    """Bloco para os prompts de conteúdo (só se o radar for recente)."""
    if not DATA.exists():
        return ""
    try:
        d = json.loads(DATA.read_text())
        if datetime.now(timezone.utc) - datetime.fromisoformat(d["data"]) > timedelta(hours=max_horas):
            return ""
    except (ValueError, KeyError):
        return ""
    temas = "\n".join(f"- {t['tema']} — {t['porque']}" for t in d["temas_em_alta"])
    ideias = "\n".join(f"- {x}" for x in d["ideias_para_hoje"])
    return ("\n\nRADAR DE HOJE (o que está em alta e o que o nicho está a publicar). Usa como INSPIRAÇÃO: podes pegar "
            "num destes temas ou ideias se servir o formato pedido, mas o conteúdo tem de ser original — nunca copies "
            "outro criador.\nEm alta:\n" + temas + "\nIdeias:\n" + ideias
            + f"\nExperiência de hoje (aplica-a se fizer sentido): {d['experiencia_do_dia']}"
            + "\nEvitar (saturado): " + "; ".join(d["evitar"]))
