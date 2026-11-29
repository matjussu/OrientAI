"""B589, part réservée sous une liste tronquée (ordre 2026-11-24-1805, option A) : docs/couverture/fiches_recherche/.

Sous `chercher_formations` tronquée, les fiches d'école de la recherche que la liste ne montre pas viennent à part, avec
leur valeur et leur prix, rangées par les mots du message de l'élève ; la liste principale est inchangée, vérifié par
préfixe ; D4 (Matteo 15706) exige seulement de ne jamais mêler les écoles aux licences ou aux masters.
Sur la base servie (`V3B_BASE_TRAVAIL`, sautés sans elle, comme `test_ecoles_moteur.py`). Chaque levier doit faire
rougir le test qui le garde (règle 9). Arguments réels du banc du 24/11 (results/multiversion/2026-11-24_fiches_justes)."""
import json
import os
from pathlib import Path

import pytest

BASE = os.environ.get("V3B_BASE_TRAVAIL")
avec_base = pytest.mark.skipif(not BASE or not Path(BASE).is_file(), reason="V3B_BASE_TRAVAIL absente (aucune construction)")

Q08_ELEVE = "Une école de design avec un diplôme reconnu par l'État, ça existe ?"
Q08_RECHERCHE = {"domaines": ["arts"], "limite": 10, "types": ["dn_made", "dna", "ecole_art", "titre_pro"]}
# B722 (29/11) : la liste est rangée par places ; à la limite 10 du banc, Strate (psup:26224) entre dans la liste
# principale et quitte la part réservée (21 écoles à part au lieu de 31 ; sonde du 29/11 sur la base servie
# 6c6761484548). Les garanties du rangement par le message se jouent donc à une limite où la liste la cache encore ET
# où l'ordre des ids ne la montre pas dans la part : sonde du 29/11, Strate montrée par le message aux limites 1 à 5,
# par l'ordre des ids aux limites 4 et 5 seulement (elle y est 5e des écoles cachées) ; limite 3.
Q08_CACHEE = {**Q08_RECHERCHE, "limite": 3}


@pytest.fixture(scope="module")
def outils():
    from src.eval.couverture.acces import outils_servis
    return outils_servis(BASE)


@pytest.fixture(autouse=True)
def sans_levier(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)


def jouer(o, nom, args, message=None):
    from src.v2.pipeline import EtatConversation
    e = EtatConversation()
    if message is not None:
        e.messages_eleve.append(message)
    return o.executer(nom, json.dumps(args, ensure_ascii=False), e)


def montres(r):
    from src.v2 import ecoles as ec
    bloc = r.texte.split(ec.TETE_FICHES_LISTE, 1)[1]
    return [i for i in r.meta["ecoles_liste"] if f"[{i}]" in bloc]


@avec_base
def test_temoin_par_le_comportement(outils):
    """Témoin rejouable sur main (règle 13, i) : aucun symbole neuf, seulement ce que lit le modèle. Sur main 0e86132e,
    il rougit par une AssertionError (Camondo, psup:26163, n'est pas dans les 10 listés)."""
    assert "[psup:26163]" in jouer(outils, "chercher_formations", Q08_RECHERCHE).texte


@avec_base
def test_liste_tronquee_montre_les_ecoles_a_part(outils, monkeypatch):
    from src.v2 import ecoles as ec
    r = jouer(outils, "chercher_formations", Q08_RECHERCHE, Q08_ELEVE)
    # B722 : 21 (31 avant) ; Camondo (psup:26163) à part, Strate dans la liste (test_b722_strate_dans_la_liste).
    assert f"{ec.TETE_FICHES_LISTE} : 21" in r.texte and "psup:26163" in r.meta["ecoles_liste"]
    bloc = r.texte.split(ec.TETE_FICHES_LISTE, 1)[1]
    assert bloc.count("| diplôme ") == ec.MAX_FICHES_RECHERCHE and "... et 16 autre(s)." in bloc
    assert set(montres(r)) <= set(r.ids)       # rendues, donc lues d'office si le brouillon les cite (M5)
    # La liste principale est inchangée : le texte d'avant le bloc est celui du levier qui l'éteint
    # (D4 exige seulement de ne jamais mêler les écoles aux licences ou aux masters).
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "ecoles_liste_absentes")
    avant = jouer(outils, "chercher_formations", Q08_RECHERCHE, Q08_ELEVE)
    assert ec.TETE_FICHES_LISTE not in avant.texte
    assert r.texte.startswith(avant.texte.split("\nMême diplôme")[0].rstrip("\n"))


