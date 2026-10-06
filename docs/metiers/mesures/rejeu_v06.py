"""Rejeu hors ligne du vérificateur Métiers v0.6 (contrat `docs/metiers/CONTRAT-metiers-v06.md`, section 8.1). Lecture
seule : aucun appel au modèle, aucun réseau (l'embedding de `chercher_connaissance` n'est jamais appelé : ses sections
sont relues dans le texte archivé de l'outil, par leur `[[id]]`).

    METIERS_BASE=<base c44cb994d85e> PYTHONPATH=. python docs/metiers/mesures/rejeu_v06.py \
        --sortie docs/metiers/mesures/rejeu_v06.json

Corpus :
- banc final du 06/10 (`results/demo/2026-10-06-metiers-v05/reponses_final_passe{1,2,3}.json`, 36 tours) : l'état de
  chaque conversation est reconstruit en rejouant les appels archivés, tour après tour, avec le code de ce dépôt ;
  témoin d'identité : le texte rendu par chaque outil rejoué est comparé au texte archivé. Texte mesuré : le 1er
  brouillon (celui que le vérificateur lit avant toute réécriture) ;
- bancs métiers du 05/10 et témoins de prod (même lecture que `effet_c5_v05.py`) : réponses finales ;
- réponses historiques (même corpus que `effet_c5_v05.py`) : état vide.

Pour chaque texte : relevés v0.5 (le `_controler` actuel du pipeline, C4 et C5 et chiffres) et relevés v0.6 (F2 à F8,
C4, et les deux contrôles en trace seule), chacun avec ses phrases, pour la lecture une par une (contrat 4.1).
Limites (contrat 8.1) : aucun de ces textes ne cite un enregistrement `[[m-...]]`, F1 et F3 (a) ne s'y exercent pas ;
F5 est simulé (montants de la rémunération du M2E ajoutés aux valeurs dès que la sortie metiers de la conversation les
porte) ; F7 lit la voie reliée dans les couples rendus (`voies_reliees`), l'enregistrement à champ n'existant pas
encore.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
BASE = os.environ.get("METIERS_BASE", str(RACINE / "data/processed/base_etape_c.sqlite"))
BANC_FINAL = RACINE / "results/demo/2026-10-06-metiers-v05"

V05 = ("non_adosses", "suites_non_adossees", "metiers_non_adosses", "formulations_interdites", "fausses_absences",
       "sans_attribution", "sans_sens", "attribution_fautive", "couples_non_rendus", "niveaux_faux",
       "voie_hors_discipline", "exhaustivite", "temps_eleve")
# Ce qui déclenchait une réécriture en v0.5 (pipeline : V7 et V8 n'en déclenchent plus, contrat 14.2).
V05_REECRIT = tuple(k for k in V05 if k not in ("sans_attribution", "sans_sens"))
V06_ACTIFS = ("F2_metier", "F3_couple", "F4_niveau", "F5_chiffres", "F6_sens", "F7_voie", "C4_suite", "F8_temps")
V06_TRACE = ("absence_metier", "mention_inconnue")
CITE = re.compile(r"\[\[([A-Za-z0-9][A-Za-z0-9_.-]*)\]\]")


def _resume(x) -> str:
    return x.get("phrase") or x.get("ligne") or x.get("mention") or x.get("metier") or str(x)


def remuneration(con) -> list[tuple[str, list[dict]]]:
    """(texte du fait, valeurs) des faits `etape_remuneration` relus : ce que l'outil v0.6 rendra en valeurs."""
    from src.eval.battery.numbers import extract_claims
    out = []
    for portee, texte, src, origine in con.execute(
            "SELECT portee, valeur_texte, source_id, origine FROM fait_metier_lu WHERE indicateur = 'etape_remuneration'"):
        vals = [{"valeur": c.value, "unite": c.unit, "id": f"f:{portee}", "cle": "etape_remuneration", "source_id": src}
                for c in extract_claims(texte)]
        out.append((texte, vals))
    return out


