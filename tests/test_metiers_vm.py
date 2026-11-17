"""Vague métiers (ordre 2026-11-16-2350) : textes de l'Onisep cités exactement (src/collect/metiers_vm.py).

Sans base : règle de lecture commune aux deux lecteurs, détecteur des textes à relire, liste relue. Les contrôles sur la
base construite et leurs leviers sont dans tests/test_metiers.py (CIBLES).
"""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path

import pytest

from src.collect import metiers_vm as vm

RACINE = Path(__file__).resolve().parents[1]
BRUT = RACINE / "data/raw/metiers/onisep_ideo_fiches_metiers.zip"

FICHE = """
<h3>Salaire</h3>
<h5>Salaire du débutant</h5>
<p>Entre 2500 et 3250 euros brut par mois, dans un restaurant
   traditionnel<br/>Entre 3000 et 4000 euros&nbsp;brut par mois, dans une brasserie</p>
<h3>Intégrer le marché du travail</h3>
<p>Un secteur en expansion</p>
<h5>Des postes</h5>
<p>A la session 2024, 1 300 postes.</p>
<p>Second paragraphe du même bloc.</p>
<h5>Et après</h5>
<p>Évoluer.</p>
"""


def test_regle_de_lecture():
    s = vm.sections(FICHE)
    # Un retour du fichier vaut un espace, <br> un retour à la ligne, l'insécable U+00A0 un espace, U+202F gardée.
    assert s[vm.IND_SALAIRE] == ("Entre 2500 et 3250 euros brut par mois, dans un restaurant traditionnel\n"
                                 "Entre 3000 et 4000 euros brut par mois, dans une brasserie")
    assert s[vm.IND_MARCHE] == ("Un secteur en expansion\nDes postes : A la session 2024, 1 300 postes.\n"
                                "Second paragraphe du même bloc.\nEt après : Évoluer.")


def test_les_deux_lecteurs_suivent_la_meme_regle():
    assert vm.attendus(FICHE) == vm.sections(FICHE)


def test_fiche_sans_section():
    assert vm.sections("<h3>Autre</h3><p>x</p>") == {} == vm.attendus("<h3>Autre</h3><p>x</p>")


@pytest.mark.parametrize("texte, attendu", [
    ("A partir de 1890 euros brut par mois, dans la fonction publique", []),
    ("Entre 1867 et 2400 euros brut par mois", []),
    ("A partir de 2171 euros brut par mois, pour un certifié\nA partir de 2196 euros brut par mois, pour un certifié",
     ["deux montants pour un même statut"]),
    ("A partir de 2175 euros brut par mois, le débutant gagne environ 1458 euros brut par mois.",
     ["plusieurs montants hors « Entre X et Y »"]),
])
def test_detecteur(texte, attendu):
    assert vm.suspect(texte) == attendu


def test_exclu_retire_le_salaire():
    relus = {"MET.1": {"verdict": "exclu"}, "MET.2": {"verdict": "garde"}}
    assert vm.salaire_retenu("MET.1", "x", relus) is None
    assert vm.salaire_retenu("MET.2", "x", relus) == "x"
    assert vm.salaire_retenu("MET.3", "x", relus) == "x"
    assert vm.salaire_retenu("MET.3", None, relus) is None


def test_liste_relue_complete_et_signee():
    relus = vm.lire_relus()
    assert sorted(m for m, x in relus.items() if x["verdict"] == "exclu") == ["MET.221", "MET.43", "MET.85", "MET.889"]
    assert all(x["relu_par"] and x["relu_le"] and x["motif"] for x in relus.values())


@pytest.mark.skipif(not BRUT.exists(), reason="brut Onisep absent (hors git)")
def test_brut_lecteurs_daccord_et_suspects_tous_relus():
    """Sur le brut verrouillé du 15/09 : les deux lecteurs s'accordent sur chaque fiche, les comptes mesurés le 16/11
    tiennent, et chaque texte désigné par le détecteur a sa ligne relue."""
    brut = vm.brut_par_metier(BRUT)
    lus = vm.lire_sections(BRUT)
    assert len(brut) == 1124
    assert [m for m, x in brut.items() if vm.attendus(x.findtext("vie_professionnelle")) != lus[m]] == []
    assert sum(vm.IND_SALAIRE in x for x in lus.values()) == 889
    assert sum(vm.IND_MARCHE in x for x in lus.values()) == 852
    suspects = {m for m, x in lus.items() if vm.IND_SALAIRE in x and vm.suspect(x[vm.IND_SALAIRE])}
    assert len(suspects) == 14 and suspects == set(vm.lire_relus())


