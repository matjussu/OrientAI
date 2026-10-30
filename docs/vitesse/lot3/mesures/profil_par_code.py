"""Chantier vitesse, L3b : le profil peut-il être enregistré par le code, sans modèle ? Mesure, 0 USD, sans base.

Référence : ce que le modèle a lui-même enregistré par `mettre_a_jour_profil` dans les 165 tours de la phase 0 (132
appels). Extraction candidate : des règles sur les messages de l'élève (question et messages précédents), champ par
champ, sans modèle (B120 a mesuré qu'une extraction par mistral-small manque un champ ou en invente). Pour chaque champ :
- accord : le modèle a rempli le champ, la règle trouve la même valeur ;
- désaccord : valeurs différentes ; manqué : la règle ne trouve rien ;
- en plus : la règle trouve une valeur dans un tour où le modèle n'a rien enregistré pour ce champ (omission du modèle
  ou excès de la règle : à lire, échantillon écrit dans la sortie).
La commune n'est pas mesurée ici (elle demande la table des communes de la base).
Sortie : `profil_par_code.txt`.
"""
from __future__ import annotations

import json
import os
import re
import sys
import unicodedata
from collections import Counter, defaultdict

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.abspath(os.path.join(ICI, "../../../.."))
sys.path.insert(0, os.path.join(DEPOT, "docs/vitesse/lot2/mesures"))
sys.path.insert(0, ICI)
from commun import tours_banc  # noqa: E402
from phase0 import JEUX  # noqa: E402


