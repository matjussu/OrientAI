"""Témoin hors ligne du mode observation (ordre 2026-11-02-1515) : des tours réels de la recette v2t, rejoués par le
pipeline de ce code, sans modèle ni réseau.

Rejeu : le modèle est une doublure qui rend, dans l'ordre, les appels d'outils enregistrés (en un seul message), puis le
premier brouillon enregistré, puis (mode actif) le second ; les outils rendent les résultats enregistrés
(`trace["outils"]`), sur les vrais lexiques et la vraie base v2t pour les contrôles. Configuration du pipeline : celle de
`src/api/v2.py`, `fabrique_mistral`, pour la v2v.

Choix des tours, écrit avant le rejeu : premier échange d'une conversation (aucun état d'un tour précédent), réécrit, sans
échéance, et dont la réécriture n'a appelé aucun outil (raisons de fin : un seul « stop » après celui du brouillon) ;
sinon on ne sait pas quels outils précédaient le brouillon. Retenus : V-INF-16 (chiffre non adossé), V-INF-09 (absence),
V-INF-15 (lecture d'office seule, aucun relevé du vérificateur).

Ce qui est exigé, par tour :
- contrôle (mode actif) : le texte servi avant rendu (`reponse_citee`) est celui que la recette a servi, et une demande
  de réécriture part au modèle. C'est le témoin que le rejeu reproduit la prod, et que le refactor du mode actif ne change
  rien sur ce tour ;
- observation : 2 appels au modèle (outils, brouillon), aucune demande de réécriture, aucun outil lu par le code, le
  brouillon servi tel quel (`reponse_citee` = premier brouillon enregistré), aucune phrase retirée, et les relevés du
  vérificateur sur le brouillon égaux à ceux enregistrés par la recette (mêmes contrôles, même entrée), notés dans
  `trace["verificateur"]`.

Usage, depuis la racine du dépôt : python docs/verificateur/temoin/temoin_brouillons_reels.py <base_etape_c.sqlite>
Écrit `sortie.json` à côté de ce fichier ; code de sortie 1 si une exigence rougit.
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path
from types import SimpleNamespace

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))

from src.v2.outils import Outils, Resultat  # noqa: E402
from src.v2.pipeline import MODELE, EtatConversation, Pipeline, resume_verificateur  # noqa: E402
from src.v2.verificateur import REECRITURE_FIN  # noqa: E402

RECETTE = RACINE / "results/multiversion/2026-10-30_recette_v2t/v2t__vertical.jsonl"
TOURS = ("V-INF-16", "V-INF-09", "V-INF-15")
RELEVES = ("non_adosses", "mal_nommes", "absences", "citations_invalides", "suites_non_adossees", "F2_metier", "F7_voie",
           "comptes_non_adosses")


def _message(texte="", appels=()):
    calls = [SimpleNamespace(id=f"c{i}", function=SimpleNamespace(
        name=o["nom"], arguments=o["arguments"] if isinstance(o["arguments"], str) else json.dumps(o["arguments"])))
        for i, o in enumerate(appels)]
    return SimpleNamespace(model=MODELE, usage=None, choices=[SimpleNamespace(
        message=SimpleNamespace(content=texte, tool_calls=calls or None), finish_reason="stop")])


class ModeleRejoue:
    def __init__(self, reponses):
        self.reponses, self.recus = list(reponses), []
        self.chat = self

    def complete(self, **kw):
        self.recus.append(kw)
        return self.reponses.pop(0)


class OutilsRejoues:
    """Les vrais outils pour tout ce que lisent les contrôles ; `executer` rend les résultats enregistrés, dans l'ordre."""

    def __init__(self, vrais: Outils, enregistres: list[dict]):
        self._vrais, self._file, self.executes = vrais, list(enregistres), []

    def __getattr__(self, nom):
        return getattr(self._vrais, nom)

    def executer(self, nom, arguments, etat=None, embed=None):
        o = self._file.pop(0)
        assert o["nom"] == nom, f"rejeu désaligné : {nom} demandé, {o['nom']} enregistré"
        self.executes.append({"nom": nom, "par_le_code": bool(o.get("par_le_code"))})
        return Resultat(texte=o.get("texte") or "", valeurs=o.get("valeurs") or [], ids=o.get("ids_rendus") or [],
                        meta=o.get("meta") or {}, erreur=o.get("erreur"))


