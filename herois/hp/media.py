"""Ilustrações (Cloudflare FLUX → Gemini), narração (Gemini TTS, voz Orus com sotaque cabo-verdiano),
alinhamento palavra a palavra (faster-whisper), música e render do Reel (Remotion)."""
import base64
import difflib
import io
import json
import os
import random
import re
import shutil
import subprocess
import time
import unicodedata
from pathlib import Path

import requests
from PIL import Image

HERE = Path(__file__).resolve().parents[1]          # herois/
STUDIO = HERE / "studio"
FPS = 30

ESTILO = ("Style: modern 2D animated cartoon series illustration (NOT photorealistic, NOT 3D render, NOT a photo), bold clean ink outlines, flat cel shading with soft gradients, "
          "vibrant warm palette of ochre, terracotta, indigo and gold, cinematic composition, vertical 9:16, "
          "keep the lower third and top of the frame simpler (room for captions). "
          "Everyone modestly and fully clothed. No text, no letters, no flags, no watermark, no logo, no religious symbols (no crosses, no crescents, no stars) on any building, dome or tower.")


def run(cmd, **kw):
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def dur(p) -> float:
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(p)]))


# ---------------------------------------------------------------- ilustrações
def _fit(raw: bytes, out: Path) -> None:
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    sc = max(1080 / im.width, 1920 / im.height)
    im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
    l, t = (im.width - 1080) // 2, (im.height - 1920) // 2
    im.crop((l, t, l + 1080, t + 1920)).save(out, "JPEG", quality=92)


def _cloudflare(prompt: str, out: Path) -> bool:
    acct, tok = os.environ.get("CLOUDFLARE_ACCOUNT_ID"), os.environ.get("CLOUDFLARE_API_TOKEN")
    if not (acct and tok):
        return False
    url = f"https://api.cloudflare.com/client/v4/accounts/{acct}/ai/run/@cf/black-forest-labs/flux-2-klein-4b"
    for i in range(3):
        try:
            r = requests.post(url, headers={"Authorization": f"Bearer {tok}"}, timeout=180,
                              files={k: (None, str(v)) for k, v in {"prompt": prompt[:2000], "width": 768, "height": 1344,
                                                                     "seed": random.randint(1, 10**9)}.items()})
            b64 = (r.json().get("result") or {}).get("image")
            if b64:
                _fit(base64.b64decode(b64), out)
                return True
            print(f"[img] Cloudflare {r.status_code}: {r.text[:200]}")
        except Exception as e:  # noqa: BLE001
            print(f"[img] Cloudflare falhou: {e}")
        time.sleep(5 * (i + 1))
    return False


