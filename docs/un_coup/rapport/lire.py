"""Lecture de l'éclaireur du prototype A (ordre 2026-11-02-1500), sans modèle : chiffres par bras, tableau par question,
et les 36 réponses côte à côte telles que l'élève les voit (texte affiché, après désignation, et les fiches montrées).

Lancement : `.venv/bin/python docs/un_coup/rapport/lire.py results/un_coup/<tag>` ; sorties dans ce dossier de résultats :
`lire.txt` (chiffres), `cote_a_cote.md` (réponses), `lire.json`.

Définitions (écrites avant la lecture des résultats) :
- **durée** : `latence_s`, le tour entier côté pipeline (filtre compris) ;
- **premier mot** : prod, la durée du tour (la réponse part entière à la fin) ; A, début de l'appel qui écrit le texte
  final + arrivée de son premier texte (`premier_texte_s`, transport en flux) ;
- **1 sur 10** : rang le plus proche (comme `src/eval/multiversion/export._p90`) ;
- **recherche sautée** : un tour sans aucune recherche exécutée (outils hors `mettre_a_jour_profil` et hors lecture
  d'office), alors que les 12 questions en demandent toutes une ;
- **chiffre sans identifiant** : un chiffre relevé par le vérificateur sur la réponse finale (`verification_finale`,
  adossés et non adossés) dont la ligne ne porte aucun `[[id]]` d'une formation rendue dans le tour. C'est ma définition,
  pas forcément celle de la mesure de référence de Claudette 1 (37 à 41 %) : la comparaison vaut entre bras.
"""
from __future__ import annotations

import json
import math
import os
import re
import statistics
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[2]
sys.path.insert(0, str(DEPOT))
BRAS = ("prod", "a1", "a2")
NOMS = {"prod": "prod v2t", "a1": "A avec réflexion", "a2": "A sans réflexion"}
MARQUEUR = re.compile(r"\[\[([^\]\s]+)\]\]")


def p90(v):
    v = sorted(v)
    return v[math.ceil(0.9 * len(v)) - 1] if v else None


def med(v):
    return round(statistics.median(v), 2) if v else None


def recherches(t: dict) -> int:
    return sum(1 for o in (t["trace"].get("outils") or []) if o.get("execute") and not o.get("erreur")
               and o["nom"] != "mettre_a_jour_profil" and not o.get("par_le_code"))


def sans_identifiant(t: dict) -> tuple[int, int]:
    """(chiffres sans identifiant de formation sur leur ligne, chiffres relevés)."""
    vf = t["trace"].get("verification_finale") or {}
    rendus = set(t.get("ids_rendus") or [])
    tous = (vf.get("adosses") or []) + (vf.get("non_adosses") or [])
    sans = sum(1 for c in tous if not any(i in rendus for i in MARQUEUR.findall(c.get("ligne") or "")))
    return sans, len(tous)


def par_bras(tours: list[dict]) -> dict:
    out = {}
    for b in BRAS:
        ts = [t for t in tours if t["bras"] == b]
        ok = [t for t in ts if not t.get("erreur")]
        appels = [a for t in ok for a in t.get("appels") or []]
        sans = [sans_identifiant(t) for t in ok]
        out[b] = {
            "tours": len(ts), "pannes": len(ts) - len(ok),
            "duree_mediane": med([t["latence_s"] for t in ok]), "duree_p90": p90([t["latence_s"] for t in ok]),
            "premier_mot_median": med([t["premier_mot_s"] for t in ok if t.get("premier_mot_s") is not None]),
            "premier_mot_p90": p90([t["premier_mot_s"] for t in ok if t.get("premier_mot_s") is not None]),
            "premier_mot_non_mesure": sum(1 for t in ok if t.get("premier_mot_s") is None),
            "cout_total": round(sum(t.get("cout_facture_usd") or 0 for t in ts), 4),
            "cout_moyen": round(statistics.mean([t["cout_facture_usd"] for t in ok if t.get("cout_facture_usd")]), 4)
            if ok else None,
            "appels_par_tour": round(len(appels) / len(ok), 2) if ok else None,
            "entree": sum(a.get("entree") or 0 for a in appels), "sortie": sum(a.get("sortie") or 0 for a in appels),
            "reflexion": sum(a.get("raisonnement") or 0 for a in appels),
            "secours_mistral": sum(1 for a in appels if a.get("fournisseur") == "mistral"),
            "echeances": sum(1 for t in ok if t["trace"].get("echeance")),
            "secours": sum(1 for t in ok if t["trace"].get("secours")),
            "recherches_sautees": [t["id"] for t in ok if recherches(t) == 0],
            "reecritures": sum(1 for t in ok if len(t["trace"].get("brouillons") or []) > 1),
            "relances": sum((t["trace"].get("un_coup") or {}).get("relances", 0) for t in ok),
            "lectures_office": sum(len(x["lus"]) for t in ok for x in (t["trace"].get("un_coup") or {}).get(
                "lectures_office", [])),
            "non_adosses": sum(len((t["trace"].get("verification_finale") or {}).get("non_adosses") or []) for t in ok),
            "sans_identifiant": [sum(s for s, _ in sans), sum(n for _, n in sans)],
            "garantie_adosses_rouge": sum(1 for t in ok if t["trace"].get("garantie_adosses") is False),
        }
    return out


