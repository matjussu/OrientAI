"""Témoins réels en PROD après la mise en prod du lot rendu propre (ordre 2026-10-12-1535 ; Jarvis : 2 à 4 tours qui
montrent R1 et R3, garde 0,25 USD ; `docs/couverture/PROCEDURE-prod-rendu.md`, section 5.3). Forme reprise de
`../2026-10-12-insertion-prod-temoins/jouer.py`.

    cd ~/projets/OrientIA && railway run python <worktree>/results/demo/2026-10-12-rendu-prod-temoins/jouer.py

Témoins, dans l'ordre (questions des archives qui avaient porté le défaut) :
- R3, conversation M3 du rebanc B26 (08/10), 2 tours : au 2e tour, le rendu archivé portait deux blocs « Sources ».
  Rouge : plus d'un bloc « Sources » ou plus d'une phrase « se limite aux formations de ma base » dans un tour.
- R1, P2 de l'éclaireur prépas (09/10) : le rendu archivé portait « La MPSI du lycée du Parc, c'est. ». Rouge : une
  signature de trou du rendu (« ( et) », « c'est. », « :. », « :, », liste qui commence par « (chiffre » ou « : »).
Un témoin sans défaut est NON DISCRIMINANT (le modèle ne produit la forme en cause que dans une minorité de tours, et
la prod n'expose pas le brouillon) : il dit seulement qu'aucun défaut n'est visible. La preuve des correctifs est le
rejeu à l'octet et le témoin d'image.

Arrêts : avant tout tour, si le bloc `v2` de `/health` diffère d'une clé de `docs/prod/empreintes_attendues.json` ;
avant chaque tour, si le total + MARGE_USD dépasse PLAFOND_USD. MARGE_USD = 0,099023, le plus cher au tarif plein des
tours d'archive de ces questions (M3.1, passe 3 du rebanc B26) ; le `cout_usd` de `done` est au tarif plein. Un tour
sans `done` compte MARGE_USD.

Testé à sec par `tester_a_sec.py`. Leviers, jamais posés en prod : `ORIENTIA_SABOTAGE_TEMOINS=garde_inerte`,
`=health_ignoree`, `=defaut_ignore` (les règles de rouge ne voient plus rien).
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import uuid
from pathlib import Path

import httpx

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from scripts.prod.fumee_v2 import lire_flux  # noqa: E402

ICI = Path(__file__).resolve().parent
URL = "https://orientia-api-production.up.railway.app"
PLAFOND_USD = 0.25
MARGE_USD = 0.099023
ATTENDU = json.loads((RACINE / "docs/prod/empreintes_attendues.json").read_text(encoding="utf-8"))["v2"]
CONVERSATIONS = [
    ("R3-ciel", ["Quelle insertion après le BTS CIEL option informatique et réseaux du lycée Jules Ferry à Versailles ?",
                 "Et pour l'option électronique et réseaux, dans le même lycée ?"]),
    ("R1-mpsi-parc", ["La MPSI du lycée du Parc à Lyon, ça mène où ?"]),
]
# Signatures de trou du rendu (`docs/couverture/rendu/mesures/mesure_rendu.py`), sans la « phrase creuse » générale
# dont 14 occurrences sur 14 étaient du français correct (« Les voici, avec ... ») : ici seulement les formes creuses.
TROUS = re.compile(r"\(\s*(?:et|ou|,|;)?\s*\)|\s(?:et|ou)\s*\)|\b(?:c'est|c’est|est ici)\s*[.;,]|:\s*[.;,]"
                   r"|(?<!\d)[,;]\s*[,;.](?!\d)|^\s*[-*•]\s*(?:\(\d|:)", re.M)
LIMITE = re.compile(r"se limite aux formations de ma base", re.I)


def _levier() -> str | None:
    return os.environ.get("ORIENTIA_SABOTAGE_TEMOINS") or None


def ecarts_health(v2: dict | None) -> dict:
    if _levier() == "health_ignoree":
        return {}
    v2 = v2 or {}
    return {k: {"attendu": v, "servi": v2.get(k)} for k, v in ATTENDU.items() if v2.get(k) != v}


def garde_franchie(total: float) -> bool:
    if _levier() == "garde_inerte":
        return False
    return total + MARGE_USD > PLAFOND_USD


def defauts(texte: str) -> list[str]:
    if _levier() == "defaut_ignore":
        return []
    corps = texte.split("\nSources :")[0]
    out = [f"trou : {corps[max(0, m.start() - 40):m.end() + 10]!r}" for m in TROUS.finditer(corps)]
    if len(re.findall(r"^Sources\s*:", texte, re.M)) > 1:
        out.append("plusieurs blocs Sources")
    if len(LIMITE.findall(texte)) > 1:
        out.append("limite redite")
    return out


def main(client: httpx.Client | None = None, flux=lire_flux, cle: str | None = None,
         sortie_chemin: Path = ICI / "reponses.json") -> int:
    cle = cle or os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente de l'environnement")
        return 1
    total = 0.0
    sortie = {"url": URL, "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "plafond_usd": PLAFOND_USD,
              "marge_usd": MARGE_USD, "tours": []}
    propre = client is None
    client = client or httpx.Client()
    rouge = False
    try:
        sortie["health_avant"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
        ecarts = ecarts_health(sortie["health_avant"])
        if ecarts:
            sortie["arret"] = f"la prod ne sert pas les empreintes du lot : {ecarts}"
            print(sortie["arret"])
            sortie_chemin.write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
            return 1
        for nom, questions in CONVERSATIONS:
            cid, historique = f"prod-rendu-{nom}-{uuid.uuid4().hex[:8]}", []
            for k, question in enumerate(questions, 1):
                if garde_franchie(total):
                    sortie["arret"] = f"garde avant {nom}.{k} : {total:.4f} + {MARGE_USD} > {PLAFOND_USD} USD"
                    break
                res = flux(client, URL, cle, question, cid, historique)
                ev = res.get("evenements") or []
                fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
                cout = fin.get("cout_usd")
                total += cout if cout is not None else MARGE_USD
                texte = "".join(e.get("content") or "" for e in ev if e.get("type") == "token")
                d = defauts(texte) if fin else ["tour sans done"]
                rouge = rouge or bool(d)
                verdict = "ROUGE" if d else "aucun défaut visible (non discriminant)"
                sortie["tours"].append({"temoin": f"{nom}.{k}", "question": question, "statut": res.get("statut"),
                                        "latence_s": res.get("latence_s"), "cout_usd": cout, "defauts": d,
                                        "verdict": verdict, "evenements": ev})
                historique += [{"role": "user", "content": question}, {"role": "assistant", "content": texte}]
                print(f"{nom}.{k}", res.get("statut"), cout, "USD", verdict, d, flush=True)
            if sortie.get("arret"):
                print(sortie["arret"])
                break
        sortie["health_apres"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
    finally:
        if propre:
            client.close()
    sortie |= {"cout_total_usd": round(total, 6), "rouge": rouge,
               "fin": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    sortie_chemin.write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"total {total:.4f} USD ; rouge={rouge}")
    return 1 if rouge else 0


if __name__ == "__main__":
    sys.exit(main())
