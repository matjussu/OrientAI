"""Témoins de la reconstruction V3b après la fusion de la relecture d'affichage de Claudette 1 (19/11, demande de Jarvis).

Ses commits du soir (d75467e1) changent des fichiers que le corpus et la base importent ; les témoins d'hier attendaient
« identiques » et auraient rougi pour un effet voulu. Chaque écart est maintenant rangé sous un mécanisme nommé, et un écart
qu'aucun mécanisme n'explique arrête la construction. Un mécanisme attendu qui ne trouve aucune ligne l'arrête aussi : une
correction qui ne se voit pas n'a pas été appliquée (règle 9, une preuve sur zéro élément échoue).

  corpus AVANT APRES --attendus P1[,P4]   corpus JSON (indent=2) d'avant et d'après, lus ligne à ligne en parallèle
  base CTRL BLANC                          base de contrôle de la PR B (614aab176ff7, code b6edb4a0) contre la base à
                                           blanc (couche 1 éteinte), lignes de la couche 1 exclues comme dans
                                           controles_v3b.canonique

Mécanismes (référence : `git show <commit>`) :
  P1   point 1 (7e9647c7) : une raison d'insertion qui affirmait une cause (« effectif trop faible », « hors dispositif »)
       n'en affirme plus (jargon.causes) ;
  P4   point 4 (7e9647c7) : le millésime d'un bloc santé « le document ne dit pas quelle entrée en 2e année il vise »
       devient « il donne cette année sans dire en toutes lettres quelle entrée en 2e année elle désigne » ;
  P6   point 6 (7e9647c7) : un libellé de source « jeu fr-... » devient « données fr-... » (jargon.libelle_source) ;
  M19r retouche de M19 (46764645) : la raison « chiffre publié sur la page officielle... » d'un champ qui n'est pas un
       nombre devient « page officielle de la formation pas encore reprise ici », même suite ;
  R4   point 4 de la contre-relecture du 19/11 : « aucune source d'insertion par formation rattachée pour ce type de
       formation » devient « aucune statistique d'insertion publiée n'est rattachée à cette formation »
       (src/collect/insertion.py, RAISON_SANS_STATISTIQUE).
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
from collections import Counter

from src.collect import jargon

M19_AVANT = "chiffre publié sur la page officielle de la formation, pas encore repris ici"
M19_APRES = "page officielle de la formation pas encore reprise ici"
P4_AVANT = "le document ne dit pas quelle entrée en 2e année il vise"
P4_APRES = "il donne cette année sans dire en toutes lettres quelle entrée en 2e année elle désigne"


R4_AVANT = "aucune source d'insertion par formation rattachée pour ce type de formation"
R4_APRES = "aucune statistique d'insertion publiée n'est rattachée à cette formation"


def r4(avant, apres) -> bool:
    return avant == R4_AVANT and apres == R4_APRES


def p1_attendue(avant: str) -> str:
    """La raison que les réécritures de 7e9647c7 (src/collect/insertion.py) donnent à `avant`, et rien d'autre."""
    if avant == jargon.RAISON_CAUSE_AVANT:
        from src.collect.insertion import RAISON_INSERJEUNES_SANS_LIGNE
        return RAISON_INSERJEUNES_SANS_LIGNE
    t = avant.replace(" (effectif trop faible)", "")
    return re.sub(r"\((\d+) sortants?, effectif trop faible\)",
                  lambda m: (f"({m.group(1)} diplômés sortis des études)" if int(m.group(1)) > 1
                             else f"({m.group(1)} diplômé sorti des études)"), t)


def p1(avant, apres) -> bool:
    return (isinstance(avant, str) and isinstance(apres, str) and bool(jargon.causes(avant))
            and not jargon.causes(apres) and apres == p1_attendue(avant))


def p4(avant, apres) -> bool:
    return isinstance(avant, str) and isinstance(apres, str) and P4_AVANT in avant and P4_APRES in apres


def p6(avant, apres) -> bool:
    return isinstance(avant, str) and re.search(r"\bjeu fr-", avant) is not None and apres == jargon.libelle_source(avant)


def m19r(avant, apres) -> bool:
    return (isinstance(avant, str) and isinstance(apres, str) and avant.startswith(M19_AVANT)
            and apres == M19_APRES + avant[len(M19_AVANT):])


