"""Lot insertion, élargissement (12/10) : chiffre national InserSup (uo_lib = National, promo 2024) pour les BUT,
masters et licences de maths / info / santé. Correspondance EXACTE mention de la fiche -> libellé national :
- BUT : spécialité de la fiche (sans « spécialité », sans parcours), normée comme `norme_libelle` de prod ;
- licence / master : nom du nœud de mention (`dn:licence:X`, `dn:master:X`, lien releve_de) ; une fiche à 2 mentions
  (double) n'a pas de clé.
Témoin positif : pour les fiches qui ONT une ligne d'établissement, la clé dérivée doit égaler le libellé de cette ligne.
Règle de diffusion (D5) : un chiffre national n'est servi que si le taux d'emploi salarié à 12 mois est diffusé
(pas « nd ») ; le seuil de diffusion d'InserSup est 20 sortants (description du jeu) ; les lignes sous 20 sont comptées.
    python3 -I nationaux.py <base> <fiches.json> <insersup.csv> > nationaux.json"""
import csv, json, re, sqlite3, sys, unicodedata, hashlib
from collections import Counter, defaultdict

BASE, FICHES, SUP = sys.argv[1:4]
def norme(t):
    s = unicodedata.normalize("NFKD", t or ""); s = "".join(ch for ch in s if not unicodedata.combining(ch)).upper()
    s = re.sub(r"\s+PARCOURS\s+.*$", "", s)
    return " ".join(re.findall(r"[A-Z0-9]+", s))
TYPE = {"BUT": "but", "master": "Master LMD", "licence": "Licence générale"}
nat = {}
for r in csv.DictReader(open(SUP, encoding="utf-8-sig"), delimiter=";"):
    if r["uo_lib"] == "National" and r["promo"] == "2024" and r["type_diplome"] in TYPE.values():
        nat[(r["type_diplome"], norme(r["libelle_diplome"]))] = r
c = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
spec = {r[0]: r[1] for r in c.execute("select id, specialite from formation")}
diplome = defaultdict(set)
for i, d in c.execute("select id, diplome from insertion_lue where dispositif='InserSup'"):
    diplome[i].add(norme(d))
F = [f for f in json.load(open(FICHES))["fiches"] if f["categorie"] in TYPE]

def cle(f):
    if f["categorie"] == "BUT":
        return norme(re.sub(r"^spécialité\s+", "", spec[f["id"]] or "", flags=re.I))
    m = [x for x in f["mentions"] if x.startswith(("dn:licence:", "dn:master:"))]
    return norme(m[0].split(":", 2)[2]) if len(m) == 1 else None

temoin, res, detail = Counter(), Counter(), {}
for f in F:
    k = cle(f); t = TYPE[f["categorie"]]
    if f["I"] and diplome.get(f["id"]):
        temoin[(f["categorie"], "clé = ligne d'établissement" if k in diplome[f["id"]] else "ÉCART")] += 1
    r = nat.get((t, k)) if k else None
    if k is None: etat = "pas de clé (double)"
    elif r is None: etat = "pas de ligne nationale"
    elif r["tx_sortants_en_emploi_sal_fr_12"] in ("", "nd"): etat = "ligne nationale non diffusée"
    else:
        n = int(float(r["nb_sortants_12"]))
        etat = "national diffusé" + (" (<20 sortants)" if n < 20 else "")
    res[(f["domaine"], f["categorie"], f["type"], "I" if f["I"] else "sans", etat)] += 1
    detail[f["id"]] = {"cle": k, "etat": etat, "I": f["I"]}
ecarts = [(f["id"], cle(f), sorted(diplome[f["id"]])) for f in F if f["I"] and diplome.get(f["id"]) and cle(f) not in diplome[f["id"]]]
cles = Counter((TYPE[f["categorie"]], detail[f["id"]]["cle"]) for f in F if not f["I"])
lignes = {f"{t}|{k}": ({x: nat[(t, k)][x] for x in ("nb_sortants_12", "nb_poursuivants_12", "tx_sortants_en_emploi_sal_fr_12")}
                       if (t, k) in nat else None) for (t, k) in cles}
out = {"empreintes": {"base": hashlib.sha256(open(BASE, "rb").read()).hexdigest()[:12],
                      "insersup": hashlib.sha256(open(SUP, "rb").read()).hexdigest()[:12]},
       "temoin": {" | ".join(k): v for k, v in temoin.items()}, "ecarts_temoin": ecarts,
       "etat": {" | ".join(k): v for k, v in sorted(res.items())},
       "cles_des_fiches_sans_taux": {f"{t}|{k}": n for (t, k), n in cles.most_common()}, "lignes_nationales": lignes,
       "detail": detail}
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
