"""Suite de M11_M6_outils_masse.py (arrêté sur un code INSEE nul) : liste complète des mentions de l'annexe comptées 0
avec une mention proche en base ; rang de la fiche dans trouver_formation(intitulé exact, commune) sur 1500 fiches
tirées (graine 20261118) ; communes avec LAS sans PASS ; G8-08 rejoué avec chercher_masters."""
import sys, json, random, collections, difflib, re
from pathlib import Path
sys.path.insert(0, ".")
from src.v2.outils import Outils, norme_libelle
B = Path.home() / "projets/.orientia-bases-ref/train1_0cf2d76283bc.sqlite"
o = Outils(chemin_base=B, conversation=True, fil=True, l4=True)
o.activer_metiers(v06=True); o.activer_lot_v2(); o.activer_licence_pro(); o.activer_perimetre()
con = o.base.con
compat = {r[0] for r in con.execute("SELECT DISTINCT libelle_vers FROM lien_lu WHERE nature = 'compatible_reglementaire'")}
zero = sorted(m for m in compat if not o.masters_par_mention.get(norme_libelle(m)))
cles = list(o.masters_par_mention)
print(f"mentions de l'annexe comptées 0 : {len(zero)}")
for m in zero:
    p = difflib.get_close_matches(norme_libelle(m), cles, n=1, cutoff=0.93)
    if p:
        print(f"   {m!r} -> {p[0]!r} ({o.masters_par_mention[p[0]]} masters)")
q = lambda s: [r[0] for r in con.execute(s)]
las_c = set(q("SELECT DISTINCT l.code_insee FROM lieu l JOIN formation f ON f.id=l.id WHERE f.type='las'"))
pass_c = set(q("SELECT DISTINCT l.code_insee FROM lieu l JOIN formation f ON f.id=l.id WHERE f.type='pass'"))
print("\ncommunes avec LAS sans PASS :", len(las_c - pass_c), "; communes avec PASS :", len(pass_c))
r = o.executer("chercher_masters", {"mention_contient": "médico-économique"})
print("\nG8-08 rejoué : chercher_masters(médico-économique) contient univ:daf5e11ee76 :", "univ:daf5e11ee76" in r.texte)
rng = random.Random(20261118)
tirage = rng.sample(o.index, 1500)
rangs = collections.Counter(); exemples = collections.defaultdict(list)
for f in tirage:
    codes = sorted(c for c in f["codes_insee"] if c)
    r = o.executer("trouver_formation", {"texte": f["intitule"][:200], **({"commune": codes[0]} if codes else {})})
    ids = re.findall(r"^- \[([^\]]+)\]", r.texte, re.M)
    k = "en tête" if ids[:1] == [f["id"]] else ("montrée, pas en tête" if f["id"] in ids else "absente des montrées")
    rangs[k] += 1
    if k != "en tête" and len(exemples[k]) < 6:
        exemples[k].append((f["id"], f["intitule"][:70], ids[:2]))
print("\ntrouver_formation(intitulé exact, commune) sur 1500 fiches tirées (graine 20261118) :", rangs.most_common())
for k, v in exemples.items():
    print(" ", k)
    for e in v:
        print("    ", e)
