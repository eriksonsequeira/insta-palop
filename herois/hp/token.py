"""Lembrete do token do Instagram (dura ~60 dias): 50 dias depois de gerado — ou logo que deixe de funcionar — abre UM
aviso no GitHub (o dono do repositório recebe-o por e-mail) com os passos para o renovar. Fechar o aviso regista a renovação."""
import json
import os
import subprocess
from datetime import datetime, timezone

import requests

TITULO = "🔑 Heróis de África: renovar o token do Instagram"
PASSOS = """@eriksonsequeira — o token que publica na @herois_africanos {estado}. Sem ele, os episódios continuam a ser criados, mas **não são publicados**.

**Como renovar (2 minutos):**
1. Abre https://developers.facebook.com/apps/1462131022785411/use_cases/customize/?use_case_enum=INSTAGRAM_BUSINESS&selected_tab=Unified-Login-API-Setup&product_route=instagram-business&business_id=928822830786760
2. Na secção **2. Generate access tokens**, linha **herois_africanos**, clica em **Generate token** e copia-o.
3. Abre https://github.com/eriksonsequeira/insta-palop/settings/secrets/actions/HEROIS_IG_TOKEN, cola o token em **Value** e clica em **Update secret**.
4. **Fecha este aviso** — o sistema regista a data de hoje como a da renovação e volta a avisar daqui a 50 dias. (Não coles o token em mais lado nenhum.)
"""


def _issues(estado: str) -> list[dict]:
    out = subprocess.run(["gh", "issue", "list", "--state", estado, "--search", "renovar o token in:title",
                          "--json", "title,closedAt", "--limit", "20"], capture_output=True, text=True).stdout
    return [i for i in json.loads(out or "[]") if i["title"] == TITULO]


def main() -> None:
    from pathlib import Path
    f = Path(__file__).resolve().parents[1] / "token.json"
    cfg = json.loads(f.read_text())
    renovado = datetime.fromisoformat(cfg["renovado"]).replace(tzinfo=timezone.utc)
    # fechar o aviso = "já renovei": a data do fecho passa a ser a da renovação
    fechos = [datetime.fromisoformat(i["closedAt"].replace("Z", "+00:00")) for i in _issues("closed") if i.get("closedAt")]
    if fechos and max(fechos) > renovado:
        renovado = max(fechos)
        cfg["renovado"] = renovado.strftime("%Y-%m-%d")
        f.write_text(json.dumps(cfg) + "\n")
        print(f"[token] renovação registada a {cfg['renovado']}")
    # o token ainda funciona?
    t = os.environ.get("IG_ACCESS_TOKEN", "").strip()
    user = os.environ.get("HEROIS_IG_USER_ID", "")
    estado = None
    try:
        d = requests.get(f"https://graph.facebook.com/v23.0/{user}/content_publishing_limit",
                         params={"access_token": t}, timeout=60).json()
        if "error" in d and d["error"].get("code") in (190, 102, 10, 200):
            estado = "**já não é válido** (" + str(d["error"].get("message", ""))[:120] + ")"
    except Exception as e:  # noqa: BLE001
        print(f"[token] não consegui testar: {e}")
    dias = (datetime.now(timezone.utc) - renovado).days
    falta = cfg["dura_dias"] - dias
    print(f"[token] renovado há {dias} dias (expira em ~{falta} dias)")
    if not estado and dias >= cfg["avisar_aos"]:
        estado = f"**deve expirar dentro de ~{max(falta, 0)} dias** (foi gerado a {renovado:%d/%m/%Y}; dura cerca de 60 dias)"
    if not estado:
        return
    if _issues("open"):
        print("[token] aviso já aberto")
        return
    subprocess.run(["gh", "label", "create", "herois", "--color", "E8A33D"], capture_output=True)
    subprocess.run(["gh", "issue", "create", "--label", "herois", "--title", TITULO,
                    "--body", PASSOS.format(estado=estado)], check=True)
    print("[token] aviso aberto no GitHub")


if __name__ == "__main__":
    main()
