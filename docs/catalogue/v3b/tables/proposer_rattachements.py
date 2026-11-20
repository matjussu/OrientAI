"""V3b couche 1 : PROPOSITION automatique des rattachements des 198 actions post-bac (classes D1, D2, N1, N2 de m7),
à relire ligne à ligne avant tout usage (CONCEPTION-couche-1.md, section 3 ; ordre 2026-11-16-1340, étape 2).

Lecture seule, gratuit. Entrées :
- `../mesures/m7_detail.json` (actions retenues, classe, candidates Parcoursup au même UAI et au même niveau) ;
- bruts Onisep et RNCP du 17/11 (`../mesures/communs.py`) ;
- catalogue Parcoursup 2026 (`data/raw/cartographie_parcoursup_2026.csv`) : `etab_nom` et `nm` nomment souvent le
  programme (« ESSEC Business School - Global BBA - track francophone ») ;
- open data Parcoursup 2025 (`data/raw/parcoursup_2025.csv`) : `lib_comp_voe_ins` (concours), `detail_forma` ;
- base servie du train 1 en lecture immuable (fichier 0cf2d76283bc) : intitulé, établissement, commune des fiches ;
- InserSup (`insersup_vises_2026-11-18.json`) : couples (établissement, diplôme), ligne candidate par les mots du
  libellé, au même UAI d'abord, sinon partout (cas ESSEC : UAI 0951214D dans InserSup, 0951266K à l'Onisep).

Ce que le script propose (jamais une décision) :
- `nomme` : la fiche nomme un programme (suffixe de `nm` ou de `etab_nom`, concours de 2025) qui partage un mot
  distinctif avec l'intitulé Onisep ou RNCP ;
- `nomme_autre` : la fiche nomme un programme sans mot commun, écartée de la proposition ;
- `sans_nom` : la fiche ne nomme aucun programme ;
- proposition de l'action : les `nomme` s'il y en a ; sinon `probable` si toutes les candidates sont `sans_nom` et
  qu'aucun autre diplôme du même lieu et du même niveau ne les réclame ; sinon `non_departage`.
Sortie : `proposition_rattachements.json`. Un compte nul fait échouer le script.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sqlite3
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
sys.path.insert(0, str(ICI.parent / "mesures"))
from communs import BRUTS, fiches_xml, for_id, lire_csv  # noqa: E402

BASE = Path.home() / "projets/_orientai-ref/train1-2026-11-17-d/base_etape_c.sqlite"
BASE_ATTENDUE = "0cf2d76283bc"
CATALOGUE = DEPOT / "data/raw/cartographie_parcoursup_2026.csv"
PSUP_2025 = DEPOT / "data/raw/parcoursup_2025.csv"
INSERSUP = BRUTS / "insersup_vises_2026-11-18.json"
SORTIE = ICI / "proposition_rattachements.json"

# Mots sans pouvoir de départage (présents dans presque tous les intitulés d'écoles ; relevés sur les intitulés m7).
VIDES = set("""de du des la le les l d et en a au aux un une pour sur avec par formation formations ecole ecoles
school business bac diplome diplomes etudes superieures superieur superieure niveau programme grande campus
bachelor bachelors sciences science management manager option parcours specialite track the of and in
commerce gestion international internationale internationaux cycle annee ans titre vise""".split())


def norme(t: str | None) -> str:
    t = unicodedata.normalize("NFKD", (t or "").lower())
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in t if not unicodedata.combining(c))).strip()


def mots(t: str | None) -> set[str]:
    # « programme grande école » nomme un programme (PGE) : ramené à son sigle avant de retirer les mots vides.
    t = re.sub(r"\bprogrammes? grandes? ecoles?\b", "pge", norme(t))
    t = re.sub(r"\binternational bba\b", "ibba", t)
    return {m for m in t.split() if m not in VIDES and len(m) > 1 and not m.isdigit()}


OUTILS_GRAMMAIRE = set("de du des la le les l d et en a au aux un une pour sur avec par the of and diplome".split())


def mots_pleins(t: str | None) -> set[str]:
    """Tous les mots sauf les mots grammaticaux : pour un test d'inclusion strict (« management » compte)."""
    return {m for m in norme(t).split() if m not in OUTILS_GRAMMAIRE and len(m) > 1}