class Rejeu:
    def __init__(self):
        from src.v2.outils import Outils
        from src.v2.pipeline import Pipeline

        class Filtre:
            def classify(self, *a, **k):
                raise AssertionError("non appelé")

        self.outils = Outils(chemin_base=BASE, conversation=True, fil=True)
        self.outils.activer_metiers()
        self.p = Pipeline(client=None, outils=self.outils, classifieur=Filtre(), connaissance=False, conversation=True,
                          fil=True, metiers=True)
        with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
            self.rem = remuneration(con)

    def executer(self, nom: str, args: dict, etat, texte_archive: str | None = None):
        """Un appel archivé, rejoué ; `chercher_connaissance` relu dans son texte archivé (aucun embedding)."""
        from src.v2.outils import Resultat
        from src.v2.pipeline import noter_resultat
        if nom == "chercher_connaissance":
            corpus = self.outils.corpus
            ids = [i for i in dict.fromkeys(CITE.findall(texte_archive or "")) if i in corpus.par_id]
            sections = [corpus.par_id[i] for i in ids]
            res = Resultat(texte=texte_archive or "", valeurs=corpus.valeurs(sections), meta={"sections": ids})
            etat.sections.update({i: corpus.par_id[i] for i in ids})
        else:
            res = self.outils.executer(nom, json.dumps(args), etat)
        noter_resultat(nom, res, etat, True, True)
        return res

    def mesurer(self, texte: str, etat, textes_outils: list[str]) -> dict:
        from src.v2 import verificateur as vf
        from src.v2.verificateur import verifier
        trace = {"outils": [], "verifications": [], "phrases_retirees": []}
        v5 = self.p._controler(texte, etat, [], trace)
        a = vf.AnalyseC5(texte, self.outils.lexique_metiers, self.outils.lexique_diplomes)
        couples, niveaux = vf.couples_et_niveaux(a, etat.metiers_couples, etat.metiers_niveaux, etat.metiers_textes)
        valeurs = list(etat.valeurs)
        joint = " ".join(textes_outils)
        for t, vals in self.rem:
            if t[:60] in joint:
                valeurs += vals
        v6 = {"F2_metier": vf.metiers_non_adosses_v06(texte, self.outils.lexique_metiers, set(etat.metiers_rendus),
                                                      textes_outils),
              "F3_couple": couples, "F4_niveau": vf.niveaux_v06(a, etat.metiers_niveaux),
              "F5_chiffres": verifier(texte, valeurs, [])["non_adosses"],
              "F6_sens": vf.sens_v06(texte, self.outils.lexique_metiers),
              "F7_voie": vf.voie_v06(a, vf.voies_reliees(etat.metiers_couples, self.outils.lexique_metiers)),
              "C4_suite": v5.get("suites_non_adossees", []),
              "F8_temps": vf.temps_eleve(a),
              "absence_metier": vf.fausses_absences(texte, self.outils.lexique_metiers),
              "mention_inconnue": vf.mentions_inconnues(texte, self.outils.lexique_masters, self.outils.lexique_diplomes,
                                                          self.outils.lexique_metiers)}
        return {"v05": {k: [_resume(x) for x in v5.get(k, [])] for k in V05 if v5.get(k)},
                "v06": {k: [_resume(x) for x in v6[k]] for k in (*V06_ACTIFS, *V06_TRACE) if v6[k]}}


def corpus_banc_final(r: Rejeu) -> tuple[list[dict], dict]:
    from src.v2.pipeline import EtatConversation
    out, identite = [], {"appels": 0, "texte_identique": 0, "differents": []}
    for p in (1, 2, 3):
        d = json.loads((BANC_FINAL / f"reponses_final_passe{p}.json").read_text(encoding="utf-8"))
        for c in d["conversations"]:
            etat, textes = EtatConversation(), []
            for i, t in enumerate(c["tours"]):
                for o in t["outils"]:
                    if not o.get("execute") or o.get("erreur"):
                        continue
                    res = r.executer(o["nom"], o.get("arguments") or {}, etat, o.get("texte"))
                    textes.append(res.texte)
                    identite["appels"] += 1
                    if res.texte == o.get("texte"):
                        identite["texte_identique"] += 1
                    else:
                        identite["differents"].append(f"P{p} {c['id']}.{i + 1} {o['nom']}")
                brouillon = (t.get("brouillons") or [t.get("reponse") or ""])[0]
                out.append({"id": f"P{p} {c['id']}.{i + 1}", "reecrit_05": len(t.get("brouillons") or []) > 1,
                            "retirees_05": len(t.get("phrases_retirees") or []),
                            **r.mesurer(brouillon, etat, textes)})
    return out, identite


