"""Rejeu hors ligne des outils du moteur servi le 01/12 (export de 169226ec, src_v2_sha 1df4e873b122)
contre la base servie (06178b961537). Usage : python rejeu.py '<nom>' '<json args>' ..."""
import json, sys, time
from pathlib import Path
from src.v2.outils import Outils
BASE = Path.home() / "projets/clairiere/ref/train-verite-2026-12-01/base/base_etape_c.sqlite"
_o = None
def outils():
    global _o
    if _o is None:
        o = Outils(chemin_base=BASE, conversation=True, fil=True, l4=True)
        o.activer_metiers(v06=True); o.activer_lot_v2(); o.activer_memoire(); o.activer_licence_pro(); o.activer_perimetre()
        _o = o
    return _o
def appel(nom, args, etat=None):
    r = outils().executer(nom, json.dumps(args), etat) if etat is not None else outils().executer(nom, json.dumps(args))
    return r
if __name__ == "__main__":
    a = sys.argv[1:]
    for i in range(0, len(a), 2):
        r = appel(a[i], json.loads(a[i+1]))
        print(f"===== {a[i]} {a[i+1]}"); print(r.texte); print("META", json.dumps({k:(v if not isinstance(v,(list,dict)) else (v if len(str(v))<300 else str(v)[:300])) for k,v in (r.meta or {}).items()}, ensure_ascii=False))
