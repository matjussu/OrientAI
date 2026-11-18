"""M11 : suites(id) sur TOUTES les fiches servies, classées par sortie ; contradiction avec les poursuites Onisep que
lire_fiche affiche. M11 (G8-05) : mentions de master de l'annexe comptées 0 alors qu'une mention de la base en diffère
d'une lettre ou d'un pluriel. M6 h : trouver_formation(intitulé exact, commune) sur un tirage de fiches (graine écrite),
rang de la fiche. M6 a : communes où « PASS à <ville> » (ville dans le texte) dirait « Aucun PASS » avec le compte
national des LAS. Code 6f0c6b1a, base servie en lecture seule."""
import sys, json, random, collections, difflib, re
from pathlib import Path
sys.path.insert(0, ".")
from src.v2.outils import Outils, norme_libelle
B = Path.home() / "projets/.orientia-bases-ref/train1_0cf2d76283bc.sqlite"
o = Outils(chemin_base=B, conversation=True, fil=True, l4=True)
o.activer_metiers(v06=True); o.activer_lot_v2(); o.activer_licence_pro(); o.activer_perimetre()
con = o.base.con
pours = {r[0] for r in con.execute("SELECT DISTINCT l1.de FROM lien l1 JOIN lien l2 ON l2.de = l1.vers AND "
                                   "l2.nature = 'poursuite_onisep' WHERE l1.nature = 'releve_de'")}
cat = collections.Counter(); contra = collections.Counter(); par_type = collections.Counter()
for f in o.index:
    t = o.executer("suites", {"id": f["id"]}).texte
    if "seules les licences rangées en maths" in t:
        k = "phrase « seules les licences rangées en maths, info, éco »"
    elif "ne relève d'aucune mention nationale" in t:
        k = "phrase « ne relève d'aucune mention nationale » (B326)"
    elif t.startswith("erreur"):
        k = "erreur : " + t[:60]
    elif "mentions de master compatibles" in t:
        k = "suites de licence (annexe)"
    else:
        k = "autre (chaîne santé, prépa, L4, site)"
    cat[k] += 1
    if k.startswith("phrase"):
        par_type[(k[:20], f["type"])] += 1
        if f["id"] in pours:
            contra[k] += 1
print("suites(id) sur", len(o.index), "fiches :")
for k, v in cat.most_common():
    print(f"  {v} {k}" + (f" ; dont {contra[k]} fiches à qui lire_fiche donne des poursuites Onisep" if k in contra else ""))
print("  par type (phrase, type) :", par_type.most_common(12))
# G8-05 : comptes « aucun master de cette mention » faux
compat = {r[0] for r in con.execute("SELECT DISTINCT libelle_vers FROM lien_lu WHERE nature = 'compatible_reglementaire'")}
zero = [m for m in compat if not o.masters_par_mention.get(norme_libelle(m))]
cles = list(o.masters_par_mention)
proches = {m: difflib.get_close_matches(norme_libelle(m), cles, n=1, cutoff=0.93) for m in zero}
faux = {m: p[0] for m, p in proches.items() if p}
print(f"\nmentions de master de l'annexe : {len(compat)} ; comptées 0 dans la base : {len(zero)} ; dont avec une mention "
      f"de la base à moins de 7 % d'écart : {len(faux)}")
for m, p in sorted(faux.items())[:12]:
    print(f"   {m!r} -> {p!r} ({o.masters_par_mention[p]} masters)")
# M6 h : rang de la fiche cherchée par son intitulé exact et sa commune
rng = random.Random(20261118)
tirage = rng.sample(o.index, 1500)
rangs = collections.Counter(); exemples = []
for f in tirage:
    insee = sorted(f["codes_insee"])[0] if f["codes_insee"] else None
    r = o.executer("trouver_formation", {"texte": f["intitule"][:200], **({"commune": insee} if insee else {})})
    ids = re.findall(r"^- \[([^\]]+)\]", r.texte, re.M)
    if ids[:1] == [f["id"]]:
        rangs["en tête"] += 1
    elif f["id"] in ids:
        rangs["montrée, pas en tête"] += 1
        if len(exemples) < 5:
            exemples.append((f["id"], f["intitule"][:60], ids[:3]))
    else:
        rangs["absente des montrées"] += 1
        if len(exemples) < 10:
            exemples.append((f["id"], f["intitule"][:60], ids[:3]))
print("\ntrouver_formation(intitulé exact, commune) sur 1500 fiches tirées (graine 20261118) :", rangs.most_common())
for e in exemples:
    print("  ", e)
# M6 a : communes avec des LAS et sans PASS
q = lambda s: [r[0] for r in con.execute(s)]
las_c = set(q("SELECT DISTINCT l.code_insee FROM lieu l JOIN formation f ON f.id=l.id WHERE f.type='las'"))
pass_c = set(q("SELECT DISTINCT l.code_insee FROM lieu l JOIN formation f ON f.id=l.id WHERE f.type='pass'"))
print("\ncommunes avec LAS sans PASS :", len(las_c - pass_c), "; avec PASS :", len(pass_c))
