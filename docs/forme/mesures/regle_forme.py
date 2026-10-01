"""Règle de forme des réponses rejouée HORS LIGNE (ordre 2026-10-01-1630, faisabilité du lot 1 « forme »).

Aucun appel : lit des réponses déjà produites (results/multiversion/) et la base C. Usage :

    python docs/forme/mesures/regle_forme.py            # écrit docs/forme/mesures/regle_forme.json et imprime les comptes

Règle rejouée (proposée par Jarvis, appliquée par le code et non par le prompt) :
    0 formation citée -> texte seul ; 1 à 5 -> liste compacte ; 6 ou plus -> tableau.

« Formations citées » se mesure de trois façons, côte à côte (plan validé par Jarvis le 01/10) :
    (a) porteurs bruts : ids de tous les porteurs des chiffres adossés de la vérification finale (le critère de Jarvis) ;
    (b) porteurs de portée « formation » (base C, table valeur), et pour un chiffre à plusieurs porteurs, seulement ceux
        dont la formation est nommée dans la ligne du chiffre ;
    (c) (b) + les formations rendues par les outils de la conversation, nommées dans une ligne de la réponse sans
        chiffre adossé (« en passant »).

La correspondance de noms (`nomme`) est une heuristique : sa précision est contrôlée à la main sur un échantillon
(`--echantillon`), voir docs/forme/FAISABILITE-forme.md.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sqlite3
import sys
import unicodedata
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2 import verificateur as vf  # noqa: E402  (lexique d'absence de la prod, sans appel)

BASE = RACINE / "data/processed/base_etape_c.sqlite"
R = RACINE / "results/multiversion"
CORPUS = {
    # Référence : le cerveau servi en prod (src/api/v2.py, VERSION = "v2e5"). Le palier 0 (9 tours de mise au point,
    # palier0/) est exclu : les 4 fichiers ci-dessous sont les runs de l'étape 5 cités par son RAPPORT.md.
    "v2e5": [R / "2026-09-27_v2e5/v2e5__g5.jsonl", R / "2026-09-27_v2e5/v2e5__gatef.jsonl",
             R / "2026-09-27_v2e5/v2e5__lot0.jsonl", R / "2026-09-27_v2e5/v2e5__vertical.jsonl"],
    # Les 213 réponses comptées par Jarvis (ordre, section Contexte).
    "v2e6": [R / "2026-09-27_v2e6/v2e6__vertical.jsonl", R / "2026-09-27_v2e6/v2e6__lot0.jsonl",
             R / "2026-09-27_v2e6/palier1bis/v2e6__gatef.jsonl", R / "2026-09-27_v2e6/passage2/v2e6__g6.jsonl"],
    # Banc apparié : les 45 mêmes tours G5 joués en v2e6 (comparaison avec v2e5__g5).
    "v2e6_g5": [R / "2026-09-27_v2e5/v2e6__g5.jsonl"],
}
PREFIXES_FORMATION = ("psup:", "psup_app:", "mm:")
LONGUE = 20  # « très longues listes (22 et 34) » de l'ordre : seuil de regroupement par établissement

# ───────────────────────────── Noms ─────────────────────────────

_VIDES = set("""de des du la le les l d et en au aux a sur pour par avec dans un une son sa ses site campus
parcours mention option voie specialite formation formations diplome national etat grade cursus annee annees
""".split())
# Mots de type : ils distinguent un BUT d'une licence dans la même ville, mais ne nomment pas la spécialité.
TYPES = {
    "bts": {"bts"}, "but": {"but", "iut"}, "licence": {"licence", "licences", "l1"}, "cpge": {"cpge", "prepa", "classe"},
    "cupge": {"cupge", "prepa"}, "master": {"master", "masters"}, "pass": {"pass"}, "las": {"las"},
    "ifsi": {"ifsi", "infirmier", "infirmiere", "soins"}, "diplome_sante": set(), "ecole_ingenieur": {"ingenieur", "ingenieurs", "ecole"},
    "titre_pro": set(), "autre": set(),
}
_GENERIQUES = _VIDES | {"universite", "lycee", "institut", "ecole", "iut", "prive", "public", "superieur", "superieure",
                        "national", "nationale", "centre", "saint", "sainte", "general", "technologique", "polyvalent",
                        "professionnel", "academie", "faculte", "ufr", "sous", "contrat", "apprentissage", "ifsi",
                        "sante", "acces", "specifique", "portail", "double", "licence", "but", "bts", "cpge", "master",
                        "groupe", "pole", "hospitalier", "hospitaliere", "universitaire", "chu", "soins", "infirmiers",
                        "infirmier", "aide", "soignants", "cfa", "formations", "enseignement", "superieur", "alternance"}
_ALTERNANCE = re.compile(r"\b(apprentissage|alternance|alternant)", re.IGNORECASE)


def norm(s: str | None) -> str:
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def jetons(s: str | None) -> set[str]:
    return {t for t in norm(s).split() if len(t) >= 3 and t not in _VIDES}


def mots_de_communes(c: sqlite3.Connection) -> set[str]:
    """Communes d'un seul mot (« rennes », « lyon ») : dans un nom d'établissement, elles désignent une ville, pas
    l'établissement (« ESUP Rennes » est à Saint-Jacques-de-la-Lande, « UPEC » n'est pas « Paris »)."""
    return {n for (n,) in ((norm(x),) for (x,) in c.execute("select nom from commune")) if n and " " not in n}


def charger_fiches(ids: set[str]) -> dict[str, dict]:
    c = sqlite3.connect(BASE)
    villes = mots_de_communes(c)
    out = {}
    for i in ids:
        r = c.execute("select f.id, f.espace, f.identifiant_source, f.intitule, f.etablissement, f.uai, f.type, "
                      "f.specialite, f.lien_officiel, l.commune from formation f left join lieu l on l.id = f.id "
                      "and l.rang = 1 where f.id = ?", (i,)).fetchone()
        if not r:
            continue
        k = ["id", "espace", "identifiant_source", "intitule", "etablissement", "uai", "type", "specialite", "lien",
             "commune"]
        f = dict(zip(k, r))
        cœur = re.sub(r"^\s*[^-]+-\s*", "", f["intitule"]) if " - " in f["intitule"] else f["intitule"]
        f["distinctifs"] = (jetons(cœur) | jetons(f["specialite"])) - _GENERIQUES - TYPES.get(f["type"], set())
        f["commune_n"] = norm(f["commune"])
        # Mots propres à l'établissement, sans ceux de la commune : « Ynov Campus - Rennes » -> {ynov}. Sinon toute
        # formation de Rennes serait nommée par une ligne sur un autre lycée de Rennes (contrôle manuel du 01/10).
        f["etab"] = jetons(f["etablissement"]) - _GENERIQUES - set(f["commune_n"].split()) - villes
        f["apprentissage"] = f["espace"] == "psup_app"
        out[i] = f
    return out


def portee(c: sqlite3.Connection, id_: str, cle: str) -> str | None:
    champ, _, session = cle.partition("@")
    r = c.execute("select portee from valeur where id = ? and champ = ? and session = ?", (id_, champ, session)).fetchone()
    return r[0] if r else None


COUVERTURE = 0.6


def nomme(f: dict, ligne: str) -> bool:
    """La ligne nomme-t-elle CETTE formation ? Type + lieu + au moins 60 % des mots distinctifs de son intitulé.

    Lieu : un mot propre de l'établissement s'il en a, sinon la commune. Seuils fixés après le premier contrôle manuel
    (01/10, 25 couples, 3 à 6 justes avec « un mot distinctif sur N » et « commune ou mot d'établissement »)."""
    n = f" {norm(ligne)} "
    toks = set(n.split())
    alias = TYPES.get(f["type"], set())
    type_ok = not alias or bool(alias & toks) or (f["type"] == "pass" and "acces specifique sante" in n)
    lieu_ok = bool(f["etab"] & toks) if f["etab"] else bool(f["commune_n"]) and f" {f['commune_n']} " in n
    if bool(_ALTERNANCE.search(ligne)) != f["apprentissage"]:
        return False        # « BTS SIO en apprentissage, Lycée Gustave Eiffel » ne nomme pas le BTS SIO sous statut scolaire
    d = f["distinctifs"]
    spec_ok = not d or len(d & toks) >= max(1, round(COUVERTURE * len(d) + 0.4999))
    return type_ok and lieu_ok and spec_ok


# ───────────────────────────── Une réponse ─────────────────────────────

_TABLEAU_MD = re.compile(r"^\s*\|.*\|\s*$")
_SEPARATEUR = re.compile(r"^\s*\|?\s*:?-{3,}")


def lignes(texte: str) -> list[str]:
    return [l for l in (texte or "").split("\n") if l.strip()]


def classe(n: int) -> str:
    return "texte" if n == 0 else "liste" if n <= 5 else "tableau"


def analyser(d: dict, base: sqlite3.Connection, fiches: dict[str, dict]) -> dict:
    t = d.get("trace") or {}
    texte = d.get("answer") or ""
    adosses = (t.get("verification_finale") or {}).get("adosses") or []
    a, b, b_max, ambigus_non_resolus, nationaux = set(), set(), set(), 0, 0
    for c in adosses:
        ids = {p["id"] for p in c["porteurs"]}
        a |= ids
        form = {i for i in ids if i.startswith(PREFIXES_FORMATION)
                and portee(base, i, next(p["cle"] for p in c["porteurs"] if p["id"] == i)) == "formation"}
        if ids and not form:
            nationaux += 1
        if len(form) == 1:
            b |= form
        elif form:
            nommees = {i for i in form if i in fiches and nomme(fiches[i], c["ligne"])}
            b |= nommees
            b_max |= nommees or form          # borne haute : tous les candidats d'un chiffre non départagé
            ambigus_non_resolus += not nommees
        if len(form) == 1:
            b_max |= form
    rendus = {i for i in (t.get("ids_rendus_conversation") or []) if i.startswith(PREFIXES_FORMATION)}
    rendus_tour, lues = set(), set()
    for o in t.get("outils") or []:
        rendus_tour |= {i for i in o.get("ids_rendus") or [] if i.startswith(PREFIXES_FORMATION)}
        if o.get("nom") in ("lire_fiche", "comparer") and not o.get("erreur"):
            args = o.get("arguments") if isinstance(o.get("arguments"), dict) else {}
            lues |= {str(i) for i in (args.get("ids") or ([args["id"]] if args.get("id") else []))}
    rendus |= rendus_tour
    en_passant = {i for i in rendus - b if i in fiches and any(nomme(fiches[i], l) for l in lignes(texte))}
    cc = set(b) | en_passant
    espaces_b = {fiches[i]["espace"] for i in cc if i in fiches}
    outils = [o["nom"] for o in t.get("outils") or [] if o.get("execute", True)]
    md = [l for l in lignes(texte) if _TABLEAU_MD.match(l)]
    return {
        "version": d.get("version"), "banc": d.get("banc"), "id": d["id"], "turn": d.get("turn"),
        "question": d.get("question"),
        "court_circuit": bool(t.get("court_circuit")), "secours": t.get("secours") or "aucun",
        "n_a": len(a), "n_b": len(b), "n_b_max": len(b_max), "n_c": len(cc),
        "classe_b_max": classe(len(b_max)), "classe_b_stable": classe(len(b)) == classe(len(b_max)),
        "fiches_rendues_tour": len(rendus_tour), "fiches_lues_tour": len(lues),
        "classe_a": classe(len(a)), "classe_b": classe(len(b)), "classe_c": classe(len(cc)),
        "ids_b": sorted(b), "ids_en_passant": sorted(en_passant),
        "ambigus_non_resolus": ambigus_non_resolus, "chiffres_sans_porteur_formation": nationaux,
        "melange_psup_mm": {"psup", "mm"} <= {e.replace("psup_app", "psup") for e in espaces_b},
        "longue": len(cc) >= LONGUE,
        "absence": vf.absences(texte),
        "tableau_markdown": len(md) >= 2 and any(_SEPARATEUR.match(l) for l in md),
        "outils": outils, "etapes": t.get("etapes") or [],
        "nb_rendus": len(rendus),
    }


def charger(nom: str) -> list[dict]:
    out = []
    for f in CORPUS[nom]:
        out += [json.loads(l) for l in f.open(encoding="utf-8")]
    return out


def ids_utiles(d: dict) -> set[str]:
    t = d.get("trace") or {}
    s = {p["id"] for c in (t.get("verification_finale") or {}).get("adosses") or [] for p in c["porteurs"]}
    s |= set(t.get("ids_rendus_conversation") or [])
    for o in t.get("outils") or []:
        s |= set(o.get("ids_rendus") or [])
    return {i for i in s if i.startswith(PREFIXES_FORMATION)}


# ───────────────────────────── Comptes ─────────────────────────────


def comptes(lignes_: list[dict]) -> dict:
    hors_cc = [x for x in lignes_ if not x["court_circuit"]]
    out = {"reponses": len(lignes_), "court_circuit": len(lignes_) - len(hors_cc)}
    for k in "abc":
        out[f"critere_{k}"] = dict(Counter(x[f"classe_{k}"] for x in hors_cc))
    out["critere_b_borne_haute"] = dict(Counter(x["classe_b_max"] for x in hors_cc))
    out["classe_b_stable_entre_bornes"] = sum(x["classe_b_stable"] for x in hors_cc)
    out["trous"] = {
        "formation_unique_c": sum(x["n_c"] == 1 for x in hors_cc),
        "en_passant_change_la_classe": sum(x["classe_b"] != x["classe_c"] for x in hors_cc),
        "en_passant_au_moins_1": sum(bool(x["ids_en_passant"]) for x in hors_cc),
        "melange_psup_mm": sum(x["melange_psup_mm"] for x in hors_cc),
        "longue_20_et_plus_c": sum(x["longue"] for x in hors_cc),
        "absence_affirmee": sum(bool(x["absence"]) for x in hors_cc),
        "tableau_markdown_du_modele": sum(x["tableau_markdown"] for x in hors_cc),
        "secours": sum(x["secours"] != "aucun" for x in hors_cc),
        "a_surclasse_vs_b": sum(x["classe_a"] != x["classe_b"] for x in hors_cc),
        "ambigus_non_resolus_reponses": sum(x["ambigus_non_resolus"] > 0 for x in hors_cc),
    }
    return out


def a_revoir(x: dict) -> list[str]:
    """Réponses non classables ou mal classées, avec la raison."""
    r = []
    if x["court_circuit"]:
        r.append("court-circuit : texte écrit d'avance, hors règle")
    if x["secours"] != "aucun":
        r.append(f"secours « {x['secours']} » : réponse écrite par le code, la règle s'applique aux fiches lues")
    if x["ambigus_non_resolus"]:
        r.append(f"{x['ambigus_non_resolus']} chiffre(s) à plusieurs porteurs dont aucun n'est nommé dans la ligne"
                 + ("" if x["classe_b_stable"] else f" ; la classe bascule ({x['classe_b']} {x['n_b']} -> "
                                                    f"{x['classe_b_max']} {x['n_b_max']})"))
    if x["classe_a"] != x["classe_b"]:
        r.append(f"critère (a) {x['classe_a']} ({x['n_a']}) contre (b) {x['classe_b']} ({x['n_b']}) : surcompte des porteurs")
    if x["classe_b"] != x["classe_c"]:
        r.append(f"formations en passant : (b) {x['n_b']} -> (c) {x['n_c']}, la classe change")
    if x["tableau_markdown"] and x["classe_c"] != "tableau":
        r.append(f"le modèle écrit un tableau markdown pour {x['n_c']} formation(s)")
    if x["melange_psup_mm"]:
        r.append("Parcoursup et MonMaster mêlés : deux blocs")
    if x["absence"]:
        r.append("absence affirmée (lexique de la prod) : ligne « Vérifié » ouverte d'office")
    return r


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--echantillon", type=int, default=0, help="tirer N couples (formation, ligne) pour contrôle manuel")
    ap.add_argument("--graine", type=int, default=20261001)
    args = ap.parse_args()

    base = sqlite3.connect(BASE)
    resultat = {"regle": "0 -> texte ; 1-5 -> liste ; 6+ -> tableau", "corpus": {}}
    for nom in CORPUS:
        donnees = charger(nom)
        fiches = charger_fiches(set().union(*(ids_utiles(d) for d in donnees)))
        lignes_ = [analyser(d, base, fiches) for d in donnees]
        for x in lignes_:
            x["a_revoir"] = a_revoir(x)
        resultat["corpus"][nom] = {"fichiers": [str(f.relative_to(RACINE)) for f in CORPUS[nom]],
                                   "comptes": comptes(lignes_), "reponses": lignes_}
        print(nom, json.dumps(resultat["corpus"][nom]["comptes"], ensure_ascii=False))

        if args.echantillon and nom == "v2e5":
            rng = random.Random(args.graine)
            couples = [(d, i) for d in donnees for i in
                       next(x for x in lignes_ if x["id"] == d["id"] and x["turn"] == d.get("turn"))["ids_en_passant"]]
            for d, i in rng.sample(couples, min(args.echantillon, len(couples))):
                f = fiches[i]
                l = next(l for l in lignes(d["answer"]) if nomme(f, l))
                print(f"\n--- {d['id']}#{d.get('turn')} {i} : {f['intitule']} | {f['etablissement']} | {f['commune']}\n    {l[:260]}")

    sortie = Path(__file__).with_name("regle_forme.json")
    sortie.write_text(json.dumps(resultat, ensure_ascii=False, indent=1), encoding="utf-8")
    print("écrit", sortie.relative_to(RACINE))


if __name__ == "__main__":
    main()