class FiltreRejoue:
    def __init__(self, filtre: dict):
        self.f = filtre

    def classify(self, message, history=None):
        return SimpleNamespace(label=self.f["label"], via="rejeu", reason=self.f.get("reason"), pre_written_response=None,
                               mal_etre=self.f.get("mal_etre", "aucun"), motifs=tuple(self.f.get("motifs") or ()),
                               encart=self.f.get("encart"))


def _outils(base: Path) -> Outils:
    """Comme `demarrer` pour la v2v, sans l'index sémantique (aucune recherche n'est rejouée pour de vrai)."""
    o = Outils(chemin_base=base, conversation=True, fil=True, l4=True)
    o.activer_metiers(v06=True)
    o.activer_lot_v2()
    o.activer_perimetre()
    return o


def _rejouer(d: dict, vrais: Outils, mode: str) -> tuple[dict, ModeleRejoue, OutilsRejoues]:
    t = d["trace"]
    avant = [o for o in t["outils"] if not o.get("par_le_code")]
    executes = [o for o in t["outils"] if o.get("execute") and (mode == "actif" or not o.get("par_le_code"))]
    modele = ModeleRejoue([_message(appels=avant), _message(t["brouillons"][0]), _message(t["brouillons"][1])])
    outils = OutilsRejoues(vrais, executes)
    jour = date.fromisoformat(t["date_du_jour"])
    p = Pipeline(modele, outils=outils, classifieur=FiltreRejoue(t["filtre"]), sommeil=lambda s: None, prompt="v10",
                 echeance_s=None, connaissance=True, conversation=True, fil=True, metiers=True, sources_par_lien=True,
                 routeur_v2j=True, lecture_office=True, date_du_jour=lambda: jour, compact=True, verificateur=mode)
    r = p.repondre(d["question"], EtatConversation(historique=list(d.get("history") or [])))
    return r, modele, outils


def _releves(v: dict) -> dict:
    return {k: sorted(json.dumps(x, sort_keys=True, ensure_ascii=False) for x in v.get(k) or []) for k in RELEVES}


def _demande_reecriture(modele: ModeleRejoue) -> bool:
    return any(REECRITURE_FIN in (m.get("content") or "") for kw in modele.recus for m in kw["messages"]
               if m["role"] == "user")


def main(base: Path) -> int:
    vrais = _outils(base)
    tours = {d["id"]: d for d in map(json.loads, RECETTE.open(encoding="utf-8"))
             if d["id"] in TOURS and (d.get("turn") or 0) == 0}
    sortie, rouge = [], False
    for id_ in TOURS:
        d = tours[id_]
        t = d["trace"]
        ra, ma, _ = _rejouer(d, vrais, "actif")
        ro, mo, oo = _rejouer(d, vrais, "observation")
        to = ro["trace"]
        exigences = {
            "actif : texte servi = celui de la recette": ra["trace"]["reponse_citee"] == t["reponse_citee"],
            "actif : demande de réécriture envoyée": _demande_reecriture(ma) and len(ma.recus) == 3,
            "observation : 2 appels au modèle, aucune demande de réécriture": len(mo.recus) == 2
            and not _demande_reecriture(mo),
            "observation : aucun outil lu par le code": not any(x["par_le_code"] for x in oo.executes),
            "observation : brouillon servi tel quel": to["brouillons"] == [t["brouillons"][0]]
            and to["reponse_citee"] == t["brouillons"][0],
            "observation : aucune phrase retirée": to["phrases_retirees"] == [],
            "observation : relevés du brouillon = ceux de la recette": _releves(to["verifications"][0])
            == _releves(t["verifications"][0]),
            "observation : relevés notés dans la trace": to["verificateur"]["mode"] == "observation"
            and to["verificateur"]["reecriture"] is True,
        }
        rouge |= not all(exigences.values())
        sortie.append({"id": id_, "question": d["question"], "exigences": exigences,
                       "verificateur": to["verificateur"], "journal": resume_verificateur(to),
                       "secondes_de_reecriture_evitees": round(sum(a["secondes"] for a in t["appels_modele"][-1:]), 1),
                       "texte_servi_par_la_recette": t["reponse_citee"], "texte_servi_en_observation": to["reponse_citee"]})
        print(id_, "VERT" if all(exigences.values()) else "ROUGE", resume_verificateur(to))
        for nom, ok in exigences.items():
            print("   ", "ok " if ok else "NON", nom)
    (Path(__file__).parent / "sortie.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=2) + "\n",
                                                       encoding="utf-8")
    return 1 if rouge else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
