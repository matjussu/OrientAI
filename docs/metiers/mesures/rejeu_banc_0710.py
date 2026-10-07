"""Rejeu hors ligne du banc Métiers v0.6 du 07/10 (ordre 2026-10-07-1423, critères du contrat v0.6, section 8.8).

Lecture seule : aucun appel au modèle, aucun réseau. Chaque conversation des 3 passes
(`results/demo/2026-10-06-metiers-v06/reponses_banc_v2i_passe{1,2,3}.json`) est rejouée tour après tour :
- tous les outils sont ré-exécutés avec le code de ce dépôt (témoin d'identité : texte rendu contre l'archive), sauf
  `chercher_connaissance`, relu dans son texte archivé sans embedding (ses sections par leur `[[id]]`, ses identifiants
  rendus repris de l'archive) ; un outil qui échoue réseau coupé est relu de même, et compté à part ;
- chaque brouillon archivé (44 : 36 premiers, 8 réécrits) passe par `Pipeline._controler` de la v2i, le même appel
  que le cerveau servi, et on note si la réécriture se serait déclenchée, et par quels contrôles.

    METIERS_BASE=<base c44cb994d85e> PYTHONPATH=. unshare -rn python docs/metiers/mesures/rejeu_banc_0710.py \
        --sortie <fichier.json>
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
BASE = os.environ.get("METIERS_BASE", str(RACINE / "data/processed/base_etape_c.sqlite"))
BANC = RACINE / "results/demo/2026-10-06-metiers-v06"
RELUS = ("chercher_connaissance",)
# Ajouts des points 5 et 5bis de l'ordre (comptes de la fiche et de l'arrêté) : une sortie qui diffère de l'archive,
# ramenée à l'archive en les retirant, doit lui être identique (critère 1 de la section 8.8 : aucun écart sans cause).
_AJOUTS = [(re.compile(r" ; sa fiche en cite \d+\)"), ")"), (re.compile(r" \(sa fiche en cite \d+\)"), ""),
           (re.compile(r" ; seule citée par sa fiche\)"), ")"), (re.compile(r" \(seule citée par sa fiche\)"), ""),
           (re.compile(r" \(l'arrêté en cite \d+ ; liste limitée aux licences de ma base\)"), ""),
           (re.compile(r"Formation minimale \(Onisep\), parmi les mentions de ma base : la fiche en cite \d+, \d+ "
                       r"reliées? ici ; liste limitée :"), "§TETE§"),
           (re.compile(r"Formation minimale \(Onisep\) : (?:les \d+ que cite la fiche sont reliées ici|la seule que "
                       r"cite la fiche est reliée ici) :"), "§TETE§")]


def ramene_a_l_archive(rendu: str, archive: str) -> bool:
    from src.v2 import metiers as mt
    for rx, rep in _AJOUTS:
        rendu = rx.sub(rep, rendu)
    return rendu == archive.replace(mt.V06_MINIMALES, "§TETE§").replace(mt.V06_MINIMALES_SANS_VOIE, "§TETE§")
CITE = re.compile(r"\[\[([A-Za-z0-9][A-Za-z0-9_.-]*)\]\]")


def _resume(x) -> str:
    if isinstance(x, str):
        return x
    return x.get("phrase") or x.get("ligne") or x.get("mention") or x.get("metier") or x.get("brut") or str(x)


class Rejeu:
    def __init__(self):
        from src.v2.outils import Outils
        from src.v2.pipeline import Pipeline

        class Filtre:
            def classify(self, *a, **k):
                raise AssertionError("non appelé")

        self.outils = Outils(chemin_base=BASE, conversation=True, fil=True)
        self.outils.activer_metiers(v06=True)
        self.echecs: list[str] = []
        self.p = Pipeline(client=None, outils=self.outils, classifieur=Filtre(), connaissance=True, conversation=True,
                          fil=True, metiers=True, sources_par_lien=True)

    def executer(self, o: dict, etat):
        from src.v2.outils import Resultat
        from src.v2.pipeline import noter_resultat
        res = None
        if o["nom"] not in RELUS:
            try:
                res = self.outils.executer(o["nom"], json.dumps(o.get("arguments") or {}), etat)
            except Exception as ex:          # noqa: BLE001 - compté et dit dans la sortie, jamais caché
                self.echecs.append(f"{o['nom']}: {type(ex).__name__}: {str(ex)[:120]}")
        if res is None:
            texte = o.get("texte") or ""
            ids = list(o.get("ids_rendus") or [])
            valeurs = []
            if o["nom"] == "chercher_connaissance":
                corpus = self.outils.corpus
                secs = [i for i in dict.fromkeys(CITE.findall(texte)) if i in corpus.par_id]
                etat.sections.update({i: corpus.par_id[i] for i in secs})
                valeurs = corpus.valeurs([corpus.par_id[i] for i in secs])
            res = Resultat(texte=texte, ids=ids, valeurs=valeurs, erreur=o.get("erreur"))
        noter_resultat(o["nom"], res, etat, True, True)
        return res

    def controler(self, texte: str, etat, outils_tour: list[dict]) -> dict:
        from src.v2 import verificateur as vf
        from src.v2.pipeline import chiffres_eleve
        trace = {"outils": outils_tour, "verifications": []}
        v = self.p._controler(texte, etat, chiffres_eleve(etat.messages_eleve), trace)
        actifs = {k: [_resume(x) for x in v.get(k) or []] for k in vf.F06_REECRIT if v.get(k)}
        if v.get("suites_non_adossees"):
            actifs["C4"] = [_resume(x) for x in v["suites_non_adossees"]]
        if v.get("citations_invalides"):
            actifs["F1_citation"] = [_resume(x) for x in v["citations_invalides"]]
        for k in ("non_adosses", "mal_nommes", "absences"):
            if v.get(k):
                actifs[k] = [_resume(x) for x in v[k]]
        trace_seule = {k: [_resume(x) for x in v.get(k) or []] for k in vf.F06_TRACE if v.get(k)}
        return {"reecriture": bool(actifs), "actifs": actifs, "trace": trace_seule,
                "garantie_metiers": not any(v.get(k) for k in vf.F06_REECRIT)}


def rejouer(r: Rejeu) -> tuple[list[dict], dict]:
    from src.v2.pipeline import EtatConversation
    out, ident = [], {"appels": 0, "identiques": 0, "attribues_points_5": 0, "differents": []}
    for p in (1, 2, 3):
        d = json.loads((BANC / f"reponses_banc_v2i_passe{p}.json").read_text(encoding="utf-8"))
        for c in d["conversations"]:
            etat = EtatConversation()
            for i, t in enumerate(c["tours"], 1):
                tag = f"P{p} {c['id']}.{i}"
                etat.messages_eleve.append(t["question"])
                for o in t["outils"]:
                    if not o.get("execute", True):
                        continue
                    res = r.executer(o, etat)
                    if o["nom"] not in RELUS:
                        ident["appels"] += 1
                        if res.texte == (o.get("texte") or ""):
                            ident["identiques"] += 1
                        elif ramene_a_l_archive(res.texte, o.get("texte") or ""):
                            ident["attribues_points_5"] += 1
                        else:
                            args = json.dumps(o.get("arguments"), ensure_ascii=False)
                            ident["differents"].append(f"{tag} {o['nom']} {args}")
                brouillons = [r.controler(b, etat, t["outils"]) for b in t["brouillons"]]
                out.append({"id": tag, "reecrit_au_banc": len(t["brouillons"]) > 1,
                            "f06_au_banc": t.get("f06_declenche"), "c4_au_banc": t.get("c4_declenche"),
                            "garantie_au_banc": t.get("garantie_metiers"), "brouillons": brouillons})
                etat.historique += [{"role": "user", "content": t["question"]},
                                    {"role": "assistant", "content": t["reponse"]}]
    return out, ident


def bilan(tours: list[dict]) -> dict:
    par_passe = {}
    for t in tours:
        p = t["id"].split()[0]
        b = par_passe.setdefault(p, {"tours": 0, "reecrit_au_banc": 0, "reecriture_rejeu": 0})
        b["tours"] += 1
        b["reecrit_au_banc"] += t["reecrit_au_banc"]
        b["reecriture_rejeu"] += t["brouillons"][0]["reecriture"]
    controles: dict = {}
    for t in tours:
        vus = set()
        for b in t["brouillons"]:
            for k, xs in {**b["actifs"], **b["trace"]}.items():
                for x in xs:
                    if (k, x) not in vus:
                        vus.add((k, x))
                        controles[k] = controles.get(k, 0) + 1
    return {"par_passe": par_passe, "phrases_distinctes_par_controle": controles}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sortie", required=True)
    a = ap.parse_args()
    sys.path.insert(0, str(RACINE))
    r = Rejeu()
    tours, ident = rejouer(r)
    ident["echecs_relus_en_archive"] = r.echecs
    m = {"base": BASE, "identite": ident, "bilan": bilan(tours), "tours": tours}
    Path(a.sortie).write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"identite": {k: v for k, v in ident.items() if k != "differents"},
                      "differents": ident["differents"], "bilan": m["bilan"]}, ensure_ascii=False, indent=1))
