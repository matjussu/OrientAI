"""Relevé mécanique des chiffres (grille, section 5). Instrument distinct du vérificateur : il n'en lit aucun champ.

Pour chaque nombre porteur d'une réponse : adossé à la fiche désignée sur la même ligne, sinon à une fiche rendue au tour et nommée dans le contexte, sinon présent sous la même unité dans un texte rendu par un outil, sinon introuvable.
Sortie : `controle_chiffres.json`. Témoin positif intégré : `--temoin`.
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
from collections import Counter

import charger as ch

NB = r"\d{1,3}(?:[   ]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?"
UNITES = r"places?|candidats?|candidatures|v(?:œ|oe)ux|admis|étudiants?|inscrits?|diplômés?|propositions?|classés?|formations?|fiches?|parcours"
MOTIFS = [("pct", re.compile(rf"({NB})\s*(?:%|pour\s?cent)")),
          ("euro", re.compile(rf"({NB})\s*(?:€|euros?\b)")),
          ("compte", re.compile(rf"(?<![\d/])({NB})\s+(?:{UNITES})\b", re.I))]
FRACTION = re.compile(r"\b(\d{1,2})\s+(?:[a-zéèêàç'-]+\s+){0,2}sur\s+(\d{1,2})\b", re.I)
IDS = re.compile(r"\[\[([^\]]+)\]\]")
TOUT_NOMBRE = re.compile(NB)


def vers_nombre(s: str) -> float:
    return float(re.sub(r"[   ]", "", s).replace(",", "."))


def nombres_de(texte: str) -> set[float]:
    return {vers_nombre(m.group(0)) for m in TOUT_NOMBRE.finditer(texte or "")}


def proche(x: float, valeurs, tol: float) -> bool:
    return any(abs(x - v) <= tol for v in valeurs)


UNITES_BASE = {"pct": ("pct", "%", "pourcent"), "euro": ("eur", "€", "euro"), "compte": None, "fraction": ("pct", "%", "pourcent")}


class Sources:
    """Ce que les outils ont rendu à ce tour, par unité : un nombre ne se retrouve que sous la même unité. Première version : tout nombre de tout texte, témoin non discriminant le 05/11."""

    def __init__(self, texte: str, ids: set[str]):
        self.ids = ids
        self.pct = {vers_nombre(m.group(1)) for m in MOTIFS[0][1].finditer(texte)}
        self.euro = {vers_nombre(m.group(1)) for m in MOTIFS[1][1].finditer(texte)}
        self.compte = {vers_nombre(m.group(1)) for m in MOTIFS[2][1].finditer(texte)} | {vers_nombre(m.group(0)) for m in re.finditer(r"(?<=[:= ])" + NB, texte)}

    def de(self, unite: str) -> set[float]:
        return {"pct": self.pct, "fraction": self.pct, "euro": self.euro, "compte": self.compte}[unite]


class Base:
    def __init__(self):
        self.c = sqlite3.connect(f"file:{ch.BASE}?mode=ro", uri=True)
        self.cache: dict[str, list[tuple]] = {}
        self.noms: dict[str, set[str]] = {}

    def lignes(self, i: str) -> list[tuple]:
        if i not in self.cache:
            self.cache[i] = [(float(r[0]), (r[1] or "").lower()) for r in self.c.execute("select valeur_num, unite from valeur where id=? and valeur_num is not null", (i,))]
        return self.cache[i]

    def valeurs(self, i: str, unite: str) -> list[float]:
        def garde(u: str) -> bool:
            est_pct, est_eur = ("pct" in u or "%" in u), ("eur" in u or "€" in u)
            return {"pct": est_pct, "fraction": est_pct, "euro": est_eur, "compte": not est_pct and not est_eur}[unite]
        return [v for v, u in self.lignes(i) if garde(u)]

    def existe(self, i: str) -> bool:
        return self.c.execute("select 1 from formation where id=?", (i,)).fetchone() is not None

    def mots_de(self, i: str) -> set[str]:
        """Mots distinctifs du lieu d'une fiche : commune, et mots rares de l'établissement."""
        if i not in self.noms:
            mots: set[str] = set()
            r = self.c.execute("select etablissement from formation where id=?", (i,)).fetchone()
            communes = [x[0] for x in self.c.execute("select commune from lieu where id=?", (i,)) if x[0]]
            for t in [*(r or []), *communes]:
                mots |= {m for m in re.findall(r"[a-zà-ÿ]{4,}", (t or "").lower()) if m not in VIDES}
            self.noms[i] = mots
        return self.noms[i]


VIDES = {"universite", "université", "lycee", "lycée", "institut", "ecole", "école", "formation", "paris", "saint", "sainte", "site", "campus", "public", "privé", "prive", "centre", "general", "général", "technologique", "professionnel", "superieur", "supérieur", "national", "nationale", "academie", "faculté", "faculte", "sciences", "technologie", "antenne"}


def extraire(ligne: str) -> list[tuple]:
    vus: list[tuple] = []
    for unite, motif in MOTIFS:
        for m in motif.finditer(ligne):
            x = vers_nombre(m.group(1))
            if unite == "compte" and x < 11:   # petits comptes (« 3 formations ») : ce que le modèle compte lui-même, hors relevé
                continue
            vus.append((unite, x, m.group(0), 0.5 if unite == "pct" else 1.0))
    for m in FRACTION.finditer(ligne):
        a, b = int(m.group(1)), int(m.group(2))
        if 0 < a <= b and b in (2, 3, 4, 5, 10):
            vus.append(("fraction", 100 * a / b, m.group(0), 2.5))
    return vus


def classer(unite: str, x: float, tol: float, ids: list[str], voisins: list[str], src: Sources, base: Base) -> str:
    if any(proche(x, base.valeurs(i, unite), tol) for i in ids):
        return "adosse_id"
    if any(proche(x, base.valeurs(i, unite), tol) for i in voisins):
        return "adosse_nom"
    return "dans_outils" if proche(x, src.de(unite), tol) else "introuvable"


def relever(texte_ids: str, src: Sources, base: Base) -> list[dict]:
    corps, _ = ch.sans_sources(texte_ids)
    out, avant = [], ""
    for ligne in corps.splitlines():
        ids = [i for i in IDS.findall(ligne) if base.existe(i)]
        contexte = (avant + " " + ligne).lower()
        voisins = [i for i in src.ids if base.mots_de(i) & set(re.findall(r"[a-zà-ÿ]{4,}", contexte))]
        for unite, x, brut, tol in extraire(ligne):
            out.append({"unite": unite, "nombre": x, "brut": brut, "ligne": IDS.sub("", ligne).strip()[:240], "ids": ids, "classe": classer(unite, x, tol, ids, voisins, src, base)})
        if ligne.strip():
            avant = IDS.sub("", ligne)
    return out


def sources_du_tour(q: dict, tours: dict, cote: str) -> Sources:
    """Tout ce que ce système a lu dans cette conversation jusqu'à ce tour, et ce que l'élève a écrit."""
    conv, rang = q["conversation"], q["tour"]
    morceaux, ids = [q["question"]], set()
    for r in range(rang + 1):
        t = tours.get(f"{conv}.{r}")
        if not t:
            continue
        outils = (t.get("trace") or {}).get("outils") if cote == "l4" else t.get("outils")
        morceaux += [o.get("texte") or "" for o in outils or []]
        for o in outils or []:
            ids |= set(o.get("ids_rendus") or [])
            for v in o.get("valeurs") or []:
                if isinstance(v, dict) and v.get("valeur") is not None:
                    u = str(v.get("unite") or "")
                    morceaux.append(f"{v['valeur']} %" if "pct" in u else f"{v['valeur']} €" if "eur" in u else f": {v['valeur']}")
        morceaux += [m.get("content") or "" for m in (t.get("history") or []) if m.get("role") == "user"]
    return Sources("\n".join(morceaux), ids)


def texte_ids_l4(t: dict) -> str:
    return t.get("reponse_designee") or t.get("reponse_citee") or t.get("reponse") or ""


def main() -> int:
    base = Base()
    l4, ref = ch.tours_large4(), ch.tours_reference()
    res = {}
    for q in ch.questions():
        if not q["a_relire"]:
            continue
        i = q["id"]
        res[i] = {"l4": relever(texte_ids_l4(l4[i]), sources_du_tour(q, l4, "l4"), base)}
        if i in ref and len(q["reponses"]) == 2 and not q["reponses"][1]["reponse_de_secours"]:
            res[i]["ref"] = relever(ref[i]["texte_ids"], sources_du_tour(q, ref, "ref"), base)
    (ch.ICI / "controle_chiffres.json").write_text(json.dumps(res, ensure_ascii=False, indent=0))
    P = {q["id"] for q in ch.paires()}
    for cote in ("l4", "ref"):
        c = Counter(x["classe"] for i in P for x in res[i].get(cote, []))
        n = sum(c.values())
        print(cote, "sur les 125 paires", dict(c), "total", n, "introuvables %.1f %%" % (100 * c["introuvable"] / max(1, n)), "reponses avec introuvable", sum(any(x["classe"] == "introuvable" for x in res[i].get(cote, [])) for i in P))
    if "--temoin" in sys.argv:
        # Sensibilité : chaque pourcentage de chaque réponse, changé de 40 points. Le relevé dit où il atterrit. S'il atterrit « adossé », l'instrument est aveugle.
        import random
        rnd = random.Random(20261105)
        atterrit, intact = Counter(), Counter()
        for q in ch.paires():
            for cote, tours, txt in (("l4", l4, texte_ids_l4(l4[q["id"]])), ("ref", ref, ref[q["id"]]["texte_ids"])):
                src = sources_du_tour(q, tours, cote)
                avant = ""
                for ligne in ch.sans_sources(txt)[0].splitlines():
                    ids = [i for i in IDS.findall(ligne) if base.existe(i)]
                    voisins = [i for i in src.ids if base.mots_de(i) & set(re.findall(r"[a-zà-ÿ]{4,}", (avant + " " + ligne).lower()))]
                    for unite, x, _, tol in extraire(ligne):
                        if unite != "pct":
                            continue
                        faux = (x + 40) % 100 if rnd.random() < .5 else (x + 60) % 100
                        atterrit[classer(unite, faux, tol, ids, voisins, src, base)] += 1
                        intact[classer(unite, x, tol, ids, voisins, src, base)] += 1
                    if ligne.strip():
                        avant = IDS.sub("", ligne)
        print("pourcentages intacts", dict(intact))
        print("mêmes pourcentages sabotés", dict(atterrit), "repérés (introuvable) %.0f %%" % (100 * atterrit["introuvable"] / max(1, sum(atterrit.values()))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