def _gemini_img(prompt: str, out: Path) -> bool:
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        return False
    for model in ("gemini-2.5-flash-image", "gemini-3.1-flash-image-preview"):
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                              headers={"x-goog-api-key": key}, timeout=240,
                              json={"contents": [{"parts": [{"text": prompt}]}],
                                    "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "9:16"}}})
            r.raise_for_status()
            for p in r.json()["candidates"][0]["content"]["parts"]:
                d = p.get("inlineData") or p.get("inline_data")
                if d:
                    _fit(base64.b64decode(d["data"]), out)
                    return True
        except Exception as e:  # noqa: BLE001
            print(f"[img] Gemini {model} falhou: {str(e)[:160]}")
    return False


ISLAMICO = re.compile(r"mosque|minaret|islam|muslim|cairo|mecca|medina|timbuktu|djenn|djinguereber|sankore|hajj|pilgrimage|"
                      r"kilwa|zanzibar|swahili|sultan|caliph|mamluk", re.I)


def prompt_final(prompt: str, personagem: str) -> str:
    extra = ""
    if ISLAMICO.search(prompt):  # o gerador tende a pôr cruzes em cúpulas (Mansa Musa foi rejeitado 2x por isso)
        extra = (" All domes and minarets are Islamic, topped with golden crescent finials; absolutely no crosses, "
                 "no churches, no Christian symbols anywhere.")
    return prompt.replace("HERO", f"the hero ({personagem})") + "." + extra + " " + ESTILO


def ilustrar(prompt: str, personagem: str, out: Path) -> None:
    full = prompt_final(prompt, personagem)
    if not (_cloudflare(full, out) or _gemini_img(full, out)):
        raise RuntimeError(f"não consegui gerar {out.name}")
    print(f"[img] {out.name} ok")


# ---------------------------------------------------------------- voz
# VOZ FIXA da série — escolhida pelo Erikson: amostras-voz/10-Orus-CV-A.mp3. NÃO MUDAR voz, modelo nem etiqueta:
# foi gerada com gemini-3.1-flash-tts-preview + esta etiqueta exata. Outro modelo (2.5) soa a outra pessoa.
VOZ = "Orus"
MODELO_VOZ = "gemini-3.1-flash-tts-preview"
TOM = ("[deep, grave and solemn voice of a historical documentary narrator telling an epic legend, measured pace, "
       "dramatic pauses, warm Cape Verdean accent from Praia with Kriolu rhythm; pronounce like African and European "
       "Portuguese, NEVER Brazilian: 'te' and 'de' never become 'tchi' or 'dji', final 's' sounds like 'sh', unstressed "
       "vowels are closed and short, final 'e' almost silent] ")
RITMO_MAX = 1.6  # palavras por segundo; acima disto abranda com atempo (mantém o timbre)
# volume da voz sempre igual: o fim das frases e as pausas dramáticas não ficam mais baixos do que o resto
NIVELAR_VOZ = "speechnorm=e=8:r=0.00005:l=1,dynaudnorm=f=150:g=9:p=0.9:m=8"


def _tts(texto: str) -> tuple[bytes, str] | None:
    """Um pedido ao Gemini TTS com a voz fixa. Devolve (pcm, rate) ou None se o modelo recusar o conteúdo."""
    key = os.environ["GEMINI_API_KEY"]
    last = ""
    for attempt in range(4):
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{MODELO_VOZ}:generateContent",
                          headers={"x-goog-api-key": key}, timeout=600,
                          json={"contents": [{"parts": [{"text": TOM + texto}]}],
                                "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {
                                    "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOZ}}}}})
        if r.status_code == 200:
            cand = (r.json().get("candidates") or [{}])[0]
            if "content" in cand:
                p = cand["content"]["parts"][0]["inlineData"]
                rate = (re.search(r"rate=(\d+)", p.get("mimeType", "")) or [0, "24000"])[1]
                return base64.b64decode(p["data"]), rate
            print(f"[voz] recusado ({cand.get('finishReason')}) — {len(texto.split())} palavras")
            return None
        last = f"{r.status_code} {r.text[:200]}"
        print(f"[voz] {last}")
        if r.status_code in (400, 404) or (r.status_code == 429 and "day" in r.text.lower()):
            break
        time.sleep(20 * (attempt + 1))
    raise RuntimeError(f"Gemini TTS ({MODELO_VOZ}) falhou: {last}")


def narrar(textos: list[str], out_wav: Path) -> list[str]:
    """Narração SEMPRE com a voz fixa (Orus, 3.1, etiqueta A). Poupa a quota (poucos pedidos por dia):
    1) guião inteiro; 2) se recusado por conteúdo, o Claude suaviza as frases violentas e tenta de novo;
    3) ainda recusado → suaviza mais (sem palavras sobre a morte); 4) → 2 metades. Nunca troca de modelo/voz. Devolve os textos usados (para legendas/alinhamento)."""
    from . import brain
    tentativas = [("inteiro", 1), ("suavizado", 1), ("muito suavizado", 1), ("muito suavizado em 2 partes", 2)]
    partes_wav: list[Path] = []
    for nome, n in tentativas:
        if nome in ("suavizado", "muito suavizado"):
            textos = brain.suavizar(textos, forte=nome == "muito suavizado")
        k = -(-len(textos) // n)
        grupos = ["\n\n".join(textos[i:i + k]) for i in range(0, len(textos), k)]
        partes_wav = []
        for gi, g in enumerate(grupos):
            res = _tts(g)
            if res is None:
                break
            pcm, rate = res
            w = out_wav.with_name(f"parte{gi}.wav")
            out_wav.with_suffix(".pcm").write_bytes(pcm)
            run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", rate, "-ac", "1", "-i", out_wav.with_suffix(".pcm"),
                 "-ar", "48000", "-af", "apad=pad_dur=0.7", w])
            out_wav.with_suffix(".pcm").unlink()
            partes_wav.append(w)
        if len(partes_wav) == len(grupos):
            print(f"[voz] {MODELO_VOZ} ok ({nome})")
            break
    else:
        raise RuntimeError("o modelo da voz recusou o guião mesmo suavizado")
    lista = out_wav.with_name("partes.txt")
    lista.write_text("".join(f"file '{w.name}'\n" for w in partes_wav))
    junto = out_wav.with_name("junto.wav")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", junto])
    palavras = len(" ".join(textos).split())
    ritmo = palavras / dur(junto)
    if ritmo > RITMO_MAX:
        f = max(RITMO_MAX / ritmo, 0.8)
        print(f"[voz] {ritmo:.2f} palavras/s — a abrandar x{f:.2f}")
        filtro = f"atempo={f:.3f},{NIVELAR_VOZ}"
    else:
        filtro = NIVELAR_VOZ
    run(["ffmpeg", "-v", "error", "-y", "-i", junto, "-af", filtro, "-ar", "48000", out_wav])
    for x in partes_wav + [lista, junto]:
        x.unlink(missing_ok=True)
    print(f"[voz] final {dur(out_wav):.1f} s ({palavras / dur(out_wav):.2f} palavras/s)")
    return textos


def _norm(w: str) -> str:
    w = unicodedata.normalize("NFKD", w.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in w if not unicodedata.combining(c)))


