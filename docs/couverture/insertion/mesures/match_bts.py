"""Remesure du 12/10 (base 3b0cd297de49) : fiches BTS maths/info/santé sans taux contre InserJeunes, par UAI + spécialité.
Jeux : lycée = brut de la construction (sha 54543bde79c2), CFA = téléchargé le 12/10 (raw/inserjeunes_cfa_bts.csv).
Témoin positif : les fiches qui ONT un taux en base, même méthode, même jeu. Lecture seule, aucun réseau.
Usage : python3 -I match_bts.py <base> <fiches.json> <lycee.csv> <cfa.csv> <sortie.json>"""
import csv, json, re, sqlite3, sys, unicodedata, hashlib
from collections import Counter, defaultdict

BASE, FICHES, LYC, CFA, OUT = sys.argv[1:6]
ANNEE = "cumul 2023-2024"

def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()

def norme(t):
    s = unicodedata.normalize("NFKD", t or "")
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).upper()
    return " ".join(re.findall(r"[A-Z0-9]+", s))

def famille(lib):
    n = norme(lib)
    opt = re.search(r"\bOPTION ([AB])\b", n)
    opt = opt.group(1) if opt else None
    if "SERVICES INFORMATIQUES AUX ORGANISATIONS" in n: return ("SIO", None)  # options fusionnées, comme la clé de prod (OPTION retirée)
    if "CYBERSECURITE" in n: return ("CIEL", opt)
    if "SYSTEMES NUMERIQUES" in n: return ("SN", opt)
    if "BIOLOGIE MEDICALE" in n: return ("ABM" if "ANALYSES" in n else "BM", None)
    if "DIETETIQUE" in n: return ("DIET_N" if "NUTRITION" in n else "DIET", None)
    if "OPTICIEN" in n: return ("OL", None)
    if "PROTHESISTE DENTAIRE" in n: return ("PD", None)
    return (n[:50], opt)

PRED = {"CIEL": "SN", "BM": "ABM", "DIET_N": "DIET"}   # BM et DIET_N : SUPPOSÉS ici, à établir par l'arrêté

def charge(p):
    idx, n, libs = defaultdict(list), 0, Counter()
    with open(p, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter=";"):
            if r["annee"] != ANNEE: continue
            n += 1
            fam = famille(r["libelle_formation"])
            idx[(r["uai"], fam)].append(r)
            if fam[0] in ("SIO","CIEL","SN","ABM","BM","DIET","DIET_N","OL","PD"): libs[(fam[0], r["libelle_formation"])] += 1
    return idx, n, libs

def a_taux(r): return any((r.get(k) or "").strip() not in ("", "nd") for k in ("taux_emploi_6_mois", "taux_emploi_12_mois", "taux_poursuite_etudes"))

def cherche(idx, uai, fam):
    lg = idx.get((uai, fam), [])
    if lg: return ("ligne avec taux" if any(map(a_taux, lg)) else "ligne sans taux", "propre")
    if fam[0] in PRED:
        lg = idx.get((uai, (PRED[fam[0]], fam[1])), [])
        if lg: return ("ligne avec taux" if any(map(a_taux, lg)) else "ligne sans taux", "prédécesseur")
    return ("aucune ligne", "UAI présent pour d'autres BTS" if any(k[0] == uai for k in idx) else "UAI absent du jeu")

c = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
row = {r[0]: r for r in c.execute("select id, uai, specialite, apprentissage, intitule, etablissement from formation")}
B = json.load(open(FICHES))["fiches"]
lyc, nl, libs_l = charge(LYC); cfa, nc, libs_c = charge(CFA)
print(f"base {sha(BASE)[:12]} | lycée {sha(LYC)[:12]} {nl} lignes {ANNEE} | CFA {sha(CFA)[:12]} {nc} lignes")
print("libellés lycée:", sorted(libs_l.items())); print("libellés CFA:", sorted(libs_c.items()))
G = {
 "T_info_scol_avec": (lambda f: f["domaine"]=="info" and f["categorie"]=="BTS" and f["I"], lyc),
 "T_sante_scol_avec": (lambda f: f["domaine"]=="sante" and f["categorie"]=="BTS" and f["I"], lyc),
 "info_scol_sans": (lambda f: f["domaine"]=="info" and f["categorie"]=="BTS" and not f["I"] and f["id"].startswith("psup:"), lyc),
 "sante_scol_sans": (lambda f: f["domaine"]=="sante" and f["categorie"]=="BTS" and not f["I"], lyc),
 "info_app_sans_CFA": (lambda f: f["domaine"]=="info" and f["categorie"]=="BTS" and not f["I"] and f["id"].startswith("psup_app:"), cfa),
 "info_app_sans_lycee": (lambda f: f["domaine"]=="info" and f["categorie"]=="BTS" and not f["I"] and f["id"].startswith("psup_app:"), lyc),
 "maths_BTS": (lambda f: f["domaine"]=="maths" and f["categorie"]=="BTS", lyc),
}
out = {"base": sha(BASE), "lycee": sha(LYC), "cfa": sha(CFA), "groupes": {}, "fiches": {}}
for nom, (garde, idx) in G.items():
    res, par = Counter(), Counter()
    for f in B:
        if not garde(f): continue
        _, uai, spec, app, intit, etab = row[f["id"]]
        fam = famille(spec); r = cherche(idx, uai, fam)
        res[r] += 1; par[(fam[0], r[0], r[1])] += 1
        out["fiches"].setdefault(nom, []).append([f["id"], uai, spec, list(r)])
    print(f"\n{nom} : {sum(res.values())}")
    for k, v in sorted(par.items()): print("   ", v, k)
    out["groupes"][nom] = {" | ".join(k): v for k, v in par.items()}
json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=1)
