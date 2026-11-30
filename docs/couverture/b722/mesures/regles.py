"""Règles candidates B722, simulées sur l'ordre complet d'un appel (avant la coupure). Aucune n'est dans src."""
import sqlite3, sys, os
sys.path.insert(0, os.getcwd())
from src.v2.connaissance import normaliser, termes_requete, _contient
BASE = "/home/matteo_linux/projets/clairiere/moteur/data/processed/base_etape_c.sqlite"
con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
PLACES = {i: v for i, v in con.execute("SELECT id, valeur_num FROM valeur_lue WHERE champ='places' AND session='2025' AND statut='disponible'")}
INFO = {i: (t, it, et, tl) for i, t, it, et, tl in con.execute("SELECT id, type, intitule, etablissement, type_libelle FROM formation")}
COMMUNES = {}
for i, c in con.execute("SELECT id, commune FROM lieu ORDER BY rang"):
    COMMUNES.setdefault(i, []).append(c or "")
SOEUR = {}   # las -> licences (même intitulé, même établissement)
for a, b in con.execute("SELECT a.id, b.id FROM formation a JOIN formation b ON a.intitule=b.intitule AND a.etablissement=b.etablissement WHERE a.type='licence' AND b.type='las'"):
    SOEUR.setdefault(b, []).append(a)
_ID = {}
def ident(i):
    if i not in _ID:
        t, it, et, tl = INFO[i]
        _ID[i] = normaliser(" ".join(x for x in (it, et, tl, *COMMUNES.get(i, [])) if x))
    return _ID[i]

def r0(ids, msg=""): return list(ids)
def r1(ids, msg=""):
    return sorted(ids, key=lambda i: (PLACES.get(i) is None, -(PLACES.get(i) or 0), i))
def termes_disc(ids, msg):
    ts = termes_requete(msg or "")
    return [t for t in ts if sum(_contient(ident(i), t) for i in ids) <= 0.5 * len(ids)]
def r2(ids, msg=""):
    ts = termes_disc(ids, msg)
    score = {i: sum(_contient(ident(i), t) for t in ts) for i in ids}
    base = {i: k for k, i in enumerate(r1(ids))}
    return sorted(ids, key=lambda i: (-score[i], base[i]))
def r2_id(ids, msg=""):
    ts = termes_disc(ids, msg)
    score = {i: sum(_contient(ident(i), t) for t in ts) for i in ids}
    return sorted(ids, key=lambda i: (-score[i], i))
def licence_avant(ordre):
    """3a : une LAS dont la licence soeur est dans la liste cède sa place : la paire sort au rang du premier des deux, licence d'abord."""
    s = set(ordre); out, faits = [], set()
    for i in ordre:
        if i in faits: continue
        grp = [i]
        if i in SOEUR:
            grp = [l for l in SOEUR[i] if l in s and l not in faits] + [i]
        else:
            grp = [i] + [las for las, ls in SOEUR.items() if i in ls and las in s and las not in faits]
            grp = [grp[0]] + [x for x in grp[1:]]
        for g in grp:
            if g not in faits:
                out.append(g); faits.add(g)
    return out
def rattachee(ordre):
    """3b : une LAS dont la licence soeur est dans la liste ne prend pas de ligne : elle est nommée sur la ligne de sa licence."""
    s = set(ordre)
    return [i for i in ordre if not (i in SOEUR and any(l in s for l in SOEUR[i]))]
REGLES = {
  "R0 id (actuel)": lambda ids, m: r0(ids),
  "R3a id + licence avant sa LAS": lambda ids, m: licence_avant(r0(ids)),
  "R3b id + LAS sur la ligne de sa licence": lambda ids, m: rattachee(r0(ids)),
  "R1 places": lambda ids, m: r1(ids),
  "R1 places + LAS rattachée": lambda ids, m: rattachee(r1(ids)),
  "R2 mots de l'élève puis places": lambda ids, m: r2(ids, m),
  "R2 + LAS rattachée": lambda ids, m: rattachee(r2(ids, m)),
}
CAND = {i: v for i, v in con.execute("SELECT id, valeur_num FROM valeur_lue WHERE champ='candidats_ont_postule' AND session='2025' AND statut='disponible'")}
def r1c(ids, msg=""):
    return sorted(ids, key=lambda i: (CAND.get(i) is None, -(CAND.get(i) or 0), i))
REGLES["R1c candidats (demande)"] = lambda ids, m: r1c(ids)
