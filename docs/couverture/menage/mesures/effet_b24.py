"""T1 (B24) : effet du plafond 50 du pré-filtre de _chercher_par_intitule sur les appels archivés. Aucun modèle.
Reprise de ~/projets/_orientai-ref/outils-b24-b29-2026-10-08/mesures/effet_b24.py (mesure du 08/10 sur 873b240b), sur
le format de appels.json (rejeu_lot.py appels). Chaque appel chercher_formations archivé qui porte intitule_contient est
joué deux fois sur le même code (git archive) et la même base : tel quel, puis avec bc.LIMITE_MAX levé dans le
processus de la sonde (aucun fichier modifié). Un écart de compte = le plafond a changé le résultat.

    python -I effet_b24.py <racine_code> <appels.json> <base.sqlite> <sortie.json>
"""
import json, re, sys
racine, entree, base, sortie = sys.argv[1:5]
sys.path.insert(0, racine)
from src.base_c import outils as bc
from src.v2 import outils as mod
from src.v2.outils import Outils
from src.v2.pipeline import EtatConversation
assert mod.__file__.startswith(racine) and bc.__file__.startswith(racine)
o = Outils(chemin_base=base, conversation=True, fil=True)
o.activer_metiers(v06=True)
appels = [a for a in json.load(open(entree, encoding="utf-8"))["chercher_formations"] if a.get("intitule_contient")]


def jouer():
    res = []
    for a in appels:
        try:
            t = o.executer("chercher_formations", json.dumps(a, ensure_ascii=False), EtatConversation()).texte
        except Exception as e:  # noqa: BLE001
            t = f"EXC {type(e).__name__}: {e}"
        m = re.search(r"(au moins )?(\d+) formation\(s\) trouvée\(s\)", t)
        res.append({"texte": t, "compte": int(m.group(2)) if m else None,
                    "au_moins": bool(m and m.group(1)) or "(au moins)" in t})
    return res


avant = jouer()
plafond = bc.LIMITE_MAX
bc.LIMITE_MAX = 10 ** 6
apres = jouer()
bc.LIMITE_MAX = plafond
lignes = [{"arguments": a, "compte_plafond": x["compte"], "au_moins_dit": x["au_moins"],
           "compte_sans_plafond": y["compte"], "texte_change": x["texte"] != y["texte"]}
          for a, x, y in zip(appels, avant, apres)]
ch = [l for l in lignes if l["compte_plafond"] != l["compte_sans_plafond"]]
v = {"code": mod.__file__.replace(racine, "<git archive>"), "base": base.rsplit("/", 1)[-1],
     "appels_intitule": len(lignes), "en_erreur": sum(1 for l in lignes if l["compte_plafond"] is None),
     "compte_change_par_le_plafond": len(ch),
     "faux_zero": [l for l in ch if l["compte_plafond"] == 0],
     "compte_sous_estime": [l for l in ch if l["compte_plafond"] not in (0, None)],
     "au_moins_dit_parmi_les_changes": sum(1 for l in ch if l["au_moins_dit"]),
     "texte_change_sans_compte_change": [l for l in lignes if l["texte_change"] and l not in ch],
     "identiques": sum(1 for l in lignes if not l["texte_change"]),
     "lignes": lignes}
json.dump(v, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print({k: (len(x) if isinstance(x, list) else x) for k, x in v.items() if k != "lignes"})
