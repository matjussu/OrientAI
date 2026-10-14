"""v2m, ordre 2026-10-14-1400 (Matteo 12456) : les textes que les outils et le vérificateur écrivent pour le modèle ne
disent plus « ma base », « mes sources », « mes fiches » : le modèle les répétait à l'élève (banc v2m du 14/10, 3 « ma
base » écrits par le modèle sur 5 méta restantes, `post/rejeu_d7_v2m.json` du tag ; `outils.PERIMETRE_VIDE` lui
demandait même de dire « je n'en trouve pas dans ma base »). Le principe de fond reste dit au modèle : une absence dans
les données n'est pas une absence dans la réalité.

Les motifs du vérificateur qui lisent le texte du MODÈLE gardent « ma base » (archives, ancien vocabulaire) et lisent en
plus « recensé(e)(s) ici », la formule des outils. Rejeu des archives : `docs/v2/mesures/rejeu_outils_sans_meta_v2m.json`
(6 035 textes, aucun détecteur ni verdict changé).
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

from src.v2 import outils as ou
from src.v2 import verificateur as vf

RACINE = Path(__file__).resolve().parents[1]
META = re.compile(r"\bmes sources\b|\bmes fiches\b|\bma base\b|\bdans mes données\b", re.I)
# Un motif d'expression régulière (argument de `re.compile`, `re.search`...) lit le texte du modèle : il n'est pas
# écrit pour lui.
FONCTIONS_RE = {"compile", "search", "match", "fullmatch", "findall", "finditer", "sub", "split"}


def textes_meta(dossier: Path) -> list[tuple[str, int, str]]:
    """Constantes de chaîne (hors docstrings et motifs) d'un dossier `src/v2` qui portent de la méta."""
    out = []
    for p in sorted(dossier.glob("*.py")):
        arbre = ast.parse(p.read_text(encoding="utf-8"))
        docs = {id(n.body[0].value) for n in ast.walk(arbre)
                if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and n.body
                and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
        motifs = {id(c) for n in ast.walk(arbre) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                  and n.func.attr in FONCTIONS_RE and getattr(n.func.value, "id", "") == "re"
                  for a in n.args[:1] for c in ast.walk(a)}
        for n in ast.walk(arbre):
            if (isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs | motifs
                    and META.search(n.value)):
                out.append((p.name, n.lineno, n.value[:120]))
    return out


def test_aucun_texte_d_outil_ne_porte_de_meta():
    assert textes_meta(RACINE / "src/v2") == []


def test_le_scan_voit_un_texte_meta(tmp_path):
    """Témoin positif du scan, dans le même run : un texte d'outil avec « ma base » est relevé, un motif ne l'est pas."""
    (tmp_path / "x.py").write_text('import re\nA = "aucune suite connue dans ma base"\nB = re.compile(r"dans ma base|reli")\n',
                                   encoding="utf-8")
    assert textes_meta(tmp_path) == [("x.py", 2, "aucune suite connue dans ma base")]


def test_perimetre_vide_garde_le_principe_et_change_la_formule():
    t = ou.PERIMETRE_VIDE
    assert "0 dans la base ne veut pas dire 0 en réalité" in t
    assert "renvoie vers Parcoursup ou MonMaster" in t and "jamais « il n'en existe pas »" in t
    assert not META.search(t)


@pytest.mark.parametrize("phrase", ["Ce métier n'est pas encore recensé ici.", "Data scientist : non recensé ici."])
def test_absence_dite_avec_la_nouvelle_formule_est_vue(phrase):
    assert vf._ABSENCE_BASE.search(vf._sans_accents(phrase))


@pytest.mark.parametrize("motif", ["_LIMITE_LISTE_METIERS", "_RESTRICTION_VOIE"])
def test_limite_dite_avec_la_nouvelle_formule_est_vue(motif):
    assert getattr(vf, motif).search(vf._sans_accents("Parmi les mentions recensées ici, deux mènent au métier."))
    assert getattr(vf, motif).search(vf._sans_accents("Les deux voies sont recensées ici."))
