"""B589, option B par la jointure lexicale (ordre 2026-11-24-1805) : docs/couverture/fiches_recherche/CONCEPTION.md.

Deux blocs, sur la base servie (`V3B_BASE_TRAVAIL`, sautés sans elle, comme `test_ecoles_moteur.py`) :
- sous `chercher_connaissance` (T3, T5 ou sans thème), les fiches d'école et de concours qui contiennent au moins
  min(2, n) termes discriminants de la question ;
- sous `chercher_formations` tronquée, les fiches d'école de la recherche que la liste ne montre pas (arbitrage (c)).
Chaque règle a son levier, et chaque levier doit faire rougir le test qui la garde (règle 9).
Les questions sont les arguments réels du banc du 24/11 (results/multiversion/2026-11-24_fiches_justes*)."""
import json
import os
from pathlib import Path

import pytest

BASE = os.environ.get("V3B_BASE_TRAVAIL")
avec_base = pytest.mark.skipif(not BASE or not Path(BASE).is_file(), reason="V3B_BASE_TRAVAIL absente (aucune construction)")

Q08_MODELE = ("Un diplôme d'école de design peut-il être reconnu par l'État ? Quels diplômes de design sont des diplômes "
              "nationaux (DN MADE, DNA) et que valent les titres certifiés des écoles privées ?")
Q08_ELEVE = "Une école de design avec un diplôme reconnu par l'État, ça existe ?"
Q08_RECHERCHE = {"domaines": ["arts"], "limite": 10, "types": ["dn_made", "dna", "ecole_art", "titre_pro"]}
HORS_SUJET = [("Quelle est la différence entre un BTS et un BUT ?", "T5"),
              ("Peut-on faire une année de césure en licence ?", None),
              ("Qui peut candidater sur MonMaster, quels diplômes sont acceptés", None),
              ("Quelles sont les règles d'accès en PASS et en LAS ?", "T3"),
              ("Droits d'inscription à l'université pour une licence, montant annuel", None)]


@pytest.fixture(scope="module")
def outils():
    from src.eval.couverture.acces import outils_servis
    return outils_servis(BASE)


def jouer(o, nom, args):
    from src.v2.pipeline import EtatConversation
    return o.executer(nom, json.dumps(args, ensure_ascii=False), EtatConversation())


def connaissance(o, question, theme="T5"):
    args = {"question": question} | ({"theme": theme} if theme else {})
    return jouer(o, "chercher_connaissance", args)


@pytest.fixture(autouse=True)
def sans_levier(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)


@avec_base
def test_temoin_par_le_comportement(outils):
    """Témoin rejouable sur main (règle 13, i) : aucun symbole neuf, seulement ce que lit le modèle. Sur main 0e86132e,
    il rougit par une AssertionError (rejeu du 24/11, MESURES.md), là où les autres tests rougissent par un symbole absent,
    ce qui ne prouve rien du comportement."""
    assert "[psup:26291]" in connaissance(outils, Q08_ELEVE).texte                       # Nantes Atlantique, grade master
    assert "[psup:26163]" in jouer(outils, "chercher_formations", Q08_RECHERCHE).texte  # Camondo, hors des 10 listées


# ── bloc sous chercher_connaissance ────────────────────────────────────────────────────────────
@avec_base
@pytest.mark.parametrize("question", [Q08_MODELE, Q08_ELEVE])
def test_q08_nomme_des_ecoles_de_design_avec_leur_valeur(outils, question):
    from src.v2 import ecoles as ec
    r = connaissance(outils, question)
    ids = r.meta.get("fiches_question") or []
    assert ec.MARQUE_FICHES_QUESTION in r.texte and {"univ:e3bd9db5c24", "psup:26291"} <= set(ids)
    bloc = r.texte.split(ec.MARQUE_FICHES_QUESTION, 1)[1]
    assert bloc.count("| diplôme ") == len(ids) and "design" in bloc.lower()
    assert set(ids) <= set(r.ids)       # rendues, donc lues d'office si le brouillon les cite (M5)


@avec_base
def test_bachelor_ne_rend_pas_un_master_par_le_nom_de_l_ecole(outils):
    """Bloquant 1 de la relecture de Jarvis (24/11) : 3 masters de HEC gardés par « études », un mot du nom de l'école."""
    q = "Bachelor d'école de commerce : valeur du diplôme, reconnaissance nationale, poursuites d'études possibles"
    ids = connaissance(outils, q).meta.get("fiches_question") or []
    assert ids and not [i for i in ids if "Hautes Études" in outils.par_id[i]["etablissement"]]


@avec_base
def test_nom_de_l_ecole_ne_compte_pas(outils):
    """Point 3 de la relecture : RUBIKA sortait sur « privé », tiré du nom de son établissement (« … technique privé RUBIKA »)."""
    ids = connaissance(outils, Q08_MODELE).meta.get("fiches_question") or []
    assert not [i for i in ids if "RUBIKA" in outils.par_id[i]["etablissement"]]


@avec_base
def test_levier_par_etablissement_fait_rougir(outils, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "fiches_recherche_par_etablissement")
    q = "Bachelor d'école de commerce : valeur du diplôme, reconnaissance nationale, poursuites d'études possibles"
    ids = connaissance(outils, q).meta.get("fiches_question") or []
    assert [i for i in ids if "Hautes Études" in outils.par_id[i]["etablissement"]]


@avec_base
def test_en_tete_donne_le_total_et_dit_la_recherche_par_mots(outils):
    from src.v2 import ecoles as ec
    r = connaissance(outils, Q08_MODELE)
    n, k = r.meta["fiches_question_total"], len(r.meta["fiches_question"])
    assert ec.tete_fiches_question(n, k) in r.texte and "pas la liste complète" in r.texte and k <= ec.MAX_FICHES_RECHERCHE


