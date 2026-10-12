"""Ventilations du lot insertion (12/10), lecture seule, aucun réseau. Rejoue les comptes de la conception, section 2.
    python3 -I ventilation.py <base> <fiches.json> <match_bts.json> <lycee.csv> <cfa.csv> <insersup.csv> > ventilation.json"""
import csv, json, re, sqlite3, sys, unicodedata, hashlib
from collections import Counter

BASE, FICHES, MATCH, LYC, CFA, SUP = sys.argv[1:7]
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()[:12]
def norme(t):
    s = unicodedata.normalize("NFKD", t or ""); s = "".join(ch for ch in s if not unicodedata.combining(ch)).upper()
    return " ".join(re.findall(r"[A-Z0-9]+", s))
def opt(t):
    m = re.search(r"\bOPTION ([AB])\b", norme(t)); return m.group(1) if m else None
def lire(p): return [r for r in csv.DictReader(open(p, encoding="utf-8-sig"), delimiter=";")]
emploi = lambda L: any(x["taux_emploi_6_mois"] or x["taux_emploi_12_mois"] for x in L)
pours = lambda L: any(x["taux_poursuite_etudes"] for x in L)
c = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
F = {f["id"]: f for f in json.load(open(FICHES))["fiches"]}
m = json.load(open(MATCH))
out = {"empreintes": {"base": sha(BASE), "lycee": sha(LYC), "cfa": sha(CFA), "insersup": sha(SUP)}}

# 1. Ce que la prod compte déjà comme « insertion disponible » en voie scolaire : poursuite seule incluse.
by = {}
for r in c.execute("select id, taux_emploi_6m, taux_emploi_12m from insertion_lue where dispositif='InserJeunes'"):
    by.setdefault(r[0], []).append(r)
out["prod_fiches_inserjeunes"] = {f"{F[i]['domaine']}|{'emploi' if any(x[1] is not None or x[2] is not None for x in L) else 'poursuite seule'}": 0 for i, L in by.items() if i in F}
for i, L in by.items():
    if i in F:
        out["prod_fiches_inserjeunes"][f"{F[i]['domaine']}|{'emploi' if any(x[1] is not None or x[2] is not None for x in L) else 'poursuite seule'}"] += 1

# 2. Santé : 62 fiches avec une ligne du prédécesseur qui porte un taux.
lyc = {}
for r in lire(LYC):
    if r["annee"] == "cumul 2023-2024": lyc.setdefault((r["uai"], norme(r["libelle_formation"])), []).append(r)
sc = Counter()
for fid, uai, sp, res in m["fiches"]["sante_scol_sans"]:
    if res == ["ligne avec taux", "prédécesseur"]:
        k = "ANALYSES DE BIOLOGIE MEDICALE" if "BIOLOGIE" in norme(sp) else "DIETETIQUE"
        sc[f"{k}|{'emploi' if emploi(lyc[(uai, k)]) else 'poursuite seule'}"] += 1
out["sante_62"] = dict(sc)

# 3. Apprentissage : 40 fiches avec une ligne CFA ; options, lignes « 1re année » écartées, CIEL : propre sinon SN.
cfa = {}
for r in lire(CFA):
    if r["annee"] == "cumul 2023-2024": cfa.setdefault(r["uai"], []).append(r)
det, cnt = {}, Counter()
for fid, uai, sp, res in m["fiches"]["info_app_sans_CFA"]:
    if res[0] != "ligne avec taux": continue
    n, o_f = norme(sp), opt(sp)
    cible = ["SERVICES INFORMATIQUES AUX ORGANISATIONS OPTION"] if "SERVICES INFORMATIQUES" in n else ["CYBERSECURITE", "SYSTEMES NUMERIQUES"]
    L = [x for x in cfa.get(uai, []) if any(norme(x["libelle_formation"]).startswith(k) for k in cible) and "1ERE ANNEE" not in norme(x["libelle_formation"])]
    if o_f: L = [x for x in L if opt(x["libelle_formation"]) == o_f]
    if "SERVICES INFORMATIQUES" not in n:
        p = [x for x in L if norme(x["libelle_formation"]).startswith("CYBERSECURITE")]
        L = p if any(x["taux_emploi_6_mois"] or x["taux_emploi_12_mois"] or x["taux_poursuite_etudes"] for x in p) else [x for x in L if norme(x["libelle_formation"]).startswith("SYSTEMES")]
    k = "emploi (+ poursuite)" if emploi(L) else ("poursuite seule" if pours(L) else "rien")
    cnt[k] += 1
    det[fid] = [k, o_f, [(x["libelle_formation"], x["taux_emploi_6_mois"], x["taux_emploi_12_mois"], x["taux_poursuite_etudes"]) for x in L]]
out["app_40"] = dict(cnt); out["app_40_detail"] = det

# 4. Licences : comptes par mention et lignes nationales InserSup (promo 2024).
lic = Counter()
for f in F.values():
    if f["categorie"] == "licence":
        lic[f"{f['domaine']}|{f['type']}|{'|'.join(f['mentions'])}|{'I' if f['I'] else 'sans'}"] += 1
out["licences"] = dict(lic)
nat = {}
for r in lire(SUP):
    if r["uo_lib"] == "National" and r["type_diplome"] == "Licence générale" and r["promo"] in ("2023", "2024") and r["libelle_diplome"] in (
            "MATHEMATIQUES", "INFORMATIQUE", "MATHEMATIQUES ET INFORMATIQUE APPLIQUEES AUX SCIENCES HUMAINES ET SOCIALES", "Toute licence générale"):
        nat[f"{r['libelle_diplome']}|{r['promo']}"] = {k: r[k] for k in ("nb_sortants_12", "nb_poursuivants_12", "tx_sortants_en_emploi_sal_fr_6",
            "tx_sortants_en_emploi_sal_fr_12", "tx_sortants_en_emploi_sal_fr_18", "tx_sortants_en_emploi_stable_12", "salaire_q2_12")}
out["insersup_national_licence"] = nat
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
