"""Lembrete do token do Instagram: pergunta à Meta quando expira e, faltando ≤10 dias (ou se já não for válido),
abre UM aviso no GitHub (o dono do repositório recebe-o por e-mail) com os passos para o renovar."""
import json
import os
import subprocess
from datetime import datetime, timezone

import requests

AVISO_DIAS = 10
TITULO = "🔑 Heróis de África: renovar o token do Instagram"
PASSOS = """O token que publica na @herois_africanos {estado}. Sem ele, os episódios continuam a ser criados, mas **não são publicados**.

**Como renovar (2 minutos):**
1. Abre https://developers.facebook.com/apps/1462131022785411/use_cases/customize/?use_case_enum=INSTAGRAM_BUSINESS&selected_tab=Unified-Login-API-Setup&product_route=instagram-business&business_id=928822830786760
2. Na secção **2. Generate access tokens**, linha **herois_africanos**, clica em **Generate token** e copia-o.
3. Abre https://github.com/eriksonsequeira/insta-palop/settings/secrets/actions/HEROIS_IG_TOKEN, cola o token em **Value** e clica em **Update secret**.
4. Fecha este aviso. (Não coles o token em mais lado nenhum.)
"""


def main() -> None:
    t = os.environ.get("IG_ACCESS_TOKEN", "").strip()
    estado = None
    try:
        d = requests.get("https://graph.facebook.com/v23.0/debug_token",
                         params={"input_token": t, "access_token": t}, timeout=60).json().get("data", {})
        if not d.get("is_valid"):
            estado = "**já não é válido**"
        else:
            exp = d.get("data_access_expires_at") or 0
            exp = min(x for x in (d.get("expires_at") or 0, exp) if x) if (d.get("expires_at") or exp) else 0
            if exp:
                dias = (datetime.fromtimestamp(exp, timezone.utc) - datetime.now(timezone.utc)).days
                print(f"[token] expira a {datetime.fromtimestamp(exp, timezone.utc):%Y-%m-%d} ({dias} dias)")
                if dias <= AVISO_DIAS:
                    estado = f"**expira a {datetime.fromtimestamp(exp, timezone.utc):%d/%m/%Y}** (faltam {dias} dias)"
            else:
                print("[token] não expira")
    except Exception as e:  # noqa: BLE001
        print(f"[token] não consegui verificar: {e}")
        return
    if not estado:
        return
    abertos = json.loads(subprocess.run(["gh", "issue", "list", "--state", "open", "--search", "renovar o token in:title",
                                         "--json", "title"], capture_output=True, text=True).stdout or "[]")
    if any(i["title"] == TITULO for i in abertos):
        print("[token] aviso já aberto")
        return
    subprocess.run(["gh", "label", "create", "herois", "--color", "E8A33D"], capture_output=True)
    subprocess.run(["gh", "issue", "create", "--label", "herois", "--title", TITULO,
                    "--body", PASSOS.format(estado=estado)], check=True)
    print("[token] aviso aberto no GitHub")


if __name__ == "__main__":
    main()