def tableau_bras(st: dict) -> list[str]:
    lignes = ["| Mesure | " + " | ".join(NOMS[b] for b in BRAS) + " |", "|---|" + "---|" * len(BRAS)]

    def l(lib, f):
        lignes.append(f"| {lib} | " + " | ".join(str(f(st[b])) for b in BRAS) + " |")
    l("tours (pannes)", lambda s: f"{s['tours']} ({s['pannes']})")
    l("durée médiane, 1 sur 10 (s)", lambda s: f"{s['duree_mediane']} ; {s['duree_p90']}")
    l("premier mot médian, 1 sur 10 (s)", lambda s: f"{s['premier_mot_median']} ; {s['premier_mot_p90']}"
      + (f" ({s['premier_mot_non_mesure']} non mesurés)" if s["premier_mot_non_mesure"] else ""))
    l("coût facturé total ; moyen par tour (USD)", lambda s: f"{s['cout_total']} ; {s['cout_moyen']}")
    l("appels au cerveau par tour", lambda s: s["appels_par_tour"])
    l("jetons d'entrée ; de sortie ; dont réflexion", lambda s: f"{s['entree']} ; {s['sortie']} ; {s['reflexion']}")
    l("réécritures", lambda s: s["reecritures"])
    l("relances (A)", lambda s: s["relances"])
    l("fiches lues d'office (A)", lambda s: s["lectures_office"])
    l("appels servis par Mistral (secours)", lambda s: s["secours_mistral"])
    l("échéances ; réponses de secours", lambda s: f"{s['echeances']} ; {s['secours']}")
    l("recherches sautées", lambda s: len(s["recherches_sautees"]) and ", ".join(s["recherches_sautees"]) or 0)
    l("chiffres non adossés (réponse finale)", lambda s: s["non_adosses"])
    l("garantie des chiffres au rouge", lambda s: s["garantie_adosses_rouge"])
    l("chiffres sans identifiant / relevés", lambda s: f"{s['sans_identifiant'][0]} / {s['sans_identifiant'][1]}"
      + (f" ({100 * s['sans_identifiant'][0] / s['sans_identifiant'][1]:.0f} %)" if s["sans_identifiant"][1] else ""))
    return lignes


def tableau_questions(tours: list[dict]) -> list[str]:
    par = {(t["id"], t["bras"]): t for t in tours}
    ids = list(dict.fromkeys(t["id"] for t in tours))
    lignes = ["| Question | " + " | ".join(f"{NOMS[b]} : premier mot / durée (s)" for b in BRAS) + " |",
              "|---|" + "---|" * len(BRAS)]
    for q in ids:
        cases = []
        for b in BRAS:
            t = par.get((q, b))
            cases.append("-" if t is None else ("panne" if t.get("erreur") else
                                                f"{t.get('premier_mot_s')} / {t['latence_s']}"))
        lignes.append(f"| {q} | " + " | ".join(cases) + " |")
    return lignes


def cote_a_cote(tours: list[dict], nom) -> list[str]:
    par = {(t["id"], t["bras"]): t for t in tours}
    ids = list(dict.fromkeys(t["id"] for t in tours))
    out = ["# Les réponses de l'éclaireur A, côte à côte", "",
           "Texte affiché à l'élève (après désignation : les identifiants sont devenus des noms de fiches), puis les fiches "
           "montrées en cartes. Ordre des bras : prod, A avec réflexion, A sans réflexion.", ""]
    for q in ids:
        t0 = next(par[(q, b)] for b in BRAS if (q, b) in par)
        out += [f"## {q}", "", f"> {t0['question']}", ""]
        for b in BRAS:
            t = par.get((q, b))
            if t is None:
                out += [f"### {NOMS[b]} : non joué", ""]
                continue
            tr = t["trace"]
            uc = tr.get("un_coup") or {}
            meta = (f"durée {t['latence_s']} s, premier mot {t.get('premier_mot_s')} s, {t.get('cout_facture_usd')} USD, "
                    f"{len(t.get('appels') or [])} appels, {recherches(t)} recherches"
                    + (f", {uc.get('relances')} relance" if uc.get("relances") else "")
                    + (", réécrit" if len(tr.get("brouillons") or []) > 1 else "")
                    + (f", échéance ({tr.get('secours')})" if tr.get("echeance") else ""))
            out += [f"### {NOMS[b]} ({meta})", ""]
            out += [t.get("reponse") or f"(panne : {(t.get('erreur') or '')[:200]})", ""]
            cartes = tr.get("designees") or []
            if cartes:
                out += ["Fiches montrées : " + " ; ".join(nom(i) for i in cartes), ""]
    return out


def main():
    dossier = Path(sys.argv[1]).resolve()
    tours = [json.loads(x) for x in (dossier / "tours.jsonl").read_text().splitlines()]
    os.environ.update(ORIENTIA_V2_VERSION="v2t",
                      ORIENTIA_BASE_C_PATH=str(DEPOT / "data/embeddings/base_c_20261030_v2t/base_etape_c.sqlite"))
    from src.v2.outils import Outils
    outils = Outils(chemin_base=Path(os.environ["ORIENTIA_BASE_C_PATH"]), conversation=True, fil=True, l4=True)

    def nom(i):
        f = outils.par_id.get(i)
        return ", ".join(filter(None, [f.get("intitule"), f.get("etablissement"), f.get("commune")])) if f else i
    st = par_bras(tours)
    lignes = [f"Éclaireur A, {len(tours)} tours ({dossier.name})", "", *tableau_bras(st), "",
              "Par question :", "", *tableau_questions(tours)]
    (dossier / "lire.txt").write_text("\n".join(lignes) + "\n")
    (dossier / "lire.json").write_text(json.dumps(st, ensure_ascii=False, indent=1) + "\n")
    (dossier / "cote_a_cote.md").write_text("\n".join(cote_a_cote(tours, nom)) + "\n")
    print("\n".join(lignes))


if __name__ == "__main__":
    main()
