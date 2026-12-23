"""Agenda: decide o que já devia ter saído hoje (hora de Lisboa) e lança UMA tarefa de cada vez.
Corre de 15 em 15 min (agendador do GitHub + "despertador" externo). Se uma verificação falhar, a seguinte apanha o atraso."""
import json
import subprocess
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from .config import ROOT

TZ = ZoneInfo("Europe/Lisbon")
FILE = ROOT / "agenda.json"
BUSY_NAMES = {"Reel diário", "Criar post", "Stories avulsos", "Estatísticas"}

# (nome, hora Lisboa, workflow, janela máxima de atraso em horas)
SLOTS = [
    ("estatisticas", "05:05", "stats.yml", 18),
    # ("reel_manha", "08:15", "reels.yml", 4),  # desligado: só Reels com vídeos do Erikson (agendados em _extras)
    # ("carrossel", "11:45", "post.yml", 4, {"_dias": [1, 3, 5]}),  # PAUSADO 23/12: alcance muito baixo (20-60) e queda de seguidores; só conteúdo revisto/agendado em _extras  # terça, quinta, sábado
    # ("story_manha_info", "09:30", "stories.yml", 2, {"mode": "info"}),  # PAUSADO 23/12: alcance muito baixo (20-60) e queda de seguidores; só conteúdo revisto/agendado em _extras
    # ("story_almoco_info", "13:00", "stories.yml", 2, {"mode": "info"}),  # PAUSADO 23/12: alcance muito baixo (20-60) e queda de seguidores; só conteúdo revisto/agendado em _extras
    # ("story_tarde", "15:15", "stories.yml", 3, {"mode": "prox"}),  # PAUSADO 23/12: alcance muito baixo (20-60) e queda de seguidores; só conteúdo revisto/agendado em _extras
    # ("story_fim_tarde_info", "18:00", "stories.yml", 2, {"mode": "info"}),  # PAUSADO 23/12: alcance muito baixo (20-60) e queda de seguidores; só conteúdo revisto/agendado em _extras
    # ("reel_noite", "19:15", "reels.yml", 3),  # desligado: idem
    # ("story_noite", "21:50", "stories.yml", 1.5, {"mode": "prox"}),  # PAUSADO 23/12: alcance muito baixo (20-60) e queda de seguidores; só conteúdo revisto/agendado em _extras
    # Heróis de África (@herois_africanos): o vídeo fica pronto na véspera (20:00), é revisto por um Claude agendado
    # (11:30 e 15:30) e publicado às 18:00. "criar" não faz nada se já houver um episódio pendente.
    ("herois", "17:30", "herois.yml", 4, {"acao": "publicar"}),  # prepara às 17:30, publica às 18:00 em ponto
    ("herois_criar", "20:00", "herois.yml", 3.5, {"acao": "criar"}),  # episódio de amanhã
    ("herois_madrugada", "01:30", "herois.yml", 5, {"acao": "criar"}),  # quota de imagens renovada à meia-noite UTC
    ("herois_manha", "09:00", "herois.yml", 3, {"acao": "criar"}),  # quota da voz renovada às 08:00 UTC
    ("herois_refazer", "12:00", "herois.yml", 5, {"acao": "criar"}),  # mais uma tentativa (a reserva cheia não gasta nada)
    ("herois_story_almoco", "12:30", "herois-stories.yml", 3, {"acao": "publicar"}),  # "Sabias que…?" (curiosidade)
    ("herois_story_noite", "21:00", "herois-stories.yml", 2.5, {"acao": "publicar"}),
    ("herois_semanal", "10:00", "herois.yml", 8, {"acao": "semanal", "_dias": [6]}),  # domingo: compilação longa no YouTube
    ("herois_relatorio", "09:00", "herois.yml", 10, {"acao": "relatorio", "_dias": [0]}),  # segunda: relatório semanal
]


def _busy() -> bool:
    """Há alguma tarefa de conteúdo a correr ou em fila? (o grupo de concorrência só guarda 1 em espera)"""
    out = subprocess.run(["gh", "run", "list", "--limit", "20", "--json", "workflowName,status"],
                         capture_output=True, text=True, check=True).stdout
    return any(r["status"] in ("queued", "in_progress", "waiting", "pending", "requested")
               and r["workflowName"] in BUSY_NAMES for r in json.loads(out))


def tick() -> None:
    now = datetime.now(TZ)
    today = now.strftime("%Y-%m-%d")
    data = json.loads(FILE.read_text()) if FILE.exists() else {}
    done = data.setdefault(today, [])
    for k in [k for k in data if not k.startswith("_") and k < (now - timedelta(days=7)).strftime("%Y-%m-%d")]:
        data.pop(k)
    # publicações marcadas à mão: {"nome", "quando": "AAAA-MM-DDTHH:MM" (Lisboa), "wf", "inputs", "substitui"}
    extras = [e for e in data.get("_extras", []) if e["quando"][:10] == today]
    replaced = {e.get("substitui") for e in extras if e.get("substitui")}
    due = []
    for e in extras:
        at = datetime.fromisoformat(e["quando"]).replace(tzinfo=TZ)
        if e["nome"] in done or now < at:
            continue
        if now - at > timedelta(hours=6):
            print(f"[agenda] {e['nome']} passou da janela — saltado")
            done.append(e["nome"])
            continue
        due.append((e["nome"], e["quando"][11:], e["wf"], e.get("inputs", {})))
    for name, hhmm, wf, max_late, *rest in SLOTS:
        inputs = dict(rest[0]) if rest else {}
        dias = inputs.pop("_dias", None)
        if dias is not None and now.weekday() not in dias:
            continue
        if name in replaced:
            continue
        h, m = map(int, hhmm.split(":"))
        at = now.replace(hour=h, minute=m, second=0, microsecond=0)
        if name in done or now < at:
            continue
        if now - at > timedelta(hours=max_late):
            print(f"[agenda] {name} ({hhmm}) passou da janela — saltado")
            done.append(name)
            continue
        due.append((name, hhmm, wf, inputs))
    if due:
        if _busy():
            print(f"[agenda] pendentes {[d[0] for d in due]}, mas há uma tarefa a correr — fica para a próxima verificação")
        else:
            name, hhmm, wf, inputs = due[0]
            cmd = ["gh", "workflow", "run", wf]
            for k, v in inputs.items():
                cmd += ["-f", f"{k}={v}"]
            subprocess.run(cmd, check=True)
            done.append(name)
            print(f"[agenda] lançado {name} ({hhmm} Lisboa) → {wf}")
    else:
        print(f"[agenda] {now:%H:%M} Lisboa — nada pendente (feito hoje: {done})")
    FILE.write_text(json.dumps(data, indent=1) + "\n")


if __name__ == "__main__":
    tick()
