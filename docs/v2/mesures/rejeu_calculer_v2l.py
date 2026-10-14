"""v2m, outil `calculer`, point d'arrêt de l'ordre 2026-10-14-1040 : rejeu sur les archives du banc v2l AVANT le code.
Lecture seule, aucun modèle. Rejouable depuis la racine :

    python3 docs/v2/mesures/rejeu_calculer_v2l.py

Question : parmi les chiffres non adossés des PREMIERS brouillons v2l (`trace.verifications[0].non_adosses`), combien
s'obtiennent par une opération de `calculer` sur des valeurs déjà rendues dans la conversation, et combien de
réécritures auraient été évitées.

Méthode, écrite avant la mesure :
- valeurs disponibles au tour t = `valeurs` de tous les outils des tours 0..t de la même conversation (l'état cumule :
  `noter_resultat`, src/v2/pipeline.py:142). Témoin de reconstruction : chaque chiffre ADOSSÉ du 1er brouillon doit
  retrouver un porteur dans ces valeurs, sinon la reconstruction est fausse et le script le dit ;
- opérations cherchées (celles de l'ordre) : somme de 2 ou 3 valeurs de même unité ; produit d'une valeur ou d'une
  somme de 2 valeurs par un nombre d'années de 2 à 6 ; ratio a/b et a/(a+b) en pourcentage, entre effectifs.
  Différence a-b (« écart ») cherchée à part : elle n'est pas dans l'ordre, elle est publiée pour décision ;
- deux niveaux d'égalité : « exact » = tolérance du vérificateur (`TOLERANCE`, fraction à 2,5 points) ; « arrondi » =
  le modèle a arrondi le résultat (écart au plus 1 % du résultat, ou arrondi à la dizaine, centaine, millier) : avec
  `calculer`, le modèle citerait la valeur de l'outil, c'est une hypothèse ;
- témoin de coïncidence : la même recherche sur chaque valeur multipliée par 1,37 ; le taux de correspondances qu'elle
  trouve est le taux de faux positifs à attendre ;
- réécriture évitée = tour réécrit dont TOUS les non adossés du 1er brouillon correspondent (exact ou arrondi) ET dont
  la 1re vérification n'a aucun autre déclencheur.
Sortie : `docs/v2/mesures/rejeu_calculer_v2l.json` et le résumé sur stdout.
"""
from __future__ import annotations

import itertools
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2.verificateur import TOLERANCE, TOLERANCE_FRACTION  # noqa: E402

CALCULER = {"somme", "produit", "ratio", "quotient_annees"}
BANC = RACINE / "results/multiversion/2026-10-13_recette_v2l/v2l__vertical.jsonl"
ANNEES = range(2, 7)


def unite_base(u: str) -> str:
    return u.split(":")[0]


def egal(v: float, c: float, u: str) -> str | None:
    if u == "frac~":
        return "exact" if abs(v - c) <= TOLERANCE_FRACTION else None
    tol = TOLERANCE.get(u, 0.5)
    if abs(v - c) <= tol:
        return "exact"
    if c and (abs(v - c) <= 0.01 * abs(c) or any(abs(v - round(c, -k)) <= tol and round(c, -k) != 0
                                                 for k in (1, 2, 3))):
        return "arrondi"
    return None


def notion(cle: str) -> str:
    return cle.partition("@")[0]


def _sens(a: dict, b: dict) -> bool:
    """Deux opérandes ont un sens ensemble : même formation (droits + CVEC, parts des admis), ou même notion sur
    plusieurs formations (places de plusieurs options). Sinon la combinaison est une coïncidence."""
    return a["id"] == b["id"] or notion(a["cle"]) == notion(b["cle"])