def corpus_0510(r: Rejeu) -> list[dict]:
    import effet_c5_v05 as e
    from src.v2.pipeline import EtatConversation
    out = []
    for c in e.corpus_bancs():
        etat, textes = EtatConversation(), []
        for i, t in enumerate(c["tours"]):
            for nom, args in t["appels"]:
                if nom == "chercher_connaissance":
                    continue                       # texte non archivé au 05/10 : pas de sections relues (limite)
                try:
                    textes.append(r.executer(nom, args, etat).texte)
                except Exception as ex:            # noqa: BLE001 - dit dans la sortie, jamais caché
                    t.setdefault("non_rejoues", []).append(f"{nom}: {type(ex).__name__}")
            out.append({"id": f"{c['id']}.{i + 1}", "non_rejoues": t.get("non_rejoues", []),
                        **r.mesurer(t["texte"], etat, textes)})
    return out


def corpus_historique(r: Rejeu) -> list[dict]:
    import effet_c5_v05 as e
    from src.v2.pipeline import EtatConversation
    return [{"id": n, **r.mesurer(t, EtatConversation(), [])} for n, t in enumerate(e.corpus_historique())]


def bilan(xs: list[dict], sans_chiffres: bool = False) -> dict:
    """`sans_chiffres` : corpus historique, état vide (aucun appel rejoué), où tout chiffre serait non adossé
    (constat de `effet_c5_v05.py`) ; le contrôle des chiffres n'y est pas compté."""
    v05r = tuple(k for k in V05_REECRIT if not (sans_chiffres and k == "non_adosses"))
    v06a = tuple(k for k in V06_ACTIFS if not (sans_chiffres and k == "F5_chiffres"))
    return {"sans_chiffres": sans_chiffres, "textes": len(xs),
            "v05_reecriture": sum(any(k in x["v05"] for k in v05r) for x in xs),
            "v06_reecriture_si_tous_actifs": sum(any(k in x["v06"] for k in v06a) for x in xs),
            "v05_par_controle": {k: sum(k in x["v05"] for x in xs) for k in V05},
            "v06_par_controle": {k: sum(k in x["v06"] for x in xs) for k in (*V06_ACTIFS, *V06_TRACE)},
            "v05_releves": sum(len(x["v05"].get(k, [])) for x in xs for k in v05r),
            "v06_releves_actifs": sum(len(x["v06"].get(k, [])) for x in xs for k in v06a)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sortie", required=True)
    ap.add_argument("--sans-historique", action="store_true")
    a = ap.parse_args()
    r = Rejeu()
    final, identite = corpus_banc_final(r)
    m = {"base": BASE, "identite_banc_final": identite, "banc_final": final, "bancs_0510": corpus_0510(r)}
    if not a.sans_historique:
        m["historique"] = corpus_historique(r)
    m["bilan"] = {k: bilan(m[k], k == "historique") for k in ("banc_final", "bancs_0510", "historique") if k in m}
    if "historique" in m:
        # État vide : les chiffres y sont tous non adossés par construction ; ni comptés (bilan) ni gardés (taille).
        for x in m["historique"]:
            x["v05"].pop("non_adosses", None)
            x["v06"].pop("F5_chiffres", None)
        m["historique"] = [x for x in m["historique"] if x["v05"] or x["v06"]]
    Path(a.sortie).write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"identite": {k: v for k, v in identite.items() if k != "differents"},
                      "differents": identite["differents"][:20], "bilan": m["bilan"]}, ensure_ascii=False, indent=1))
