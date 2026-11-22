"""Mesure 8 : ce que le taux d'emploi salarié en France d'InserSup exclut, pour les diplômes visés et à grade des écoles
(retour de Jarvis du 18/11 sur la ligne « Emploi » de la conception de la couche 1).

Définitions lues dans la note méthodologique d'InserSup (pièce jointe du jeu, copie dans
`textes/insersup_note_methodologique.pdf`) :
- taux d'emploi salarié en France = sortants en emploi salarié en France / sortants de la promotion ;
- sortants = diplômés de moins de 30 ans qui ne poursuivent pas d'études en N+1 ou N+2 ; la poursuite est repérée dans
  Sise, Sifa, BPBac et la DSN (apprentis, Cifre), des fichiers français ;
- l'emploi non salarié (BNS) est un taux à part ; l'emploi à l'étranger n'est mesuré que par l'enquête IP des
  universités, pas pour les écoles ;
- sur Parcoursup, le ministère n'expose pas ce taux mais trois parts : emploi salarié en France, poursuite d'études,
  autre situation.

Entrée : `bruts/insersup_vises_2026-11-18.json`, export du jeu fr-esr-insersup du 18/11/2026, lignes « Diplôme visé% »,
genre, nationalité et régime « ensemble », obtention « diplômé », un diplôme précis (pas « all »), un établissement (pas
« National »). Pour chaque couple (établissement, diplôme), la ligne de la promotion la plus récente qui publie un nombre
de sortants à 12 mois.

Rattachement aux 342 actions de la couche 1 (`m7_detail.json`) : APPROCHÉ, par l'UAI et le niveau seuls (le rattachement
relu n'existe pas encore, B504) ; il dit combien d'actions ont au moins une ligne InserSup plausible, pas laquelle.
Sortie : m8_insersup_lisibilite.json. Un compte nul fait échouer le script.
"""
from __future__ import annotations

import hashlib
import json
import statistics
from collections import Counter
from pathlib import Path

from communs import BRUTS

ICI = Path(__file__).resolve().parent
ENTREE = BRUTS / "insersup_vises_2026-11-18.json"
NIVEAU = {"Diplôme visé niveau bac + 3": 3, "Diplôme visé niveau bac + 3 ou bac + 4 grade licence": (3, 4),
          "Diplôme visé niveau bac + 4": 4, "Diplôme visé niveau bac + 5": 5, "Diplôme visé niveau bac + 5 grade master": 5}


def nombre(v) -> float | None:
    """Nombre, ou None pour « nd » et les vides. L'export JSON rend les taux et effectifs en texte (« 23.36 »)."""
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(str(v).replace(",", "."))
    except (TypeError, ValueError):
        return None


def part(n: float, d: float) -> float:
    return round(100 * n / d, 1)


def quartiles(xs: list[float]) -> dict:
    q = statistics.quantiles(xs, n=4)
    return {"n": len(xs), "min": min(xs), "q1": round(q[0], 1), "mediane": round(q[1], 1), "q3": round(q[2], 1),
            "max": max(xs)}


