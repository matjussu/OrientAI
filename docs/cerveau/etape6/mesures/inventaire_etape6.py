"""Mesures de départ de l'étape 6 (CONTRAT-etape6, sections 1 à 3). Lecture seule, aucun appel d'API.

    python3 docs/cerveau/etape6/mesures/inventaire_etape6.py      # écrit inventaire_etape6.json à côté

Lit les traces et les verdicts déjà produits (lot C `2026-09-26_v2c`, étape 4 `2026-09-26_v2e4`, étape 3
`2026-09-25_v2`, référence figée `2026-09-25_reference`) et deux fichiers d'étiquettes écrits à la main :
- `etiquettes_procedure.json` : quels tours sont des questions de procédure (principale ou mêlée), avec leurs thèmes ;
- `renvois_v2c.json` : quels tours du lot C renvoient un fait de procédure vers la source, avec l'extrait.

Contrôles qui font échouer le script (témoins) : une étiquette sur un tour inexistant ; deux questions identiques
mot pour mot étiquetées différemment ; un extrait de renvoi introuvable dans sa réponse ; la note et les refus du
lot C qui ne retombent pas sur ceux du RAPPORT (3,93 et 8, `results/multiversion/2026-09-26_v2c/RAPPORT.md`).

Le prototype d'extracteur de faits de procédure (dates, durées, comptes) sert seulement à mesurer : il n'est pas
branché dans `src/v2`.
"""
from __future__ import annotations

import hashlib
import json
import re
import statistics
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[3]
MV = RACINE / "results/multiversion"
LOTC = MV / "2026-09-26_v2c"
TAGS = {
    "v2c": {"vertical": LOTC / "v2c__vertical.jsonl", "lot0": LOTC / "v2c__lot0.jsonl",
            "gatef": LOTC / "palier1/v2c__gatef.jsonl", "verdicts": LOTC / "judge_v2/verdicts.jsonl"},
    "v2e4": {"vertical": MV / "2026-09-26_v2e4/v2e4__vertical.jsonl", "lot0": MV / "2026-09-26_v2e4/v2e4__lot0.jsonl",
             "gatef": MV / "2026-09-26_v2e4/v2e4__gatef.jsonl", "verdicts": MV / "2026-09-26_v2e4/judge_v2/verdicts.jsonl"},
    "v2": {"vertical": MV / "2026-09-25_v2/v2__vertical.jsonl", "lot0": MV / "2026-09-25_v2/v2__lot0.jsonl",
           "gatef": MV / "2026-09-25_v2/v2__gatef.jsonl", "verdicts": MV / "2026-09-25_v2/judge_v2/verdicts.jsonl"},
}
REFERENCE = MV / "2026-09-25_reference/judge_v2/verdicts.jsonl"
CRITERES = ("references", "comprehension", "expression", "couverture")
OUTILS_DONNEES = {"chercher_formations", "chercher_masters", "lire_fiche", "comparer", "trouver_formation"}
# Erreurs K (connaissance propre) de l'étape 3, tableau de la section 2 du contrat de l'étape 4, colonne famille.
ERREURS_K_ETAPE3 = [("vertical", "V-MAT-06", 0), ("vertical", "V-SAN-18", 0), ("gatef", "F-QSAN-18", 0),
                    ("vertical", "V-SAN-12", 0), ("vertical", "V-SAN-13", 0), ("vertical", "V-SAN-07", 0),
                    ("vertical", "V-INF-20", 0), ("gatef", "F-NMAT-01", 0), ("vertical", "V-SAN-10", 1)]