@avec_base
def test_homonymes_une_seule_ligne(outils):
    """psup:47377, 47378, 47379 : trois fiches « Designer Industriel » de RUBIKA (même intitulé, même établissement)."""
    ids = connaissance(outils, "Une école de designer industriel, ça existe ?").meta["fiches_question"]
    assert len({"psup:47377", "psup:47378", "psup:47379"} & set(ids)) == 1


@avec_base
@pytest.mark.parametrize("question,theme", HORS_SUJET)
def test_question_de_procedure_aucun_bloc(outils, question, theme):
    from src.v2 import ecoles as ec
    assert ec.MARQUE_FICHES_QUESTION not in connaissance(outils, question, theme).texte


@avec_base
def test_levier_un_terme_fait_rougir(outils, monkeypatch):
    """La règle des deux termes est ce qui garde les questions de procédure (sonde du 24/11 : MonMaster, 122 fiches)."""
    from src.v2 import ecoles as ec
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "fiches_recherche_un_terme")
    assert ec.MARQUE_FICHES_QUESTION in connaissance(outils, *HORS_SUJET[2]).texte


@avec_base
def test_levier_sans_seuil_fait_rougir(outils, monkeypatch):
    """« école » et « commerce » sont dans plus de la moitié des fiches : sans la règle de fréquence, ils suffisent."""
    from src.v2 import ecoles as ec
    q = "Peut-on entrer dans une école de commerce après un BTS ?"
    assert ec.MARQUE_FICHES_QUESTION not in connaissance(outils, q, "T3").texte
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "fiches_recherche_sans_seuil")
    assert ec.MARQUE_FICHES_QUESTION in connaissance(outils, q, "T3").texte


@avec_base
def test_levier_absentes_fait_rougir(outils, monkeypatch):
    from src.v2 import ecoles as ec
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "fiches_recherche_absentes")
    assert ec.MARQUE_FICHES_QUESTION not in connaissance(outils, Q08_ELEVE).texte


@avec_base
@pytest.mark.parametrize("theme", ["T1", "T2", "T4", "T7"])
def test_autres_themes_aucun_bloc(outils, theme):
    from src.v2 import ecoles as ec
    assert ec.MARQUE_FICHES_QUESTION not in connaissance(outils, Q08_ELEVE, theme).texte


@avec_base
def test_concours_joint_par_son_nom_pas_repete(outils):
    r = connaissance(outils, "Le concours Passerelle et le design, quelles écoles ?")
    assert r.ids.count("concours:passerelle") <= 1


# ── part réservée sous chercher_formations (arbitrage (c)) ─────────────────────────────────────
@avec_base
def test_liste_tronquee_montre_les_ecoles_a_part(outils, monkeypatch):
    from src.v2 import ecoles as ec
    r = jouer(outils, "chercher_formations", Q08_RECHERCHE)
    assert f"{ec.TETE_FICHES_LISTE} : 31" in r.texte and "psup:26224" in r.meta["ecoles_liste"]   # Strate, base servie
    bloc = r.texte.split(ec.TETE_FICHES_LISTE, 1)[1]
    assert bloc.count("| diplôme ") == ec.MAX_FICHES_RECHERCHE and "... et 26 autre(s)." in bloc
    # La liste nationale n'est pas changée (D4) : le texte d'avant le bloc est celui du levier qui l'éteint.
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "ecoles_liste_absentes")
    avant = jouer(outils, "chercher_formations", Q08_RECHERCHE)
    assert ec.TETE_FICHES_LISTE not in avant.texte
    assert r.texte.startswith(avant.texte.split("\nMême diplôme")[0].rstrip("\n"))


def jouer_avec_message(o, nom, args, message):
    from src.v2.pipeline import EtatConversation
    e = EtatConversation()
    e.messages_eleve.append(message)
    return o.executer(nom, json.dumps(args, ensure_ascii=False), e)


@avec_base
def test_part_reservee_rangee_par_le_message(outils):
    """Point 4 de la relecture : rangée par le message de l'élève, Strate (psup:26224) est montrée."""
    r = jouer_avec_message(outils, "chercher_formations", Q08_RECHERCHE, Q08_ELEVE)
    montres = [i for i in r.meta["ecoles_liste"] if f"[{i}]" in r.texte]
    assert "psup:26224" in montres


@avec_base
def test_levier_par_id_fait_rougir(outils, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "ecoles_liste_par_id")
    r = jouer_avec_message(outils, "chercher_formations", Q08_RECHERCHE, Q08_ELEVE)
    assert "[psup:26224]" not in r.texte


@avec_base
def test_liste_non_tronquee_aucun_bloc(outils):
    from src.v2 import ecoles as ec
    r = jouer(outils, "chercher_formations", {**Q08_RECHERCHE, "limite": 500})
    assert ec.TETE_FICHES_LISTE not in r.texte


def test_valeur_courte_dans_les_mots_du_renvoi():
    from src.v2 import ecoles as ec

    class O:
        ecole_val = {"a": {"ecole_rncp_type": (None, "Diplôme visé")},
                     "b": {"ecole_rncp_type": (None, "Diplôme visé grade de licence")},
                     "c": {"ecole_rncp_type": (None, "Diplôme conférant le grade de Master")},
                     "d": {}}
    assert [ec.valeur_courte(O, i) for i in "abcd"] == ["visé par l'État sans grade", "au grade de licence",
                                                        "au grade de master", None]
