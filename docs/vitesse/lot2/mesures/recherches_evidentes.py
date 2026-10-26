"""Livrable 2 : recherches « évidentes » (déductibles par règle avant le modèle) et recherches qui auraient pu partir
dans un même appel. Aucun appel, aucune dépense ; bancs Mistral seulement (les rejeux exacts n'ont pas les arguments).

Usage : TRACES_V2N=<dossier> python docs/vitesse/lot2/mesures/recherches_evidentes.py > recherches_evidentes.txt

1. Premier appel de recherche (le premier qui demande un outil autre que le profil). Chaque outil est jugé DÉDUCTIBLE
   par une règle simple, écrite ici et appliquée au texte de l'élève (question, messages précédents de l'élève, profil
   connu avant le tour) :
   - profil : oui (extraction par un petit modèle, montée et jouée chez Scaleway le 26/10 : variante L12,
     `_orientai-ref/vitesse-cout-2026-10-26/RAPPORT.md`, section 4) ;
   - texte libre (`texte`, `intitule_contient`, `mention_contient`, `mention`, `metier`, `filieres`) : au moins 60 % de
     ses mots pleins sont dans le texte de l'élève, sigles de `src/v2/sigles.json` dépliés ;
   - `types` : chaque type est nommé (mot ou synonyme de TYPES ci-dessous) ; `domaines` : chaque domaine est nommé
     (DOMAINES ci-dessous) ; lieux (`commune`, `communes`, `pres_de`, `departements`, `regions`) : une commune du texte
     ou du profil (le code sait passer de la commune au département) ; `apprentissage`/`alternance` : le mot est écrit ;
   - `ids` (lire_fiche, comparer, suites, metiers) : tous déjà connus avant le tour (`profil_avant.formations_citees`) ;
   - réglages sans contenu (`limite`, `tri`, `detail`, `session`, `rayon_km`) : neutres ;
   - `chercher_connaissance`, `lister_valeurs`, `trouver_commune` : NON (question reformulée par le modèle, thème choisi).
   Un appel est ÉVIDENT si tous ses outils le sont : le code aurait pu les lancer avant le modèle, et cet appel-là
   disparaît. La règle est une borne haute (des mots retrouvés ne disent pas que le code aurait su lesquels prendre) ;
   10 cas tirés au hasard sont imprimés pour relecture.
2. Appels de recherche suivants, avant la rédaction : DÉPENDANT s'il lit (lire_fiche, comparer, suites ou metiers par
   id) des fiches rendues plus tôt dans le tour ; RELANCE s'il rappelle un outil déjà appelé dans le tour avec d'autres
   arguments (élargir, corriger) ; INDÉPENDANT sinon (il aurait pu partir dans l'appel précédent).
Tours au rattachement sûr seulement (`commun.rattacher`).
"""
from __future__ import annotations

import collections
import json
import os
import random
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import BANCS, DEPOT, PROFIL, med, q, roles, tours_banc  # noqa: E402

VIDES = set("les des une un le la de du et en au aux pour par sur avec dans est sont que qui quoi pas plus mon ma mes "
            "ton ta tes son sa ses c est ca ce cette ces je tu il elle on nous vous ils elles a l d j m n s t y ou "
            "comme faire fait veux voudrais apres avant entre etre avoir bac".split())
TYPES = {"pass": ["pass", "medecine", "sante"], "las": ["las"], "licence": ["licence", "fac", "l1", "l2", "l3", "universite"],
         "but": ["but", "iut"], "bts": ["bts"], "cpge": ["prepa", "cpge", "mpsi", "mp2i", "pcsi", "ptsi", "ecg", "khagne", "hypokhagne"],
         "cupge": ["cupge", "prepa"], "ifsi": ["ifsi", "infirm"], "diplome_sante": ["kine", "psychomot", "orthophon", "ergo",
         "manip", "radio", "sage", "audioprothes", "orthopt", "pedicur", "dieteti", "sante"],
         "ecole_ingenieur": ["ingenieur", "inge", "insa", "ecole"], "titre_pro": ["titre"], "cs": ["certificat", "cs"]}
DOMAINES = {"info": ["info", "nsi", "cyber", "dev", "code", "ordinateur", "numerique", "reseau", "sio", "ciel", "miage"],
            "maths": ["math"], "sante": ["sante", "medecin", "infirm", "kine", "soin", "paramedic", "pharma"],
            "eco_gestion": ["eco", "gestion", "commerce", "compta", "financ", "management", "marketing"],
            "droit": ["droit", "juri"], "physique_chimie": ["physique", "chimie"], "ingenieur": ["ingenieur", "inge"],
            "vie": ["bio", "svt", "vivant"], "sport": ["sport", "staps"], "arts": ["art", "design"],
            "lettres_com": ["lettre", "langue", "communication"], "sciences_humaines": ["psycho", "socio", "histoire"]}
NEUTRES = {"limite", "tri", "detail", "session", "rayon_km", "profil_sante", "statut", "taux_acces_min",
           "taux_acces_max", "places_min", "part_bac_techno_min", "part_bac_pro_min", "capacite_min"}
