"""L3b du chantier vitesse (v2u, docs/vitesse/lot3/CONCEPTION-L3b.md) : les champs fermés du profil lus par le code dans
les messages de l'élève, sans modèle.

Règles prudentes : seulement des formes explicites (« je suis en terminale », « 14 de moyenne », « spé maths NSI »,
« mon fils », « en alternance », « pas un gros budget »), jamais une cible (« aller en L2 »), jamais sous une négation
(« j'ai arrêté la spé maths »). Mesure du 30/10 sur les 165 tours de la phase 0, contre ce que le modèle a enregistré lui-même
(`docs/vitesse/lot3/mesures/profil_par_code.txt`, branche `feat/verificateur-chiffres`) : 267 accords, 15 désaccords, 33
manqués sur les champs qu'il a remplis, et 38 champs que le modèle avait omis ; les trois défauts de règle lus dans les
désaccords (cible, négation, « spé SVT physique ») sont corrigés ici. La commune n'est pas lue (table des communes : B315).
B120 (extraction par mistral-small : un champ manqué, un autre inventé) ne s'applique pas : aucun modèle n'est appelé.
"""
from __future__ import annotations

import re
import unicodedata

from pydantic import ValidationError

from src.v2.profil import MettreAJourProfilE5


def _norme(s: str) -> str:
    s = unicodedata.normalize("NFKD", (s or "").lower())
    return "".join(c for c in s if not unicodedata.combining(c)).replace("’", "'")


_NEGATION = r"(?:arrete|abandonne|lache|plus de|pas de|pas la|sans)\W+(?:\w+\W+){0,2}"
_SPES = (("mathematiques", r"\bspe(?:s)?\.? (?:\w+ ){0,2}maths?\b|\bmaths? (?:physique|nsi|svt|ses|\+)|maths? expertes?"),
         ("nsi", r"\bnsi\b"),
         ("physique_chimie", r"physique[- ]?chimie|\bmaths? physique\b|\bspe(?:s)? (?:\w+ ){0,2}physique"),
         ("svt", r"\bsvt\b"),
         ("sciences_ingenieur", r"\bspe(?:s)? (?:\w+ ){0,2}si\b|\+ ?si\b|sciences de l.ingenieur"),
         ("ses", r"\bses\b"),
         ("maths_expertes", r"maths? expertes?"),
         ("maths_complementaires", r"maths? complementaires?"))


def _cherche(motif: str, t: str) -> bool:
    """Le motif présent hors d'une négation proche (« j'ai arrêté la spé maths » n'est pas une spécialité suivie)."""
    return any(not re.search(_NEGATION + r"$", t[max(0, m.start() - 40):m.start()]) for m in re.finditer(motif, t))


def extraire(texte: str) -> dict:
    """Les champs fermés lus dans `texte` (messages de l'élève), aux valeurs du schéma du profil ; {} si rien de sûr."""
    t = _norme(texte)
    p: dict = {}
    m = re.search(r"\b(\d{1,2}(?:[.,]\d+)?)\s*(?:/\s*20\s*)?(?:de moyenne|de moy\b|en moyenne)", t)
    if m:
        p["moyenne"] = float(m.group(1).replace(",", "."))
    if re.search(r"\bmon fils\b|\bma fille\b|\bmon enfant\b", t):
        p["statut"] = "parent"
    if re.search(r"\bterminale\b|\bterm\b|\ben tle\b", t):
        p["niveau_actuel"] = "terminale"
    for niv, motif in (("bac+1", r"\bje suis en l1\b"), ("bac+2", r"\bje suis en l2\b"), ("bac+3", r"\bje suis en l3\b"),
                       ("bac+4", r"\bje suis en m1\b"), ("bac+5", r"\bje suis en m2\b"),
                       ("bac+1", r"\bje suis en (?:mpsi|mp2i|pcsi|prepa)\b")):
        if re.search(motif, t):
            p["niveau_actuel"] = niv
    if "statut" not in p and re.search(r"reorient|(?:ca )?(?:ne )?me plait pas|j.ai rate|\brate mon\b", t):
        p["statut"] = "reorientation"
    if "statut" not in p and (p.get("niveau_actuel") == "terminale"
                              or re.search(r"\bje suis en (?:sti2d|st2s|stmg|stl|std2a|bac pro)\b", t)):
        p["statut"] = "lyceen"
    if "statut" not in p and str(p.get("niveau_actuel", "")).startswith("bac+"):
        p["statut"] = "etudiant"
    for code in ("sti2d", "st2s", "stmg", "stl", "std2a", "sthr", "s2tmd", "stav"):
        if re.search(rf"\b{code}\b", t):
            p["voie_bac"] = code
    if re.search(r"\bbac pro\b|\bbac professionnel", t):
        p["voie_bac"] = "professionnelle"
    if "voie_bac" not in p and re.search(r"\bspe\b|\bspecialite|maths expertes|\bgenerale\b|\bnsi\b", t):
        p["voie_bac"] = "generale"
    spes = [code for code, motif in _SPES if _cherche(motif, t)]
    if spes and p.get("voie_bac", "generale") == "generale":
        p["specialites"] = spes[:4]
    if re.search(r"alternance|apprentissage|apprenti\b", t) and not re.search(r"pas (?:en |d.)(?:alternance|apprenti)", t):
        p["alternance"] = "souhaitee"
    if re.search(r"pas (?:un )?gros budget|petit budget|pas les moyens|payer un appart|pas beaucoup d.argent", t):
        p["budget"] = "serre"
    try:
        MettreAJourProfilE5(**p)               # une valeur hors du schéma n'entre jamais au profil
    except ValidationError:
        return {}
    return p
