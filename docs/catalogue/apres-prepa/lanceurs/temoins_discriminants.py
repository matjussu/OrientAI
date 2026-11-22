"""Lot A : les critères des témoins de prod (`temoins_prod_lot_a.py`) séparent-ils le moteur servi de la tête ? Outils
seuls, hors ligne, aucun modèle : chaque appel qu'un tour attend est joué sur un code donné (`git archive`) et la base
servie ; on regarde si la chaîne attendue (ou interdite) figure dans la sortie. Lancer une fois avec le moteur servi,
une fois avec la tête, et comparer.
    python -I temoins_discriminants.py <racine_code> <base.sqlite> <sortie.json>"""
import json
import sys

racine, base, sortie = sys.argv[1:4]
sys.path.insert(0, racine)
from src.v2.outils import Outils  # noqa: E402

o = Outils(chemin_base=base, conversation=True, fil=True, l4=True)
o.activer_metiers(v06=True); o.activer_lot_v2(); o.activer_memoire(); o.activer_licence_pro(); o.activer_perimetre()
APPELS = {
    "pcsi_fiche": [("suites", {"id": "psup:8183"}), ("suites", {"mention": "PC"}),
                   ("suites", {"id": "psup:8183", "concours": "Mines-Ponts"})],
    "ecg": [("suites", {"mention": "ECG"}), ("suites", {"mention": "ECG", "concours": "BCE"}),
            ("chercher_connaissance", {"question": "en prépa ECG combien de places à la BCE"})],
    "bl_hors_lot": [("suites", {"mention": "B/L"}), ("suites", {"id": "psup:8187"})],
}
CHERCHE = {"pcsi_fiche": ("PC*", "417", "555", "638"), "ecg": ("ECT",), "bl_hors_lot": ("pas encore le détail", "4 880", "4\\u202f880", "535")}
out = {}
for nom, appels in APPELS.items():
    out[nom] = []
    for outil, a in appels:
        r = o.executer(outil, a)
        t = r.texte or ""
        out[nom].append({"outil": outil, "arguments": a, "erreur": r.erreur, "debut": t[:160],
                         "trouve": {c: (c in t) for c in CHERCHE[nom]}})
json.dump(out, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for nom, l in out.items():
    for x in l:
        print(nom, x["outil"], json.dumps(x["arguments"], ensure_ascii=False), "erreur" if x["erreur"] else "", x["trouve"])
