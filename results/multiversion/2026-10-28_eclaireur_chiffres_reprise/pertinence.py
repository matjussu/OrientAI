"""Mesure 6 (pertinence des chiffres), relecture à la main par Claudette 2, le 28/10, après les deux passages.

Jugement porté par notion, tour par tour, la question sous les yeux (sortie de `lire_eclaireur.py`) : une notion est
pertinente si elle porte sur ce que la question demande, ou sur ce dont la réponse a besoin pour conclure (sélectivité :
taux d'accès, places, candidats ; profil : répartition par bac, mentions ; coût ; insertion quand elle est demandée).
La liste NON_PERTINENTES ci-dessous est la relecture elle-même ; le script ne fait que compter les chiffres rendus
(v2r9 : écrits par le code) et adossés (v2r) qui tombent dessus.
Usage : python results/multiversion/2026-10-28_eclaireur_chiffres_reprise/pertinence.py
"""
import json
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
NEUF = ["results/multiversion/2026-10-28_eclaireur_chiffres/v2r9__vertical.jsonl",
        "results/multiversion/2026-10-28_eclaireur_chiffres_reprise/v2r9__vertical.jsonl",
        "results/multiversion/2026-10-28_eclaireur_chiffres_reprise/v2r9__lot_v2.jsonl"]
REF = ["results/multiversion/2026-10-28_recette_v2r/v2r__vertical.jsonl",
       "results/multiversion/2026-10-28_recette_v2r/v2r__lot_v2.jsonl"]
# (tour, notion) jugées non pertinentes pour la question du tour.
NON_PERTINENTES = {
    ("PIE-02.0", "part_acceptes_meme_etablissement"), ("PIE-02.0", "part_acceptes_femmes"),
    ("V-INF-02.0", "part_meme_academie"), ("V-INF-02.0", "part_acces_pro"),
    ("V-INF-02.1", "part_femmes"), ("V-INF-02.1", "part_meme_academie"), ("V-INF-02.1", "part_acces_pro"),
    ("V-INF-05.0", "part_femmes"), ("V-INF-05.0", "part_admis_debut_pp"),
    ("V-INF-05.0", "insertion_nationale_emploi_salarie_fr"), ("V-INF-05.0", "insertion_nationale_poursuivants"),
    ("V-INF-10.0", "part_meme_academie"), ("V-INF-10.0", "insertion_nationale_sortants"),
    ("V-INF-10.1", "part_boursiers"), ("V-INF-10.1", "cout.droits_inscription_eur"),
    ("V-INF-11.0", "insertion_nationale_emploi_salarie_fr"), ("V-INF-11.0", "part_admis_debut_pp"),
    ("V-INF-11.0", "insertion.taux_emploi_salarie_fr_6m"),
    ("V-MAT-02.0", "insertion_nationale_emploi_salarie_fr"), ("V-MAT-02.0", "insertion_nationale_poursuivants"),
    ("V-MAT-04.0", "part_admis_debut_pp"), ("V-MAT-04.0", "part_acces_general"),
    ("V-SAN-20.1", "part_femmes"), ("V-SAN-20.1", "part_acces_techno"),
}


def compter(fichiers, jeton_seul):
    total, non, par = 0, 0, Counter()
    for f in fichiers:
        for ligne in (RACINE / f).read_text(encoding="utf-8").splitlines():
            x = json.loads(ligne)
            tour = f"{x['id']}.{x.get('turn') or 0}"
            for c in ((x["trace"].get("verification_finale") or {}).get("adosses") or []):
                if jeton_seul and not c.get("jeton"):
                    continue
                if not c.get("porteurs"):
                    continue
                notion = c["porteurs"][0]["cle"].split("@")[0]
                if notion == "procedure":
                    continue
                total += 1
                if (tour, notion) in NON_PERTINENTES:
                    non += 1
                    par[(tour, notion)] += 1
    return {"chiffres": total, "non_pertinents": non, "part_pertinente": round(1 - non / total, 3) if total else None,
            "detail": {f"{t} {n}": v for (t, n), v in sorted(par.items())}}


def main() -> int:
    out = {"v2r9_chiffres_ecrits_par_le_code": compter(NEUF, True), "v2r_chiffres_adosses": compter(REF, False)}
    (Path(__file__).resolve().parent / "pertinence.json").write_text(json.dumps(out, ensure_ascii=False, indent=1),
                                                                     encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
