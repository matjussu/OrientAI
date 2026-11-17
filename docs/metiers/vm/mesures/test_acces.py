"""Test d'accès VM (méthode OrientAI, règle 1) : 30 métiers tirés (graine 20261117), 15 neufs et 15 déjà en base, chacun
appelé par l'outil `metiers` sous 4 formes de nom tirées de sa fiche (nom complet, masculin, féminin, premier synonyme).
Une case est verte si l'outil rend LE métier (« Métier : <libellé> ») et, quand la base porte un salaire, le bloc salaire."""
import json, random, sqlite3, sys, zipfile, xml.etree.ElementTree as ET
sys.path.insert(0, ".")
from src.v2.outils import Outils
from src.collect.ideo_fiches import normalize_all_metiers
BASE, REF = sys.argv[1], sys.argv[2]
o = Outils(BASE, conversation=True, fil=True, l4=True); o.activer_metiers(v06=True)
con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
avant = {n for (n,) in sqlite3.connect(f"file:{REF}?mode=ro", uri=True).execute("SELECT noeud_id FROM noeud WHERE type_noeud='metier'")}
tous = sorted(n for (n,) in con.execute("SELECT noeud_id FROM noeud WHERE type_noeud='metier'"))
sal = {p for (p,) in con.execute("SELECT portee FROM fait WHERE indicateur='salaire_debutant_onisep'")}
z = zipfile.ZipFile("data/raw/metiers/onisep_ideo_fiches_metiers.zip"); (n,) = [x for x in z.namelist() if x.endswith(".xml")]
F = {f["identifiant"]: f for f in normalize_all_metiers(ET.parse(z.open(n)).getroot().findall("metier"))}
rng = random.Random(20261117)
tirage = rng.sample([x for x in tous if x not in avant], 15) + rng.sample(sorted(avant), 15)
lignes, rouges = [], 0
for noeud in tirage:
    f = F[noeud[4:]]
    formes = {"nom": f["nom_metier"], "masculin": f.get("libelle_masculin"), "feminin": f.get("libelle_feminin"),
              "synonyme": (f.get("synonymes") or [None])[0]}
    cases = {}
    for k, nom in formes.items():
        if not nom:
            cases[k] = "-"
            continue
        r = o.executer("metiers", {"metier": nom})
        ok = r.texte.startswith(f"Métier : {f['nom_metier']}.") and (noeud not in sal or "salaire du débutant selon l'Onisep" in r.texte)
        plusieurs = "plusieurs fiches" in r.texte
        cases[k] = "vert" if ok else ("plusieurs" if plusieurs else "ROUGE")
        rouges += cases[k] == "ROUGE"
        if cases[k] != "vert":
            cases[k] += f" ({nom!r} -> {r.texte[:90]!r})"
    lignes.append((noeud, "neuf" if noeud not in avant else "en base", f["nom_metier"], cases))
for l in lignes: print(json.dumps(l, ensure_ascii=False))
print("rouges :", rouges)
