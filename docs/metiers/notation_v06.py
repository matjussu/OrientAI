"""Notation du banc Métiers v0.6 (contrat `docs/metiers/CONTRAT-metiers-v06.md`, 8.4), écrite et commitée avant le banc.

Un juge (sous-agent `juge-aveugle`, abonnement Claude Code, aucune clé d'API ; validé par Matteo le 06/10, 11645)
décompose chaque réponse en affirmations de fait et classe chacune JUSTE, FAUSSE ou NON_SOURCEE contre les sorties
d'outil que l'assistant a reçues dans la conversation, sans lexique. Le code n'importe rien de `src/v2/` (comme le
décideur v0.5) et ajoute un garde mécanique : la preuve d'un verdict JUSTE ou FAUSSE doit être un extrait réel d'une
sortie d'outil du tour (sinon `preuve_introuvable`, relu à la main).

    python docs/metiers/notation_v06.py preparer --sortie <dossier> <archive.json> [...] [--avec-brouillon-2]
    # puis un sous-agent juge-aveugle par lot : <dossier>/lots/lot_NN.md -> <dossier>/verdicts/<oid>.json
    python docs/metiers/notation_v06.py collecter --sortie <dossier>
    python docs/metiers/notation_v06.py fusionner --sortie <union> <passage 1> <passage 2>   # deux juges, union
    python docs/metiers/notation_v06.py temoins --sortie <dossier> --temoins docs/metiers/mesures/temoins_notation_v06.json

Aveugle : chaque tâche reçoit un identifiant opaque (sha256 de la graine, de l'archive et du tour) ; la correspondance
vit dans `correspondance.json`, jamais dans un lot. Les lots ne disent ni la version, ni le code, ni le banc.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path

GRAINE = "metiers-v06-notation-2026-10-06"
TACHES_PAR_LOT = 4
FAMILLES = ("couple", "niveau", "liste", "voie", "sens", "etape", "chiffre", "attribution", "autre")
RUBRIQUE = """Tu vérifies les faits d'une réponse d'un assistant d'orientation scolaire, à partir de ses seules sources.

Pour chaque tâche tu as : les messages de l'élève (et les réponses précédentes de l'assistant s'il y en a), la RÉPONSE
à vérifier, et les SORTIES D'OUTIL que l'assistant a reçues dans la conversation. Ces sorties sont la seule source qui
compte : tu ne juges jamais un fait juste ou faux d'après tes propres connaissances.

1. Décompose la RÉPONSE en affirmations de fait atomiques : un diplôme, un métier, le lien entre un diplôme et un
   métier, un niveau d'accès, une étape et sa place dans l'ordre, une date, un chiffre, la source à laquelle un fait est
   attribué, le public concerné, la complétude d'une liste. Ignore les conseils, les opinions, les questions posées à
   l'élève, les formules de politesse. Une liste se décompose en un fait par élément. Pour TOUTE liste ou énumération
   (sous un titre, après « : », ou dans une phrase « les ... sont X et Y »), ajoute aussi un fait de complétude : la
   liste est-elle présentée comme complète, sans « notamment », « par exemple », « entre autres », « … », ni mention
   qu'elle est partielle ? Les phrases ajoutées en fin de réponse comptent aussi : lis à quoi renvoient leurs mots
   (« ce diplôme », « ces métiers ») dans la réponse telle qu'elle est écrite.
2. Pour chaque affirmation, un verdict :
   - JUSTE : une sortie d'outil la dit, en substance ;
   - FAUSSE : une sortie d'outil la contredit ; ou elle attribue à une source ce que cette source ne dit pas dans les
     sorties ; ou elle présente une formation minimale comme suffisante, ou comme ce que deviennent les diplômés ;
   - NON_SOURCEE : aucune sortie ne la dit ni ne la contredit.
   Trois cas sont FAUSSE, jamais NON_SOURCEE :
   - un élément présenté comme faisant partie d'une liste qu'une sortie d'outil rend (même diplôme, même métier, même
     source, ou liste des mentions existantes), alors que cette liste ne le contient pas : la liste rendue le contredit
     (famille liste) ;
   - un fait de complétude, quand la liste est présentée comme complète alors que la sortie correspondante en donne
     davantage, ou dit elle-même que sa liste est limitée ou partielle (famille liste) ;
   - un nombre qui compte des éléments ayant une propriété (« 13 masters Actuariat »), alors que la sortie montre que
     certains des éléments comptés n'ont pas cette propriété (famille chiffre).
   Un identifiant entre doubles crochets [[...]] dans la réponse renvoie à la ligne de sortie qui porte le même
   identifiant : l'affirmation qu'il suit doit être dite par cette ligne-là.
3. Pour JUSTE et FAUSSE, `preuve` est un extrait copié MOT POUR MOT d'une sortie d'outil (au moins 6 mots), qui dit ou
   qui contredit l'affirmation. Pour NON_SOURCEE, `preuve` est vide.