def test_lecteur_controle_voit_une_extraction_fautive(monkeypatch):
    """Témoin du second lecteur : une extraction qui lit les retours du fichier comme des retours du texte (le défaut
    du premier jet, 47 textes) est vue par `attendus`."""
    fautive = lambda s: "\n".join(x.strip() for x in s.split("\n") if x.strip())  # noqa: E731
    monkeypatch.setattr(vm, "_propre", lambda s: fautive(__import__("re").sub(r"<[^>]+>", " ", s)))
    assert vm.sections(FICHE) != vm.attendus(FICHE)


# ── Outil `metiers` (v06) sur une base qui porte la vague ─────────────────────────────────────────────────────────────

BASE_VM = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))


def _base_vm() -> bool:
    if not BASE_VM.exists():
        return False
    with sqlite3.connect(f"file:{BASE_VM}?mode=ro", uri=True) as con:
        return con.execute("SELECT 1 FROM fait WHERE indicateur = ? LIMIT 1", (vm.IND_SALAIRE,)).fetchone() is not None


SANS_VM = pytest.mark.skipif(not _base_vm(), reason="base de la vague métiers non construite (METIERS_BASE)")


@pytest.fixture(scope="module")
def outils_vm():
    if not _base_vm():
        pytest.skip("base de la vague métiers non construite (METIERS_BASE)")
    from src.v2.outils import Outils
    o = Outils(chemin_base=BASE_VM, conversation=True, fil=True, l4=True)    # lecture seule : aucune copie
    o.activer_metiers(v06=True)
    return o


def _metier(o, nom):
    r = o.executer("metiers", {"metier": nom})
    assert not r.erreur, r.texte
    return r


@SANS_VM
def test_salaire_cite_exactement_et_adosse(outils_vm, monkeypatch):
    r = _metier(outils_vm, "infirmier")
    assert "salaire du débutant selon l'Onisep (Idéo-Fiches métiers du 15/09/2026)" in r.texte
    assert "« A partir de 1890 euros brut par mois, dans la fonction publique »" in r.texte
    assert 1890.0 in [v["valeur"] for v in r.valeurs]                        # adossé au contrôle des chiffres
    assert "pas de chiffre officiel de salaire" not in r.texte
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "vm_sans_textes")             # levier : la sortie d'avant
    r = _metier(outils_vm, "infirmier")
    assert "salaire du débutant" not in r.texte and 1890.0 not in [v["valeur"] for v in r.valeurs]


@SANS_VM
def test_salaire_exclu_rend_pas_de_chiffre(outils_vm):
    r = _metier(outils_vm, "ostéopathe")                                     # MET.221, exclu par salaires_relus.csv
    assert "salaire du débutant" not in r.texte and "pas de chiffre officiel de salaire" in r.texte


@SANS_VM
def test_metier_sans_lien_trouve_et_dit_non_relie(outils_vm, monkeypatch):
    r = _metier(outils_vm, "boulanger")
    assert r.texte.startswith("Métier : boulanger/ère.")
    assert "n'est relié à aucune formation dans les sources de Clairière" in r.texte       # P2, B225, gardé
    assert "« CAP boulanger »" in r.texte and "que je n'ai pas reliées à mes fiches de formation" in r.texte
    assert "autres formations minimales" not in r.texte                      # aucune formation reliée au-dessus
    assert r.meta["nb"] == 0                                                 # C5 ne change pas de périmètre (B450)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "sans_lien_comme_relie")
    assert "n'est relié à aucune formation" not in _metier(outils_vm, "boulanger").texte


@SANS_VM
def test_table_couvre_les_metiers_sans_lien(monkeypatch):
    from src.v2 import metiers as mt
    with sqlite3.connect(f"file:{BASE_VM}?mode=ro", uri=True) as con:
        assert mt.table_noms(con).resoudre("boulanger")[0] == "un"
        monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "noms_relies_seuls")      # levier : la table d'avant la vague
        assert mt.table_noms(con).resoudre("boulanger")[0] == "aucun"


@SANS_VM
def test_lexique_c5_borne_aux_metiers_relies():
    from src.v2 import metiers as mt
    with sqlite3.connect(f"file:{BASE_VM}?mode=ro", uri=True) as con:
        t = mt.table_noms(con)
        lex = mt.lexique(con, t)
        assert lex and all(t.est_relie(n) for n, _ in lex.values())
        assert "BOULANGER" not in lex
