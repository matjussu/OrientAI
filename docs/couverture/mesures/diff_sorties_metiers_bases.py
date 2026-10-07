"""Sorties des appels du banc du 07/10, nouveau code, ancienne base contre nouvelle base : chaque ligne qui change est
classée ; une ligne hors des classes attendues est un écart non expliqué."""
import json, sys, difflib, collections, re
sys.path.insert(0, '.'); sys.path.insert(0, 'docs/metiers/mesures')
import rejeu_banc_0710 as rb
from src.v2.outils import Outils
from src.v2.pipeline import EtatConversation, noter_resultat
def outils(base):
    o = Outils(chemin_base=base, conversation=True, fil=True); o.activer_metiers(v06=True); return o
A, B = outils(sys.argv[1]), outils(sys.argv[2])
classes = collections.Counter(); inexpl = []
def classe(l):
    if "[[c-" in l or "licences compatibles" in l: return "compat (nouvelles mentions de licence)"
    if "mentions proches couvertes" in l: return "mentions proches (nouvelles mentions de licence)"
    return None
for p in (1, 2, 3):
    d = json.loads((rb.BANC / f"reponses_banc_v2i_passe{p}.json").read_text())
    for c in d["conversations"]:
        ea, eb = EtatConversation(), EtatConversation()
        for t in c["tours"]:
            for o in t["outils"]:
                if not o.get("execute", True) or o["nom"] in rb.RELUS: continue
                args = json.dumps(o.get("arguments") or {})
                try:
                    ra, rbb = A.executer(o["nom"], args, ea), B.executer(o["nom"], args, eb)
                except Exception as ex:
                    inexpl.append(f"{o['nom']} {args}: {ex}"); continue
                noter_resultat(o["nom"], ra, ea, True, True); noter_resultat(o["nom"], rbb, eb, True, True)
                if ra.texte == rbb.texte: classes["identique"] += 1; continue
                for l in difflib.unified_diff(ra.texte.split("\n"), rbb.texte.split("\n"), lineterm="", n=0):
                    if l[:1] in "+-" and l[:3] not in ("+++", "---"):
                        k = classe(l)
                        if k: classes[k] += 1
                        else: inexpl.append(f"P{p} {c['id']} {o['nom']} {args} : {l[:200]}")
print(dict(classes)); print("lignes non expliquées :", len(inexpl)); print("\n".join(inexpl[:15]))