def candidats(valeurs: list[dict], u: str):
    """(résultat, opération lisible, famille) pour l'unité du chiffre cherché."""
    vus, vs = set(), []
    for x in valeurs:            # une valeur rendue deux fois (deux outils) ne compte qu'une fois
        k = (x["id"], x["cle"], x["valeur"])
        if k not in vus:
            vus.add(k)
            vs.append(x)
    meme = [x for x in vs if x["unite"] == u] if u != "frac~" else [x for x in vs if x["unite"] == "pct"]
    for a in meme:
        yield a["valeur"], f"{a['id']} {a['cle']}", "arrondi_seul"
    if u in ("eur", "effectif", "places", "pct"):
        for n in range(2, 7):
            for groupe in itertools.combinations(meme, n):
                if all(_sens(groupe[0], g) for g in groupe[1:]) and (
                        len({g["id"] for g in groupe}) == 1 or len({notion(g["cle"]) for g in groupe}) == 1):
                    tot = sum(g["valeur"] for g in groupe)
                    yield tot, "+".join(f"{g['id']} {g['cle']}" for g in groupe), "somme"
                    if u == "eur" and len({g["id"] for g in groupe}) == 1:
                        for k in ANNEES:
                            yield k * tot, f"{k}x(" + "+".join(g["cle"] for g in groupe) + ")", "produit"
            if n >= 3 and len(meme) > 12:
                break                                            # borne de calcul, dite dans le JSON
        for a, b in itertools.combinations(meme, 2):
            if _sens(a, b):
                yield abs(a["valeur"] - b["valeur"]), f"|{a['id']} {a['cle']} - {b['id']} {b['cle']}|", "difference"
        if u == "eur":
            for a in meme:
                for k in ANNEES:
                    yield k * a["valeur"], f"{k}x{a['id']} {a['cle']}", "produit"
                    yield a["valeur"] / k, f"{a['id']} {a['cle']}/{k}", "quotient_annees"
    if u in ("pct", "frac~"):
        es = [x for x in vs if x["unite"] == "effectif" and x["valeur"] > 0]
        for a, b in itertools.permutations(es, 2):
            if a["id"] == b["id"]:
                yield 100 * a["valeur"] / b["valeur"], f"{a['id']} {a['cle']}/{b['cle']}", "ratio"
                yield 100 * a["valeur"] / (a["valeur"] + b["valeur"]), f"{a['id']} {a['cle']}/({a['cle']}+{b['cle']})", "ratio"


ORDRE = {"somme": 0, "produit": 0, "ratio": 0, "quotient_annees": 1, "difference": 2, "arrondi_seul": 3}


def chercher(v: float, u: str, valeurs: list[dict]) -> dict | None:
    meilleur = None
    for c, op, fam in candidats(valeurs, u):
        niveau = egal(v, c, u)
        if fam == "arrondi_seul" and niveau == "exact":
            continue             # une valeur exacte serait adossée : rien à chercher de ce côté
        if niveau:
            cle = (ORDRE[fam], niveau != "exact")
            if meilleur is None or cle < (ORDRE[meilleur["famille"]], meilleur["niveau"] != "exact"):
                meilleur = {"resultat": round(c, 2), "operation": op, "famille": fam, "niveau": niveau}
    return meilleur


ANNEE = re.compile(r"\b(?:en|de|depuis|session|promotion|rentrée|année)\s+(20[12]\d)\b", re.I)
SUR_CENT = re.compile(r"\b(\d{1,3})\s+(?:candidats?|diplômés?|admis|étudiants?|élèves?)\s+sur\s+100\b", re.I)


def faux_releve(c: dict) -> str | None:
    """Chiffre non adossé qui n'est pas un chiffre faux : une année lue comme un effectif, ou « N candidats sur 100 »
    (un pourcentage dit autrement) lu comme un effectif. Relevé pour Matteo (réponses amputées), pas pour `calculer`."""
    if c["unite"] == "effectif" and 2010 <= c["valeur"] <= 2029 and any(int(m.group(1)) == c["valeur"]
                                                                        for m in ANNEE.finditer(c["ligne"])):
        return "annee_lue_comme_effectif"
    if c["unite"] == "effectif" and any(int(m.group(1)) == c["valeur"] for m in SUR_CENT.finditer(c["ligne"])):
        return "sur_100_lu_comme_effectif"
    return None


