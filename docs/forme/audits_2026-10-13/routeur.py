"""Audit 1 (ordre 2026-10-13-1018) : le routeur (filtre de périmètre, `src/rag/scope_classifier.py`) sur les archives v2.
Lecture seule, aucun modèle. Rejouable :

    PYTHONPATH=. python docs/forme/audits_2026-10-13/routeur.py --sortie docs/forme/audits_2026-10-13/routeur.json

Méthode, écrite avant la mesure :
- corpus = tous les tours rendus des archives (`docs/couverture/rendu/mesures/archives.py`, `tours()`), v2 seulement
  (version qui commence par « v2 ») ; dédoublonnage par (question normalisée, réponse) pour les listes ;
- un tour est un court-circuit si sa réponse COMMENCE par l'une des 4 réponses écrites d'avance du classifieur
  (OUT_OF_SCOPE, URGENT, IDENTITY, GREETING : 60 premiers caractères) ; le label vient de la trace quand elle existe
  (`trace.filtre` de la ligne même du tour : fichier et rang ; la première version joignait par texte de question, tous
  runs confondus, et donnait à une question la raison d'un autre run, corrigé le 13/10), sinon de ce texte ;
- la règle déclenchante est rejouée sur la question, sans modèle : regex identité, salutation, urgence (ordre du
  classifieur) ; une regex trouvée donne son motif et sa ligne dans le fichier ; aucune regex = décision du modèle de
  filtre (« llm »), dont la raison n'est connue que par la trace ;
- familles de questions légitimes hors orientation stricte : motifs ci-dessous, écrits avant la mesure, cherchés dans
  toutes les questions v2 ; pour chacune, ce que Claire a répondu (court-circuit et label, ou réponse complète).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(RACINE / "docs/couverture/rendu/mesures"))
from archives import tours  # noqa: E402
from src.rag import scope_classifier as sc  # noqa: E402

FICHIER = RACINE / "src/rag/scope_classifier.py"
LIGNES = FICHIER.read_text(encoding="utf-8").splitlines()
REPONSES = {"out_of_scope": sc.OUT_OF_SCOPE_RESPONSE, "urgent": sc.URGENT_RESPONSE,
            "identity": sc.IDENTITY_RESPONSE, "greeting": sc.GREETING_RESPONSE}
FAMILLES = {
    "donnees_personnelles_memoire": r"\b(mes donn[ée]es|donn[ée]es (?:sur|de) moi|tu (?:te )?souviens|tu sais (?:sur|de) moi|"
                                    r"m[ée]moire|oublie|efface|supprime|rgpd|qu'?est-ce que tu sais)\b",
    "moral_stress": r"\b(stress|angoiss|peur|craque|d[ée]prim|moral|fatigu|d[ée]courag|perdu|nul(?:le)?\b|panique|"
                    r"tiens plus|j'en peux plus)",
    "fonctionnement_claire": r"\b(tu es (?:une? )?(?:ia|robot|bot)|qui es[- ]tu|comment tu (?:marches|fonctionnes)|"
                             r"d'o[uù] viennent|tes sources|tu te trompes|fiable|chatgpt|comment tu sais)",
    "parents": r"\b(mon fils|ma fille|mon enfant|nos enfants|en tant que parent|je suis (?:sa|son) (?:m[eè]re|p[eè]re)|"
               r"notre fils|notre fille)\b",
    "organisation_calendrier": r"\b(calendrier|date limite|quand (?:faut|dois|est-ce)|avant le \d|inscription|"
                               r"dossier (?:à|a) rendre|v(?:oe|œ)ux|phase compl[ée]mentaire|r[ée]sultats? parcoursup)\b",
}


def norme(s: str) -> str:
    s = unicodedata.normalize("NFKD", (s or "").lower()).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", s).strip()


def ligne_du_motif(motif: str) -> int | None:
    for k, l in enumerate(LIGNES, 1):
        if motif in l:
            return k
    for k, l in enumerate(LIGNES, 1):              # motif écrit sur plusieurs chaînes : sa première moitié
        if motif[:30] in l:
            return k
    return None


def regle(question: str) -> dict:
    for label, f in (("identity", sc.detect_identity_signals_regex), ("greeting", sc.detect_greeting_signals_regex),
                     ("urgent", sc.detect_urgent_signals_regex)):
        m = f(question)
        if m:
            return {"via": f"regex_{label}", "label_regex": label, "motif": m[0], "ligne": ligne_du_motif(m[0])}
    return {"via": "llm", "label_regex": None, "motif": None, "ligne": None}


def label_par_texte(rendu: str) -> str | None:
    for label, rep in REPONSES.items():
        if (rendu or "").strip().startswith(rep.strip()[:60]):
            return label
    return None


def mesurer() -> dict:
    tous = [t for t in tours() if str(t.get("version") or "").startswith("v2")]
    traces = {}                    # (fichier, rang) -> trace.filtre ; rang = numéro de ligne non vide, comme `tours()`
    for p in sorted((RACINE / "results").rglob("*.jsonl")):
        lignes = [x for x in p.read_text(encoding="utf-8", errors="ignore").splitlines() if x.strip()]
        for k, l in enumerate(lignes, 1):
            if '"filtre"' not in l:
                continue
            try:
                r = json.loads(l)
            except ValueError:
                continue
            f = (r.get("trace") or {}).get("filtre") if isinstance(r, dict) else None
            if f:
                traces[(str(p.relative_to(RACINE)), k)] = {**f, "id": r.get("id"), "turn": r.get("turn"),
                                                           "historique": len(r.get("history") or [])}
    cc, par_label, uniques = [], Counter(), {}
    for t in tous:
        lab = label_par_texte(t["rendu"])
        if not lab:
            continue
        f = traces.get((t["fichier"], t["rang"])) or {}
        rg = regle(t["question"])
        cc.append(t)
        par_label[lab] += 1
        cle = (norme(t["question"]), lab)
        u = uniques.setdefault(cle, {"question": t["question"], "label": lab, "occurrences": 0, "fichiers": set(),
                                     "versions": set(), **rg, "raisons_trace": set(), "via_trace": set(), "ids": set(),
                                     "historique_max": 0})
        u["occurrences"] += 1
        u["fichiers"].add(t["fichier"])
        u["versions"].add(t.get("version") or "?")
        if f:
            u["raisons_trace"].add(f.get("reason"))
            u["via_trace"].add(f.get("via"))
            u["ids"].add(f"{f.get('id')}#{f.get('turn')}")
            u["historique_max"] = max(u["historique_max"], f["historique"])
    fam = defaultdict(list)
    vus = set()
    for t in tous:
        q = t["question"] or ""
        for nom, rx in FAMILLES.items():
            if re.search(rx, q, re.I) and (nom, norme(q)) not in vus:
                vus.add((nom, norme(q)))
                lab = label_par_texte(t["rendu"])
                fam[nom].append({"question": q, "reponse": f"court-circuit {lab}" if lab else "réponse complète",
                                 "extrait": (t["rendu"] or "")[:300], "fichier": t["fichier"], "version": t.get("version")})
    return {"methode": __doc__, "tours_v2": len(tous), "courts_circuits": len(cc), "par_label": dict(par_label),
            "uniques": [{**u, "fichiers": sorted(u["fichiers"]), "versions": sorted(u["versions"])}
                        for u in uniques.values()],
            "familles": {k: {"questions": len(v), "court_circuit": sum(x["reponse"] != "réponse complète" for x in v),
                             "exemples": v} for k, v in fam.items()}}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sortie", type=Path, required=True)
    a = ap.parse_args()
    r = mesurer()
    a.sortie.write_text(json.dumps(r, ensure_ascii=False, indent=1, default=sorted), encoding="utf-8")
    print(json.dumps({k: r[k] for k in ("tours_v2", "courts_circuits", "par_label")}, ensure_ascii=False))
    for u in sorted(r["uniques"], key=lambda x: (x["label"], -x["occurrences"])):
        print(f"[{u['label']:12s}] x{u['occurrences']:2d} {u['via']:15s} l.{u['ligne']} {u['question'][:110]!r}"
              f" | {sorted(u['ids'])} hist<={u['historique_max']} trace: {sorted(u['via_trace'])} {sorted(u['raisons_trace'])}")
    for k, v in r["familles"].items():
        print(f"famille {k}: {v['questions']} questions, {v['court_circuit']} court-circuitées")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
