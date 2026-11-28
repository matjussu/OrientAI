"""Relevé des variables de prod par NOM, jamais par valeur (G14, 01/10/2026).

Railway : `railway variables --json` (service lié, environnement production), seules les clés sont gardées.
Vercel : API REST du projet front, avec le jeton de la CLI ; seuls des champs de métadonnées sont gardés
(nom, cible, branche, type, intégration d'origine, id, dates). Le champ `value` n'est jamais lu.

Usage :
  python3 scripts/prod/noms_variables.py railway
  python3 scripts/prod/noms_variables.py vercel
  python3 scripts/prod/noms_variables.py attendre NOM present|absent [--max 600]
      sonde Vercel toutes les 15 s, imprime l'heure UTC à laquelle NOM apparaît (ou disparaît) ; sert de témoin
      au test de la synchronisation Railway vers Vercel (latence mesurée, pas supposée).
"""

from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

PROJET_FRONT = "prj_hYvCw3kZbKeoXY6tXgclsaYl4Bch"
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # lancé en `python3 scripts/prod/...` : racine du dépôt
from src.chemins import SITE  # noqa: E402

DOSSIER_FRONT = str(SITE)
AUTH_CLI = os.path.expanduser("~/.local/share/com.vercel.cli/auth.json")
CHAMPS = ("key", "target", "gitBranch", "type", "configurationId", "id", "createdAt", "updatedAt")


def noms_railway() -> list[str]:
    sortie = subprocess.run(["railway", "variables", "--json"], capture_output=True, text=True, check=True).stdout
    return sorted(json.loads(sortie))


def envs_vercel() -> list[dict]:
    with open(os.path.join(DOSSIER_FRONT, ".vercel/project.json")) as f:
        equipe = json.load(f)["orgId"]
    with open(AUTH_CLI) as f:
        jeton = json.load(f)["token"]
    req = urllib.request.Request(
        f"https://api.vercel.com/v10/projects/{PROJET_FRONT}/env?teamId={equipe}",
        headers={"Authorization": f"Bearer {jeton}"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        brut = json.load(r)["envs"]
    return [{k: e.get(k) for k in CHAMPS} for e in brut]


def _date(ms: int | None) -> str:
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ") if ms else "-"


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    if argv[0] == "railway":
        noms = noms_railway()
        print(len(noms), "variables :", " ".join(noms))
        return 0
    if argv[0] == "vercel":
        envs = sorted(envs_vercel(), key=lambda e: (e["key"], str(e["target"])))
        print(len(envs), "variables,", sum(1 for e in envs if e["configurationId"]), "venues d'une intégration")
        for e in envs:
            print(e["key"], ",".join(e["target"] or []), e["gitBranch"] or "-", e["type"],
                  e["configurationId"] or "manuelle", e["id"], _date(e["updatedAt"]))
        return 0
    if argv[0] == "attendre" and len(argv) >= 3 and argv[2] in ("present", "absent"):
        nom, voulu = argv[1], argv[2] == "present"
        maxi = int(argv[argv.index("--max") + 1]) if "--max" in argv else 600
        debut = time.time()
        print("début", dt.datetime.now(dt.timezone.utc).strftime("%H:%M:%SZ"), "attente de", nom, argv[2])
        while time.time() - debut < maxi:
            cibles = sorted(",".join(e["target"]) for e in envs_vercel() if e["key"] == nom)
            if bool(cibles) == voulu:
                print("atteint", dt.datetime.now(dt.timezone.utc).strftime("%H:%M:%SZ"),
                      f"après {time.time() - debut:.0f} s, cibles : {cibles or '-'}")
                return 0
            time.sleep(15)
        print("NON atteint après", maxi, "s")
        return 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