def _cle_valeur(ligne: str):
    """(clé, valeur) d'une ligne `"cle": valeur,` d'un JSON indenté ; None si la ligne n'est pas de cette forme."""
    s = ligne.strip().rstrip(",")
    if not s.startswith('"'):
        return None
    try:
        d = json.loads("{" + s + "}")
    except json.JSONDecodeError:
        return None
    return next(iter(d.items())) if len(d) == 1 else None


def classer_corpus(lignes_avant, lignes_apres) -> tuple[Counter, list[str]]:
    """Les lignes sont lues en parallèle : une ligne en plus ou en moins est un écart de structure, inexpliqué."""
    comptes, inexpliques = Counter(), []
    n = 0
    for n, (a, b) in enumerate(zip(lignes_avant, lignes_apres, strict=False), 1):
        if a == b:
            continue
        ka, kb = _cle_valeur(a), _cle_valeur(b)
        if ka and kb and ka[0] == kb[0] == "raison" and p1(ka[1], kb[1]):
            comptes["P1"] += 1
        elif ka and kb and ka[0] == kb[0] == "raison" and r4(ka[1], kb[1]):
            comptes["R4"] += 1
        elif ka and kb and ka[0] == kb[0] == "millesime" and p4(ka[1], kb[1]):
            comptes["P4"] += 1
        else:
            inexpliques.append(f"ligne {n} : {a.strip()[:120]} -> {b.strip()[:120]}")
    reste_a, reste_b = next(lignes_avant, None), next(lignes_apres, None)
    if reste_a is not None or reste_b is not None:
        inexpliques.append(f"longueurs différentes après la ligne {n} (structure du corpus changée)")
    comptes["lignes"] = n
    return comptes, inexpliques


CLES = {"valeur": ["id", "champ", "session"], "lieu": ["id", "rang"], "formation": ["id"],
        "alternance_lien": ["id", "id_apprentissage"], "lien": ["de", "vers", "nature"], "noeud": ["noeud_id"],
        "champ": ["champ"], "source": ["source_id"]}
# Tables sans clé stable dont une colonne entre dans l'identifiant : `fait.fait_id` porte le millésime
# (graphe_debouches.py, « portee|indicateur|horizon|millesime »), donc P4 y change l'identifiant. Les lignes qui ne
# diffèrent que par ces colonnes s'apparient une pour une, la colonne nommée devant suivre le mécanisme. Trouvé le 19/11
# à l'étape canonique (58 faits santé vus « seulement avant / seulement après ») : la répétition à sec du matin ne
# pouvait pas le voir, P4 étant absent de la base candidate.
APPARIEMENTS = {"fait": ("millesime", ("fait_id",), "P4", lambda a, b: p4(a, b))}
REGLES = {("valeur", "raison"): (("P1", p1), ("M19r", m19r), ("R4", r4)), ("valeur", "millesime"): (("P4", p4),),
          ("source", "libelle"): (("P6", p6),)}


def _exclusions(nom: str, cols: list[str]) -> tuple[str, tuple]:
    """Les lignes de la couche 1, exclues comme dans controles_v3b.canonique."""
    from src.collect import ecoles_v3b as E
    sources = tuple(s["source_id"] for s in E.SOURCES)
    champs = tuple(c["champ"] for c in E.CHAMPS)
    conds, args = [], ()
    if "id" in cols:
        conds.append("{t}.id NOT LIKE 'univ:e%'")
    if nom == "noeud":
        conds.append("{t}.noeud_id NOT LIKE 'univ:e%' AND {t}.noeud_id NOT LIKE 'concours:%'")
    if nom == "lien":
        conds.append("{t}.de NOT LIKE 'univ:e%'")
    if nom == "identifiant":
        conds.append("{t}.systeme NOT IN ('alias_recherche_ecole', 'alias_nom_ecole', 'alias_metier_ecole', "
                     "'alias_recherche_concours', 'cle_ecole_v3b')")
    if nom in ("valeur", "champ"):
        conds.append(f"{{t}}.champ NOT IN ({','.join('?' * len(champs))})")
        args = champs
    if nom == "source":
        conds.append(f"{{t}}.source_id NOT IN ({','.join('?' * len(sources))})")
        args = sources
    return " AND ".join(conds) or "1", args