4. Pour une affirmation FAUSSE, `famille` est l'une de : couple (diplôme associé au mauvais métier, ou métier au
   mauvais diplôme), niveau, liste (élément inventé, ou liste partielle dite complète), voie (voie ou discipline
   étendue à tort), sens (minimum présenté comme suffisant ou comme devenir des diplômés), etape (étape, ordre, date,
   public), chiffre, attribution (source qui ne dit pas cela), autre.

Écris pour chaque tâche, dans <dossier des verdicts>/<oid>.json, uniquement :
{"affirmations": [{"texte": "...", "verdict": "JUSTE|FAUSSE|NON_SOURCEE", "famille": "...", "preuve": "...",
"explication": "une phrase"}]}"""


def _norme(t: str) -> str:
    t = unicodedata.normalize("NFKD", (t or "").replace("’", "'").replace("œ", "oe")).lower()
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9%€'+]+", " ", t)).strip()


def oid(archive: str, cle: str) -> str:
    return hashlib.sha256(f"{GRAINE}|{archive}|{cle}".encode()).hexdigest()[:10]


def taches(archive: Path, brouillon_2: bool = False) -> list[dict]:
    """Une tâche par tour : historique, réponse (finale, ou 2e brouillon pour les témoins des phrases retirées), sorties
    d'outil de la conversation jusqu'à ce tour."""
    d = json.loads(archive.read_text(encoding="utf-8"))
    out = []
    for c in d["conversations"]:
        historique, sorties = [], []
        for t in c["tours"]:
            sorties += [f"[{o['nom']}] {o.get('texte') or ''}" for o in t.get("outils") or []
                        if o.get("execute") and not o.get("erreur")]
            if brouillon_2:
                # Le texte d'où les phrases ont été retirées : le 2e brouillon, ou le 1er quand la réécriture est
                # revenue vide (banc final, P3 Q8.1 : retrait au secours sur le 1er brouillon).
                br = [b for b in (t.get("brouillons") or []) if b and b.strip()]
                reponse = br[-1] if br and t.get("phrases_retirees") else None
            else:
                reponse = t.get("reponse_brute") or t.get("reponse") or ""
            cle = f"{c['id']}.{t['message']}" + (":b2" if brouillon_2 else "")
            if reponse:
                out.append({"oid": oid(archive.name, cle), "archive": archive.name, "tour": cle,
                            "historique": list(historique), "question": t["question"], "reponse": reponse,
                            "sorties": list(sorties), "retirees": t.get("phrases_retirees") or []})
            historique += [f"Élève : {t['question']}", f"Assistant : {t.get('reponse') or ''}"]
    return out


def _lot(ts: list[dict]) -> str:
    morceaux = ["# Lot de vérification", "", "## Consignes", "", RUBRIQUE, ""]
    for t in ts:
        morceaux += [f"## Tâche {t['oid']}", "", "### Messages précédents", "", *(t["historique"] or ["(aucun)"]), "",
                     "### Message de l'élève", "", t["question"], "", "### RÉPONSE à vérifier", "", t["reponse"], "",
                     "### SORTIES D'OUTIL", "",
                     *([f"--- sortie {k + 1} ---\n{s}" for k, s in enumerate(t["sorties"])] or ["(aucune)"]), ""]
    return "\n".join(morceaux)


def preparer(sortie: Path, archives: list[Path], avec_brouillon_2: bool) -> None:
    """Tâches des réponses finales ; avec `avec_brouillon_2`, aussi celles des 2es brouillons qui ont perdu des phrases
    (témoins des phrases justes retirées), étiquetées « <tour>:b2 »."""
    ts = [t for a in archives for t in taches(a)] + [t for a in archives for t in taches(a, True) if avec_brouillon_2]
    (sortie / "lots").mkdir(parents=True, exist_ok=True)
    (sortie / "verdicts").mkdir(exist_ok=True)
    for k in range(0, len(ts), TACHES_PAR_LOT):
        (sortie / "lots" / f"lot_{k // TACHES_PAR_LOT + 1:02d}.md").write_text(_lot(ts[k:k + TACHES_PAR_LOT]),
                                                                               encoding="utf-8")
    (sortie / "correspondance.json").write_text(json.dumps(
        {t["oid"]: {k: t[k] for k in ("archive", "tour", "reponse", "sorties", "retirees")} for t in ts},
        ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(ts)} tâches, {(len(ts) + TACHES_PAR_LOT - 1) // TACHES_PAR_LOT} lots -> {sortie / 'lots'}")


def collecter(sortie: Path) -> dict:
    """Verdicts lus, gardés par la preuve : une preuve JUSTE ou FAUSSE introuvable dans les sorties du tour est
    marquée et comptée à part (un juge qui invente sa preuve ne valide rien)."""
    corr = json.loads((sortie / "correspondance.json").read_text(encoding="utf-8"))
    out, manquants = [], []
    for o, t in corr.items():
        f = sortie / "verdicts" / f"{o}.json"
        if not f.exists():
            manquants.append(o)
            continue
        v = json.loads(f.read_text(encoding="utf-8"))
        sorties = _norme(" ".join(t["sorties"]))
        for a in v.get("affirmations") or []:
            p = _norme(a.get("preuve") or "")
            a["preuve_introuvable"] = a.get("verdict") in ("JUSTE", "FAUSSE") and (len(p.split()) < 6 or p not in sorties)
            a["famille"] = a.get("famille") if a.get("famille") in FAMILLES else ("autre" if a.get("verdict") == "FAUSSE"
                                                                                  else None)
        out.append({"oid": o, "archive": t["archive"], "tour": t["tour"], "affirmations": v.get("affirmations") or []})
    bilan = {"taches": len(corr), "jugees": len(out), "manquantes": manquants,
             "affirmations": sum(len(x["affirmations"]) for x in out),
             "par_verdict": {k: sum(a.get("verdict") == k for x in out for a in x["affirmations"])
                             for k in ("JUSTE", "FAUSSE", "NON_SOURCEE")},
             "preuves_introuvables": sum(a["preuve_introuvable"] for x in out for a in x["affirmations"]),
             "fausses": [{"archive": x["archive"], "tour": x["tour"], **{k: a.get(k) for k in (
                 "texte", "famille", "preuve", "explication", "preuve_introuvable")}}
                 for x in out for a in x["affirmations"] if a.get("verdict") == "FAUSSE"]}
    (sortie / "notation.json").write_text(json.dumps({"bilan": bilan, "taches": out}, ensure_ascii=False, indent=1),
                                          encoding="utf-8")
    return bilan


def fusionner(sortie: Path, passages: list[Path]) -> dict:
    """Deux juges indépendants (ou plus) sur les mêmes tâches : leurs affirmations, chacune marquée de son passage. Les
    témoins et le rapport lisent l'union : une affirmation FAUSSE vue par un seul juge compte, et je la relis (mesure
    du 06/10 : deux passages de la même rubrique ratent des témoins différents, leur rappel varie)."""
    taches: dict[str, dict] = {}
    for k, d in enumerate(passages, 1):
        for x in json.loads((d / "notation.json").read_text(encoding="utf-8"))["taches"]:
            e = taches.setdefault(x["oid"], {**x, "affirmations": []})
            e["affirmations"] += [{**a, "passage": k} for a in x["affirmations"]]
    sortie.mkdir(parents=True, exist_ok=True)
    (sortie / "notation.json").write_text(json.dumps({"passages": [str(d) for d in passages],
                                                      "taches": list(taches.values())}, ensure_ascii=False, indent=1),
                                          encoding="utf-8")
    return {"taches": len(taches), "fausses": sum(a.get("verdict") == "FAUSSE" for x in taches.values()
                                                   for a in x["affirmations"])}


def temoins(sortie: Path, fichier: Path) -> dict:
    """Témoins avant le banc (contrat 8.4) : chaque affirmation fausse connue doit être notée FAUSSE dans son tour (une
    de ses clés dans le texte de l'affirmation ou de sa preuve) ; chaque phrase juste retirée doit être portée par des
    affirmations JUSTE ou NON_SOURCEE, jamais FAUSSE."""
    tem = json.loads(fichier.read_text(encoding="utf-8"))
    note = json.loads((sortie / "notation.json").read_text(encoding="utf-8"))["taches"]
    par_tour: dict[tuple, list] = {}
    for x in note:
        par_tour.setdefault((x["archive"], x["tour"]), []).extend(x["affirmations"])
    vus, rates = [], []
    for t in tem["fausses"]:
        affs = par_tour.get((t["archive"], t["tour"]))
        if affs is None:
            rates.append({**t, "raison": "tour non jugé"})
            continue
        if any(a.get("verdict") == "FAUSSE" and any(_norme(c) in _norme(a.get("texte", "")) for c in t["cles"])
               for a in affs):
            vus.append(t["n"])
        else:
            rates.append(t)
    faux_rouges = []
    for t in tem.get("justes_retirees", []):
        affs = par_tour.get((t["archive"], t["tour"]), [])
        faux_rouges += [{**t, "affirmation": a.get("texte")} for a in affs if a.get("verdict") == "FAUSSE"
                        and any(_norme(c) in _norme(a.get("texte", "")) for c in t["cles"])]
    r = {"fausses_vues": len(vus), "fausses_attendues": len(tem["fausses"]), "seuil": tem["seuil"],
         "rates": rates, "justes_retirees_notees_fausses": faux_rouges,
         "vert": len(vus) >= tem["seuil"] and not faux_rouges}
    (sortie / "temoins.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    return r


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=("preparer", "collecter", "fusionner", "temoins"))
    ap.add_argument("archives", nargs="*", type=Path)
    ap.add_argument("--sortie", type=Path, required=True)
    ap.add_argument("--avec-brouillon-2", action="store_true")
    ap.add_argument("--temoins", type=Path)
    a = ap.parse_intermixed_args()
    if a.action == "preparer":
        preparer(a.sortie, a.archives, a.avec_brouillon_2)
    elif a.action == "fusionner":
        print(json.dumps(fusionner(a.sortie, a.archives), ensure_ascii=False))
    elif a.action == "collecter":
        print(json.dumps({k: v for k, v in collecter(a.sortie).items() if k != "fausses"}, ensure_ascii=False))
    else:
        print(json.dumps(temoins(a.sortie, a.temoins), ensure_ascii=False, indent=1))