def main() -> int:
    tours = [json.loads(lg) for lg in BANC.read_text().splitlines() if lg.strip()]
    par_conv = defaultdict(list)
    for r in tours:
        par_conv[r["id"]].append(r)
    reconstruction_ratee = 0
    details, resume = [], Counter()
    for r in tours:
        t = r["trace"]
        valeurs = [v for x in par_conv[r["id"]] if x["turn"] <= r["turn"] for o in x["trace"]["outils"]
                   for v in (o.get("valeurs") or [])]
        v0 = t["verifications"][0]
        for a in v0["adosses"]:   # témoin de reconstruction
            u = a["unite"]
            if not any(unite_base(x["unite"]) == unite_base(u) for x in valeurs) and not a.get("porteurs"):
                reconstruction_ratee += 1
        for a in v0["adosses"]:
            if a.get("porteurs") and not any(p.get("id") == x.get("id") and p.get("cle") == x.get("cle")
                                             for p in a["porteurs"] for x in valeurs + [{"id": None}]):
                if all(p.get("cle") != "procedure" for p in a["porteurs"]):
                    reconstruction_ratee += 1
        stp = [x for x in t["appels_modele"] if x["finish_reason"] != "tool_calls"]
        reecrit = len(stp) > 1
        autres = [k for k, x in v0.items() if isinstance(x, list) and x and k not in ("adosses", "eleve", "non_adosses")]
        na = v0.get("non_adosses") or []
        trouves = []
        for c in na:
            u = unite_base(c["unite"])
            fr = faux_releve(c)
            m = None if fr else chercher(c["valeur"], u, valeurs)
            temoin = chercher(c["valeur"] * 1.37, u, valeurs)
            resume["non_adosses"] += 1
            if temoin and temoin["famille"] in CALCULER:
                resume["temoin_coincidence_calculer"] += 1
            if fr:
                resume[fr] += 1
            elif m:
                resume[f"{m['famille']}_{m['niveau']}"] += 1
            else:
                resume["sans_correspondance"] += 1
            trouves.append({"valeur": c["valeur"], "unite": c["unite"], "ligne": c["ligne"][:200], "faux_releve": fr,
                            "correspondance": m, "temoin_x1_37": temoin})
        ok = [x for x in trouves if x["correspondance"] and x["correspondance"]["famille"] in CALCULER]
        ok_diff = [x for x in trouves if (x["correspondance"] and x["correspondance"]["famille"] != "arrondi_seul")
                   or x["faux_releve"]]
        if na:
            resume["tours_avec_non_adosses"] += 1
        if reecrit:
            resume["tours_reecrits"] += 1
            if na and len(ok) == len(na) and not autres:
                resume["reecritures_evitees"] += 1
            if na and len(ok_diff) == len(na) and not autres:
                resume["reecritures_evitees_avec_difference_et_faux_releves"] += 1
        if na:
            details.append({"tour": f"{r['id']}.{r['turn']}", "reecrit": reecrit, "autres_declencheurs": autres,
                            "chiffres": trouves})
    resume["reconstruction_ratee"] = reconstruction_ratee
    sortie = {"resume": dict(sorted(resume.items())), "classement": partie2(), "tours": details}
    (Path(__file__).with_suffix(".json")).write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(sortie["resume"], ensure_ascii=False, indent=1))
    print(json.dumps(sortie["classement"], ensure_ascii=False, indent=1))
    for d in details:
        for x in d["chiffres"]:
            m = x["correspondance"]
            print(f"{d['tour']:12s} {'R' if d['reecrit'] else '-'} {x['valeur']:>9} {x['unite']:12s} "
                  f"{(x['faux_releve'] or ((m['famille'] + '/' + m['niveau'] + ' ' + m['operation'][:60] + ' = ' + str(m['resultat'])) if m else 'aucune')):80s}"
                  f" | {x['ligne'][:90]}")
    return 0 if reconstruction_ratee == 0 else 1


# ── Partie 2 : classement lu à la main (rejeu_calculer_v2l_classement.json), contrôlé ici ───────────────────
CLASSEMENT = Path(__file__).with_name("rejeu_calculer_v2l_classement.json")
SCENARIOS = {
    "calculer seul": {"calculer"},
    "calculer + difference": {"calculer", "difference"},
    "calculer + texte_source structuré": {"calculer", "texte_source"},
    "calculer + faux relevés corrigés": {"calculer", "faux_releve"},
    "calculer + texte_source + faux relevés": {"calculer", "texte_source", "faux_releve"},
    "toutes les familles sauf procedure": {"calculer", "difference", "texte_source", "faux_releve", "arrondi_valeur",
                                           "fraction_hors_regle", "fraction_denominateur"},
}


