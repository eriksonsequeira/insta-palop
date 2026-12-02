"""Formato "Tech em vídeo": Reel a partir de um vídeo OFICIAL de uma empresa de tecnologia.

Passos: procurar nos canais oficiais → escolher (Claude) → descarregar → transcrever → narração PT
(legendas + voz Gemini dos Reels) → montar (Remotion, composição Repost) com música própria → capa → legenda.
Sempre com a fonte visível ("Fonte: <empresa> · vídeo oficial") e na legenda do post.
"""
import json
import random
import shutil
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

from pydantic import BaseModel, Field

from . import brain
from .config import IG_HANDLE, MEDIA, ROOT

STUDIO = ROOT / "reel-studio"
USED = ROOT / "reposts.json"
CHANNELS = ["tesla", "nvidia", "Apple", "Google", "OpenAI", "SpaceX", "BostonDynamics", "figureai", "Xiaomi", "Samsung",
            "Microsoft", "GoogleDeepMind", "anthropic-ai", "UnitreeRobotics", "Meta", "amazon"]
MIN_S, MAX_S, MAX_DAYS = 25, 200, 14


def _ytdlp(*args: str) -> str:
    return subprocess.run(["yt-dlp", "--no-warnings", *args], capture_output=True, text=True, timeout=600).stdout


def candidates() -> list[dict]:
    """Vídeos recentes (≤ 14 dias, 25–200 s) dos canais oficiais, ainda não usados."""
    used = set(json.loads(USED.read_text())) if USED.exists() else set()
    out = []
    for h in CHANNELS:
        lines = _ytdlp("--skip-download", "--flat-playlist", "--playlist-end", "6",
                       "--print", "%(id)s\t%(duration)s\t%(playlist_channel)s\t%(title)s", f"https://www.youtube.com/@{h}/videos")
        for ln in lines.splitlines():
            try:
                vid, dur, ch, title = ln.split("\t", 3)
                dur = float(dur)
            except ValueError:
                continue
            if vid in used or not (MIN_S <= dur <= MAX_S):
                continue
            out.append({"id": vid, "dur": dur, "canal": ch, "titulo": title})
    # data de publicação (só para os que passaram o filtro de duração)
    limit = (datetime.now(timezone.utc) - timedelta(days=MAX_DAYS)).strftime("%Y%m%d")
    fresh = []
    for c in out:
        meta = _ytdlp("--skip-download", "--print", "%(upload_date)s\t%(channel_is_verified)s\t%(description).400s",
                      f"https://www.youtube.com/watch?v={c['id']}").split("\t", 2)
        if len(meta) == 3 and meta[0] >= limit:
            c.update(data=meta[0], verificado=meta[1], descricao=meta[2])
            fresh.append(c)
    print(f"[tech] {len(fresh)} candidatos recentes em {len(CHANNELS)} canais oficiais")
    return fresh


class Escolha(BaseModel):
    id: str
    motivo: str = Field(description="porque interessa ao público (1 frase)")


class Linha(BaseModel):
    s: float = Field(description="segundo em que a frase começa no vídeo")
    e: float = Field(description="segundo em que acaba")
    t: str = Field(description="frase em português de Portugal, curta (máx. 70 caracteres)")


class Pacote(BaseModel):
    titulo: str = Field(description="título por cima do vídeo, 70–110 caracteres, factual e com gancho, pode ter 1–2 emojis no fim")
    linhas: list[Linha] = Field(description="narração PT: tradução fiel da fala; se o vídeo não tem fala, 4–7 frases de contexto factuais")
    legenda: str = Field(description="legenda do post (PT-PT): 1.ª linha com palavra-chave + gancho; contexto factual; pergunta final; "
                         "termina com '🎬 Vídeo: <empresa> (canal oficial). Narração em português: @erikson_sequeira'. Sem hashtags.")
    hashtags: list[str] = Field(description="5 hashtags específicas e pesquisáveis, sem #")


