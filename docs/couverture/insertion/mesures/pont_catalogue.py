"""Cause des BTS info en apprentissage sans ligne CFA (12/10) et pont par le catalogue des formations en apprentissage.
Pour chaque fiche psup_app de BTS info (base 3b0cd297de49) : son UAI Parcoursup (cod_uai) est cherché comme UAI de LIEU
de formation OU de formateur dans le catalogue (le lieu est vide pour 536 formations publiées sur 1 169) (même famille SIO / CIEL-SN, même option si la fiche en a une) ; on en tire l'UAI du
formateur et du gestionnaire ; puis la ligne InserJeunes CFA (cumul 2023-2024) sous l'UAI direct, du formateur ou du
gestionnaire, même famille (SIO ; CIEL sinon SN prédécesseur), lignes « 1re année » écartées.
Témoin positif : les 40 fiches rapprochées en direct. Piège mesuré : nombre de lieux servis par le formateur et par le
gestionnaire (une ligne d'un CFA à plusieurs lieux décrit tous ses lieux ensemble).
    python3 -I pont_catalogue.py <base> <match_bts.json> <cfa.csv> <catalogue.json> > pont_catalogue.json"""
import csv, json, re, sqlite3, sys, unicodedata, hashlib
from collections import Counter, defaultdict
BASE, MATCH, CFA, CAT = sys.argv[1:5]
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()[:12]
def norme(t):
    s = unicodedata.normalize("NFKD", t or ""); s = "".join(ch for ch in s if not unicodedata.combining(ch)).upper()
    return " ".join(re.findall(r"[A-Z0-9]+", s))
def fam(t):
    n = norme(t)
    if "1ERE ANNEE" in n: return None
    o = re.search(r"\bOPTION ([AB])\b", n); o = o.group(1) if o else None
    if "SERVICES INFORMATIQUES AUX ORGANISATIONS" in n: return ("SIO", o)
    if "CYBERSECURITE" in n: return ("CIEL", o)
    if "SYSTEMES NUMERIQUES" in n: return ("SN", o)
    return None
def taux(r): return {k: r[k] for k in ("taux_emploi_6_mois", "taux_emploi_12_mois", "taux_poursuite_etudes") if r[k] not in ("", "nd")}
cfa = defaultdict(list)
for r in csv.DictReader(open(CFA, encoding="utf-8-sig"), delimiter=";"):
    f = fam(r["libelle_formation"])
    if r["annee"] == "cumul 2023-2024" and f: cfa[r["uai"]].append((f, r))
cat = json.load(open(CAT))["formations"]
par_lieu = defaultdict(list); lieux_formateur = defaultdict(set); lieux_gest = defaultdict(set)
for x in cat:
    f = fam(x["intitule_long"])
    if not f or not x["published"]: continue
    lieu = x["etablissement_lieu_formation_uai"]
    par_lieu[lieu].append((f, x))
    if x["etablissement_formateur_uai"] and x["etablissement_formateur_uai"] != lieu:
        par_lieu[x["etablissement_formateur_uai"]].append((f, x))  # l'UAI Parcoursup est souvent celui du formateur
    if x["etablissement_formateur_uai"]: lieux_formateur[(x["etablissement_formateur_uai"], f[0])].add(lieu)
    if x["etablissement_gestionnaire_uai"]: lieux_gest[(x["etablissement_gestionnaire_uai"], f[0])].add(lieu)
c = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
spec = {r[0]: (r[1], r[2]) for r in c.execute("select id, uai, specialite from formation")}
m = json.load(open(MATCH))

def lignes(uai, f):
    """Lignes CFA de la famille (option respectée si connue) ; CIEL : propres si un taux, sinon SN."""
    L = cfa.get(uai, [])
    def de(fa): return [r for g, r in L if g[0] == fa and (f[1] is None or g[1] in (None, f[1]))]
    if f[0] == "CIEL":
        p = de("CIEL")
        return (p, "propre") if any(taux(r) for r in p) else (de("SN"), "SN prédécesseur")
    return de(f[0]), "propre"

res, det, temoin, piege = Counter(), {}, Counter(), Counter()
for fid, uai, sp, r0 in m["fiches"]["info_app_sans_CFA"]:
    f = fam(sp) or ("?", None)
    direct, nat_d = lignes(uai, f)
    entrees = [x for g, x in par_lieu.get(uai, []) if g[0] in ({"CIEL", "SN"} if f[0] == "CIEL" else {f[0]}) and (f[1] is None or g[1] in (None, f[1]))]
    form = sorted({x["etablissement_formateur_uai"] for x in entrees if x["etablissement_formateur_uai"]})
    gest = sorted({x["etablissement_gestionnaire_uai"] for x in entrees if x["etablissement_gestionnaire_uai"]})
    if any(taux(r) for r in direct): voie = "direct"
    else:
        voie = None
        for nom, U in (("formateur", form), ("gestionnaire", gest)):
            for u in U:
                if u != uai and any(taux(r) for r in lignes(u, f)[0]):
                    voie = voie or f"par le {nom}"
        if voie is None:
            if not entrees: voie = "lieu absent du catalogue"
            elif any(lignes(u, f)[0] for u in set(form + gest + [uai])): voie = "ligne CFA sans taux (non diffusée)"
            elif any(u in cfa for u in set(form + gest + [uai])): voie = "CFA dans InserJeunes, pas ce BTS"
            else: voie = "aucun UAI du catalogue dans InserJeunes"
    res[(f[0], voie)] += 1
    if r0[0] == "ligne avec taux":
        temoin[("catalogue trouve le lieu" if entrees else "lieu absent du catalogue",
                "formateur = UAI Parcoursup" if uai in form else "formateur différent", voie)] += 1
    if voie.startswith("par le"):
        u = (form if "formateur" in voie else gest)
        piege[(voie, "un seul lieu" if all(len((lieux_formateur if "formateur" in voie else lieux_gest)[(x, "CIEL" if f[0] == "CIEL" else f[0])]) <= 1 for x in u) else "plusieurs lieux")] += 1
    det[fid] = {"uai": uai, "famille": f, "voie": voie, "formateurs": form, "gestionnaires": gest}
out = {"empreintes": {"base": sha(BASE), "cfa": sha(CFA), "catalogue": sha(CAT)},
       "voies": {" | ".join(map(str, k)): v for k, v in sorted(res.items())},
       "temoin_40_direct": {" | ".join(k): v for k, v in temoin.items()},
       "piege_lieux_multiples": {" | ".join(k): v for k, v in piege.items()}, "detail": det}
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