def recalculer(op: dict, valeurs: list[dict]) -> float:
    vals = []
    for id_, cle in op["operandes"]:
        trouve = [v["valeur"] for v in valeurs if v["id"] == id_ and v["cle"] == cle]
        if not trouve:
            raise SystemExit(f"opérande absent de la trace : {id_} {cle}")
        vals.append(trouve[0])
    if op["op"] == "somme":
        return sum(vals)
    if op["op"] == "produit":
        return op["annees"] * sum(vals)
    if op["op"] == "complement":
        return 100 - vals[0]
    raise SystemExit(f"opération inconnue {op['op']}")


def partie2() -> dict:
    tours = [json.loads(lg) for lg in BANC.read_text().splitlines() if lg.strip()]
    classe = json.loads(CLASSEMENT.read_text())["chiffres"]
    k, controles = 0, Counter()
    par_tour = defaultdict(list)
    for r in tours:
        t = r["trace"]
        nom = f"{r['id']}.{r['turn']}"
        valeurs = [v for x in tours if x["id"] == r["id"] and x["turn"] <= r["turn"] for o in x["trace"]["outils"]
                   for v in (o.get("valeurs") or [])]
        textes = re.sub(r"(?<=\d)[ \u00a0\u202f](?=\d{3}\b)", "", " ".join(
            o.get("texte") or "" for x in tours if x["id"] == r["id"] and x["turn"] <= r["turn"] for o in x["trace"]["outils"]))
        for c in t["verifications"][0].get("non_adosses") or []:
            if k >= len(classe):
                raise SystemExit(f"chiffre non classé : {nom} {c['valeur']} {c['unite']}")
            cl = classe[k]
            k += 1
            if (cl["tour"], cl["valeur"], cl["unite"]) != (nom, c["valeur"], c["unite"]):
                raise SystemExit(f"classement désaligné au rang {k}: {cl['tour']} {cl['valeur']} contre {nom} {c['valeur']}")
            if cl["famille"] == "calculer":
                res = recalculer(cl["operation"], valeurs)
                if abs(res - cl["operation"]["resultat"]) > 1e-9:
                    raise SystemExit(f"{nom} : opération recalculée {res} contre {cl['operation']['resultat']}")
                controles["calculer_recalcules"] += 1
            if cl["famille"] == "texte_source":
                if not re.search(rf"\b{int(c['valeur'])}\b", textes):
                    raise SystemExit(f"{nom} : {c['valeur']} absent des textes d'outil")
                controles["texte_source_retrouves"] += 1
            if cl["famille"] == "faux_releve":
                if not (faux_releve(c) or re.search(rf"sur 100 \w+[^.;]{{0,40}}\b{int(c['valeur'])}\b", c["ligne"])):
                    raise SystemExit(f"{nom} : faux relevé non reconnu par le détecteur")
                controles["faux_releves_reconnus"] += 1
            par_tour[nom].append(cl["famille"])
    if k != len(classe):
        raise SystemExit(f"{len(classe) - k} chiffres classés en trop")
    familles = Counter(f for fs in par_tour.values() for f in fs)
    info = {}
    for r in tours:
        t = r["trace"]
        nom = f"{r['id']}.{r['turn']}"
        stp = [x for x in t["appels_modele"] if x["finish_reason"] != "tool_calls"]
        v0 = t["verifications"][0]
        info[nom] = {"reecrit": len(stp) > 1, "retirees": len(t.get("phrases_retirees") or []),
                     "autres": [kk for kk, x in v0.items() if isinstance(x, list) and x
                                and kk not in ("adosses", "eleve", "non_adosses")]}
    scen = {}
    for nom_s, fam in SCENARIOS.items():
        evitees = sorted(n for n, fs in par_tour.items() if info[n]["reecrit"] and not info[n]["autres"]
                         and all(f in fam for f in fs))
        amputations = sorted(n for n, fs in par_tour.items() if not info[n]["reecrit"] and info[n]["retirees"]
                             and all(f in fam for f in fs))
        gardes = sum(1 for fs in par_tour.values() for f in fs if f in fam)
        scen[nom_s] = {"chiffres_gardes": gardes, "reecritures_evitees": len(evitees), "tours": evitees,
                       "amputations_sans_reecriture_evitees": amputations}
    return {"familles": dict(familles.most_common()), "controles": dict(controles),
            "tours_reecrits": sum(i["reecrit"] for i in info.values()),
            "tours_reecrits_par_chiffres": sum(1 for n, i in info.items() if i["reecrit"] and n in par_tour),
            "scenarios": scen}


if __name__ == "__main__":
    raise SystemExit(main())