def choose(cands: list[dict]) -> dict:
    lst = "\n".join(f"- id={c['id']} | {c['canal']} | {int(c['dur'])}s | {c['data']} | {c['titulo']} | {c['descricao'][:200]}" for c in cands)
    e = brain._parse_cli(
        "Escolhe UM vídeo oficial para um Reel do Erikson (tecnologia, IA, robótica, negócios; público PALOP + Portugal, "
        "não técnico). Prefere vídeos visuais e impressionantes (robôs, foguetões, produtos novos, IA a fazer algo), "
        "com uma história clara. Evita eventos longos, entrevistas, conteúdo para programadores e anúncios de compras.\n\n" + lst,
        Escolha, tools="WebSearch")
    c = next((c for c in cands if c["id"] == e.id), cands[0])
    print(f"[tech] escolhido: {c['canal']} — {c['titulo']} ({e.motivo})")
    return c


def download(c: dict, d: Path) -> Path:
    out = d / "fonte.mp4"
    subprocess.run(["yt-dlp", "--no-warnings", "-f", "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b", "--merge-output-format", "mp4",
                    "-o", str(out), f"https://www.youtube.com/watch?v={c['id']}"], check=True, timeout=900)
    return out


def transcribe(video: Path) -> list[dict]:
    import numpy as np
    from faster_whisper import WhisperModel
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0
    segs, _ = WhisperModel("medium", device="cpu", compute_type="int8").transcribe(audio, vad_filter=True)
    return [{"s": round(s.start, 2), "e": round(s.end, 2), "t": s.text.strip()} for s in segs]


def package(c: dict, fala: list[dict], dur: float) -> Pacote:
    falas = "\n".join(f"[{x['s']:.1f}-{x['e']:.1f}] {x['t']}" for x in fala) or "(sem fala — só música/imagens)"
    return brain._parse_cli(
        f"Vídeo oficial de {c['canal']}: \"{c['titulo']}\" ({dur:.0f} s, publicado {c['data']}).\nDescrição: {c['descricao']}\n\n"
        f"Fala original com tempos:\n{falas}\n\n"
        "Prepara o Reel em português de Portugal para o Erikson. Se há fala, traduz fielmente em frases curtas, mantendo os tempos "
        "(cada frase tem de caber no seu intervalo quando lida em voz alta: ~14 caracteres por segundo). Se não há fala, escreve "
        "4–7 frases de contexto factual (confirma na internet o que é o produto/novidade) espalhadas pelo vídeo, com espaço entre elas. "
        "Nada inventado.", Pacote, tools="WebSearch,WebFetch")