def norme(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def extraire(texte: str) -> dict:
    t = norme(texte)
    p: dict = {}
    m = re.search(r"\b(\d{1,2}(?:[.,]\d+)?)\s*(?:/\s*20\s*)?(?:de moyenne|de moy\b|en moyenne)", t)
    if m:
        p["moyenne"] = float(m.group(1).replace(",", "."))
    if re.search(r"\bmon fils\b|\bma fille\b|\bmon enfant\b", t):
        p["statut"] = "parent"
    if re.search(r"\bterminale\b|\bterm\b|\ben tle\b", t):
        p["niveau_actuel"] = "terminale"
    elif re.search(r"\b(premiere|1re|1ere)\b(?! annee)", t):
        p["niveau_actuel"] = "premiere"
    # valeurs du schéma (src/v2/profil.py, Niveau) : bac+N
    for niv, motif in (("bac+1", r"\bl1\b"), ("bac+2", r"\bl2\b"), ("bac+3", r"\bl3\b"), ("bac+4", r"\bm1\b"),
                       ("bac+5", r"\bm2\b")):
        if re.search(motif, t):
            p["niveau_actuel"] = niv
    if re.search(r"\bje suis en (?:mpsi|mp2i|pcsi|prepa)\b", t) and "niveau_actuel" not in p:
        p["niveau_actuel"] = "bac+1"
    if "statut" not in p and re.search(r"reorient|(?:ca )?(?:ne )?me plait pas|j.ai rate|\brate mon\b", t):
        p["statut"] = "reorientation"
    if "statut" not in p and (p.get("niveau_actuel") in ("terminale", "premiere")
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
    spes = []
    for code, motif in (("mathematiques", r"\bspe(?:s)?\.? (?:\w+ )?maths?\b|\bmaths? (?:physique|nsi|svt|ses|\+)|spe maths"
                                           r"|maths? expertes?"),
                        ("nsi", r"\bnsi\b"), ("physique_chimie", r"physique[- ]?chimie|\bmaths? physique\b|\bspe physique"),
                        ("svt", r"\bsvt\b"), ("sciences_ingenieur", r"\bspe(?:s)? (?:\w+ )?si\b|\+ ?si\b|sciences de l.ingenieur"),
                        ("ses", r"\bses\b"), ("maths_expertes", r"maths? expertes?"),
                        ("maths_complementaires", r"maths? complementaires?")):
        if re.search(motif, t):
            spes.append(code)
    if ("maths_complementaires" in spes and "mathematiques" in spes
            and not re.search(r"\bspe(?:s)? (?:\w+ )?maths?\b", t)):
        spes.remove("mathematiques")          # les maths complémentaires ne sont pas la spécialité maths
    if spes and p.get("voie_bac", "generale") == "generale":
        p["specialites"] = spes
    if re.search(r"alternance|apprentissage|apprenti\b", t):
        p["alternance"] = "souhaitee"
    if re.search(r"pas (?:un )?gros budget|petit budget|pas les moyens|payer un appart|pas beaucoup d.argent", t):
        p["budget"] = "serre"
    return p


def egal(champ: str, a, b) -> bool:
    if champ == "moyenne":
        return abs(float(a) - float(b)) < 0.01
    if champ == "specialites":
        return set(a) == set(b)
    return norme(str(a)) == norme(str(b))


def main(regles=None, sortie: str = "profil_par_code.txt") -> None:
    regles = regles or extraire
    champs = ("statut", "niveau_actuel", "moyenne", "voie_bac", "specialites", "alternance", "budget")
    res = defaultdict(Counter)
    exemples = defaultdict(list)
    tours_profil = 0
    for chemin in JEUX.values():
        for t in tours_banc(chemin):
            ref: dict = {}
            for o in t["outils"]:
                if o["nom"] == "mettre_a_jour_profil":
                    a = o["arguments"]
                    ref.update(json.loads(a) if isinstance(a, str) else (a or {}))
            texte = " ".join([h.get("content", "") for h in t["history"] or [] if h.get("role") == "user"]
                             + [t["question"] or ""])
            ref.update({k: v for k, v in (t["trace"].get("profil_avant") or {}).items() if k not in ref})
            tours_profil += bool(ref)
            ext = regles(texte)
            for c in champs:
                if c in ref and ref[c] not in (None, [], ""):
                    if c not in ext:
                        res[c]["manqué"] += 1
                        if len(exemples[(c, "manqué")]) < 3:
                            exemples[(c, "manqué")].append(f"{t['id']} modèle={ref[c]!r} « {texte[:90]} »")
                    elif egal(c, ext[c], ref[c]):
                        res[c]["accord"] += 1
                    else:
                        res[c]["désaccord"] += 1
                        if len(exemples[(c, "désaccord")]) < 3:
                            exemples[(c, "désaccord")].append(f"{t['id']} modèle={ref[c]!r} règle={ext[c]!r}")
                elif c in ext:
                    res[c]["en plus"] += 1
                    if len(exemples[(c, "en plus")]) < 3:
                        exemples[(c, "en plus")].append(f"{t['id']} règle={ext[c]!r} « {texte[:90]} »")
    out = [f"# Profil par le code : règles contre ce que le modèle a enregistré (165 tours, {tours_profil} avec un "
           f"profil)\n", f"{'champ':14s} {'accord':>7s} {'désaccord':>10s} {'manqué':>7s} {'en plus':>8s}"]
    for c in champs:
        r = res[c]
        out.append(f"{c:14s} {r['accord']:7d} {r['désaccord']:10d} {r['manqué']:7d} {r['en plus']:8d}")
    out.append("\nExemples :")
    for (c, k), v in sorted(exemples.items()):
        out += [f"  [{c}, {k}] {x}" for x in v]
    open(os.path.join(ICI, sortie), "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    # `--module <chemin de src/v2/profil_code.py>` : mesurer le module servi par la v2u (branche feat/vitesse-lot3) au
    # lieu des règles de ce fichier ; sortie dans `profil_par_code_module.txt`.
    if len(sys.argv) == 3 and sys.argv[1] == "--module":
        import importlib.util
        sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(sys.argv[2]), "../..")))
        spec = importlib.util.spec_from_file_location("profil_code", sys.argv[2])
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        main(module.extraire, "profil_par_code_module.txt")
    else:
        main()