@avec_base
def test_part_reservee_rangee_par_le_message(outils):
    """Point 4 de la relecture de Jarvis : rangée par le message de l'élève, Strate (psup:26224) est montrée."""
    r = jouer(outils, "chercher_formations", Q08_CACHEE, Q08_ELEVE)
    assert "psup:26224" not in r.ids[:Q08_CACHEE["limite"]]          # la liste la cache : la preuve porte sur elle
    assert "psup:26224" in montres(r)


@avec_base
def test_levier_par_id_fait_rougir(outils, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "ecoles_liste_par_id")
    r = jouer(outils, "chercher_formations", Q08_CACHEE, Q08_ELEVE)
    assert "psup:26224" not in r.ids[:Q08_CACHEE["limite"]] and "psup:26224" not in montres(r)


@avec_base
def test_b722_strate_dans_la_liste(outils, monkeypatch):
    """B722 : à la limite du banc, Strate est dans la liste principale (rang 6 sur 430 au rejeu du 29/11) ; sous
    l'ordre d'avant, elle n'y était pas (rang 277) et seule la part réservée la montrait."""
    assert "psup:26224" in jouer(outils, "chercher_formations", Q08_RECHERCHE, Q08_ELEVE).ids[:Q08_RECHERCHE["limite"]]
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "ordre_par_id")
    assert "psup:26224" not in jouer(outils, "chercher_formations", Q08_RECHERCHE, Q08_ELEVE).ids[:Q08_RECHERCHE["limite"]]


@avec_base
@pytest.mark.parametrize("message", [None, "", "Et alors ?"])
def test_sans_mot_discriminant_l_ordre_des_ids(outils, message):
    """Comportement connu (réserve du relecteur, mesurée le 24/11) : sans message, ou sans terme discriminant, la part
    réservée est dans l'ordre des ids."""
    r = jouer(outils, "chercher_formations", Q08_RECHERCHE, message)
    assert montres(r) == sorted(r.meta["ecoles_liste"])[:5]


@avec_base
def test_liste_non_tronquee_aucun_bloc(outils):
    from src.v2 import ecoles as ec
    r = jouer(outils, "chercher_formations", {**Q08_RECHERCHE, "limite": 500}, Q08_ELEVE)
    assert ec.TETE_FICHES_LISTE not in r.texte


@avec_base
def test_chercher_connaissance_sans_bloc_d_ecole(outils):
    """Option A : le bloc sous chercher_connaissance est retiré (B723) ; la sortie ne porte aucune fiche d'école."""
    r = jouer(outils, "chercher_connaissance", {"question": Q08_ELEVE, "theme": "T5"}, Q08_ELEVE)
    assert "| diplôme " not in r.texte and not [i for i in r.ids if i in outils.ecole_val]


def test_valeur_courte_dans_les_mots_du_renvoi():
    from src.v2 import ecoles as ec

    class O:
        ecole_val = {"a": {"ecole_rncp_type": (None, "Diplôme visé")},
                     "b": {"ecole_rncp_type": (None, "Diplôme visé grade de licence")},
                     "c": {"ecole_rncp_type": (None, "Diplôme conférant le grade de Master")},
                     "d": {}}
    assert [ec.valeur_courte(O, i) for i in "abcd"] == ["visé par l'État sans grade", "au grade de licence",
                                                        "au grade de master", None]