def voice(linhas: list[Linha], dur: float, d: Path) -> Path:
    """Voz Gemini (a dos Reels) por frase, colocada no seu tempo; acelera um pouco se não couber."""
    import os
    raws = []
    if os.environ.get("GEMINI_API_KEY"):
        from . import reel
        reel.GEMINI_STYLE = ""  # o modelo novo lê a instrução em voz alta
        for i, l in enumerate(linhas):
            raws.append(d / f"v{i:02d}_raw.wav")
            reel._gemini_tts(l.t, raws[-1])
    else:
        raws = _remote_tts([l.t for l in linhas], d)
    parts, ins, filt = [], [], []
    for i, l in enumerate(linhas):
        raw, cut = raws[i], d / f"v{i:02d}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af",
                        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                        str(cut)], check=True)
        n = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(cut)],
                                 capture_output=True, text=True).stdout)
        nxt = linhas[i + 1].s if i + 1 < len(linhas) else dur
        slot = max(0.8, nxt - l.s - 0.15)
        tempo = min(1.3, max(1.0, n / slot))
        parts.append((cut, l.s, tempo))
    for i, (f, s, tempo) in enumerate(parts):
        ins += ["-i", str(f)]
        ms = int(s * 1000)
        filt.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atempo={tempo:.3f},adelay={ms}|{ms}[a{i}]")
    filt.append("".join(f"[a{i}]" for i in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,apad,atrim=0:{dur:.2f}[v]")
    out = d / "voz.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(filt), "-map", "[v]", str(out)], check=True)
    return out


def _remote_tts(texts: list[str], d: Path) -> list[Path]:
    """Sem chave Gemini local: gera a voz no GitHub (workflow dub.yml) e traz os ficheiros."""
    import time
    start = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    subprocess.run(["gh", "workflow", "run", "dub.yml", "-f", "json=" + json.dumps([{"t": t} for t in texts], ensure_ascii=False)],
                   check=True, cwd=ROOT)
    rid = ""
    for _ in range(30):
        time.sleep(5)
        runs = json.loads(subprocess.run(["gh", "run", "list", "--workflow", "dub.yml", "--limit", "1", "--json", "databaseId,createdAt"],
                                         capture_output=True, text=True, cwd=ROOT).stdout or "[]")
        if runs and runs[0]["createdAt"][:19] >= start:
            rid = str(runs[0]["databaseId"])
            break
    if not rid:
        raise RuntimeError("dub.yml não arrancou")
    subprocess.run(["gh", "run", "watch", rid, "--exit-status", "--interval", "10"], check=True, cwd=ROOT, capture_output=True)
    out = d / "dub"
    shutil.rmtree(out, ignore_errors=True)
    subprocess.run(["gh", "run", "download", rid, "-n", "dub", "-D", str(out)], check=True, cwd=ROOT)
    print(f"[tech] voz gerada no GitHub ({len(texts)} frases)")
    return [out / f"{i:02d}.wav" for i in range(len(texts))]


def music(d: Path) -> Path:
    tracks = sorted((ROOT / "assets" / "music").glob("*.mp3"))
    fam = random.choice(sorted({t.stem.rsplit("-", 1)[0] for t in tracks}))
    pair = [t for t in tracks if t.stem.startswith(fam)][:2]
    out = d / "musica.mp3"
    if len(pair) == 2:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(pair[0]), "-i", str(pair[1]), "-filter_complex",
                        "acrossfade=d=3:c1=tri:c2=tri", str(out)], check=True)
    else:
        shutil.copy(pair[0], out)
    print(f"[tech] música: {fam}")
    return out


def build(c: dict, p: Pacote, src: Path, dur: float, d: Path) -> None:
    from .render import _avatar_uri
    pub = STUDIO / "public" / "story_assets"
    pub.mkdir(parents=True, exist_ok=True)
    _avatar_uri()
    shutil.copy(ROOT / "assets" / "perfil.jpg", pub / "perfil_repost.jpg")
    shutil.copy(src, pub / "repost.mp4")
    shutil.copy(music(d), pub / "repost_musica.mp3")
    props = {"video": "story_assets/repost.mp4", "avatar": "story_assets/perfil_repost.jpg", "nome": "Erikson Sequeira",
             "handle": IG_HANDLE.lstrip("@"), "titulo": p.titulo, "fonte": f"{c['canal']} · vídeo oficial",
             "legendas": [l.model_dump() for l in p.linhas], "musica": "story_assets/repost_musica.mp3", "dur": dur}
    pf = d / "props.json"
    pf.write_text(json.dumps(props, ensure_ascii=False))
    base = d / "base.mp4"
    subprocess.run(["npx", "remotion", "render", "src/index.ts", "Repost", str(base.resolve()), f"--props={pf.resolve()}",
                    "--crf=20", "--log=error"], cwd=STUDIO, check=True, timeout=1800)
    # capa: um frame do meio, sem legendas
    props_c = {**props, "legendas": []}
    pc = d / "props_capa.json"
    pc.write_text(json.dumps(props_c, ensure_ascii=False))
    subprocess.run(["npx", "remotion", "still", "src/index.ts", "Repost", str((d / "capa.jpg").resolve()), f"--props={pc.resolve()}",
                    f"--frame={int(dur * 30 * 0.4)}", "--image-format=jpeg", "--jpeg-quality=92", "--log=error"], cwd=STUDIO, check=True)
    vz = voice(p.linhas, dur, d)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(base), "-i", str(vz), "-filter_complex",
                    "[1:a]loudnorm=I=-15:TP=-2,asplit=2[vo][sc];[0:a]volume=-6dB[m];[m][sc]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=400[md];"
                    "[md][vo]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "4.5M", "-bufsize", "9M",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(d / "reel.mp4")], check=True)
    keep = d / ".build"  # para poder voltar a montar sem refazer voz/tradução (fora do git)
    keep.mkdir(exist_ok=True)
    for f in [vz, pf]:
        shutil.move(str(f), keep / Path(f).name)
    for f in [base, src, pc, *d.glob("v*.wav"), d / "musica.mp3"]:
        Path(f).unlink(missing_ok=True)
    shutil.rmtree(d / "dub", ignore_errors=True)


