"""v2m : l'outil `calculer` (ordre 2026-10-14-1040, go de Jarvis au point d'arrêt).

Le modèle ne calcule plus : il demande au code une somme, un produit par un nombre d'années, un ratio d'effectifs ou un
complément à 100, sur des valeurs DÉJÀ rendues par un outil dans la conversation (`etat.valeurs`). Le résultat est une
valeur comme les autres, avec un libellé qui dit l'opération et l'hypothèse ; il entre dans `etat.valeurs` par le seul
chemin des outils (`noter_resultat`), et le vérificateur l'adosse sans rien changer à sa règle.

Pourquoi (rejeu des 1ers brouillons v2l, `docs/v2/mesures/rejeu_calculer_v2l.json`, classement relu) : 7 chiffres
non adossés sur 40 relèvent de ces quatre opérations (« environ 850 € pour les 3 ans » à V-INF-05.1, « 1 300 places au
total » à V-SAN-10.0...) ; le vérificateur les retirait. 3 réécritures sur 30 auraient été évitées par lui seul.

Règles, chacune refusée avec un message qui dit quoi faire :
- un opérande se désigne par (identifiant, valeur), tels que l'outil les a rendus : le modèle voit les valeurs, pas les
  clés internes. Un couple absent de `etat.valeurs` est refusé ;
- même unité pour tous les opérandes ; une somme de parts (pourcentages) porte sur une même formation, une somme d'autres
  unités sur une même formation ou une même notion ;
- produit : montants en euros d'une même formation, nombre d'années explicite (2 à 10). Hypothèse dite : le montant
  d'une année répété ;
- ratio : deux effectifs d'une même formation (ou un effectif et un total calculé), en pourcentage, à une décimale ;
- complément : un seul pourcentage ;
- jamais de places divisées par des candidats (ni l'inverse) : ce n'est pas un taux d'accès (consigne v8, corrigée le
  14/10 à la demande de Jarvis) ; refus explicite, levier `ratio_places_candidats` ;
- jamais de moyenne entre établissements : garantie STRUCTURELLE, aucune opération « moyenne », et aucune opération ne
  divise un total de plusieurs formations (ratio et produit exigent une même formation, une somme de parts de plusieurs
  formations est refusée). Vérifiée chemin par chemin par `tests/test_v2m_calculer.py`.
Identifiant du résultat : `calcul:<n>`, avec ses `operandes` (id, clé, source) ; le pipeline donne au front les sources
des opérandes, et un bloc de formation ne montre jamais un chiffre calculé comme un chiffre de la fiche.

Leviers (règle 9), ORIENTIA_SABOTAGE_V2 : `calculer_sans_controle` (un opérande non rendu est accepté, valeur prise telle
quelle) ; `calcul_faux` (le résultat est décalé de 1).
"""
from __future__ import annotations

import os

from src.v2.outils import Calculer, Resultat

SABOTAGES = ("calculer_sans_controle", "calcul_faux", "ratio_places_candidats")


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_V2") or None
    return s if s in SABOTAGES else None


def _notion(cle: str) -> str:
    return (cle or "").partition("@")[0]


def _refus(motif: str) -> Resultat:
    return Resultat(texte=f"erreur : calcul refusé, {motif}", erreur="calcul_refuse")


def _trouver(id_: str, valeur: float, valeurs: list[dict]) -> dict | None:
    """La valeur rendue pour cet identifiant, à 0,005 près ; la plus récente si plusieurs sessions la portent."""
    cands = [v for v in valeurs if v.get("id") == id_ and abs(float(v["valeur"]) - float(valeur)) < 0.005]
    if not cands:
        return None
    return max(cands, key=lambda v: (v.get("cle") or "").partition("@")[2])


def _periode(libelles: list[str]) -> str:
    bas = [x.lower() for x in libelles]
    if all("par an" in x or "annuel" in x for x in bas):
        return "Total annuel"
    if all("du cycle" in x for x in bas):
        return "Total du cycle"
    return "Total"


