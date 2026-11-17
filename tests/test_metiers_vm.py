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


# ── B451 (17/11) : les licences pro reliées par la règle de Matteo 15603, atteintes par le diplôme ───────────────────
MENTION_LP = "licence pro mention métiers de l'informatique : applications web"
NOEUD_LP = "dn:lp:METIERS DE L INFORMATIQUE APPLICATIONS WEB"


def _relie_lp() -> bool:
    if not _base_vm():
        return False
    with sqlite3.connect(f"file:{BASE_VM}?mode=ro", uri=True) as con:
        return con.execute("SELECT 1 FROM metier_lu WHERE de = ? LIMIT 1", (NOEUD_LP,)).fetchone() is not None


SANS_LP = pytest.mark.skipif(not _relie_lp(), reason="base sans licence pro reliée (règle de Matteo 15603)")


@SANS_LP
def test_licence_pro_par_sa_mention(outils_vm, monkeypatch):
    r = outils_vm.executer("metiers", {"mention": MENTION_LP})
    assert not r.erreur and r.meta["nb"] > 0, r.texte
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "lp_mention_ignoree")          # levier : la lecture d'avant
    assert outils_vm.executer("metiers", {"mention": MENTION_LP}).erreur


@SANS_LP
def test_licence_pro_par_sa_fiche(outils_vm):
    """Une fiche licence pro née de SISE atteint ses métiers par son diplôme : le lien releve_de porte une source et
    `lien_lu` le projette (le défaut du 17/11 : 1 086 liens sans source, « Pas de métiers »)."""
    with sqlite3.connect(f"file:{BASE_VM}?mode=ro", uri=True) as con:
        (fid,) = con.execute("SELECT de FROM lien WHERE vers = ? AND nature = 'releve_de' ORDER BY de LIMIT 1",
                             (NOEUD_LP,)).fetchone()
        assert con.execute("SELECT 1 FROM lien_lu WHERE de = ? AND vers = ?", (fid, NOEUD_LP)).fetchone()
    r = outils_vm.executer("metiers", {"id": fid})
    assert not r.erreur and r.meta["nb"] > 0 and "Pas de métiers" not in r.texte, r.texte


@SANS_LP
def test_chaque_type_de_diplome_par_sa_fiche_et_par_son_libelle(outils_vm, monkeypatch):
    """Relecture du 17/11 : toutes les entrées de l'outil, pour chaque type de diplôme relié (mesure du 17/11 : 16 types,
    6 refusés par leur libellé avant `_libelle_exact`, la licence pro refusée par sa fiche et sa mention avant B451)."""
    con = outils_vm.base.con
    types = con.execute("""SELECT n.type_formation, min(lu.de) FROM metier_lu lu JOIN noeud n ON n.noeud_id = lu.de
                           WHERE n.type_noeud = 'diplome_national' GROUP BY 1 ORDER BY 1""").fetchall()
    assert len(types) >= 16

    def rouges() -> list:
        out = []
        for typ, dn in types:
            lib = con.execute("SELECT libelle FROM noeud WHERE noeud_id = ?", (dn,)).fetchone()[0]
            (fiche,) = con.execute("SELECT de FROM lien_lu WHERE vers = ? AND nature = 'releve_de' ORDER BY de LIMIT 1",
                                   (dn,)).fetchone() or (None,)
            mention = f"{typ} {lib}" if typ in ("licence", "master") else lib
            for kw in ({"id": fiche}, {"mention": mention}):
                r = outils_vm.executer("metiers", kw) if all(kw.values()) else None
                if r is None or r.erreur or not (r.meta or {}).get("nb"):
                    out.append((typ, kw))
        return out

    assert rouges() == []
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "libelle_exact_ignore")
    assert {t for t, _ in rouges()} == {"dejeps", "deust", "dn_made", "dna", "efts", "titre_pro"}


@SANS_LP
def test_liste_d_un_diplome_dit_vrai_sur_les_salaires(outils_vm, monkeypatch):
    """Relecture du 17/11 (C6) : « pas de chiffre officiel de salaire pour ces métiers » était faux sur le BTS SIO."""
    r = outils_vm.executer("metiers", {"mention": "BTS services informatiques aux organisations"})
    assert "l'Onisep en donne un pour" in r.texte and "pas de chiffre officiel de salaire" not in r.texte
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "vm_sans_textes")
    assert "pas de chiffre officiel de salaire" in outils_vm.executer(
        "metiers", {"mention": "BTS services informatiques aux organisations"}).texte


@SANS_LP
def test_licence_pro_par_le_debut_de_sa_mention(outils_vm, monkeypatch):
    """Contre-passe de la relecture du 17/11 : « licence pro aménagement paysager » désigne la seule licence pro dont la
    mention commence par ces mots (« ... conception gestion entretien »). Mots entiers, un seul diplôme, sinon refus."""
    r = outils_vm.executer("metiers", {"mention": "licence pro aménagement paysager"})
    assert not r.erreur and r.meta["nb"] > 0, r.texte
    con = outils_vm.base.con
    # Un début porté par plusieurs licences pro n'est jamais tranché (mesuré : « métiers de l'industrie » en porte plusieurs).
    n = con.execute("SELECT count(*) FROM noeud WHERE noeud_id LIKE 'dn:lp:METIERS DE L INDUSTRIE %'").fetchone()[0]
    assert n > 1 and outils_vm.executer("metiers", {"mention": "licence pro métiers de l'industrie"}).erreur
    # Un mot coupé n'est pas un début de mention (« aménagement pays » n'est pas « aménagement paysager »).
    assert outils_vm.executer("metiers", {"mention": "licence pro aménagement pays"}).erreur
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "lp_prefixe_ignore")
    assert outils_vm.executer("metiers", {"mention": "licence pro aménagement paysager"}).erreur