def create(force_id: str = "") -> str:
    if force_id:
        meta = _ytdlp("--skip-download", "--print", "%(channel)s\t%(title)s\t%(upload_date)s\t%(description).400s",
                      f"https://www.youtube.com/watch?v={force_id}").split("\t", 3)
        c = {"id": force_id, "canal": meta[0], "titulo": meta[1], "data": meta[2], "descricao": meta[3] if len(meta) > 3 else ""}
    else:
        cands = candidates()
        if not cands:
            raise SystemExit("[tech] sem vídeos oficiais novos esta semana")
        c = choose(cands)
    pid = f"tech-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{c['id']}"
    d = MEDIA / pid
    d.mkdir(parents=True, exist_ok=True)
    src = download(c, d)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)],
                               capture_output=True, text=True).stdout)
    fala = transcribe(src)
    print(f"[tech] fala: {len(fala)} segmentos")
    p = package(c, fala, dur)
    build(c, p, src, dur, d)
    (d / "reel.json").write_text(json.dumps({"legenda": p.legenda, "hashtags": p.hashtags, "fonte": c}, ensure_ascii=False, indent=1))
    used = json.loads(USED.read_text()) if USED.exists() else []
    if c["id"] not in used:
        USED.write_text(json.dumps(used + [c["id"]], indent=1))
    print(f"[tech] pronto: {pid} — {p.titulo}")
    return pid


def next_slot() -> str:
    """Próximo 07:00 de Lisboa (hoje se ainda antes das 06:30, senão amanhã)."""
    from zoneinfo import ZoneInfo
    now = datetime.now(ZoneInfo("Europe/Lisbon"))
    day = now if now.hour < 6 or (now.hour == 6 and now.minute < 30) else now + timedelta(days=1)
    a = json.loads((ROOT / "agenda.json").read_text()).get("_extras", [])
    taken = {e.get("quando", "")[:10] for e in a if e.get("wf") == "reels.yml"}
    while day.strftime("%Y-%m-%d") in taken:  # um Reel por manhã
        day += timedelta(days=1)
    return day.strftime("%Y-%m-%dT07:00")


def local() -> None:
    """No Mac (o YouTube bloqueia o GitHub): cria, grava no repositório e agenda para as 07:00 — o GitHub publica."""
    subprocess.run(["git", "pull", "-q", "--rebase", "--autostash"], cwd=ROOT, check=True)
    pid = create()
    quando = next_slot()
    ag = ROOT / "agenda.json"
    a = json.loads(ag.read_text())
    a.setdefault("_extras", []).append({"nome": f"tech_{pid}", "quando": quando, "wf": "reels.yml",
                                        "inputs": {"post_id": pid, "only_publish": "1"}})
    ag.write_text(json.dumps(a, ensure_ascii=False, indent=2))
    subprocess.run(["git", "add", f"media/{pid}", "reposts.json", "agenda.json"], cwd=ROOT, check=True)
    subprocess.run(["git", "commit", "-qm", f"Tech em vídeo {pid} agendado para {quando}"], cwd=ROOT, check=True)
    subprocess.run(["bash", "scripts/push.sh"], cwd=ROOT, check=True)
    print(f"[tech] agendado: {pid} → {quando}")


if __name__ == "__main__":
    import os
    import sys
    if "--local" in sys.argv:
        local()
        sys.exit(0)
    if "--test" in sys.argv:  # só cria, não grava nem agenda
        fid = sys.argv[sys.argv.index("--id") + 1] if "--id" in sys.argv else ""
        print(create(fid))
        sys.exit(0)
    pid = create()
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"post_id={pid}\n")