LECTURES = {"lire_fiche", "comparer", "suites", "metiers"}
JAMAIS = {"chercher_connaissance", "lister_valeurs", "trouver_commune"}
SIGLES = {k: v for k, v in json.load(open(f"{DEPOT}/src/v2/sigles.json")).items() if not k.startswith("_")}


def norm(t: str) -> str:
    t = unicodedata.normalize("NFD", str(t).lower())
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in t if unicodedata.category(c) != "Mn"))


def mots(t: str) -> list[str]:
    return [m for m in norm(t).split() if m not in VIDES and len(m) >= 2]


def source_eleve(tour: dict) -> str:
    morceaux = [tour["question"] or ""] + [m.get("content", "") for m in tour["history"] if m.get("role") == "user"]
    p = tour["profil_avant"]
    morceaux += [json.dumps({k: v for k, v in p.items() if k != "formations_citees"}, ensure_ascii=False)]
    texte = norm(" ".join(morceaux))
    for s, lectures in SIGLES.items():                 # sigles dépliés
        if re.search(rf"\b{re.escape(s)}\b", texte):
            texte += " " + " ".join(lectures)
    return texte


def present(racines: list[str], texte: str) -> bool:
    return any(re.search(rf"\b{re.escape(r)}", texte) for r in racines)


def libre_ok(valeur, texte: str) -> bool:
    vals = valeur if isinstance(valeur, list) else [valeur]
    for v in vals:
        m = mots(v)
        if m and sum(1 for x in m if re.search(rf"\b{re.escape(x[:5])}", texte)) / len(m) < 0.6:
            return False
    return True


def lieu_ok(texte: str, tour: dict) -> bool:
    # Une commune connue du profil, ou un nom propre de lieu dans la question : approché par « le profil a une commune
    # ou la question nomme une ville du profil d'après » (le profil d'après est ce que le petit modèle aurait extrait).
    apres = tour["trace"].get("profil_apres") or {}
    return bool(tour["profil_avant"].get("commune") or apres.get("commune"))


def deductible(nom: str, args, tour: dict, texte: str) -> tuple[bool, str]:
    if nom == PROFIL:
        return True, "profil"
    if nom in JAMAIS:
        return False, nom
    if isinstance(args, str):
        try:
            args = json.loads(args)
        except ValueError:
            return False, "arguments illisibles"
    args = dict(args or {})
    for k in ("pres_de", "tri"):
        if isinstance(args.get(k), str):
            try:
                args[k] = json.loads(args[k])
            except ValueError:
                pass
    connus = set(tour["profil_avant"].get("formations_citees") or [])
    for k, v in args.items():
        if k in NEUTRES or v in (None, [], ""):
            continue
        if k in ("id", "ids"):
            ids = v if isinstance(v, list) else [v]
            if not set(ids) <= connus:
                return False, f"{nom}.{k} hors des fiches connues avant le tour"
        elif k == "types":
            if not all(present(TYPES.get(x, [x]), texte) for x in v):
                return False, f"{nom}.types {v}"
        elif k == "domaines":
            if not all(present(DOMAINES.get(x, [x]), texte) for x in v):
                return False, f"{nom}.domaines {v}"
        elif k in ("commune", "communes", "pres_de", "departements", "regions", "regions_academiques"):
            if not lieu_ok(texte, tour):
                return False, f"{nom}.{k} sans lieu connu"
        elif k in ("apprentissage", "alternance"):
            if not present(["apprenti", "alternan"], texte):
                return False, f"{nom}.{k}"
        elif k in ("texte", "intitule_contient", "mention_contient", "mention", "metier", "filieres", "secteurs"):
            if not libre_ok(v, texte):
                return False, f"{nom}.{k} « {v} »"
        else:
            return False, f"{nom}.{k} (non couvert)"
    return True, nom


def ids_args(o: dict) -> set[str]:
    a = o.get("arguments")
    if isinstance(a, str):
        try:
            a = json.loads(a)
        except ValueError:
            return set()
    a = a or {}
    v = a.get("ids") or ([a["id"]] if a.get("id") else [])
    return set(v)


