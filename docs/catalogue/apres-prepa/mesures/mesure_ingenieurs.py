"""Écoles d'ingénieurs dans l'Onisep : périmètre « après prépa ou bac+2 », doublons avec la base (ordre 2026-11-18-2030).

Lecture seule. Brut : Onisep Idéo-Actions du 20/10/2026 (sha256 a0aa9c8070aa), celui de la mesure V3b de Claudette 2,
avec sa règle de famille (docs/couverture/carte_v0/mesures/compare_onisep.py, famille « école d'ingénieurs ») et son
niveau d'entrée CALCULÉ (niveau de sortie moins durée du cycle ; aucun champ ne le porte). Témoin : on doit retrouver
ses 876 actions, 331 entrées après le bac et 517 à bac+2 (docs/catalogue/v3b/MESURES-cadrage.md, branche
feat/v3b-couche1-c2), sinon la mesure s'arrête.
Base : la base servie (0cf2d76283bc), pour savoir quels établissements (UAI) la base connaît déjà, et par quoi.

    python3 -I mesure_ingenieurs.py <actions.csv> <base.sqlite> <sortie.json>
"""
import csv, hashlib, json, re, sqlite3, sys
from collections import Counter
from pathlib import Path

actions, base, sortie = sys.argv[1:4]
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "docs/couverture/carte_v0/mesures"))
from compare_onisep import famille_onisep  # noqa: E402

assert hashlib.sha256(Path(actions).read_bytes()).hexdigest()[:12] == "a0aa9c8070aa", "autre brut que celui de la V3b"
lignes = list(csv.DictReader(open(actions, encoding="utf-8-sig", newline=""), delimiter=";"))
ing = [r for r in lignes if famille_onisep(r) == "école d'ingénieurs"]


def bac_plus(t):
    m = re.search(r"bac\s*\+\s*(\d+)", t or "")
    return int(m.group(1)) if m else None


def ans(t):
    m = re.search(r"(\d+)\s*ans?\b", t or "")
    return int(m.group(1)) if m else None


def entree(r):
    s, d = bac_plus(r["FOR niveau de sortie"]), ans(r["AF durée cycle standard"])
    return None if s is None or d is None or s - d < 0 else s - d


for r in ing:
    r["_entree"], r["_type"] = entree(r), (r["FOR type"] or "").strip()
e = Counter(r["_entree"] for r in ing)
assert (len(ing), e[0], e[2]) == (876, 331, 517), (len(ing), e)   # témoin : les comptes de Claudette 2

con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
uai_ing = {r[0] for r in con.execute("SELECT DISTINCT uai FROM formation WHERE type = 'ecole_ingenieur' AND uai IS NOT NULL")}
uai_tout = {r[0] for r in con.execute("SELECT DISTINCT uai FROM formation WHERE uai IS NOT NULL")}
ing_psup_par_uai = Counter(r[0] for r in con.execute("SELECT uai FROM formation WHERE type = 'ecole_ingenieur'"))


def connu(r):
    u = (r["ENS code UAI"] or "").strip()
    return "UAI avec une fiche ecole_ingenieur" if u in uai_ing else ("UAI en base, autre type" if u in uai_tout
                                                                     else "UAI absent de la base")


cycle = lambda r: r["_type"].startswith("cycle préparatoire")   # noqa: E731
apres_bac2 = [r for r in ing if r["_entree"] == 2 and not cycle(r)]
out = {
    "brut": {"fichier": Path(actions).name, "sha256_12": "a0aa9c8070aa"},
    "base_sha256_12": hashlib.sha256(Path(base).read_bytes()).hexdigest()[:12],
    "actions": len(ing),
    "par_type": Counter(r["_type"] for r in ing).most_common(),
    "par_nature": Counter(r["FOR nature du certificat"] for r in ing).most_common(),
    "par_entree_calculee": sorted(((k if k is not None else -1), v) for k, v in e.items()),
    "type_x_entree": sorted(((t, k if k is not None else -1), v) for (t, k), v in
                            Counter((r["_type"], r["_entree"]) for r in ing).items()),
    "cycles_preparatoires": sum(1 for r in ing if cycle(r)),
    "apres_bac2_hors_cycles": {
        "actions": len(apres_bac2),
        "etablissements_uai": len({r["ENS code UAI"] for r in apres_bac2}),
        "formations_distinctes": len({r["FOR URL et ID Onisep"] for r in apres_bac2}),
        "statut": Counter(r["ENS statut"] for r in apres_bac2).most_common(),
        "connu_de_la_base": Counter(connu(r) for r in apres_bac2).most_common(),
    },
    "apres_bac_hors_cycles": {
        "actions": sum(1 for r in ing if r["_entree"] == 0 and not cycle(r)),
        "connu_de_la_base": Counter(connu(r) for r in ing if r["_entree"] == 0 and not cycle(r)).most_common(),
    },
    "cycles_connu_de_la_base": Counter(connu(r) for r in ing if cycle(r)).most_common(),
    "base": {"fiches_ecole_ingenieur": sum(ing_psup_par_uai.values()), "uai_ecole_ingenieur": len(uai_ing)},
}
# Établissements « connus par leur seule entrée après le bac » : UAI d'une action à bac+2 qui a une fiche ingénieur en
# base, et dont toutes les fiches ingénieur de la base sont des entrées post-bac (la base n'a que Parcoursup).
out["apres_bac2_hors_cycles"]["actions_dont_uai_a_une_fiche_ingenieur_postbac"] = sum(
    1 for r in apres_bac2 if r["ENS code UAI"] in uai_ing)
json.dump(out, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=list)
print(json.dumps(out, ensure_ascii=False, indent=1, default=list))