def exige(n: int, quoi: str) -> None:
    if not n:
        raise SystemExit(f"compte nul : {quoi}")


def suffixe_programme(nm: str, fl: str) -> str:
    """Ce que `nm` ajoute à la filière (« ... Bac + 3 - BACHELOR BUSINESS » -> « BACHELOR BUSINESS »)."""
    nm, fl = (nm or "").strip(), (fl or "").strip()
    reste = nm[len(fl):] if fl and nm.startswith(fl) else ""
    return reste.strip(" -–")


def suffixe_etab(etab_nom: str, etab_base: str) -> str:
    """Ce que le nom d'établissement du catalogue ajoute (« ESSEC Business School - Global BBA - track francophone -
    Campus de Paris-Cergy (95) » -> « Global BBA - track francophone ») : segments entre tirets qui ne sont ni le nom
    de l'école ni un campus ou une ville entre parenthèses."""
    segs = [s.strip() for s in re.split(r"\s[-–]\s", etab_nom or "")]
    ecole = mots(etab_base)
    garde = [s for s in segs[1:] if not re.search(r"campus|\(\d", s, re.I) and not (mots(s) and mots(s) <= ecole)]
    return " - ".join(garde)


def main() -> None:
    from hashlib import sha256
    if not sha256(BASE.read_bytes()).hexdigest().startswith(BASE_ATTENDUE):
        raise SystemExit("base inattendue")
    m7 = json.loads((ICI.parent / "mesures/m7_detail.json").read_text(encoding="utf-8"))
    post = [a for a in m7 if a["classe"] in ("D1", "D2", "N1", "N2")]
    exige(len(post), "actions post-bac")
    # Une action Onisep peut être listée à deux lieux (4 cas, B524) : l'index par identifiant seul garde le dernier lieu
    # et prête son nom au premier (défaut vu par le relecteur, R-15 et R-28, 18/11). Index par (action, UAI).
    actions = {}
    for r in lire_csv("actions"):
        actions[(r["Action de Formation (AF) identifiant Onisep"], r["ENS code UAI"].strip())] = r
    xml = fiches_xml()

    def sigle(af: str) -> str:
        """Sigle de la fiche Onisep (1d) de la formation de l'action (« PGE »), vide si la fiche manque."""
        f = xml.get(for_id(next(r for (x, _), r in actions.items() if x == af)["FOR URL et ID Onisep"]))
        return (f.findtext("sigle") or "").strip() if f is not None else ""

    con = sqlite3.connect(f"file:{BASE}?immutable=1", uri=True)
    base = {}
    for id_, intit, etab, uai, statut, typ, fil, lien in con.execute(
            "SELECT id, intitule, etablissement, uai, statut, type_libelle, filiere, lien_officiel FROM formation "
            "WHERE espace IN ('psup','psup_app')"):
        base[id_] = {"intitule": intit, "etablissement": etab, "uai": uai, "statut": statut, "type": typ,
                     "filiere": fil, "lien": lien}
    communes = {i: c for i, c in con.execute("SELECT id, commune FROM lieu WHERE rang = 0")}
    places = {i: v for i, v in con.execute(
        "SELECT id, valeur_num FROM valeur WHERE champ = 'places' AND session = '2025' AND statut = 'disponible'")}
    exige(len(base), "fiches Parcoursup de la base")

    with open(CATALOGUE, encoding="utf-8-sig", newline="") as f:
        cat = {r["gta"]: r for r in csv.DictReader(f, delimiter=";")}
    with open(PSUP_2025, encoding="utf-8-sig", newline="") as f:
        p25 = {r["cod_aff_form"]: r for r in csv.DictReader(f, delimiter=";")}
    exige(len(cat), "catalogue 2026")

    def source_fiche(fid: str) -> dict:
        code = fid.split(":", 1)[1]
        b, c, p = base.get(fid, {}), cat.get(code, {}), p25.get(code, {})
        prog = " | ".join(x for x in (suffixe_programme(c.get("nm"), c.get("fl")),
                                       suffixe_etab(c.get("etab_nom"), b.get("etablissement")),
                                       p.get("detail_forma") or "") if x)
        concours = (p.get("lib_comp_voe_ins") or "").split(" - ")[0] if " - " in (p.get("lib_comp_voe_ins") or "") else ""
        return {"id": fid, "intitule_base": b.get("intitule"), "etablissement_base": b.get("etablissement"),
                "uai": b.get("uai"), "commune": communes.get(fid), "filiere_base": b.get("filiere"),
                "catalogue_2026": {k: c.get(k) for k in ("etab_nom", "nm", "fl", "aut", "etab_url")} if c else None,
                "open_data_2025": {k: p.get(k) for k in ("lib_comp_voe_ins", "fil_lib_voe_acc", "detail_forma",
                                                           "capa_fin")} if p else None,
                "places_2025": places.get(fid), "fiche_officielle": b.get("lien"),
                "programme_nomme": prog, "concours_2025": concours}

    # Lieu et niveau -> actions, pour le « réclamé par un autre diplôme ».
    groupe = defaultdict(list)
    for a in post:
        groupe[(a["uai"], a["sortie"])].append(a["AF"])

    # InserSup : un couple (établissement, diplôme), son dernier libellé, ses promotions et son type.
    ins = json.loads(INSERSUP.read_text(encoding="utf-8"))
    couples = {}
    for r in ins:
        k = (r["etablissement"], r["diplome"])
        c = couples.setdefault(k, {"uai": r["etablissement"], "diplome": r["diplome"], "uo_lib": r["uo_lib"],
                                   "libelle": r["libelle_diplome"], "types": set(), "promos": set(), "inf": set()})
        c["types"].add(r["type_diplome_long"])
        c["promos"].update(r["promo"] or [])
        if r.get("inf"):
            c["inf"].add(r["inf"])
    exige(len(couples), "couples InserSup")
    niv = {"Diplôme visé niveau bac + 3": {3}, "Diplôme visé niveau bac + 3 ou bac + 4 grade licence": {3, 4},
           "Diplôme visé niveau bac + 4": {4}, "Diplôme visé niveau bac + 5": {5},
           "Diplôme visé niveau bac + 5 grade master": {5}}

    def ecole(a: dict) -> set[str]:
        """Mots du nom de l'école : nom du lieu Onisep et étiquette entre parenthèses de l'intitulé (« (ESSEC) »)."""
        tag = re.findall(r"\(([^)]*)\)", a["intitule_onisep"])
        return (mots(actions[(a["AF"], a["uai"])]["Lieu d'enseignement (ENS) libellé"]) | set().union(*(mots(x) for x in tag))) \
            - {"ecole", "institut"}

    def insersup(a: dict) -> list[dict]:
        cles = mots(a["intitule_onisep"]) | mots(a["rncp_intitule"])
        rn, ec = mots_pleins(a["rncp_intitule"]), ecole(a)
        out = []
        for c in couples.values():
            nivs = set().union(*(niv[t] for t in c["types"]))
            if a["sortie"] not in nivs:
                continue
            communs_ = cles & mots(c["libelle"])
            meme = c["uai"] == a["uai"]
            lib = mots_pleins(c["libelle"]) | mots(c["uo_lib"])
            inclus = bool(rn) and rn <= mots_pleins(c["libelle"])
            if meme or (inclus and ec & lib) or len(communs_) >= 2:
                out.append({"uai": c["uai"], "meme_uai": meme, "diplome": c["diplome"], "uo_lib": c["uo_lib"],
                            "libelle": c["libelle"], "types": sorted(c["types"]), "promos": sorted(c["promos"]),
                            "inf": sorted(c["inf"]), "mots_communs": sorted(communs_), "titre_rncp_inclus": inclus})
        out.sort(key=lambda x: (not x["meme_uai"], -len(x["mots_communs"])))
        return out[:6]

    # N1, N2 : fiches du catalogue de la même commune dont le nom partage un mot avec le nom du lieu Onisep.
    def voisines(a: dict) -> list[str]:
        r = actions[(a["AF"], a["uai"])]
        cle = mots(r["Lieu d'enseignement (ENS) libellé"])
        out = []
        for code, c in cat.items():
            if norme(c.get("commune")) == norme(a["commune"]) and cle & mots(c.get("etab_nom")):
                if f"psup:{code}" in base:
                    out.append(f"psup:{code}")
        return out

    # UAI des certificateurs RNCP : SIREN du certificateur (export RNCP) -> UAI de même SIREN (structures Onisep 1c).
    def siren(x: str | None) -> str:
        return re.sub(r"\D", "", x or "")[:9]
    uai_par_siren = defaultdict(set)
    for st in lire_csv("structures"):
        if st["code UAI"].strip() and siren(st["n° SIRET"]):
            uai_par_siren[siren(st["n° SIRET"])].add(st["code UAI"].strip())
    cert_siren = defaultdict(set)
    for r in lire_csv("rncp_certificateurs"):
        cert_siren[r["Numero_Fiche"]].add(siren(r["Siret_Certificateur"]))

    def choix_insersup(a: dict, ins_l: list[dict]) -> dict:
        """Ligne InserSup proposée : titre RNCP inclus dans le libellé, au même UAI (portée « lieu »), sinon à l'UAI
        d'un certificateur RNCP (portée « école certificatrice, tous lieux ») ; plusieurs codes au même UAI : celui
        de la promotion la plus récente. Aucune : « aucune »."""
        cert = set().union(*(uai_par_siren.get(x, set()) for x in cert_siren.get(a["rncp"], set()) if x))
        incl = [x for x in ins_l if x["titre_rncp_inclus"]]
        for portee, garde in (("lieu", [x for x in incl if x["meme_uai"]]),
                              ("ecole_certificatrice", [x for x in incl if x["uai"] in cert])):
            if garde:
                g = max(garde, key=lambda x: (x["promos"][-1] if x["promos"] else ""))
                return {"portee": portee, "uai": g["uai"], "diplome": g["diplome"], "libelle": g["libelle"],
                        "promos": g["promos"], "autres_codes": [x["diplome"] for x in garde if x is not g]}
        return {"portee": "aucune", "uais_certificateurs": sorted(cert),
                "lignes_incluses_ailleurs": [(x["uai"], x["diplome"]) for x in incl]}

    lignes = []
    for a in post:
        r = actions[(a["AF"], a["uai"])]
        cles = mots(a["intitule_onisep"]) | mots(a["rncp_intitule"]) | mots(sigle(a["AF"]))
        # Nom commercial lu dans InserSup : une ligne du même niveau dont le libellé contient TOUS les mots
        # distinctifs de l'intitulé RNCP (ex. « ... MANAGEMENT INTERNATIONAL (GLOBAL BBA) DE L'ESSEC ») prête ses
        # mots en plus. Trace dans `insersup_nom`.
        ins_l = insersup(a)
        forts = [x for x in ins_l if x["titre_rncp_inclus"] and (x["meme_uai"] or ecole(a) & mots(x["libelle"]))]
        ajout = (set().union(*(mots(x["libelle"]) for x in forts)) - cles - ecole(a)) if forts else set()
        cles |= ajout
        cands = [c["id"] for c in a["candidats"]] or voisines(a)
        evals = []
        for fid in cands:
            s = source_fiche(fid)
            # Mots de lieu (commune de la fiche et de l'action, « distanciel ») : jamais un nom de programme.
            geo = mots(s["commune"]) | mots(a["commune"]) | {"distanciel", "entierement", "arrondissement", "paris"}
            nommes = mots(s["programme_nomme"]) - geo
            communs_ = sorted(cles & nommes)
            etat = "nomme" if communs_ else "nomme_autre" if nommes else "sans_nom"
            evals.append({**s, "etat": etat, "mots_communs": communs_})
        meilleur = max((len(e["mots_communs"]) for e in evals), default=0)
        nom = [e["id"] for e in evals if e["etat"] == "nomme" and len(e["mots_communs"]) == meilleur]
        seule = len(groupe[(a["uai"], a["sortie"])]) == 1
        if a["classe"] in ("N1", "N2"):
            prop, ret = ("a_relire_autre_uai_ou_niveau" if evals else "aucune"), []
        elif nom:
            prop, ret = "nomme", nom
        elif evals and all(e["etat"] == "sans_nom" for e in evals) and seule:
            prop, ret = "probable", [e["id"] for e in evals]
        else:
            prop, ret = "non_departage", []
        lignes.append({
            "AF": a["AF"], "classe": a["classe"], "lieu": a["lieu"], "uai": a["uai"], "commune": a["commune"],
            "statut": a["statut"], "intitule_onisep": a["intitule_onisep"], "sortie": a["sortie"], "duree": a["duree"],
            "sigle_onisep": sigle(a["AF"]), "rncp": a["rncp"], "rncp_type": a["rncp_type"], "rncp_intitule": a["rncp_intitule"],
            "rncp_fin": a["rncp_fin"], "certificateurs": a["certificateurs"], "cout_texte": a["cout_texte"],
            "onisep_page": r.get("AF page web") or r.get("FOR URL et ID Onisep"),
            "autres_diplomes_meme_lieu_niveau": [x for x in groupe[(a["uai"], a["sortie"])] if x != a["AF"]],
            "candidates": evals, "proposition": prop, "retenues_proposees": ret, "insersup": ins_l,
            "insersup_nom": [{"uai": x["uai"], "diplome": x["diplome"], "libelle": x["libelle"]} for x in forts],
            "mots_ajoutes_par_insersup": sorted(ajout), "insersup_propose": choix_insersup(a, ins_l)})

    # Une fiche proposée à deux diplômes : elle va à celui qui la nomme le mieux (plus de mots communs) ; à égalité,
    # conflit, à trancher à la relecture (contrôle bloquant T-V3B-RATTACHE).
    score = {(l["AF"], c["id"]): len(c["mots_communs"]) for l in lignes for c in l["candidates"]}
    par_fiche = defaultdict(list)
    for l in lignes:
        for f in l["retenues_proposees"]:
            par_fiche[f].append(l["AF"])
    for l in lignes:
        garde = []
        for f in l["retenues_proposees"]:
            rivaux = [x for x in par_fiche[f] if x != l["AF"]]
            if any(score.get((x, f), 0) > score.get((l["AF"], f), 0) for x in rivaux):
                continue        # un autre diplôme la nomme mieux
            garde.append(f)
        if l["proposition"] == "nomme" and not garde:
            l["proposition"] = "non_departage"
        l["retenues_proposees"] = garde
    par_fiche = defaultdict(list)
    for l in lignes:
        for f in l["retenues_proposees"]:
            par_fiche[f].append(l["AF"])
    for l in lignes:
        l["conflits"] = {f: [x for x in par_fiche[f] if x != l["AF"]] for f in l["retenues_proposees"]
                         if len(par_fiche[f]) > 1}
    bilan = {"actions": len(lignes), "propositions": dict(Counter(l["proposition"] for l in lignes)),
             "lignes_en_conflit": sum(1 for l in lignes if l["conflits"]),
             "avec_ligne_insersup_meme_uai": sum(1 for l in lignes if any(x["meme_uai"] for x in l["insersup"])),
             "avec_ligne_insersup_autre_uai": sum(1 for l in lignes if l["insersup"]
                                                   and not any(x["meme_uai"] for x in l["insersup"])),
             "entrees": {"m7_detail": hashlib.sha256((ICI.parent / "mesures/m7_detail.json").read_bytes()).hexdigest()[:12],
                         "catalogue_2026": hashlib.sha256(CATALOGUE.read_bytes()).hexdigest()[:12],
                         "parcoursup_2025": hashlib.sha256(PSUP_2025.read_bytes()).hexdigest()[:12],
                         "insersup": hashlib.sha256(INSERSUP.read_bytes()).hexdigest()[:12], "base": BASE_ATTENDUE}}
    SORTIE.write_text(json.dumps({"bilan": bilan, "lignes": lignes}, ensure_ascii=False, indent=1) + "\n",
                      encoding="utf-8")
    print(json.dumps(bilan, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