def alinhar(wav: Path, textos: list[str], pasta: Path) -> list[list[dict]]:
    """Transcreve, alinha com o guião, corta voz_NN.mp3 por cena e devolve tempos por palavra (relativos a cada cena)."""
    import numpy as np
    from faster_whisper import WhisperModel
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         check=True, capture_output=True).stdout
    model = WhisperModel(os.environ.get("WHISPER_MODEL", "medium"), device="cpu", compute_type="int8")
    segs, _ = model.transcribe(np.frombuffer(pcm, np.float32), language="pt", word_timestamps=True)
    hw = [{"w": w.word.strip(), "s": w.start, "e": w.end} for s in segs for w in s.words]
    sw = [(i, w) for i, t in enumerate(textos) for w in t.split()]
    sm = difflib.SequenceMatcher(None, [_norm(w) for _, w in sw], [_norm(w["w"]) for w in hw], autojunk=False)
    tim = [None] * len(sw)
    for b in sm.get_matching_blocks():
        for k in range(b.size):
            tim[b.a + k] = (hw[b.b + k]["s"], hw[b.b + k]["e"])
    ok = sum(t is not None for t in tim) / max(len(sw), 1)
    print(f"[alinhar] {ok:.0%} das palavras alinhadas")
    if ok < 0.75:
        raise RuntimeError(f"a narração não corresponde ao guião ({ok:.0%} alinhado)")
    for i in range(len(tim)):
        if tim[i] is None:
            prev = next((tim[j][1] for j in range(i - 1, -1, -1) if tim[j]), 0.0)
            nxt = next((tim[j][0] for j in range(i + 1, len(tim)) if tim[j]), prev + 0.4)
            tim[i] = (prev, max(prev + 0.05, min(nxt, prev + 0.4)))
    total, n = dur(wav), len(textos)
    first = [next(k for k, (i, _) in enumerate(sw) if i == c) for c in range(n)]
    last = [max(k for k, (i, _) in enumerate(sw) if i == c) for c in range(n)]
    cuts = [0.0] + [(tim[last[c]][1] + tim[first[c + 1]][0]) / 2 for c in range(n - 1)] + [total]
    out = []
    for c in range(n):
        a0, a1 = cuts[c], cuts[c + 1]
        if c == n - 1:  # a narração acaba em "… de África." — corta o que vier depois
            a1 = min(a1, tim[last[c]][1] + 0.35)
        a1 = max(a1, min(a0 + 1.5, total))  # alinhamento torto no fim nunca dá um corte negativo
        run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-ss", f"{a0:.3f}", "-to", f"{a1:.3f}",
             "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "48000", "-b:a", "192k", pasta / f"voz_{c:02d}.mp3"])
        words = []
        for k, (i, w) in enumerate(sw):
            if i != c:
                continue
            words.append({"w": w, "s": round(tim[k][0] - a0, 3), "e": round(tim[k][1] - a0, 3)})
        out.append(words)
    return out