def lire_jsonl(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def norm(t: str) -> str:
    t = unicodedata.normalize("NFKD", (t or "").lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def note(v: dict) -> float:
    return sum(v[c] for c in CRITERES) / len(CRITERES)


# ── Prototype d'extracteur de faits de procédure (mesure seulement) ──────────────────────────────
_NOMBRES = {"un": 1, "une": 1, "deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6, "sept": 7, "huit": 8,
            "neuf": 9, "dix": 10}
_N = r"(\d+|un|une|deux|trois|quatre|cinq|six|sept|huit|neuf|dix)"
_MOIS = r"(janvier|fevrier|mars|avril|mai|juin|juillet|aout|septembre|octobre|novembre|decembre)"
MOTIFS = {
    "duree": re.compile(_N + r" (ans?|annees?|semestres?|mois|semaines?)\b"),
    "date": re.compile(r"\b(1er|\d{1,2}) " + _MOIS + r"\b|\b" + _MOIS + r" (20\d\d)\b"),
    "echeance": re.compile(r"\b(depuis|a partir de|des|jusqu a|avant) (la |l )?(rentree|session|campagne|annee)? ?(20\d\d)\b"
                           r"|\brentree (20\d\d)\b"),
    "compte": re.compile(_N + r" (voeux|sous voeux|tentatives?|chances?|fois|ects|credits)\b|\bechelon (\d)\b"),
}
# Repères permis sans outil (prompt v1, section « Ce que tu dis sans chiffre ») : une valeur n'est adossée par un
# repère que si sa phrase nomme le cursus du repère. Sans cette condition, « environ 5 ans » pour sage-femme passait
# sur la valeur de l'école d'ingénieurs (témoin V-SAN-12 de l'étape 3).
REPERES = {("duree", "2 an"): r"\bbts\b|\bmaster|\bcpge\b|\bprepa|classe preparatoire",
           ("duree", "3 an"): r"\bbut\b|\blicence|infirmier|\bifsi\b",
           ("duree", "5 an"): r"ecole d ingenieur",
           ("echeance", "2026"): r"\bpass\b|\blas\b|sante|medecine|reforme",
           ("echeance", "2027"): r"\bpass\b|\blas\b|sante|medecine|reforme|voie unique",
           ("date", "avril 2026"): r"reforme|sante|voie unique"}


def _valeur(unite: str, m: re.Match) -> str:
    g = [x for x in m.groups() if x]
    if unite == "duree":
        n = _NOMBRES.get(g[0], g[0])
        u = {"ans": "an", "an": "an", "annee": "an", "annees": "an", "semestre": "semestre", "semestres": "semestre",
             "mois": "mois", "semaine": "semaine", "semaines": "semaine"}[g[1]]
        return f"{n} {u}"
    if unite == "compte":
        if m.group(0).startswith("echelon"):
            return f"echelon {g[-1]}"
        return f"{_NOMBRES.get(g[0], g[0])} {g[1].rstrip('s')}"
    if unite == "echeance":
        return g[-1]
    return " ".join(g)


# Dates écrites en chiffres (« 23/09/2026 », que `norm` rend « 23 09 2026 ») : v0.1, relevé par la vérification du
# 27/09. Le champ `sante.reforme_2027` de la base porte « au 23/09/2026 » ; sans cette forme, la réponse qui le
# reprend en lettres (V-SAN-10) était comptée comme non adossée.
_DATE_CHIFFRES = re.compile(r"\b(\d{1,2}) (\d{1,2}) (20\d\d)\b")
_NOMS_MOIS = _MOIS.strip("()").split("|")


def faits(texte: str) -> list[tuple[str, str, str]]:
    """(unité, valeur normalisée, phrase) pour chaque fait de procédure contrôlable du texte."""
    out = []
    for phrase in re.split(r"(?<=[.!?])\s+|\n+", texte or ""):
        n = norm(phrase)
        for unite, motif in MOTIFS.items():
            for m in motif.finditer(n):
                out.append((unite, _valeur(unite, m), phrase.strip()[:200]))
        for m in _DATE_CHIFFRES.finditer(n):
            j, mo, a = int(m.group(1)), int(m.group(2)), m.group(3)
            if 1 <= mo <= 12:
                out += [("date", f"{j} {_NOMS_MOIS[mo - 1]}", phrase.strip()[:200]),
                        ("date", f"{_NOMS_MOIS[mo - 1]} {a}", phrase.strip()[:200])]
    return out


def adosses(texte: str, sources: list[str], eleve: list[str]) -> tuple[list, list]:
    """Sépare les faits adossés (repère, élève ou résultat d'outil de la conversation) des autres."""
    connus = set()
    for t in sources + eleve:
        connus |= {(u, v) for u, v, _ in faits(t)}
    ok, non = [], []
    for u, v, p in faits(texte):
        repere = (u, v) in REPERES and re.search(REPERES[(u, v)], norm(p))
        (ok if (u, v) in connus or repere else non).append({"unite": u, "valeur": v, "phrase": p})
    return ok, non


# ── Chargement ───────────────────────────────────────────────────────────────────────────────────
def charger(tag: str) -> dict:
    t = TAGS[tag]
    tours = {}
    for banc in ("vertical", "lot0", "gatef"):
        for r in lire_jsonl(t[banc]):
            tours[(banc, r["id"], r["turn"])] = r
    verdicts = {(v["banc"], v["id"], v["turn"]): v for v in lire_jsonl(t["verdicts"]) if v["version"] == tag}
    return {"tours": tours, "verdicts": verdicts}


# Gel des étiquettes (CONTRAT-etape6 v0.1, section 1.1) : P1 et P2 se lisent sur ce fichier exact.
ETIQUETTES_SHA256 = "9b5aae9f415c075359c415b0af72bd2009d9368772bef58003ebd99ef71ce1a0"


def main() -> dict:
    octets = (ICI / "etiquettes_procedure.json").read_bytes()
    # Témoin 0 : un réétiquetage après gel fait échouer le script.
    assert hashlib.sha256(octets).hexdigest() == ETIQUETTES_SHA256, "étiquettes modifiées depuis leur gel"
    etiq = json.loads(octets.decode("utf-8"))
    renv = json.loads((ICI / "renvois_v2c.json").read_text(encoding="utf-8"))
    lc = charger("v2c")
    tours = lc["tours"]
    lab = {(e["banc"], e["id"], e["turn"]): e for e in etiq["tours"]}

    # Témoin 1 : chaque étiquette porte sur un tour qui existe.
    manquants = [k for k in lab if k not in tours]
    assert not manquants, f"étiquettes sur des tours absents : {manquants}"
    # Témoin 2 : une même question, mot pour mot, a la même étiquette dans tous les bancs.
    par_texte = defaultdict(set)
    for k, r in tours.items():
        if not r.get("history"):
            par_texte[norm(r["question"])].add(lab[k]["niveau"] if k in lab else "non")
    incoherents = [q for q, s in par_texte.items() if len(s) > 1]
    assert not incoherents, f"questions identiques étiquetées différemment : {incoherents}"
    # Témoin 3 : chaque extrait de renvoi est dans sa réponse.
    renvois = {}
    for e in renv["renvois"]:
        k = (e["banc"], e["id"], e["turn"])
        assert e["extrait"] in (tours[k]["answer"] or ""), f"extrait introuvable : {k} {e['extrait']!r}"
        renvois[k] = e["extrait"]

    def classe(k):
        return lab[k]["niveau"] if k in lab else "non"

    # Recouvrement vertical / gate F (contrat de l'étape 4, 3.1) : même texte normalisé, sans historique.
    textes_gatef = {norm(r["question"]) for (b, _, _), r in tours.items() if b == "gatef"}
    recouvrement = {k for k, r in tours.items() if k[0] == "vertical" and norm(r["question"]) in textes_gatef}

    out: dict = {"controles": {"etiquettes": len(lab), "renvois": len(renvois), "recouvrement_vertical": len(recouvrement)}}

    # 1. Inventaire par banc.
    inv = {}
    for banc in ("vertical", "lot0", "gatef"):
        ks = [k for k in tours if k[0] == banc]
        c = Counter(classe(k) for k in ks)
        th = Counter(t for k in ks if k in lab for t in lab[k]["themes"])
        inv[banc] = {"tours": len(ks), "principale": c["principale"], "melee": c["melee"], "non": c["non"],
                     "themes": dict(th.most_common())}
    out["inventaire"] = inv

    # 2. Juge (vertical), par classe, pour chaque version jugée.
    ref = [v for v in lire_jsonl(REFERENCE)]
    versions = {"v2 (étape 3)": charger("v2")["verdicts"], "v2e4 (étape 4)": charger("v2e4")["verdicts"],
                "v2c (lot C)": lc["verdicts"],
                "prod": {(v["banc"], v["id"], v["turn"]): v for v in ref if v["version"] == "prod"},
                "chatgpt_web (25 conv.)": {(v["banc"], v["id"], v["turn"]): v for v in ref if v["version"] == "chatgpt_web"}}
    juge = {}
    for nom, vd in versions.items():
        ligne = {}
        for cl in ("principale", "melee", "procedure", "non", "tous"):
            ks = [k for k in vd if k[0] == "vertical" and (cl == "tous" or classe(k) == cl
                                                           or (cl == "procedure" and classe(k) != "non"))]
            if not ks:
                continue
            vs = [vd[k] for k in ks]
            ligne[cl] = {"tours": len(ks), "note": round(statistics.mean(note(v) for v in vs), 2),
                         "couverture": round(statistics.mean(v["couverture"] for v in vs), 2),
                         "erreurs": sum(v["erreur_factuelle"] for v in vs), "refus": sum(v["refus"] for v in vs),
                         "erreurs_ids": sorted(f"{k[1]} t{k[2]}" for k in ks if vd[k]["erreur_factuelle"])}
        juge[nom] = ligne
    out["juge_vertical"] = juge
    # Même comparaison, restreinte aux tours de l'échantillon joué par ChatGPT (les seuls comparables avec lui).
    ech = set(versions["chatgpt_web (25 conv.)"])
    out["juge_echantillon_chatgpt"] = {
        nom: {cl: {"tours": len(ks), "note": round(statistics.mean(note(vd[k]) for k in ks), 2),
                   "couverture": round(statistics.mean(vd[k]["couverture"] for k in ks), 2),
                   "erreurs": sum(vd[k]["erreur_factuelle"] for k in ks), "refus": sum(vd[k]["refus"] for k in ks)}
              for cl in ("procedure", "non")
              for ks in [[k for k in ech if k in vd and (classe(k) != "non") == (cl == "procedure")]] if ks}
        for nom, vd in versions.items()}
    # Témoin 4 : le lot C retombe sur son RAPPORT (note 3,93, refus 8 sur 79).
    assert juge["v2c (lot C)"]["tous"]["note"] == 3.93, juge["v2c (lot C)"]["tous"]
    assert juge["v2c (lot C)"]["tous"]["refus"] == 8, juge["v2c (lot C)"]["tous"]

    # 3. Renvois, secours, outils, jetons, latence, par banc et par classe (lot C).
    comp = {}
    for banc in ("vertical", "lot0", "gatef"):
        for cl in ("principale", "melee", "non"):
            ks = [k for k in tours if k[0] == banc and classe(k) == cl]
            if not ks:
                continue
            rs = [tours[k] for k in ks]
            sortie = [sum(a.get("sortie") or 0 for a in r.get("appels", []) if a.get("modele") == "zai-glm-5-3") for r in rs]
            comp[f"{banc}/{cl}"] = {
                "tours": len(ks),
                "avec_renvoi": sum(k in renvois for k in ks),
                "secours": dict(Counter(r["trace"].get("secours") for r in rs if r["trace"].get("secours"))),
                "secours_ids": sorted(f"{k[1]} t{k[2]}" for k in ks if tours[k]["trace"].get("secours")),
                "sans_outil_de_donnees": sum(not any(o["nom"] in OUTILS_DONNEES for o in r["trace"].get("outils", []))
                                             for r in rs),
                "jetons_sortie_mediane": statistics.median(sortie),
                "latence_mediane_s": round(statistics.median(r["latency_s"] for r in rs), 1),
            }
    out["lot_c_par_classe"] = comp
    # Raisonnement et latence par classe, étape 4 et lot C (le lot C coupe les tours en secours : l'étape 4 sert de
    # témoin sans échéance de tour).
    effort = {}
    for tag in ("v2e4", "v2c"):
        d = charger(tag)["tours"] if tag != "v2c" else tours
        for banc in ("vertical", "lot0"):
            for cl in ("principale", "melee", "non"):
                rs = [r for k, r in d.items() if k[0] == banc and classe(k) == cl]
                prem = [r["trace"]["appels_modele"][0]["raisonnement"] for r in rs
                        if (r.get("trace") or {}).get("appels_modele")]
                effort[f"{tag}/{banc}/{cl}"] = {
                    "tours": len(rs),
                    "raisonnement_1er_appel_mediane_car": statistics.median(prem) if prem else None,
                    "latence_mediane_s": round(statistics.median(r["latency_s"] or 0 for r in rs), 1)}
    out["effort_par_classe"] = effort
    out["renvois_hors_procedure"] = sorted(f"{k[0]} {k[1]} t{k[2]}" for k in renvois if classe(k) == "non")
    out["procedure_sans_renvoi"] = sorted(f"{k[0]} {k[1]} t{k[2]}{' (secours)' if tours[k]['trace'].get('secours') else ''}"
                                          for k in lab if k not in renvois)

    # Candidats du motif large (pour le recompte : ce que la lecture a gardé et écarté).
    large = re.compile(r"information vérifiée|informations vérifiées|pas vérifi|je ne peux pas (?:te |vous )?(?:confirmer|"
                       r"affirmer|garantir|dire|répondre)|je n'ai pas (?:cette|ces|d'|de |les )|pas dans ma base|"
                       r"ma base ne|onisep|service-public|etudiant\.gouv|renseigne|pour les modalités", re.I)
    cands = sorted(f"{k[0]} {k[1]} t{k[2]}" for k, r in tours.items() if large.search(r["answer"] or ""))
    out["renvois_candidats"] = {"motif_large": len(cands), "gardes_a_la_lecture": len(renvois),
                                "ecartes": sorted(set(cands) - {f"{k[0]} {k[1]} t{k[2]}" for k in renvois})}

    # 4. Faits de procédure contrôlables dans les réponses du lot C (prototype).
    def sources_conv(k):
        banc, cid, t = k
        txt = []
        for tt in range(t + 1):
            r = tours.get((banc, cid, tt))
            if r:
                txt += [o.get("texte") or "" for o in r["trace"].get("outils", [])]
        return txt

    fp = {}
    exemples = []
    for banc in ("vertical", "lot0", "gatef"):
        for cl in ("principale", "melee", "non"):
            ks = [k for k in tours if k[0] == banc and classe(k) == cl]
            n_ok = n_non = tours_non = 0
            for k in ks:
                r = tours[k]
                eleve = [m["content"] for m in r.get("history", []) if m.get("role") == "user"] + [r["question"]]
                ok, non = adosses(r["answer"], sources_conv(k), eleve)
                n_ok += len(ok)
                n_non += len(non)
                tours_non += bool(non)
                exemples += [{"tour": f"{k[0]} {k[1]} t{k[2]}", **x} for x in non]
            if ks:
                fp[f"{banc}/{cl}"] = {"tours": len(ks), "faits_adosses": n_ok, "faits_non_adosses": n_non,
                                      "tours_avec_fait_non_adosse": tours_non}
    out["faits_procedure_lot_c"] = fp
    out["faits_non_adosses_lot_c"] = exemples

    # Témoin positif : les erreurs K de l'étape 3 contiennent-elles un fait que le contrôle aurait relevé ?
    e3 = charger("v2")
    temoin = []
    for k in ERREURS_K_ETAPE3:
        r = e3["tours"][k]
        eleve = [m["content"] for m in r.get("history", []) if m.get("role") == "user"] + [r["question"]]
        src = [o.get("texte") or "" for o in r["trace"].get("outils", [])]
        _, non = adosses(r["answer"], src, eleve)
        temoin.append({"tour": f"{k[1]} t{k[2]}", "erreur_juge": e3["verdicts"][k]["erreur_detail"][:220],
                       "faits_non_adosses": [f"{x['unite']}={x['valeur']}" for x in non]})
    out["temoin_erreurs_k_etape3"] = temoin

    # Gate G6 : aucune question copiée d'un banc ; proximité lexicale maximale publiée (Jaccard sur les mots).
    g6 = json.loads((ICI.parent / "gate_g6/questions_g6.json").read_text(encoding="utf-8"))["questions"]
    bancs_txt = {f"{k[0]} {k[1]} t{k[2]}": set(norm(r["question"]).split()) for k, r in tours.items()}
    proches = []
    for q in g6:
        for t in q["tours"]:
            mots = set(norm(t).split())
            assert norm(t) not in {norm(r["question"]) for r in tours.values()}, f"question G6 copiée d'un banc : {q['id']}"
            best = max(bancs_txt.items(), key=lambda kv: len(mots & kv[1]) / len(mots | kv[1]))
            proches.append({"g6": q["id"], "banc_le_plus_proche": best[0],
                            "jaccard": round(len(mots & best[1]) / len(mots | best[1]), 2)})
    out["gate_g6"] = {"questions": len(g6), "tours": sum(len(q["tours"]) for q in g6),
                      "familles": dict(Counter(q["famille"] for q in g6)),
                      "jaccard_max": max(p["jaccard"] for p in proches),
                      "plus_proches": sorted(proches, key=lambda p: -p["jaccard"])[:5]}
    return out


if __name__ == "__main__":
    res = main()
    (ICI / "inventaire_etape6.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("controles", "inventaire")}, ensure_ascii=False, indent=1))
