"""État des lieux du vérificateur des chiffres (ordre 2026-10-28-0840, livrable 1). Hors ligne, 0 USD.

Rejoue le vérificateur de `main` (a0726e11, `src/v2/verificateur.py` inchangé) sur toutes les réponses archivées
d'octobre et mesure, pour chaque chiffre que le modèle écrit :
1. son statut au vérificateur : adossé, venu de l'élève, non adossé ;
2. pour un non adossé, sa famille (classement automatique, relu à la main sur échantillon, voir le rapport) :
   année, arrondi d'une valeur rendue, fraction hors règle, total calculé, nombre écrit dans le texte d'un outil sans
   valeur structurée, valeur rendue sous une autre unité, sinon inexpliqué ;
3. pour un adossé, la PAIRE chiffre-formation : la formation que le texte désigne pour ce chiffre (`[[id]]`) est-elle
   l'une de celles qui portent la valeur ? Le vérificateur ne regarde pas ce point (B93, B111) ;
4. les nombres du texte que le vérificateur ne lit pas du tout (hors unité contrôlée), par famille.

Attribution d'un chiffre à une formation (règle écrite après la relecture d'un premier tirage de 20, où la règle
« le marqueur qui précède » donnait 20 faux candidats sur 20 : le modèle écrit le marqueur tantôt avant, tantôt après
les chiffres, et nomme souvent les formations en clair, sans marqueur) : candidats = le marqueur qui précède et celui
qui suit le chiffre dans la même phrase de la même ligne ; tableaux exclus (un tableau désigné est remplacé par le bloc
du code, R7). Une paire est :
- `juste`      : un candidat porte la valeur (drapeau `ambigue` : deux candidats différents, un seul la porte) ;
- `fausse`     : aucun candidat ne la porte, une autre formation de la conversation la porte ;
- `nationale`  : seules des valeurs de portée non formation la portent (chiffres nationaux, procédures) ;
- `sans_marqueur` : aucun marqueur dans la phrase, la paire n'est pas lisible dans le texte.
Une paire fausse est un CANDIDAT : le rapport en relit un échantillon à la main pour mesurer la précision.

Corpus : chaque ligne de `results/**/*.jsonl` dont le chemin porte une date d'octobre 2026 et qui a une trace v2 ;
valeurs des outils de la conversation jusqu'à ce tour (comme `docs/v2/mesures/rejeu_verificateur.py`) ; tours
dédoublonnés sur le texte du 1er brouillon (les bancs recopient les réponses de référence à l'octet).
Textes mesurés : le 1er brouillon (écriture libre du modèle), le dernier brouillon (après réécriture), la réponse
servie (contrôle : chiffres non adossés restés).

Usage : .venv/bin/python docs/chiffres/mesures/etat_des_lieux.py [--sortie DOSSIER]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2 import verificateur as vf  # noqa: E402
from src.v2.designation import MARQUEUR  # noqa: E402

MOIS = re.compile(r"2026-10-\d\d")
_NB = re.compile(r"(?<![\w.,])(\d{1,3}(?:[  ]\d{3})+|\d+)(?:[.,](\d+))?")
_URL = re.compile(r"https?://\S+")
_CROCHETS = re.compile(r"\[\[[^\]]*\]\]")


SANS_VALEURS: Counter = Counter()


def corpus() -> dict:
    """Deux formats : lignes `.jsonl` du lanceur des bancs (`trace` v2), et fichiers `.json` des éclaireurs et rebancs
    (`conversations[].tours[]`, trace à plat dans le tour), ramenés au premier."""
    convs = defaultdict(list)
    for p in sorted((RACINE / "results").rglob("*.jsonl")):
        if not MOIS.search(str(p)):
            continue
        for k, ligne in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines()):
            if '"outils"' not in ligne:
                continue
            try:
                x = json.loads(ligne)
            except ValueError:
                continue
            t = x.get("trace") if isinstance(x, dict) else None
            if isinstance(t, dict) and isinstance(t.get("outils"), list):
                convs[(str(p.relative_to(RACINE)), x.get("id"))].append((x.get("turn") or 0, k, x))
    for p in sorted((RACINE / "results").rglob("*.json")):
        if not MOIS.search(str(p)) or p.stat().st_size > 200_000_000:
            continue
        brut = p.read_text(encoding="utf-8", errors="ignore")
        if '"brouillons"' not in brut or '"conversations"' not in brut:
            continue
        try:
            d = json.loads(brut)
        except ValueError:
            continue
        if not isinstance(d, dict) or not isinstance(d.get("conversations"), list):
            continue
        version = d.get("version") or (re.search(r"v2[a-z]\d?", p.name) or [None])[0]
        tours_f = [t for c in d["conversations"] if isinstance(c, dict) for t in (c.get("tours") or [])
                   if isinstance(t, dict) and isinstance(t.get("outils"), list)]
        if not any("valeurs" in o for t in tours_f for o in t["outils"]):
            # Archive sans valeurs structurées : le vérificateur n'y est pas rejouable. On lit ses verdicts enregistrés.
            SANS_VALEURS["fichiers"] += 1
            for t in tours_f:
                SANS_VALEURS["tours"] += 1
                ver = [v for v in (t.get("verifications") or []) if isinstance(v, dict)]
                if ver:
                    SANS_VALEURS["b1_adosses"] += len(ver[0].get("adosses") or [])
                    SANS_VALEURS["b1_non_adosses"] += len(ver[0].get("non_adosses") or [])
                    SANS_VALEURS["dernier_non_adosses"] += len(ver[-1].get("non_adosses") or [])
            continue
        for c in d["conversations"]:
            if not isinstance(c, dict):
                continue
            historique = []
            for k, t in enumerate(c.get("tours") or []):
                if not isinstance(t, dict) or not isinstance(t.get("outils"), list):
                    continue
                q = t.get("question") if isinstance(t.get("question"), str) else str(t.get("message") or "")
                x = {"id": c.get("id"), "turn": k, "question": q, "history": list(historique), "version": version,
                     "answer": t.get("reponse") or "",
                     "trace": {"outils": t["outils"], "brouillons": t.get("brouillons") or [],
                               "phrases_retirees": t.get("phrases_retirees") or [], "secours": t.get("secours")}}
                convs[(str(p.relative_to(RACINE)), c.get("id"))].append((k, k, x))
                historique += [{"role": "user", "content": q}, {"role": "assistant", "content": x["answer"]}]
    return convs


def messages_eleve(x: dict) -> list[str]:
    out = [h.get("content") or "" for h in (x.get("history") or []) if isinstance(h, dict) and h.get("role") == "user"]
    return out + [x.get("question") or ""]


# ── Familles d'un non adossé ──────────────────────────────────────────────────────────────────

def _nombres_texte(textes: list[str]) -> set[float]:
    out = set()
    for t in textes:
        for m in _NB.finditer(_CROCHETS.sub(" ", t or "")):
            try:
                out.add(vf._to_float(m.group(1), m.group(2)))
            except ValueError:
                pass
    return out


def famille_non_adosse(c: dict, valeurs: list[dict], nombres_outils: set[float]) -> str:
    v, u = c["valeur"], c["unite"]
    if vf.est_fraction(u):
        proches = [x for x in valeurs if x["unite"] == "pct" and abs(x["valeur"] - v) <= 10]
        return "fraction_hors_regle" if proches else "inexplique"
    if float(v).is_integer() and 1900 <= v <= 2100 and u in ("effectif", "places", "eur"):
        return "annee"
    meme = [x["valeur"] for x in valeurs if x["unite"] == u]
    if u == "pct" and any(abs(x - v) <= 3 for x in meme):
        return "arrondi"
    if u != "pct" and any(x and abs(x - v) / max(abs(x), 1) <= 0.06 for x in meme):
        return "arrondi"
    if u in ("eur", "effectif", "places"):
        if any(abs(a * k - v) <= 1 for a in meme for k in (2, 3, 4, 5)) or \
                any(abs(a + b - v) <= 1 or abs(abs(a - b) - v) <= 1 for i, a in enumerate(meme) for b in meme[i + 1:]):
            return "total_calcule"
    if v in nombres_outils:
        return "texte_outil"
    autres = [x for x in valeurs if x["unite"] != u and abs(x["valeur"] - v) <= vf.TOLERANCE.get(x["unite"], 0.5)]
    if autres:
        return "autre_unite"
    return "inexplique"


# ── Paires chiffre-formation ──────────────────────────────────────────────────────────────────

_PHRASE = re.compile(r"(?<=[;!?])\s+|(?<=\.)\s+(?=[A-ZÀ-Ý*(\[-])")
_FORMATION = ("psup", "psup_app", "mm")


def morceaux(texte: str) -> list[tuple[str, str | None, str | None, str]]:
    """(ligne, marqueur précédent, marqueur suivant, morceau) : chaque phrase de chaque ligne hors tableau, coupée aux
    marqueurs ; le morceau entre deux marqueurs a pour candidats ces deux marqueurs, dans la même phrase seulement."""
    out = []
    for ligne in (texte or "").split("\n"):
        if not ligne.strip() or ligne.lstrip().startswith("|"):
            continue
        for phrase in _PHRASE.split(ligne):
            ms = list(MARQUEUR.finditer(phrase))
            bornes = [0] + [x for m in ms for x in (m.start(), m.end())] + [len(phrase)]
            for i in range(len(ms) + 1):
                prec = ms[i - 1].group(1) if i > 0 else None
                suiv = ms[i].group(1) if i < len(ms) else None
                out.append((ligne, prec, suiv, phrase[bornes[2 * i]:bornes[2 * i + 1]]))
    return out


def paires(texte: str, valeurs: list[dict], eleve) -> list[dict]:
    """Paire de chaque chiffre adossé hors tableau. Candidats : le marqueur qui précède et celui qui suit, dans la même
    phrase (le modèle écrit l'un ou l'autre ordre). `juste` si un candidat porte la valeur ; `fausse` si aucun ne la
    porte alors qu'une formation de la conversation la porte ; `ambigue` est un drapeau : les deux candidats existent,
    diffèrent, et un seul porte la valeur (le texte ne dit pas à laquelle le chiffre appartient)."""
    out = []
    for ligne, prec, suiv, seg in morceaux(texte):
        if not seg.strip():
            continue
        cands = [c for c in (prec, suiv) if c]
        r = vf.verifier(seg, valeurs, eleve)
        for c in r["adosses"]:
            ids = {p["id"] for p in c["porteurs"]}
            formation = {i for i in ids if (i or "").split(":")[0] in _FORMATION}
            if not formation:
                statut = "nationale"
            elif not cands:
                statut = "sans_marqueur"
            elif any(x in ids for x in cands):
                statut = "juste"
            else:
                statut = "fausse"
            ambigue = statut == "juste" and len(set(cands)) == 2 and sum(x in ids for x in cands) == 1
            out.append({"valeur": c["valeur"], "unite": c["unite"], "ligne": ligne.strip(), "segment": seg.strip(),
                        "id": prec or suiv, "candidats": cands, "statut": statut, "ambigue": ambigue,
                        "porteurs": sorted(ids)[:6]})
    return out


# ── Nombres que le vérificateur ne lit pas ────────────────────────────────────────────────────

_DUREE = re.compile(r"^[  ]?(?:ans?|années?|mois|semaines?|jours?|heures?|h\b|semestres?|trimestres?)", re.I)
_RANG = re.compile(r"^(?:er|re|ère|e|è|ème|eme|nd|nde)\b", re.I)
_ECTS = re.compile(r"^[  ]?(?:ECTS|crédits?)", re.I)
_BAC = re.compile(r"bac[  ]?\+[  ]?$", re.I)


def nombres_libres(texte: str, lus: list) -> Counter:
    """Familles des nombres hors chiffres contrôlés (hors marqueurs, URL et liste « Sources »)."""
    corps = (texte or "").split("\nSources :")[0]
    lus_par_ligne = Counter((c.line, round(c.value, 2)) for c in lus)
    out = Counter()
    for brute in corps.split("\n"):
        ligne = _URL.sub(lambda m: " " * len(m.group(0)), _CROCHETS.sub(lambda m: " " * len(m.group(0)), brute))
        vus = Counter()
        fractions = [m.span() for m in vf._FRACTION.finditer(ligne)]
        for m in _NB.finditer(ligne):
            if any(a <= m.start() < b for a, b in fractions):
                continue            # « 1 sur 3 » : lu comme une fraction par le vérificateur
            v = vf._to_float(m.group(1), m.group(2))
            cle = (brute.strip(), round(v, 2))
            if vus[cle] < lus_par_ligne.get(cle, 0):
                vus[cle] += 1
                continue
            apres, avant = ligne[m.end():], ligne[:m.start()]
            if re.match(r"^\s*(?:[-*]\s*)?$", avant) and re.match(r"^[.)]\s", apres):
                f = "liste_numerotee"
            elif float(v).is_integer() and 1900 <= v <= 2100:
                f = "annee"
            elif _BAC.search(avant):
                f = "niveau_bac_plus"
            elif _RANG.match(apres):
                f = "rang"
            elif _DUREE.match(apres):
                f = "duree"
            elif _ECTS.match(apres):
                f = "ects"
            elif re.match(r"^[  ]?(?:/20|sur 20)", apres):
                f = "note_sur_20"
            elif re.match(r"^[  ]?(?:janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|"
                          r"décembre)", apres, re.I):
                f = "date"
            elif re.match(r"^[  ]?(?:%|€|euros?|places?)", apres, re.I):
                f = "unite_controlee_non_lue"
            else:
                f = "autre"
            out[f] += 1
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sortie", default=str(Path(__file__).resolve().parent / "etat_des_lieux"))
    args = ap.parse_args()
    sortie = Path(args.sortie)
    sortie.mkdir(parents=True, exist_ok=True)

    convs = corpus()
    vus: set[str] = set()
    tot = Counter()
    statut = {k: Counter() for k in ("b1", "dernier", "servi")}
    unites = {k: Counter() for k in ("b1", "dernier")}
    familles = Counter()
    familles_ex = defaultdict(list)
    paires_b1, paires_der = Counter(), Counter()
    paires_ex = []
    libres = Counter()
    libres_ex = []
    par_fichier = Counter()
    tours_avec_na = Counter()
    par_version = defaultdict(Counter)
    temps = Counter()
    servis_na = []
    for (fichier, cid), tours in sorted(convs.items()):
        valeurs: list = []
        textes_outils: list[str] = []
        for _, _, x in sorted(tours, key=lambda z: (z[0], z[1])):
            t = x["trace"]
            valeurs = valeurs + [v for o in t["outils"] for v in (o.get("valeurs") or [])]
            textes_outils = textes_outils + [o.get("texte") or "" for o in t["outils"]]
            brouillons = [b for b in (t.get("brouillons") or []) if b]
            if not brouillons:
                tot["tours_sans_brouillon"] += 1
                continue
            h = hashlib.sha256(brouillons[0].encode()).hexdigest()
            if h in vus:
                tot["doublons"] += 1
                continue
            vus.add(h)
            tot["tours"] += 1
            par_fichier[fichier] += 1
            version = str(x.get("version") or "?")
            par_version[version]["tours"] += 1
            eleve = vf.chiffres_eleve(messages_eleve(x))
            nombres_outils = _nombres_texte(textes_outils)
            # Réponse servie : son corps seulement ; la liste « Sources » est écrite par le code, et ses URL encodées
            # (« %20 ») se lisent comme des pourcentages (relevé du 28/10 : 72 des 83 « non adossés servis »).
            servi = (x.get("answer") or "").split("\nSources :")[0]
            for nom, texte in (("b1", brouillons[0]), ("dernier", brouillons[-1]), ("servi", servi)):
                r = vf.verifier(texte, valeurs, eleve)
                for k in ("adosses", "eleve", "non_adosses"):
                    statut[nom][k] += len(r[k])
                if nom in unites:
                    for c in r["adosses"] + r["eleve"] + r["non_adosses"]:
                        unites[nom][c["unite"].split(":")[0] if not vf.est_fraction(c["unite"]) else "fraction"] += 1
                if r["non_adosses"]:
                    tours_avec_na[nom] += 1
                par_version[version][f"{nom}_chiffres"] += sum(len(r[k]) for k in ("adosses", "eleve", "non_adosses"))
                par_version[version][f"{nom}_non_adosses"] += len(r["non_adosses"])
                if nom == "servi":
                    servis_na += [{"fichier": fichier, "conv": cid, "tour": x.get("turn"), "version": version,
                                   "secours": t.get("secours"), "valeur": c["valeur"], "unite": c["unite"],
                                   "ligne": c["ligne"][:300]} for c in r["non_adosses"]]
                if nom == "b1":
                    for c in r["non_adosses"]:
                        f = famille_non_adosse(c, valeurs, nombres_outils)
                        familles[f] += 1
                        familles_ex[f].append({"fichier": fichier, "id": cid, "tour": x.get("turn"),
                                               "valeur": c["valeur"], "unite": c["unite"], "ligne": c["ligne"][:300]})
                    for p in paires(texte, valeurs, eleve):
                        paires_b1[p["statut"]] += 1
                        paires_b1["drapeau_ambigue"] += p["ambigue"]
                if nom == "dernier":
                    servi = x.get("answer") or ""
                    for p in paires(texte, valeurs, eleve):
                        paires_der[p["statut"]] += 1
                        par_version[version][f"paire_{p['statut']}"] += 1
                        paires_der["drapeau_ambigue"] += p["ambigue"]
                        par_version[version]["paire_drapeau_ambigue"] += p["ambigue"]
                        if p["statut"] == "fausse":
                            frag = MARQUEUR.sub("", p["segment"]).strip()[:40]
                            p["servi"] = bool(frag) and frag in servi
                            paires_der["fausse_servie" if p["servi"] else "fausse_retiree"] += 1
                            paires_ex.append({"fichier": fichier, "conv": cid, "tour": x.get("turn"), **p})
                    lus = vf.chiffres(texte)
                    lib = nombres_libres(texte, lus)
                    libres += lib
                    if lib.get("autre"):
                        libres_ex.append({"fichier": fichier, "conv": cid, "tour": x.get("turn"),
                                          "n_autre": lib["autre"]})
            tot["reecrits"] += len(brouillons) > 1
            # Temps de la réécriture : appels au cerveau après le premier appel qui écrit du texte (1er brouillon).
            appels = [a for a in (t.get("appels_modele") or []) if isinstance(a, dict)]
            k1 = next((i for i, a in enumerate(appels) if (a.get("caracteres_texte") or 0) > 0), None)
            if k1 is not None and len(brouillons) > 1:
                sec = sum(a.get("secondes") or 0 for a in appels[k1 + 1:])
                b1_na = bool(vf.verifier(brouillons[0], valeurs, eleve)["non_adosses"])
                cle = "reecriture_avec_non_adosse_b1" if b1_na else "reecriture_sans_non_adosse_b1"
                temps[cle + "_tours"] += 1
                temps[cle + "_secondes"] += round(sec, 2)
            if appels:
                temps["cerveau_secondes_tous_tours"] += round(sum(a.get("secondes") or 0 for a in appels), 2)
                temps["tours_avec_appels"] += 1
            tot["phrases_retirees"] += len(t.get("phrases_retirees") or [])

    resume = {
        "corpus": {"fichiers": len(par_fichier), **tot},
        "archives_sans_valeurs_verdicts_enregistres": dict(SANS_VALEURS),
        "statut_chiffres": {k: dict(v) for k, v in statut.items()},
        "unites": {k: dict(v) for k, v in unites.items()},
        "tours_avec_non_adosse": dict(tours_avec_na),
        "temps_reecriture": {k: round(v, 1) for k, v in temps.items()},
        "familles_non_adosses_b1": dict(familles.most_common()),
        "paires_b1": dict(paires_b1),
        "paires_dernier_brouillon": dict(paires_der),
        "nombres_libres_dernier_brouillon": dict(libres.most_common()),
        "par_version": {k: dict(v) for k, v in sorted(par_version.items())},
        "par_fichier": dict(par_fichier),
    }
    (sortie / "resume.json").write_text(json.dumps(resume, ensure_ascii=False, indent=1), encoding="utf-8")
    (sortie / "non_adosses_b1.json").write_text(json.dumps(familles_ex, ensure_ascii=False, indent=1), encoding="utf-8")
    (sortie / "non_adosses_servis.json").write_text(json.dumps(servis_na, ensure_ascii=False, indent=1), encoding="utf-8")
    (sortie / "paires_fausses.json").write_text(json.dumps(paires_ex, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in resume.items() if k != "par_fichier"}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