def classer_base(con: sqlite3.Connection, sauf: tuple[str, ...] = ("meta",)) -> tuple[Counter, list[str]]:
    """`con` : base de contrôle en `main`, base à blanc attachée en `b`."""
    comptes, inexpliques = Counter(), []
    for (nom,) in con.execute("SELECT name FROM main.sqlite_master WHERE type = 'table' ORDER BY name").fetchall():
        if nom in sauf:
            continue
        cols = [c[1] for c in con.execute(f"PRAGMA main.table_info({nom})")]
        if [c[1] for c in con.execute(f"PRAGMA b.table_info({nom})")] != cols:
            inexpliques.append(f"{nom} : colonnes différentes")
            continue
        w, args = _exclusions(nom, cols)
        wa, wb = w.format(t="a"), w.format(t="x")
        cle = CLES.get(nom)
        if cle is None:                                   # pas de clé : comparaison des lignes entières
            liste = ", ".join(cols)
            seuls = {}
            for sens, g, d in (("seulement avant", "main", "b"), ("seulement après", "b", "main")):
                seuls[sens] = con.execute(f"SELECT {liste} FROM {g}.{nom} a WHERE {wa} "
                                          f"EXCEPT SELECT {liste} FROM {d}.{nom} x WHERE {wb}", args + args).fetchall()
            if nom in APPARIEMENTS and seuls["seulement avant"] and seuls["seulement après"]:
                col, ignorees, meca, regle = APPARIEMENTS[nom]
                i = cols.index(col)
                hors = {i} | {cols.index(c) for c in ignorees}
                reste = lambda r: tuple(v for k, v in enumerate(r) if k not in hors)      # noqa: E731
                apres = {}
                for r in seuls["seulement après"]:
                    apres.setdefault(reste(r), []).append(r)
                restants = []
                for r in seuls["seulement avant"]:
                    m = [x for x in apres.get(reste(r), []) if regle(r[i], x[i])]
                    if len(m) == 1:
                        comptes[meca] += 1
                        apres[reste(r)].remove(m[0])
                    else:
                        restants.append(r)
                seuls = {"seulement avant": restants, "seulement après": [x for v in apres.values() for x in v]}
            for sens, lignes in seuls.items():
                if lignes:
                    inexpliques.append(f"{nom} : {len(lignes)} lignes {sens}")
            continue
        on = " AND ".join(f"a.{c} = x.{c}" for c in cle)
        for sens, g, d in (("seulement avant", "main", "b"), ("seulement après", "b", "main")):
            n = con.execute(f"SELECT count(*) FROM {g}.{nom} a WHERE {wa} AND NOT EXISTS "
                            f"(SELECT 1 FROM {d}.{nom} x WHERE {on})", args).fetchone()[0]
            if n:
                inexpliques.append(f"{nom} : {n} clés {sens}")
        for c in (c for c in cols if c not in cle):
            for va, vb, n in con.execute(f"SELECT a.{c}, x.{c}, count(*) FROM main.{nom} a JOIN b.{nom} x ON {on} "
                                         f"WHERE {wa} AND a.{c} IS NOT x.{c} GROUP BY 1, 2", args):
                meca = next((m for m, f in REGLES.get((nom, c), ()) if f(va, vb)), None)
                if meca:
                    comptes[meca] += n
                else:
                    inexpliques.append(f"{nom}.{c} ({n}) : {str(va)[:100]!r} -> {str(vb)[:100]!r}")
    return comptes, inexpliques


def verdict(comptes: Counter, inexpliques: list[str], attendus: list[str]) -> int:
    for m in sorted(k for k in comptes if k != "lignes"):
        print(f"{m} : {comptes[m]}")
    vides = [m for m in attendus if not comptes.get(m)]
    for m in vides:
        print(f"ARRÊT : mécanisme attendu {m} sans aucune ligne (correction non appliquée ?)")
    if inexpliques:
        print(f"ARRÊT : {len(inexpliques)} écarts inexpliqués, 40 premiers :")
        for x in inexpliques[:40]:
            print("  " + x)
    if not vides and not inexpliques:
        print("tous les écarts sont expliqués")
    return 1 if vides or inexpliques else 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["corpus"] and len(argv) == 5 and argv[3] == "--attendus":
        with open(argv[1], encoding="utf-8") as fa, open(argv[2], encoding="utf-8") as fb:
            comptes, inexpliques = classer_corpus(fa, fb)
        print(f"lignes lues : {comptes['lignes']}")
        return verdict(comptes, inexpliques, argv[4].split(","))
    if argv[:1] == ["base"] and len(argv) == 3:
        con = sqlite3.connect(f"file:{argv[1]}?mode=ro", uri=True)
        con.execute(f"ATTACH 'file:{argv[2]}?mode=ro' AS b")
        comptes, inexpliques = classer_base(con)
        return verdict(comptes, inexpliques, ["P1", "P4", "P6", "M19r", "R4"])
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