# ---------------------------------------------------------------- render
def render(pasta: Path, ep: dict, tempos: list[list[dict]], out_mp4: Path) -> None:
    pub = STUDIO / "public" / "ep"
    shutil.rmtree(pub, ignore_errors=True)
    pub.mkdir(parents=True)
    musicas = sorted((HERE / "assets" / "music").glob("*.mp3"))
    mus = random.choice(musicas)
    run(["ffmpeg", "-v", "error", "-y", "-i", mus, "-t", "120", "-af", "acompressor=threshold=-26dB:ratio=4:attack=50:release=400,loudnorm=I=-22:TP=-3:LRA=5,afade=t=in:d=1.5",
         "-b:a", "192k", pub / "musica.mp3"])
    shutil.copy(HERE / "assets" / "cta-seguir.mp3", pub / "cta.mp3")
    cenas, t = [], 0
    n = len(ep["cenas"])
    for i, c in enumerate(ep["cenas"]):
        img = f"c{i + 1:02d}.jpg"
        shutil.copy(pasta / "cenas" / img, pub / img)
        voz = f"voz_{i:02d}.mp3"
        shutil.copy(pasta / voz, pub / voz)
        delay = 8 if i else 4
        tail = 4 if i < n - 1 else 300
        d = delay + round(dur(pub / voz) * FPS) + tail
        cenas.append({"img": f"ep/{img}", "ano": c.get("ano"), "from": t, "dur": d, "voz": f"ep/{voz}",
                      "vozDelay": delay, "words": tempos[i]})
        t += d
    props = {"heroi": ep["heroi"], "datas": ep["datas"], "paises": ep["paises"], "episodio": ep["numero"],
             "serie": "Heróis de África", "conta": "@herois_africanos", "proximo": ep.get("proximo", ""),
             "abertura": (ep.get("titulo_ecra") or "").upper(),
             "cta": "ep/cta.mp3", "musica": "ep/musica.mp3", "cenas": cenas}
    (STUDIO / "public" / "props.json").write_text(json.dumps(props, ensure_ascii=False))
    raw = pasta / "raw.mp4"
    run(["npx", "remotion", "render", "src/index.ts", "Heroi", raw, "--props=public/props.json", "--concurrency=2"],
        cwd=STUDIO)
    # áudio no padrão do Instagram e ficheiro leve (servido pelo GitHub, limite 100 MB)
    run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-c:v", "libx264", "-preset", "medium", "-crf", "21",
         "-maxrate", "6M", "-bufsize", "12M", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
         "-ar", "48000", "-b:a", "192k", "-movflags", "+faststart", out_mp4])
    raw.unlink()
    print(f"[render] {out_mp4} ({dur(out_mp4):.1f} s, {out_mp4.stat().st_size / 1e6:.1f} MB)")


def _ts(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def legendas(reel: Path, textos: list[str], srt: Path, max_palavras: int = 7) -> None:
    """Legendas (SRT) do vídeo final: tempos do Whisper sobre o próprio reel, texto exato do guião."""
    import numpy as np
    from faster_whisper import WhisperModel
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(reel), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         check=True, capture_output=True).stdout
    model = WhisperModel(os.environ.get("WHISPER_MODEL", "medium"), device="cpu", compute_type="int8")
    segs, _ = model.transcribe(np.frombuffer(pcm, np.float32), language="pt", word_timestamps=True)
    hw = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
    sw = [(i, w) for i, t in enumerate(textos) for w in t.split()]
    sm = difflib.SequenceMatcher(None, [_norm(w) for _, w in sw], [_norm(w[0]) for w in hw], autojunk=False)
    tim = [None] * len(sw)
    for b in sm.get_matching_blocks():
        for k in range(b.size):
            tim[b.a + k] = hw[b.b + k][1:]
    ok = sum(t is not None for t in tim) / max(len(sw), 1)
    if ok < 0.7:
        raise RuntimeError(f"legendas: só {ok:.0%} alinhado")
    for i in range(len(tim)):  # palavras não reconhecidas: entre as vizinhas
        if tim[i] is None:
            prev = next((tim[j][1] for j in range(i - 1, -1, -1) if tim[j]), 0.0)
            tim[i] = (prev, prev + 0.3)
    linhas, atual = [], []
    for k, (cena, w) in enumerate(sw):
        atual.append(k)
        fim_frase = w.endswith((".", "!", "?", "…", ":"))
        muda_cena = k + 1 < len(sw) and sw[k + 1][0] != cena
        if len(atual) >= max_palavras or fim_frase or muda_cena or k == len(sw) - 1:
            linhas.append(atual); atual = []
    out = []
    for n, ks in enumerate(linhas, 1):
        a, b = tim[ks[0]][0], tim[ks[-1]][1]
        if n < len(linhas):
            b = min(max(b, a + 0.8), tim[linhas[n][0]][0])
        out.append(f"{n}\n{_ts(a)} --> {_ts(b)}\n{' '.join(sw[k][1] for k in ks)}\n")
    srt.write_text("\n".join(out), encoding="utf-8")
    print(f"[legendas] {len(linhas)} linhas, {ok:.0%} alinhado")
