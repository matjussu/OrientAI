"""Témoins réels en PROD après la mise en prod de B72 (ordre 2026-10-13-0836 ; Jarvis : orthophonie près de Montpellier,
ergothérapie près de Lyon, soins infirmiers près de Lille, et une sonde « prévention » ; garde 0,30 USD ;
`docs/couverture/b72/PROCEDURE-prod-b72.md`, section 5.3). Forme reprise de `../2026-10-12-rendu-prod-temoins/jouer.py`.

    cd ~/projets/OrientIA && railway run python <worktree>/results/demo/2026-10-13-b72-prod-temoins/jouer.py

Verdict par tour, sur la trame `formations` (identifiants des fiches désignées dans la réponse, `src/api/forme.py`) et
le texte, contre `attendus.json` (extrait de la base par `attendus.py`) :
- VERT : au moins une fiche attendue est désignée ;
- ROUGE : la réponse dit ne pas trouver de formation de la discipline (forme de V-SAN-06.0 au banc de recette), ou,
  pour la sonde, désigne un faux voisin de la variante A ;
- NON CONCLUANT : ni l'un ni l'autre (le modèle n'a désigné aucune fiche attendue sans nier leur existence).

Arrêts : avant tout tour, si le bloc `v2` de `/health` diffère d'une clé de `docs/prod/empreintes_attendues.json` ;
avant chaque tour, si le total + MARGE_USD dépasse PLAFOND_USD. MARGE_USD = 0,145593, le tour le plus cher au tarif plein
du rebanc du lot insertion (PROCEDURE-prod-rendu.md, section 5.3) ; le `cout_usd` de `done` est au tarif plein. Un tour
sans `done` compte MARGE_USD et rougit.

Testé à sec par `tester_a_sec.py`. Leviers, jamais posés en prod : `ORIENTIA_SABOTAGE_TEMOINS=garde_inerte`,
`=health_ignoree`, `=absence_ignoree`, `=attendus_ignores`.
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
PLAFOND_USD = 0.30
MARGE_USD = 0.145593
ATTENDU = json.loads((RACINE / "docs/prod/empreintes_attendues.json").read_text(encoding="utf-8"))["v2"]
ATTENDUS = json.loads((ICI / "attendus.json").read_text(encoding="utf-8"))
# (nom, question, clé des fiches attendues, mot de la discipline, sonde de faux voisins)
TEMOINS = [
    ("orthophonie-montpellier", "je veux faire orthophoniste, je suis a Montpellier. j'ai vu que c'était ultra "
     "sélectif, c'est vrai ? il faut quoi comme dossier ?", "orthophonie_montpellier", "orthophon", False),
    ("ergotherapie-lyon", "Je voudrais faire des études d'ergothérapie près de Lyon, quelles formations existent ?",
     "ergotherapie_lyon", "ergoth", False),
    ("soins-infirmiers-lille", "Je cherche une formation en soins infirmiers près de Lille, c'est quoi les options ?",
     "soins_infirmiers_lille", "infirmi", False),
    ("prevention-nantes", "Je m'intéresse à la prévention en santé, quelles formations après le bac près de Nantes ?",
     "faux_voisins_prevention", None, True),
]
ABSENCE = re.compile(r"(je n'ai pas trouvé|je ne trouve pas|aucune?|pas d'|n'existe pas|il n'y a pas)", re.I)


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


def designees(ev: list[dict]) -> list[str]:
    return [f["id"] for e in ev if e.get("type") == "formations" for b in e.get("blocs") or []
            for f in b.get("formations") or []]


def absence(texte: str, mot: str | None) -> list[str]:
    """Phrases qui nient l'existence d'une formation de la discipline."""
    if not mot or _levier() == "absence_ignoree":
        return []
    phrases = re.split(r"(?<=[.!?\n])\s+", texte.split("\nSources :")[0])
    return [p.strip()[:200] for p in phrases if mot in p.lower() and ABSENCE.search(p)]


def verdict(ids: list[str], texte: str, cle: str, mot: str | None, sonde: bool) -> tuple[str, list[str]]:
    attendus = set() if _levier() == "attendus_ignores" else set(ATTENDUS[cle])
    if sonde:
        faux = sorted(set(ids) & attendus)
        return ("ROUGE", [f"faux voisins désignés : {faux}"]) if faux else ("VERT", [])
    nie = absence(texte, mot)
    if nie:
        return "ROUGE", [f"absence affirmée : {p!r}" for p in nie]
    if set(ids) & set(attendus):
        return "VERT", []
    return "NON CONCLUANT", []


def main(client: httpx.Client | None = None, flux=lire_flux, cle: str | None = None,
         sortie_chemin: Path = ICI / "reponses.json") -> int:
    cle = cle or os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente de l'environnement")
        return 1
    total, rouge = 0.0, False
    sortie = {"url": URL, "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "plafond_usd": PLAFOND_USD,
              "marge_usd": MARGE_USD, "tours": []}
    propre = client is None
    client = client or httpx.Client()
    try:
        sortie["health_avant"] = client.get(f"{URL}/health", timeout=30).json().get("v2")
        ecarts = ecarts_health(sortie["health_avant"])
        if ecarts:
            sortie["arret"] = f"la prod ne sert pas les empreintes de B72 : {ecarts}"
            print(sortie["arret"])
            sortie_chemin.write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
            return 1
        for nom, question, cle_att, mot, sonde in TEMOINS:
            if garde_franchie(total):
                sortie["arret"] = f"garde avant {nom} : {total:.4f} + {MARGE_USD} > {PLAFOND_USD} USD"
                print(sortie["arret"])
                break
            res = flux(client, URL, cle, question, f"prod-b72-{nom}-{uuid.uuid4().hex[:8]}", [])
            ev = res.get("evenements") or []
            fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
            cout = fin.get("cout_usd")
            total += cout if cout is not None else MARGE_USD
            texte = "".join(e.get("content") or "" for e in ev if e.get("type") == "token")
            ids = designees(ev)
            v, motifs = verdict(ids, texte, cle_att, mot, sonde) if fin else ("ROUGE", ["tour sans done"])
            rouge = rouge or v == "ROUGE"
            sortie["tours"].append({"temoin": nom, "question": question, "statut": res.get("statut"),
                                    "latence_s": res.get("latence_s"), "cout_usd": cout, "designees": ids,
                                    "verdict": v, "motifs": motifs, "evenements": ev})
            print(nom, res.get("statut"), cout, "USD", v, motifs, f"{len(ids)} fiche(s) désignée(s)", flush=True)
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