def calculer(p: Calculer, valeurs: list[dict]) -> Resultat:
    ops = []
    for x in p.operandes:
        v = _trouver(x.id, x.valeur, valeurs)
        if v is None:
            if _sabotage() != "calculer_sans_controle":
                return _refus(f"{x.id} = {x.valeur:g} non rendu dans cette conversation ; lis d'abord la fiche "
                              "(lire_fiche ou comparer) et reprends le chiffre tel qu'il est rendu")
            v = {"valeur": float(x.valeur), "unite": ops[0]["unite"] if ops else "eur", "id": x.id, "cle": "inconnue",
                 "source_id": None, "portee": None, "libelle": "chiffre non rendu"}
        ops.append(v)
    unites = {v["unite"] for v in ops}
    if p.operation == "ratio" and unites == {"places", "effectif"} and _sabotage() != "ratio_places_candidats":
        return _refus("des places divisées par des candidats (ou l'inverse) ne sont pas un taux d'accès : cite le "
                      "taux d'accès rendu par l'outil")
    if len(unites) > 1 and not (p.operation == "ratio" and _sabotage() == "ratio_places_candidats"):
        return _refus(f"unités différentes ({', '.join(sorted(unites))}) : un calcul ne mélange pas les unités")
    unite = ops[0]["unite"]
    # Identifiants réels : ceux des opérandes, et pour un total déjà calculé, ceux de ses propres opérandes.
    ids = {o["id"] for v in ops for o in (v.get("operandes") or [v])}
    meme_formation = len(ids) == 1
    libs = [v.get("libelle") or _notion(v.get("cle")) for v in ops]

    if p.operation == "somme":
        if len(ops) < 2:
            return _refus("une somme demande au moins deux chiffres")
        if unite == "pct" and not meme_formation:
            return _refus("une somme de parts porte sur une même formation")
        if not meme_formation and len({_notion(v.get("cle")) for v in ops}) > 1:
            return _refus("une somme porte sur une même formation, ou sur un même chiffre de plusieurs formations")
        resultat = sum(v["valeur"] for v in ops)
        libelle = f"{_periode(libs)} : " + " + ".join(libs)
        hypothese = None
    elif p.operation == "produit":
        if unite != "eur":
            return _refus("le produit ne porte que sur des montants en euros")
        if p.annees is None:
            return _refus("le produit demande le nombre d'années (annees)")
        if not meme_formation:
            return _refus("le produit porte sur les montants d'une même formation")
        resultat = p.annees * sum(v["valeur"] for v in ops)
        hypothese = f"le montant d'une année répété sur {p.annees} ans"
        libelle = f"Total sur {p.annees} ans : ({' + '.join(libs)}) × {p.annees} ; hypothèse : {hypothese}"
    elif p.operation == "ratio":
        if len(ops) != 2 or (unite != "effectif" and _sabotage() != "ratio_places_candidats"):
            return _refus("le ratio porte sur deux effectifs (le numérateur puis le dénominateur)")
        if not meme_formation:
            return _refus("le ratio porte sur deux effectifs d'une même formation")
        if ops[1]["valeur"] <= 0:
            return _refus("le dénominateur est nul")
        resultat = round(100 * ops[0]["valeur"] / ops[1]["valeur"], 1)
        unite = "pct"
        hypothese = None
        libelle = f"Part calculée : {libs[0]} / {libs[1]}"
    else:   # complement
        if len(ops) != 1:
            return _refus("le complément porte sur un seul pourcentage")
        if unite != "pct":
            return _refus("le complément porte sur un pourcentage")
        resultat = round(100 - ops[0]["valeur"], 1)
        hypothese = None
        libelle = f"Complément à 100 de : {libs[0]}"

    if _sabotage() == "calcul_faux":
        resultat += 1
    portees = {v.get("portee") for v in ops}
    operandes = []
    for v in ops:     # un total calculé dans un autre total garde les sources de ses propres opérandes
        operandes += v.get("operandes") or [{"id": v["id"], "cle": v.get("cle"), "source_id": v.get("source_id")}]
    rang = 1 + sum(1 for v in valeurs if str(v.get("id")).startswith("calcul:"))
    valeur = {"valeur": float(resultat), "unite": unite, "id": f"calcul:{rang}", "cle": f"calcul.{p.operation}",
              "source_id": "calcul", "portee": portees.pop() if len(portees) == 1 else None, "libelle": libelle,
              "operandes": operandes}
    lisible = f"{resultat:g}".replace(".", ",") + {"eur": " €", "pct": " %", "places": " places", "effectif": ""}[unite]
    texte = (f"Résultat : {lisible} ({libelle}). Cite ce chiffre tel quel"
             + (f", en disant l'hypothèse : {hypothese}" if hypothese else "") + ".")
    return Resultat(texte=texte, valeurs=[valeur], ids=[], meta={"operation": p.operation, "operandes": len(ops)})
