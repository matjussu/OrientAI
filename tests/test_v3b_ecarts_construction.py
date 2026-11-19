"""Témoins de la reconstruction V3b après la fusion du 19/11 (docs/catalogue/v3b/construction/ecarts.py) : chaque écart
est rangé sous un mécanisme ; un écart inexpliqué, ou un mécanisme attendu sans aucune ligne, arrête (règle 9)."""
from __future__ import annotations

import importlib.util
import json
import sqlite3
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "ecarts", Path(__file__).resolve().parents[1] / "docs/catalogue/v3b/construction/ecarts.py")
X = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(X)

CAUSE = "InserJeunes ne publie pas ce BTS pour ce lycée (effectif trop faible ou lycée hors dispositif)"
SANS = "aucune ligne InserJeunes trouvée pour ce BTS dans ce lycée"
MIL_AV = "« numerus apertus MMOPK 2027-2028 » : " + X.P4_AVANT
MIL_AP = "document : « numerus apertus MMOPK 2027-2028 » ; " + X.P4_APRES


def _corpus(raison: str, millesime: str, extra: str = "x") -> list[str]:
    return (json.dumps([{"raison": raison, "millesime": millesime, "autre": extra}], ensure_ascii=False, indent=2)
            + "\n").splitlines(keepends=True)


def test_corpus_ecarts_attendus_seulement():
    c, i = X.classer_corpus(iter(_corpus(CAUSE, MIL_AV)), iter(_corpus(SANS, MIL_AP)))
    assert i == [] and c["P1"] == 1 and c["P4"] == 1
    assert X.verdict(c, i, ["P1", "P4"]) == 0


def test_corpus_ecart_inexplique_arrete():
    c, i = X.classer_corpus(iter(_corpus(CAUSE, MIL_AV)), iter(_corpus(SANS, MIL_AP, extra="y")))
    assert len(i) == 1 and X.verdict(c, i, ["P1", "P4"]) == 1


def test_corpus_mecanisme_attendu_absent_arrete():
    c, i = X.classer_corpus(iter(_corpus(SANS, MIL_AP)), iter(_corpus(SANS, MIL_AP)))
    assert i == [] and X.verdict(c, i, ["P1"]) == 1          # rien n'a changé : la correction ne s'est pas appliquée


def test_corpus_ligne_en_plus_arrete():
    a = _corpus(CAUSE, MIL_AV)
    c, i = X.classer_corpus(iter(a), iter(a[:-1] + ['  "neuf": 1\n'] + a[-1:]))
    assert any("longueurs" in x for x in i)


def _bases(raison_apres: str, libelle_apres: str):
    con = sqlite3.connect(":memory:")
    con.execute("ATTACH ':memory:' AS b")
    for s in ("main", "b"):
        con.execute(f"CREATE TABLE {s}.valeur (id TEXT, champ TEXT, session TEXT, raison TEXT, millesime TEXT)")
        con.execute(f"CREATE TABLE {s}.source (source_id TEXT, libelle TEXT)")
        con.execute(f"CREATE TABLE {s}.meta (cle TEXT, valeur TEXT)")
    con.executemany("INSERT INTO main.valeur VALUES ('psup:1', ?, '2025', ?, ?)",
                    [("insertion", CAUSE, None), ("sante.x", None, MIL_AV), ("fiche", X.M19_AVANT + " (2026)", None)])
    con.executemany("INSERT INTO b.valeur VALUES ('psup:1', ?, '2025', ?, ?)",
                    [("insertion", raison_apres, None), ("sante.x", None, MIL_AP), ("fiche", X.M19_APRES + " (2026)", None)])
    con.execute("INSERT INTO main.source VALUES ('s', 'jeu fr-esr-parcoursup')")
    con.execute("INSERT INTO b.source VALUES ('s', ?)", (libelle_apres,))
    con.execute("INSERT INTO b.meta VALUES ('levier', 'construction_a_blanc')")      # meta hors comparaison
    return con


def test_base_ecarts_attendus_seulement():
    c, i = X.classer_base(_bases(SANS, "données fr-esr-parcoursup"))
    assert i == [] and {k: c[k] for k in ("P1", "P4", "P6", "M19r")} == {"P1": 1, "P4": 1, "P6": 1, "M19r": 1}
    assert X.verdict(c, i, ["P1", "P4", "P6", "M19r"]) == 0


def test_base_ecart_inexplique_arrete():
    c, i = X.classer_base(_bases("une autre raison inventée", "données fr-esr-parcoursup"))
    assert len(i) == 1 and X.verdict(c, i, ["P1", "P4", "P6", "M19r"]) == 1
    c, i = X.classer_base(_bases(SANS, "jeu fr-esr-parcoursup"))                       # P6 non appliqué
    assert i == [] and X.verdict(c, i, ["P1", "P4", "P6", "M19r"]) == 1


def _bases_fait(millesime_apres: str, valeur_apres: int = 5):
    con = sqlite3.connect(":memory:")
    con.execute("ATTACH ':memory:' AS b")
    for s in ("main", "b"):
        con.execute(f"CREATE TABLE {s}.fait (fait_id TEXT, portee TEXT, valeur_num REAL, millesime TEXT)")
    con.execute("INSERT INTO main.fait VALUES (?, 'etab:x', 5, ?)", ("etab:x|" + MIL_AV, MIL_AV))
    con.execute("INSERT INTO b.fait VALUES (?, 'etab:x', ?, ?)", ("etab:x|" + millesime_apres, valeur_apres, millesime_apres))
    return con


def test_fait_renomme_par_p4_est_apparie():
    """Canonique du 19/11 : 58 faits santé vus « seulement avant / seulement après », leur fait_id portant le millésime."""
    c, i = X.classer_base(_bases_fait(MIL_AP))
    assert i == [] and c["P4"] == 1


def test_fait_qui_change_de_valeur_reste_inexplique():
    c, i = X.classer_base(_bases_fait(MIL_AP, valeur_apres=6))
    assert c["P4"] == 0 and len(i) == 2
    c, i = X.classer_base(_bases_fait("un autre millésime"))
    assert c["P4"] == 0 and len(i) == 2


def test_r4_raison_d_insertion_sans_type():
    c, i = X.classer_corpus(iter(_corpus(X.R4_AVANT, MIL_AV)), iter(_corpus(X.R4_APRES, MIL_AV)))
    assert i == [] and c["R4"] == 1
    c, i = X.classer_corpus(iter(_corpus(X.R4_AVANT, MIL_AV)), iter(_corpus("une autre raison", MIL_AV)))
    assert len(i) == 1
    from src.collect.insertion import RAISON_SANS_STATISTIQUE
    assert X.R4_APRES == RAISON_SANS_STATISTIQUE