def main() -> None:
    random.seed(20261026)
    tot = collections.Counter()
    temps = collections.defaultdict(float)
    motifs = collections.Counter()
    par_outil = collections.Counter()
    exemples = []
    for nom, chemin in BANCS.items():
        if not os.path.exists(chemin):
            continue
        c = collections.Counter()
        tc = collections.defaultdict(float)
        for t in tours_banc(chemin):
            if not t["appels"] or t["court_circuit"] or not t["sur"]:
                continue
            c["tours"] += 1
            c["appels"] += len(t["appels"])
            tc["entrée"] += sum(a["entree"] for a in t["appels"])
            rs = roles(t)
            cerveau = sum(a["s"] for a in t["appels"]) + sum(t["coupes"])
            tc["cerveau"] += cerveau
            texte = source_eleve(t)
            premier = True
            vus, rendus = set(), set()
            for a, r in zip(t["appels"], rs):
                if a["fin"] != "tool_calls" or r.startswith("REECRITURE"):
                    continue
                outils = [t["outils"][i] for i in a["indices"]]
                if r == "PROFIL":
                    c["appels profil seul"] += 1
                    tc["profil seul"] += a["s"]
                    tc["entrée profil seul"] += a["entree"]
                    continue
                if premier:
                    premier = False
                    jug = [deductible(o["nom"], o.get("arguments"), t, texte) for o in outils]
                    for o, (ok, m) in zip(outils, jug):
                        if o["nom"] != PROFIL:
                            par_outil[(o["nom"], ok)] += 1
                        if not ok:
                            motifs[m.split(" ")[0]] += 1
                    if all(ok for ok, _ in jug):
                        c["premier évident"] += 1
                        tc["premier évident"] += a["s"]
                        tc["entrée premier évident"] += a["entree"]
                        exemples.append((nom, t["id"], t["question"], [(o["nom"], o.get("arguments")) for o in outils]))
                    elif any(ok for ok, m in jug if m != "profil"):
                        c["premier partiel"] += 1
                    else:
                        c["premier non"] += 1
                    c["premiers"] += 1
                    tc["premiers"] += a["s"]
                else:
                    lectures = [o for o in outils if o["nom"] in LECTURES and ids_args(o) and ids_args(o) <= rendus]
                    if lectures:
                        k = "dépendant"
                        if all(o in lectures or o["nom"] == PROFIL for o in outils):
                            k = "dépendant (lectures seules)"
                    elif any(o["nom"] in vus for o in outils):
                        k = "relance"
                    else:
                        k = "indépendant"
                    c[k] += 1
                    tc[k] += a["s"]
                    tc["entrée " + k] += a["entree"]
                for o in outils:
                    vus.add(o["nom"])
                    rendus |= set(o.get("ids_rendus") or [])
        print(f"== {nom} (tours sûrs : {c['tours']}, temps du cerveau {tc['cerveau']:.0f} s)")
        print(f"  premier appel de recherche : {c['premiers']} ({tc['premiers'] / tc['cerveau']:.0%} du temps) ; évident "
              f"en entier {c['premier évident']} ({tc['premier évident'] / tc['cerveau']:.1%} du temps), partiel "
              f"{c['premier partiel']}, non {c['premier non']} ; appels « profil seul » {c['appels profil seul']} "
              f"({tc['profil seul'] / tc['cerveau']:.1%})")
        print("  appels de recherche suivants : " + ", ".join(
            f"{k} {c[k]} ({tc[k] / tc['cerveau']:.1%} du temps)"
            for k in ("dépendant (lectures seules)", "dépendant", "relance", "indépendant")))
        tot.update(c)
        for k, v in tc.items():
            temps[k] += v
    print(f"\n== TOUS LES BANCS (tours sûrs : {tot['tours']}, temps du cerveau {temps['cerveau']:.0f} s)")
    print(f"  premier appel : {tot['premiers']} ; évident en entier {tot['premier évident']} "
          f"({tot['premier évident'] / tot['premiers']:.0%}, {temps['premier évident'] / temps['cerveau']:.1%} du temps) ; "
          f"partiel {tot['premier partiel']} ; non {tot['premier non']}")
    print("  suivants : " + ", ".join(f"{k} {tot[k]} ({temps[k] / temps['cerveau']:.1%} du temps)"
                                       for k in ("dépendant (lectures seules)", "dépendant", "relance", "indépendant")))
    retirables = ("profil seul", "premier évident", "dépendant (lectures seules)", "indépendant")
    n_ret = tot["appels profil seul"] + tot["premier évident"] + tot["dépendant (lectures seules)"] + tot["indépendant"]
    e_ret = sum(temps["entrée " + k] for k in retirables)
    s_ret = sum(temps[k] for k in retirables)
    print(f"  BORNE HAUTE « moins d'appels » (profil seul + premier évident + lectures dépendantes seules + indépendants) : "
          f"{n_ret} appels sur {tot['appels']} ({n_ret / tot['appels']:.0%}), {n_ret / tot['tours']:.2f} par tour ; "
          f"{s_ret / temps['cerveau']:.0%} du temps du cerveau ; {e_ret / temps['entrée']:.0%} de son entrée "
          f"({e_ret / max(1, n_ret):.0f} jetons d'entrée par appel retiré)")
    print("  outils du premier appel, déductibles / non : " + ", ".join(
        f"{n} {par_outil[(n, True)]}/{par_outil[(n, False)]}" for n in sorted({n for n, _ in par_outil})))
    print("  motifs de non-déduction les plus fréquents : " + ", ".join(f"{m} {k}" for m, k in motifs.most_common(12)))
    print("\n  10 premiers appels jugés évidents, tirés au hasard (relecture) :")
    for nom, i, qu, outils in random.sample(exemples, min(10, len(exemples))):
        print(f"   - {nom} {i} : « {(qu or '')[:140]} »")
        print(f"     {json.dumps(outils, ensure_ascii=False)[:420]}")


if __name__ == "__main__":
    main()