def main() -> None:
    lignes = json.loads(ENTREE.read_bytes())
    if not lignes:
        raise SystemExit("export vide")
    dernier: dict[tuple, dict] = {}
    for r in lignes:
        if nombre(r.get("nb_sortants_12")) is None:
            continue
        k = (r["etablissement"], r["diplome"])
        if k not in dernier or max(r["promo"]) > max(dernier[k]["promo"]):
            dernier[k] = r
    if not dernier:
        raise SystemExit("aucune ligne avec des sortants à 12 mois")

    publies, illisibles, salaire = [], Counter(), 0
    for (etab, dip), r in dernier.items():
        s, p = nombre(r["nb_sortants_12"]), nombre(r.get("nb_poursuivants_12"))
        tx = nombre(r.get("tx_sortants_en_emploi_sal_fr_12"))
        if tx is None:
            illisibles["taux non publié (effectif sous 20, même cumulé)"] += 1
            continue
        if p is None:
            illisibles["taux publié, poursuivants non publiés"] += 1
            continue
        e = nombre(r.get("nb_sortants_en_emploi_sal_fr_12")) or tx * s / 100
        diplomes = s + p
        ns = nombre(r.get("tx_sortants_en_emploi_non_sal_12"))
        salaire += nombre(r.get("salaire_q2_12")) is not None
        publies.append({"etablissement": etab, "diplome": dip, "type": r["type_diplome_long"], "promo": r["promo"],
                        "libelle": r["libelle_diplome"], "uo_lib": r["uo_lib"], "sortants": s, "poursuivants": p,
                        "taux_affiche": tx, "part_emploi_sal_fr": part(e, diplomes), "part_poursuite": part(p, diplomes),
                        "part_autre": part(diplomes - e - p, diplomes), "taux_non_salarie": ns})
    if not publies:
        raise SystemExit("aucun diplôme publiable")

    n = len(publies)
    ecart = [x["taux_affiche"] - x["part_emploi_sal_fr"] for x in publies]

    def compte(f) -> str:
        k = sum(1 for x in publies if f(x))
        return f"{k} / {n} ({100 * k / n:.0f} %)"

    # Rattachement approché aux 342 actions de la couche 1.
    detail = json.loads((ICI / "m7_detail.json").read_text())
    niveaux_uai = {}
    for x in publies:
        niv = NIVEAU.get(x["type"])
        niveaux_uai.setdefault(x["etablissement"], set()).update(niv if isinstance(niv, tuple) else {niv})
    approche = sum(1 for a in detail if a["sortie"] in niveaux_uai.get(a["uai"], set()))

    # Salaire médian à 12 mois : dans quelle promotion il est publié (toutes promotions, pas seulement la dernière).
    sal = {}
    for r in lignes:
        if nombre(r.get("salaire_q2_12")) is not None:
            k = (r["etablissement"], r["diplome"])
            sal[k] = max(sal.get(k, "0"), max(r["promo"]))
    # Taux non salarié : la description du jeu dit que la base non-salariés la plus récente porte sur 2023.
    ns_recent = Counter("0.0" if nombre(r.get("tx_sortants_en_emploi_non_sal_12")) == 0 else
                        "nd" if nombre(r.get("tx_sortants_en_emploi_non_sal_12")) is None else "positif"
                        for r in lignes if max(r["promo"]) >= "2023")
    ns_ancien = Counter("0.0" if nombre(r.get("tx_sortants_en_emploi_non_sal_12")) == 0 else
                        "nd" if nombre(r.get("tx_sortants_en_emploi_non_sal_12")) is None else "positif"
                        for r in lignes if max(r["promo"]) < "2023")

    exemples = {k: next((x for x in publies if x["diplome"] == k), None) for k in ("M000231", "M000060", "M000213")}
    sortie = {
        "entree": {"fichier": ENTREE.name, "sha256_12": hashlib.sha256(ENTREE.read_bytes()).hexdigest()[:12],
                   "lignes": len(lignes)},
        "couples_etablissement_diplome_avec_sortants_12": len(dernier),
        "non_publiables": dict(illisibles),
        "publiables": n,
        "avec_salaire_median_12": salaire,
        "taux_non_salarie_publie": compte(lambda x: x["taux_non_salarie"] is not None),
        "taux_non_salarie_lignes_promo_2023_et_apres": dict(ns_recent),
        "taux_non_salarie_lignes_promo_avant_2023": dict(ns_ancien),
        "salaire_median_12_publie (couples, toutes promotions)": len(sal),
        "salaire_median_12_promotion_la_plus_recente": dict(Counter(sal.values())),
        "part_poursuite": quartiles([x["part_poursuite"] for x in publies]),
        "part_autre_situation": quartiles([x["part_autre"] for x in publies]),
        "taux_affiche_moins_part_emploi (points)": quartiles(ecart),
        "poursuite_au_moins_50": compte(lambda x: x["part_poursuite"] >= 50),
        "autre_situation_au_moins_30": compte(lambda x: x["part_autre"] >= 30),
        "autre_situation_au_moins_50": compte(lambda x: x["part_autre"] >= 50),
        "par_type": {t: {"n": sum(1 for x in publies if x["type"] == t),
                         "part_poursuite_mediane": statistics.median([x["part_poursuite"] for x in publies if x["type"] == t]),
                         "part_autre_mediane": statistics.median([x["part_autre"] for x in publies if x["type"] == t])}
                     for t in sorted({x["type"] for x in publies})},
        "actions_couche1_avec_ligne_plausible (UAI et niveau, approché)": f"{approche} / {len(detail)}",
        "exemples": exemples,
    }
    (ICI / "m8_insersup_lisibilite.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in sortie.items() if k != "exemples"}, ensure_ascii=False, indent=1))
    for k, x in exemples.items():
        if x:
            print(k, x["promo"], "sortants", x["sortants"], "poursuivants", x["poursuivants"], "taux", x["taux_affiche"],
                  "parts emploi/poursuite/autre", x["part_emploi_sal_fr"], x["part_poursuite"], x["part_autre"])


if __name__ == "__main__":
    main()
