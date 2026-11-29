"""Imagens geradas por IA (Cloudflare Workers AI, FLUX) para ilustrar exemplos nos Reels."""
import base64
import io
import os
from pathlib import Path

import requests
from PIL import Image

MODEL = os.environ.get("CF_IMAGE_MODEL", "@cf/black-forest-labs/flux-2-klein-4b")
STYLE = (" Photorealistic editorial photograph, natural light, shallow depth of field, modern and clean. "
         "When people appear, they are Black African or Afro-Portuguese professionals. "
         "Unbranded devices, no logos, no text, no watermarks.")


def generate(subject: str, context: str, out: Path, w: int = 1024, h: int = 1024) -> Path | None:
    acct, tok = os.environ.get("CLOUDFLARE_ACCOUNT_ID"), os.environ.get("CLOUDFLARE_API_TOKEN")
    if not (acct and tok):
        return None
    # a fala NÃO entra no pedido (o modelo escreve-a na imagem); só o assunto em inglês
    prompt = f"{subject}.{STYLE} Absolutely no written words, letters or screens with text."
    for _ in range(2):
        r = requests.post(f"https://api.cloudflare.com/client/v4/accounts/{acct}/ai/run/{MODEL}",
                          headers={"Authorization": f"Bearer {tok}"}, timeout=180,
                          files={k: (None, str(v)) for k, v in {"prompt": prompt, "width": w, "height": h}.items()})
        try:
            b64 = (r.json().get("result") or {}).get("image")
        except Exception:  # noqa: BLE001
            b64 = None
        if b64:
            Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGB").save(out, quality=90)
            return out
        print(f"[ai-img] falhou: {r.status_code} {r.text[:160]}")
    return None
