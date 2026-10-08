"""B23, correctif 1 (go de Matteo 11860, critère `docs/couverture/b23/CRITERE-correctif1-b23.md`) : une recherche
`trouver_formation` tronquée ne dit plus son nombre de candidats, ni dans la sortie de l'outil (F2, F3) ni dans la
raison de réécriture (F6). Une recherche non tronquée garde son compte (F1). Levier : `compte_candidats_rendu`."""
import re

from src.v2 import verificateur as vf
from tests.test_v2_lotC import base_requise, outils  # noqa: F401 - fixture partagée

SIO = {"texte": "BTS SIO", "types": ["bts"]}            # cas d'origine : 985 candidats, 416 au meilleur score
LILLE = {"texte": "PASS Lille"}   # 375 candidats, groupe ex æquo de 13 rendu en entier (F3), mesuré le 08/10


def _tete(r) -> str:
    return r.texte.split("\n", 1)[0]


@base_requise
def test_f2_tronquee_sans_nombre_de_candidats(outils):  # noqa: F811
    r = outils.executer("trouver_formation", SIO)
    assert r.meta["tronque"] and r.meta["nb_candidats"] > r.meta["groupe_meilleur_score"] > 10
    assert _tete(r) == "les 10 candidats les plus proches, d'autres ne sont pas montrés (à lire avec lire_fiche) :"
    assert str(r.meta["nb_candidats"]) not in r.texte


@base_requise
def test_f3_groupe_ex_aequo_dit_sans_nombre_de_candidats(outils):  # noqa: F811
    r = outils.executer("trouver_formation", LILLE)
    g = r.meta["groupe_meilleur_score"]
    assert r.meta["tronque"] and 10 < g == r.meta["montres"] < r.meta["nb_candidats"]  # F3 bien exercé
    assert _tete(r) == (f"les {g} candidats les plus proches, tous à égalité au meilleur score, d'autres ne sont pas "
                        "montrés (à lire avec lire_fiche) :")
    assert not re.match(rf"{r.meta['nb_candidats']}\b", _tete(r))


@base_requise
def test_f1_non_tronquee_garde_son_compte(outils):  # noqa: F811
    r = outils.executer("trouver_formation", {"texte": "BUT informatique", "commune": "La Rochelle", "types": ["but"]})
    assert not r.meta["tronque"]
    assert _tete(r) == f"{len(r.ids)} candidat(s) (à lire avec lire_fiche) :"


@base_requise
def test_f1_non_tronquee_avec_groupe_ex_aequo_inchangee(outils):  # noqa: F811
    # Seconde forme non tronquée, oubliée par le critère et relevée par effet_correctif1.py (08/10) : 13 candidats tous
    # à égalité, rendus en entier.
    r = outils.executer("trouver_formation", {"texte": "ISFA actuariat"})
    assert not r.meta["tronque"] and r.meta["groupe_meilleur_score"] == len(r.ids) > 10
    assert _tete(r) == f"{len(r.ids)} candidat(s), dont les {len(r.ids)} à égalité au meilleur score (à lire avec lire_fiche) :"


@base_requise
def test_f6_raison_sans_nombre(outils):  # noqa: F811
    r = outils.executer("trouver_formation", SIO)
    raison = vf.motif_incomplet([{"nom": "trouver_formation", "execute": True, "meta": r.meta}])
    assert raison == "trouver_formation a montré 10 candidats, d'autres ne sont pas montrés"


@base_requise
def test_levier_rebranche_l_ancien_compte(outils, monkeypatch):  # noqa: F811
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "compte_candidats_rendu")
    r = outils.executer("trouver_formation", SIO)
    assert _tete(r).startswith(f"{r.meta['nb_candidats']} candidat(s), les 10 plus proches")
    assert vf.motif_incomplet([{"nom": "trouver_formation", "execute": True, "meta": r.meta}]).endswith(
        f"sur {r.meta['nb_candidats']}")
