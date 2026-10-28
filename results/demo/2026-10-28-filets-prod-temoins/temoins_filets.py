"""Témoins en PROD des filets B172 et B174 (ordre 2026-10-27-1515, procédure `docs/prod/PROCEDURE-prod-filets.md`).

    .venv/bin/python results/demo/2026-10-28-filets-prod-temoins/temoins_filets.py sante
    .venv/bin/python results/demo/2026-10-28-filets-prod-temoins/temoins_filets.py lignes <tours.json> <logs.jsonl>

`sante` (public, gratuit) : `/health`, `v2.cerveau.silence_s` = `SILENCE_S` du code, `sabotage` null.
`lignes` : après les trois tours de `results/demo/2026-10-26-v2p-prod-temoins/temoins_prod.py tours`, la ligne de
journal de chaque tour (même recherche que `temoins_prod.py lignes`). VERT si la ligne porte la clé `garde_rendu`
(None : la garde n'a rien remplacé ; sa présence prouve que le code de B174 sert) et si chaque appel à Scaleway porte
`premier_octet_s` et `silence_max_s`, nombres sous `SILENCE_S` (le transport en flux de B172 sert).
Contrôle du contrôle (27/10, à sec) : la vraie ligne v2p du 26/10 (`lignes_journal_railway.jsonl` du dossier v2p)
rougit ; voir `controle_a_sec.txt`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(RACINE / "results/demo/2026-10-26-v2p-prod-temoins"))

URL = "https://orientia-api-production.up.railway.app"


def juger(x: dict, silence_s: float) -> list[str]:
    motifs = []
    if "garde_rendu" not in x:
        motifs.append("clé garde_rendu absente : le code de B174 ne sert pas")
    elif x["garde_rendu"] is not None:
        motifs.append(f"garde déclenchée : {x['garde_rendu']} (lire la réponse servie)")
    appels = x.get("appels") or []
    scw = [a for a in appels if a.get("fournisseur") == "scaleway"]
    if not scw:
        motifs.append("aucun appel servi par Scaleway")
    for i, a in enumerate(scw):
        for k in ("premier_octet_s", "silence_max_s"):
            v = a.get(k)
            if not isinstance(v, (int, float)) or v >= silence_s:
                motifs.append(f"appel Scaleway {i} : {k} = {v!r}")
    return motifs


def sante() -> int:
    import httpx

    from src.api.flux_scaleway import SILENCE_S
    c = httpx.get(f"{URL}/health", timeout=30).json().get("v2", {}).get("cerveau") or {}
    ok = c.get("silence_s") == SILENCE_S and c.get("sabotage") is None and c.get("actif") == "scaleway"
    print(json.dumps(c, ensure_ascii=False))
    print("VERT" if ok else f"ROUGE : silence_s {c.get('silence_s')!r} (attendu {SILENCE_S}), actif {c.get('actif')!r}, "
                            f"sabotage {c.get('sabotage')!r}")
    return 0 if ok else 1


def lignes(fichier: Path, logs: Path) -> int:
    from src.api.flux_scaleway import SILENCE_S
    from temoins_prod import lignes_du_journal
    t = json.loads(fichier.read_text(encoding="utf-8"))
    journal = lignes_du_journal(logs)
    pire = 0
    for tour in t["tours"]:
        trouvees = [x for x in journal if x.get("conversation") == tour["conversation"] and "latence_s" in x]
        if len(trouvees) != 1:
            print(f"{tour['nom']} : ROUGE, {len(trouvees)} ligne(s)")
            pire = 1
            continue
        motifs = juger(trouvees[0], SILENCE_S)
        octets = [a.get("premier_octet_s") for a in trouvees[0].get("appels") or []]
        print(f"{tour['nom']} : {'VERT' if not motifs else 'ROUGE : ' + str(motifs)} ; premiers octets {octets}")
        pire = pire or bool(motifs)
    return pire


def main() -> int:
    if sys.argv[1] == "sante":
        return sante()
    return lignes(Path(sys.argv[2]), Path(sys.argv[3]))


if __name__ == "__main__":
    sys.exit(main())
