"""Relecture de l'affichage de la prod, PR moteur (ordre 2026-11-17-2011, étape 4).

Un bloc par mécanisme de docs/catalogue/revue/RAPPORT-relecture-prod.md : le défaut mesuré sur la base servie
(0cf2d76283bc), la correction, et le levier ORIENTIA_SABOTAGE_V2 qui rend le comportement d'avant et fait rougir le
témoin. Les ids viennent des fiches de mesure (relecture-prod/M<n>.md). Ignoré sans la base du train 1.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
BASE = RACINE / "data/processed/base_etape_c.sqlite"


def _base_train1() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT 1 FROM lien WHERE nature = 'poursuite_onisep' LIMIT 1").fetchone() is not None


pytestmark = pytest.mark.skipif(not _base_train1(), reason="base du train 1 (poursuites Onisep) absente")


@pytest.fixture(scope="module")
def o():
    """Les outils comme la prod v2w les ouvre (docs/catalogue/revue/relecture_prod.py, même appel)."""
    from src.v2.outils import Outils
    o = Outils(conversation=True, fil=True, l4=True)
    o.activer_metiers(v06=True)
    o.activer_lot_v2()
    o.activer_licence_pro()
    o.activer_perimetre()
    return o


@pytest.fixture
def sabote(monkeypatch):
    def poser(levier: str | None):
        if levier:
            monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", levier)
        else:
            monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    poser(None)
    return poser


# ── M11 : suites ──────────────────────────────────────────────────────────────────────────────────────────────────────
PHRASE_FIGEE = "seules les licences rangées en maths"


def _temoin_m11(o) -> bool:
    """Le BTS CIEL en apprentissage (psup_app:41401) : lire_fiche lui donne 11 poursuites Onisep, suites disait « aucune
    suite connue »."""
    r = o.executer("suites", {"id": "psup_app:41401"})
    return ("citées par l'Onisep" in r.texte and "aucune suite connue" not in r.texte
            and r.meta.get("poursuites_onisep") and r.meta["nb"] == len(r.meta["poursuites_onisep"]))


def test_m11_suites_rend_les_poursuites_onisep(o, sabote):
    assert _temoin_m11(o)
    r = o.executer("suites", {"id": "psup:10011"})     # BUT GIM : poursuites par parcours
    assert "master mention électronique, énergie électrique, automatique" in r.texte
    assert "aucune n'est une garantie d'admission" in r.texte and "Sources : S1 Onisep" in r.texte


def test_m11_levier_rend_la_phrase_figee_et_rougit(o, sabote):
    sabote("suites_sans_onisep")
    assert not _temoin_m11(o)
    assert PHRASE_FIGEE in o.executer("suites", {"id": "psup_app:41401"}).texte


def test_m11_sans_poursuite_dit_ce_que_l_outil_couvre(o, sabote):
    master = o.executer("suites", {"id": "mm:0900816N1CXR"}).texte
    deust = o.executer("suites", {"id": "psup:39833"}).texte
    for t in (master, deust):
        assert PHRASE_FIGEE not in t and "aucune suite connue dans ma base" in t
        assert "l'Onisep ne cite aucune poursuite" in t
    assert "C'est un master" in master
    nb = len({r[0] for r in o.base.con.execute(
        "SELECT DISTINCT de FROM lien_lu WHERE nature = 'compatible_reglementaire'")})
    assert f"relie {nb} mentions nationales de licence" in deust


def test_m11_b326_garde_sa_raison(o, sabote):
    r = o.executer("suites", {"id": "psup:25819"})
    assert r.meta.get("raison") == "sans_mention_nationale" and PHRASE_FIGEE not in r.texte


def test_m11_phrase_d_etape(o, sabote):
    # B810 : la fin d'étape vient de la table de src/v2/phrases.py ; le cas Onisep reste lu dans le résultat.
    from src.v2 import phrases as ph
    r = o.executer("suites", {"id": "psup_app:41401"})
    e = ph.etape("suites", {"id": "psup_app:41401"}, r, ph.Affichage())
    assert ph.cas_suites(r.meta) == "diplome" and e.fin.endswith("d'études possibles")


def test_m11_acces_un_bts_trouve_par_ses_mots_a_ses_poursuites(o, sabote):
    """Test d'accès : l'élève nomme son BTS, la fiche trouvée a des suites."""
    import re
    r = o.executer("trouver_formation", {"texte": "BTS CIEL option électronique et réseaux en apprentissage"})
    ids = re.findall(r"\[((?:psup|psup_app):\d+)\]", r.texte)
    assert ids
    assert "citées par l'Onisep" in o.executer("suites", {"id": ids[0]}).texte


def _meef(o) -> str:
    return next(l for l in o.executer("suites", {"mention": "Histoire"}).texte.splitlines()
                if "pratique et ingénierie de la formation" in l)


def test_m11_g805_mention_au_pluriel_pres(o, sabote):
    """L'annexe écrit « pratique et ingénierie », la base « PRATIQUES ET INGENIERIE » (56 masters)."""
    assert "56 masters de cette mention" in _meef(o)
    sabote("mention_master_exacte")
    assert "aucun master de cette mention" in _meef(o)


def test_m11_catalogue_v2w_seul_change():
    from src.v2.outils import catalogue
    kw = dict(connaissance=True, conversation=True, fil=True, metiers=True, metiers_v06=True, lot_v2=True, eco=True,
              compact=True, l4=True, memoire=True)
    desc = {f["function"]["name"]: f["function"]["description"] for f in catalogue(**kw, licence_pro=True)}
    assert "l'Onisep cite" in desc["suites"]
    avant = {f["function"]["name"]: f["function"]["description"] for f in catalogue(**kw)}
    assert "l'Onisep" not in avant["suites"]


# ── M7 : comparer ─────────────────────────────────────────────────────────────────────────────────────────────────────
def _ligne(texte: str, debut: str) -> str:
    return next(l for l in texte.splitlines() if l.startswith(debut))


def _temoin_m7(o) -> bool:
    """Un coût non disponible (psup:14770, éklore-ed Pau) et un apprentissage gratuit (psup_app:23708) face à SKEMA Lille à
    11 000 euros par an (psup:31191) : « sans objet » se lisait « pas de frais ». Fiches hors de la couche 1 V3b (fusion
    du 19/11) : ESDES (psup:31184) et EMLV (psup:50683), témoins d'origine, sont devenues des fiches d'école dont le prix
    remplace le coût Onisep (R1, Jarvis 18/11), et le témoin rendait faux sans levier. Train « vérité » (B510, base
    06178b961537) : le « 11 000 euros par an » de SKEMA ne vaut que pour la 1re et la 2e année et n'est plus un coût
    annuel ; il est remplacé par psup:12503 (« 13860 euros en 2026 (4620 euros par an) », hors couche 1). Rejoué le 30/11 :
    vrai sans levier, faux sous `comparer_cout_sans_objet`."""
    t = o.executer("comparer", {"ids": ["psup:14770", "psup:12503", "psup_app:23708"]}).texte
    an = _ligne(t, "- Frais de scolarité par an")
    return ("[psup:14770] non disponible (aucune formation Onisep" in an and "gratuite pour l'apprenti" in an
            and "sans objet" not in an)


def test_m7_comparer_rend_l_etat_du_cout(o, sabote):
    assert _temoin_m7(o)
    t = o.executer("comparer", {"ids": ["psup:23234", "psup:50683"]}).texte    # IFSI : fourchette, pas de coût du cycle
    # Base de contrôle de la PR B (18/11, 614aab176ff7) : M5, un coût sans période n'est plus dit « du cycle » ; la fourchette reste citée, sur sa ligne.
    assert "de 1400 euros jusqu'à 4200 euros" in _ligne(t, "- Frais de scolarité selon l'Onisep, période non précisée")


def test_m7_levier_rend_sans_objet_et_rougit(o, sabote):
    sabote("comparer_cout_sans_objet")
    assert not _temoin_m7(o)


def test_m7_fiche_sans_chiffre_comparable_le_dit(o, sabote):
    t = o.executer("comparer", {"ids": ["univ:df136697919", "psup:50683"]}).texte
    assert "[univ:df136697919] ne porte aucun des chiffres comparés ici ; sa fiche porte : Candidature" in t
    assert "[univ:df136697919] coût non renseigné pour cette formation" in t
    assert "[psup:50683] ne porte aucun" not in t
    sabote("comparer_cout_sans_objet")
    assert "ne porte aucun des chiffres" not in o.executer("comparer", {"ids": ["univ:df136697919", "psup:50683"]}).texte


# ── R3 (contre-relecture de la PR A, 18/11) : la LAS et la réforme 2027 partout ──────────────────────────────────────
def _temoin_r3(o) -> bool:
    """trouver_formation (R1, `_nom_liste`) et suites (G3-02) disent la LAS ; le type « licence » dit qu'il comprend les
    LAS (G2-04, Amiens) ; une liste ou une comparaison de PASS dit la réforme 2027 (G3-09, les 13 PASS de Paris)."""
    trouver = o.executer("trouver_formation", {"texte": "Licence Portail Chimie Le Mans"}).texte
    suites = o.executer("suites", {"id": "psup:27512"}).texte
    amiens = o.executer("chercher_formations", {"types": ["licence"], "communes": ["80021"]}).texte
    paris = o.executer("chercher_formations", {"types": ["pass"], "communes": ["75056"]}).texte
    comp = o.executer("comparer", {"ids": ["psup:28097", "psup:28451"]}).texte
    return ("[psup:26996] Licence - Portail Physique, chimie - Parcours physique-chimie ou physique franco-allemand "
            "(LAS : licence avec option accès santé)" in trouver
            and "[psup:27512] Licence - Portail Chimie (LAS : licence avec option accès santé)." in suites
            and "Le type « licence » comprend aussi les LAS" in amiens
            and "rentrée 2027" in paris and "rentrée 2027" in comp)


def test_r3_la_las_et_la_reforme_sont_dites_partout(o, sabote):
    assert _temoin_r3(o)


def test_r3_borne_de_fourchette_marque_la_las(o):
    las = next(f["id"] for f in o.index if f["type"] == "las" and "las" not in f["intitule_norm"].split())
    assert o._marque_borne(las) == " (LAS)" and o._marque_borne("psup:10202") == ""


def test_r3_levier_rend_la_correction_a_mi_chemin_et_rougit(o, sabote):
    sabote("las_a_mi_chemin")
    assert not _temoin_r3(o)


# ── R4 : comparer ne se tait plus sur le coût ni sur les candidats ───────────────────────────────────────────────────
def _temoin_r4(o) -> bool:
    """Aucune fiche à montant comparable : la gratuité de l'apprenti (efts psup_app:24981, G4 N1) et la fourchette d'un IEP
    (psup:31214, G5 N4) disparaissaient. Candidats « sans objet » d'une fiche en apprentissage qui en porte 522
    (psup_app:36546, G2-09). Montant sous condition cité sans sa condition (psup:25011, G4-03). « Sources : » vide (G8)."""
    efts = o.executer("comparer", {"ids": ["psup_app:24981", "psup:25090"]}).texte
    iep = o.executer("comparer", {"ids": ["psup:31214", "psup:34465"]}).texte
    deust = o.executer("comparer", {"ids": ["psup_app:36546", "psup:31233"]}).texte
    es = o.executer("comparer", {"ids": ["psup_app:33945", "psup:25011"]}).texte
    univ = o.executer("comparer", {"ids": ["univ:df136697919", "univ:daf5e11ee76"]}).texte
    return ("- Coût : [psup_app:24981] la fiche publie : gratuit pour l'apprenti oui" in efts
            and "[psup:31214] la fiche publie : frais de scolarité de 0 à 14900 euros selon l'Onisep" in iep
            and "[psup_app:36546] pas publié sous cette forme ; sa fiche publie : candidats (vœux) 522 candidats" in deust
            # M5 (PR B) : le montant sous condition n'est plus un chiffre du champ coût, il est cité avec sa condition.
            and "[psup:25011] la fiche publie : montant soumis à une condition, voir le texte de la source oui (S6) ; "
                "texte de la source : « 20747 euros en 2026 (pris en charge" in es
            and not univ.rstrip().endswith("Sources :"))


def test_r4_comparer_dit_le_cout_et_les_candidats(o, sabote):
    assert _temoin_r4(o)


def test_r4_levier_rend_comparer_d_avant_et_rougit(o, sabote):
    sabote("comparer_a_mi_chemin")
    assert not _temoin_r4(o)


# ── M1 et M3 : « Existe en alternance » ───────────────────────────────────────────────────────────────────────────────
def _alternance(o, fid: str) -> str:
    t = o.executer("lire_fiche", {"id": fid, "detail": True}).texte
    return "\n".join(l for l in t.splitlines() if l.startswith(("- Existe en alternance", "- Existe en apprentissage")))


def _temoin_m1_m3(o) -> bool:
    """psup:31184 (« non » nu, 17 357 fiches) ; psup:9555, le témoin B467 : « oui » tenu de la seule commune, l'INFN
    n'a aucun apprentissage ; mm:0900820SV72L : sa jumelle mm:0900820SRD2N est en alternance."""
    non, b467, mm = _alternance(o, "psup:31184"), _alternance(o, "psup:9555"), _alternance(o, "mm:0900820SV72L")
    return (": non" not in non and "aucune entrée en apprentissage n'est rattachée à cette formation" in non
            and ": oui" not in b467 and "d'autres établissements de la commune" in b467
            and "(autre établissement de la commune) : H3 Campus Paris" in b467
            and "[mm:0900820SRD2N]" in mm)


def test_m1_m3_le_critere_est_dit(o, sabote):
    assert _temoin_m1_m3(o)
    mixte = _alternance(o, "psup:11750")
    assert "oui, le même diplôme existe en apprentissage dans cet établissement, et dans d'autres" in mixte
    assert "(même établissement) : Lycée professionnel Augustin Arron" in mixte
    assert "oui, MonMaster marque cette entrée" in _alternance(o, "mm:0900820SRD2N")


def test_m1_m3_levier_rend_oui_non_nus_et_rougit(o, sabote):
    sabote("alternance_critere_tu")
    assert not _temoin_m1_m3(o)
    assert "- Existe en alternance : non (" in _alternance(o, "psup:31184")


# ── R2 (contre-relecture de la PR A, 18/11) : la phrase d'alternance ne dit que ce que la donnée tient ────────────────
def _temoin_r2(o) -> bool:
    """psup:10032 (Poissy) : alternance = 0, alors que psup_app:10010 et psup_app:33977 sont le même BTS en apprentissage
    à Poissy (rattachement par commune perdu à la construction, PR B) ; « ni dans sa commune » était faux. psup:9555 :
    « pas dans cet établissement » redisait une absence comme un non. psup:52020, valeur non disponible : l'ancienne
    définition restait servie. « (liste dans le détail) » était écrit dans le détail même."""
    # Base de contrôle de la PR B : R2 a rendu à Poissy (psup:10032) son rattachement par commune ; le témoin d'une
    # alternance à 0 sans aucun lien devient psup:10028 (mesuré le 18/11 sur 614aab176ff7).
    poissy, infn, neuve = _alternance(o, "psup:10028"), _alternance(o, "psup:9555"), _alternance(o, "psup:52020")
    return ("ni dans sa commune" not in poissy and "pas la preuve qu'elle n'existe pas en alternance" in poissy
            and "pas dans cet établissement" not in infn and "ne prouve pas qu'il n'en propose pas" in infn
            and "(liste plus bas)" in infn and "liste dans le détail" not in infn + poissy + neuve
            and "non disponible" in neuve and "leur absence ne prouve pas" in neuve)


def test_r2_alternance_une_definition_et_rien_d_affirme_au_dela_de_la_donnee(o, sabote):
    assert _temoin_r2(o)


def test_r2_levier_rend_les_phrases_de_la_pr_a_et_rougit(o, sabote):
    sabote("alternance_phrase_pr_a")
    assert not _temoin_r2(o)
    assert "ni dans cet établissement ni dans sa commune" in _alternance(o, "psup:10028")


def test_r2_base_poissy_retrouve_ses_apprentissages(o):
    """R2 (PR B) : le département sur trois caractères du jeu apprentissage est résolu ; psup:10032 (Poissy) est rattaché
    aux BTS en apprentissage de sa commune (3 762 liens par commune de plus sur la base de contrôle du 18/11)."""
    assert "existe en apprentissage dans d'autres établissements de la commune" in _alternance(o, "psup:10032")


# ── M6b, M6e, M6g : ce que la ligne de liste et l'en-tête de comparer disent ─────────────────────────────────────────
def _temoin_m6(o) -> bool:
    """Le Mans : la LAS psup:26861 (15 places) portait le nom exact de la licence psup:8736 (220 places) ; psup:39312,
    bachelor d'UniLaSalle, s'affichait « Formation Bac + 3 ». Lot fiches justes (24/11, relecture R2) : le titre lisible
    du gabarit vide vaut aussi dans les listes (`intitule_lisible`), il dit le bachelor et sa durée sans la marque."""
    t = o.executer("comparer", {"ids": ["psup:26861", "psup:8736", "psup:39312"]}).texte
    return ("[psup:26861] Licence - Portail Droit - Parcours Droit Général (LAS : licence avec option accès santé) |" in t
            and "[psup:8736] Licence - Portail Droit - Parcours Droit Général | Le Mans" in t
            and "[psup:39312] Bachelor d'une école d'ingénieurs, entrée après le bac, diplôme de niveau bac + 3 |" in t)


def test_m6_la_ligne_dit_ce_qui_distingue(o, sabote):
    assert _temoin_m6(o)
    t = o.executer("chercher_formations", {"types": ["licence"], "communes": ["72181"],
                                           "intitule_contient": "Droit"}).texte
    assert "(LAS : licence avec option accès santé)" in t


# ── R1 (contre-relecture de la PR A, 18/11) : homonymes ──────────────────────────────────────────────────────────────
def _temoin_r1(o) -> bool:
    """Faux homonymes de la PR A : deux DN MADE de Caen de spécialités différentes (G6 N1) et les options A et B du BTS
    d'Andrézieux (G1 N-1), marqués parce que la clé était coupée au premier « : » de l'intitulé. Vrais homonymes de
    Lannion (G1-08) : la marque dit que rien ne les distingue, au lieu de renvoyer à lire_fiche.
    B733 (29/11) : Lannion n'est plus homonyme, le catalogue nomme ses deux CUPGE (« Cybersécurité », « Physique et
    Photonique ») ; le vrai homonyme témoin est la double licence Histoire de Sciences Po, que le catalogue ne sépare
    pas (ref/b733-mesure-2026-11-29/exemples.txt)."""
    caen = o.executer("comparer", {"ids": ["psup:24295", "psup:24296"]}).texte
    andrezieux = o.executer("comparer", {"ids": ["psup:20200", "psup:5370", "psup_app:40989"]}).texte
    vrais = o.executer("comparer", {"ids": ["psup:32552", "psup:32553"]}).texte
    return ("homonyme" not in caen and "homonyme" not in andrezieux
            and vrais.count("(homonyme : même nom, établissement et commune que 1 autre fiche ; rien ici ne les "
                            "distingue") == 2 and "à distinguer par lire_fiche" not in vrais)


def test_r1_seuls_les_vrais_homonymes_sont_marques(o, sabote):
    assert _temoin_r1(o)


def test_r1_marque_hors_de_la_liste_affichee_et_dans_trouver_formation(o, sabote):
    """PSB à Paris (G5 N1) : psup:39302, même nom, même école, même ville, n'était pas dans les 20 premières ; et
    trouver_formation ne marquait rien (ICAM Nantes, G5 ; Lyon 2, G2 N-02). B733 (29/11) : PSB (« French Track »,
    « English Track ») et les licences de droit de Lyon 2 sont désormais nommées par le catalogue ; les témoins sont des
    groupes qu'il ne sépare pas, Sciences Po (32553 hors de la liste) et le BUT Carrières sociales de l'IUT de Paris."""
    assert "(homonyme :" in o.executer("comparer", {"ids": ["psup:32552", "psup:24295"]}).texte.split("\n")[1]
    t = o.executer("trouver_formation", {"texte": "BUT Carrières sociales assistance sociale Paris"}).texte
    assert ("[psup:29073] BUT - Carrières sociales Parcours assistance sociale (homonyme : même nom, établissement et "
            "commune que 1 autre fiche") in t


def test_r1_levier_rend_la_marque_d_avant_et_rougit(o, sabote):
    sabote("homonyme_par_liste")
    assert not _temoin_r1(o)
    assert "(homonyme :" not in o.executer("trouver_formation",
                                           {"texte": "BUT Carrières sociales assistance sociale Paris"}).texte


def test_m6_levier_rend_la_ligne_nue_et_rougit(o, sabote):
    sabote("ligne_sans_type")
    assert not _temoin_m6(o)


# ── M20 et M6d ────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_m20_pas_de_none_dans_l_en_tete(o, sabote):
    """8 283 fiches (masters, site d'université) n'ont pas de département : « Paris (None) »."""
    t = o.executer("lire_fiche", {"id": "mm:0900820SV72L"}).texte
    assert "(None)" not in t and "| Paris" in t
    # Base de contrôle de la PR B : M20 remplit le département de mm:0900820SV72L ; le levier se voit sur un des 31 lieux
    # restés sans nom de département (code qu'aucun lieu ne nomme), mm:1301043C2B68.
    t = o.executer("lire_fiche", {"id": "mm:1301043C2B68"}).texte
    assert "(None)" not in t
    sabote("departement_none")
    assert "(None)" in o.executer("lire_fiche", {"id": "mm:1301043C2B68"}).texte


def test_m6d_le_type_titre_pro_ne_dit_plus_titres_professionnels():
    """Libellé seul : garantie structurelle (une table), vérifiée par la valeur, sans levier."""
    from src.api.clairiere import TYPES_SINGULIER
    from src.v2.outils import TYPES_PHRASE
    assert "titres professionnels" not in TYPES_PHRASE["titre_pro"]
    assert TYPES_PHRASE["titre_pro"].startswith("formations professionnelles")
    assert TYPES_SINGULIER["titre_pro"] == "formation professionnelle"


# ── M14 : le bloc des métiers par les masters ne dit plus « formation minimale » ──────────────────────────────────────
def _temoin_m14(o) -> bool:
    t = o.executer("metiers", {"mention": "licence Economie et gestion"}).texte
    return ("est la formation minimale" not in t and "(niveau d'accès : bac + 3) par le master" in t
            and "parmi les formations d'accès" in t)


def test_m14_niveau_d_acces_et_formulation(o, sabote):
    assert _temoin_m14(o)


def test_m14_levier_rend_formation_minimale_et_rougit(o, sabote):
    sabote("master_formation_minimale")
    assert not _temoin_m14(o)
    assert "est la formation minimale" in o.executer("metiers", {"mention": "licence Economie et gestion"}).texte


# ── M10 : chaînes servies hors de leur cible ──────────────────────────────────────────────────────────────────────────
def _temoin_m10(o) -> bool:
    """a : psup:26163 (école d'art privée) recevait « le DNSEP confère le grade de master » ; f : un EJE (psup:23430)
    recevait la durée de l'éducateur spécialisé ; e : une LAS (psup:26861) recevait « ne se redouble pas en PASS » ;
    d : une BCPST (psup:10045) recevait les classes étoilées MP*, MPI*, PSI*."""
    # a : la chaîne des écoles d'art (DN MADE, DNA, DNSEP) n'est pas attachée à psup:26163. Avant la fusion du 19/11, le
    # témoin cherchait « grade de master » ; la fiche est devenue une école V3b dont le diplôme visé (RNCP39543) confère
    # réellement ce grade, sourcé : le témoin vise désormais la chaîne elle-même (« DNSEP », absent sans levier, présent
    # sous chaines_hors_cible, mesure du 19/11).
    art = o.executer("lire_fiche", {"id": "psup:26163"}).texte + o.executer("suites", {"id": "psup:26163"}).texte
    eje = o.executer("suites", {"id": "psup:23430"}).texte
    las = next(l for l in o.executer("suites", {"id": "psup:26861"}).texte.splitlines() if l.startswith("6."))
    bcpst = o.executer("suites", {"id": "psup:10045"}).texte
    return ("DNSEP" not in art and "Éducateur spécialisé : six semestres" not in eje
            and "après une LAS validée" in las and "ne se redouble pas en PASS" not in las
            and "MP*" not in bcpst and "relue dans ma base" not in bcpst)


def test_m10_chaines_dans_leur_cible(o, sabote):
    assert _temoin_m10(o)
    es = o.executer("suites", {"id": "psup:23429"}).texte
    assert "Éducateur spécialisé : six semestres" in es and "Les cinq diplômes d'État" in es
    assert "Note de lecture" not in es
    assert "MP*" in o.executer("suites", {"mention": "MPSI"}).texte
    both = o.executer("suites", {"mention": "PASS ou LAS"}).texte
    assert "pour un PASS, après un PASS validé" in both and "pour une LAS, après une LAS validée" in both


@pytest.mark.parametrize("levier", ["chaines_hors_cible", "sante_point6_pass_seul", "prepa_generique_partout"])
def test_m10_leviers_rougissent(o, sabote, levier):
    sabote(levier)
    assert not _temoin_m10(o)


# ── M6a : « œ » dans le chemin santé ; compte des LAS sans lieu ───────────────────────────────────────────────────────
def _temoin_m6a(o) -> bool:
    scho = o.executer("trouver_formation", {"texte": "PASS à Schœlcher"}).texte
    poit = o.executer("trouver_formation", {"texte": "PASS à Poitiers"}).texte
    return "[psup:26823]" in scho and "463 LAS" not in poit and "à cet endroit" not in poit


def test_m6a_schoelcher_et_compte_local(o, sabote):
    assert _temoin_m6a(o)
    t = o.executer("trouver_formation", {"texte": "PASS", "commune": "Poitiers"}).texte
    assert "Aucun PASS à cet endroit, mais 13 LAS" in t


@pytest.mark.parametrize("levier", ["las_compte_national", "sante_ligatures_perdues"])
def test_m6a_leviers_rougissent(o, sabote, levier):
    sabote(levier)
    assert not _temoin_m6a(o)


# ── M6h : l'intitulé exact passe devant sa voisine au même score ─────────────────────────────────────────────────────
def _premier(o, texte: str, commune: str) -> str:
    import re
    t = o.executer("trouver_formation", {"texte": texte, "commune": commune}).texte
    return re.findall(r"^- \[([^\]]+)\]", t, re.M)[0]


def test_m6h_intitule_exact_en_tete(o, sabote):
    """G4-12 : psup_app:23706 (Educateur Technique Spécialisé) passait devant psup_app:23708, l'intitulé exact.
    Rejeu du tirage de la mesure (1 500 fiches, graine 20261118) : 1 197 en tête sous le levier (chiffre du rapport),
    1 240 corrigé (18/11)."""
    assert _premier(o, "D.E Educateur Spécialisé - en apprentissage", "21231") == "psup_app:23708"
    sabote("intitule_exact_apres")
    assert _premier(o, "D.E Educateur Spécialisé - en apprentissage", "21231") == "psup_app:23706"


# ── M12b, M12c : la ligne « Diplôme » ─────────────────────────────────────────────────────────────────────────────────
def _diplome(o, fid: str) -> str:
    return next(l for l in o.executer("lire_fiche", {"id": fid}).texte.splitlines() if l.startswith("- Diplôme :"))


def test_m12_duree_habituelle_et_cs(o, sabote):
    """psup:33625 (CS SNO) : « niveau de sortie : bac + 1 ; durée : 1 an (32 formations), 2 ans (1 formation) »."""
    t = _diplome(o, "psup:33625")
    assert "durée habituelle : 1 an" in t and "(32 formations)" not in t and "bac + 1" not in t
    assert "années d'études après le bac : 1 an" in t
    assert "niveau de sortie : bac + 2 ; durée : 2 ans" in _diplome(o, "psup:9555")     # un seul cas : inchangé
    sabote("duree_repartition")
    assert "(32 formations)" in _diplome(o, "psup:33625")


# ── M17d, M17f, M17g : phrases du chemin santé ───────────────────────────────────────────────────────────────────────
def _temoin_m17(o) -> bool:
    suites = o.executer("suites", {"id": "psup:50641"}).texte          # PASS ou LAS neuve, page non relevée
    fiche = o.executer("lire_fiche", {"id": "psup:50641"}).texte
    note = o.executer("trouver_formation", {"texte": "PASS à Lille"}).texte.splitlines()[0]
    return ("non indiqué sur la fiche" not in suites + fiche and "page Parcoursup de cette formation pas encore reprise ici" in fiche
            and "dans des conditions fixées par arrêté" in suites and "sauf la kinésithérapie" not in suites
            and "rentrée 2027" in note and "licence portail santé" in note)


def test_m17_phrases_sante(o, sabote):
    assert _temoin_m17(o)


def test_m17_levier_rougit(o, sabote):
    sabote("sante_phrases_avant")
    assert not _temoin_m17(o)


# ── M18 : fiches du site de Dauphine ──────────────────────────────────────────────────────────────────────────────────
def _temoin_m18(o) -> bool:
    t = o.executer("lire_fiche", {"id": "univ:d7a9f56733e", "detail": True}).texte
    tete = t.splitlines()[0]
    return ("alternance possible (selon l'université)" in tete and "| en apprentissage" not in tete
            and "Intitulés, tels que la page les cite : Data scientist" in t and "citées sans année" in t)


def test_m18_dauphine(o, sabote):
    assert _temoin_m18(o)


def test_m18_levier_rougit(o, sabote):
    sabote("dauphine_avant")
    assert not _temoin_m18(o)


# ── M19, part moteur ──────────────────────────────────────────────────────────────────────────────────────────────────
def _temoin_m19(o) -> bool:
    """psup:14770 : coût non disponible, rendu en détail, absent du compte « autres chiffres » ; psup:25819 : « (autre) ».
    Avant la fusion du 19/11 : psup:31184 (ESDES), devenue une fiche d'école V3b dont le coût Onisep sort du rendu (R1)."""
    t = o.executer("lire_fiche", {"id": "psup:14770"}).texte
    autres = next(l for l in t.splitlines() if "autres chiffres sur cette fiche" in l)
    b326 = o.executer("suites", {"id": "psup:25819"}).texte
    return "Coût" in autres and "(autre)" not in b326


def test_m19_compte_et_type_brut(o, sabote):
    assert _temoin_m19(o)
    detail = o.executer("lire_fiche", {"id": "psup:14770", "detail": True}).texte
    n_detail = sum(1 for l in detail.splitlines() if l.startswith("- ") and " : " in l and not l.startswith(
        ("- Existe en apprentissage", "- Insertion (", "- Poursuites", "- Diplôme :")))
    import re
    t = o.executer("lire_fiche", {"id": "psup:14770"}).texte
    n_essentiel = sum(1 for l in t.splitlines() if l.startswith("- ") and "autres chiffres" not in l
                      and not l.startswith(("- Insertion (", "- Poursuites", "- Diplôme :")))
    n_autres = int(re.search(r"- (\d+) autres chiffres", t).group(1))
    assert n_essentiel + n_autres == n_detail


def test_m19_levier_rougit(o, sabote):
    sabote("jargon_moteur_avant")
    assert not _temoin_m19(o)


# ── R5 (contre-relecture de la PR A, 18/11) : deux recherches anciennes (présentes avant la PR A) ─────────────────────
TEXTE_PASS_PARIS = "PASS (parcours d'accès spécifique santé) Parcours d'Accès Spécifique Santé (PASS) à Paris"


def _temoin_r5(o) -> bool:
    """« PASS à Paris » sans commune : Orsay (Paris-Saclay) et Bobigny (Sorbonne Paris Nord) passaient devant Paris, les
    29 ex aequo départagés par id (G3 N1). Licences de Lille : le coût annuel ne lisait que les frais de scolarité de 3
    fiches privées, « de 4620 € » pour 160 licences dont 111 publiques à 178 € de droits (G2 N-01)."""
    t = o.executer("trouver_formation", {"texte": TEXTE_PASS_PARIS}).texte
    montres = [l for l in t.splitlines() if l.startswith("- [")]
    lille = o.executer("chercher_formations", {"types": ["licence"], "communes": ["59350"]}).texte
    return (len(montres) == 10 and all(l.endswith("| Paris (score 1.0)") for l in montres)
            and "de 178 € [psup:15007] à 6850 € [psup:39089] (114 renseignées" in lille)   # suite : privées hors compte (19/11)


def test_r5_recherches_commune_du_texte_et_cout_annuel(o, sabote):
    assert _temoin_r5(o)


def test_r5_leviers_rendent_les_recherches_d_avant_et_rougissent(o, sabote):
    sabote("commune_du_texte_ignoree")
    assert not _temoin_r5(o)
    assert "Orsay (score 1.0)" in o.executer("trouver_formation", {"texte": TEXTE_PASS_PARIS}).texte
    sabote("cout_borne_scolarite_seule")
    assert not _temoin_r5(o)
    assert "de 4620 € [psup:12503]" in o.executer("chercher_formations", {"types": ["licence"],
                                                                         "communes": ["59350"]}).texte


# ── R6 : odontologie en LAS, 2,2 % partout ────────────────────────────────────────────────────────────────────────────
def test_r6_arrondi_au_demi_superieur(sabote):
    from src.v2 import sante as st
    assert st._pct(2.15) == "2,2 %" and st._pct(22.0) == "22 %" and st._pct(2.14) == "2,1 %"
    sabote("sante_arrondi_flottant")
    assert st._pct(2.15) == "2,1 %"


def test_r6_suites_d_une_las_dit_2_2_pour_l_odontologie(o, sabote):
    """G3-07 : 2,1 % dans suites, 2,2 % en fiche et en base (cellule SIES 2.15)."""
    assert "odontologie 2,2 %" in o.executer("suites", {"id": "psup:27512"}).texte
    sabote("sante_arrondi_flottant")
    assert "odontologie 2,1 %" in o.executer("suites", {"id": "psup:27512"}).texte


# ── R7 (contre-relecture de la PR A, 18/11) : Dauphine et prépa D1 ────────────────────────────────────────────────────
def _temoin_r7(o) -> bool:
    """Les fiches métier de l'Onisep étaient dites citées par la page (G8 N3) ; les UE de deux parcours, en double
    (G8 N4, univ:d2c04e5dd45) ; la prépa ENS Rennes D1 recevait les concours des écoles de commerce (G8 N2, psup:4289)."""
    mfe = o.executer("lire_fiche", {"id": "univ:d6fc6e04fa8", "detail": True}).texte
    ue = o.executer("lire_fiche", {"id": "univ:d2c04e5dd45", "detail": True}).texte
    d1 = o.executer("suites", {"id": "psup:4289"}).texte
    return ("Fiches métier de l'Onisep rapprochées par relecture (la page ne les cite pas sous ce nom) : contrôleur/euse"
            in mfe and "(20 distincts : la page en cite plusieurs dans plus d'un parcours)" in ue
            and "écoles de commerce" not in d1 and "ma base" not in d1)


def test_r7_dauphine_et_prepa_d1(o, sabote):
    assert _temoin_r7(o)
    # lot A (21/11) : une ECT reçoit la chaîne de commerce (places BCE et Ecricome Prépa), plus la phrase hors lot
    assert "Places offertes en 2026 aux candidats de prépa par BCE" in o.executer("suites", {"id": "psup:35996"}).texte


def test_r7_leviers_rougissent(o, sabote):
    sabote("dauphine_r7_avant")
    assert not _temoin_r7(o)
    sabote("prepa_eco_phrase_avant")
    assert not _temoin_r7(o)


# ── R9 : « 1 places », « 1 métiers » ──────────────────────────────────────────────────────────────────────────────────
def test_r9_un_au_singulier(o, sabote):
    """psup:44300 (Sciences Po-LUISS, Nancy) : « Places : 1 places » (G5 N6)."""
    t = o.executer("chercher_formations", {"types": ["iep"], "communes": ["54395"]}).texte
    import re
    assert "[psup:44300]" in t and "Places : 1 place (" in t and not re.search(r"(?<!\d)1 places", t)
    sabote("pluriel_sur_un")
    assert "Places : 1 places (" in o.executer("chercher_formations", {"types": ["iep"], "communes": ["54395"]}).texte


# ── R8 (contre-relecture de la PR A, 18/11) : metiers ─────────────────────────────────────────────────────────────────
def _temoin_r8(o) -> bool:
    """psup_app:48690 : « Titre_pro assistant de direction (Pigier) » pour une formation d'école spécialisée (G7 N2) ;
    DSP psup:51905 : « dis ce que tu sais [...] ses suites » quand suites répond « aucune suite connue » (G4-13)."""
    pigier = o.executer("metiers", {"id": "psup_app:48690"}).texte
    dsp = o.executer("metiers", {"id": "psup:51905"}).texte
    return ("Titre_pro" not in pigier and "Assistant de direction (Pigier) :" in pigier
            and "pour 1 de ces 1 métiers" not in pigier
            and "seulement les suites que l'outil suites rend" in dsp and "ses suites" not in dsp)


def test_r8_metiers_sans_code_ni_suites_de_memoire(o, sabote):
    assert _temoin_r8(o)


def test_r8_levier_rougit(o, sabote):
    sabote("metiers_r8_avant")
    assert not _temoin_r8(o)


# Contrôle ciblé du 18/11 (apres2-controle.md, point 1) : R8 avait retiré « Licence » et « Master » des en-têtes.
def _temoin_entete_type(o) -> bool:
    licence = o.executer("metiers", {"id": "psup:28436"}).texte
    master = o.executer("metiers", {"mention": "master Actuariat"}).texte
    return ("\nLicence Droit :" in licence and "\nDroit :" not in licence
            and "\nMaster Actuariat :" in master and "\nActuariat :" not in master and _temoin_r8(o))


def test_r8_entete_garde_licence_et_master(o, sabote):
    assert _temoin_entete_type(o)


def test_r8_entete_levier_rougit(o, sabote):
    sabote("metiers_entete_sans_type")
    assert not _temoin_entete_type(o)


# Contrôle ciblé du 18/11 (effet de bord de R5) : la ville nommée passait devant le type nommé.
def _temoin_type_avant_ville(o) -> bool:
    t = o.executer("trouver_formation", {"texte": "Master INFORMATION, COMMUNICATION à Dijon"}).texte
    return "[mm:1202858E7LBY]" in t and "[psup:13056]" not in t and "[psup:3243]" not in t


def test_r5_type_nomme_avant_la_ville(o, sabote):
    assert _temoin_type_avant_ville(o)


def test_r5_type_nomme_levier_rougit(o, sabote):
    sabote("type_du_texte_apres_commune")
    assert not _temoin_type_avant_ville(o)


# ── M6c (Matteo 15720) : les certificats de spécialisation entrent dans « cs » par leur intitulé Parcoursup ──────────
# Mesure du 18/11 sur la base du train 1 (0cf2d76283bc) : 1 061 fiches « Certificat de Spécialisation ... », 619 dans le
# type par leur lien au diplôme, 442 dehors ; Albi : 4 fiches, 0 rendue (M6.md, sonde du relecteur).
def test_m6c_cs_d_albi(o, sabote, levier=None):
    sabote(levier)
    r = o.executer("chercher_formations", {"types": ["cs"], "communes": ["81004"]})
    assert "4 formation(s) trouvée(s)" in r.texte and len(r.ids) == 4


def test_m6c_falsification(o, sabote):
    with pytest.raises(AssertionError):
        test_m6c_cs_d_albi(o, sabote, levier="cs_par_lien_seul")


def test_m6c_les_442_entrent_aucun_non_cs():
    from src.v2.outils import CS_PAR_INTITULE
    from src.base_c.outils import TYPES_CALCULES
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        dans = {i for (i,) in con.execute(
            f"SELECT f.id FROM formation f WHERE {TYPES_CALCULES['cs']} OR {CS_PAR_INTITULE['cs']}")}
        cs = {i for (i,) in con.execute("SELECT id FROM formation WHERE intitule LIKE 'Certificat de Spécialisation%'")}
        lies = {i for (i,) in con.execute(f"SELECT f.id FROM formation f WHERE {TYPES_CALCULES['cs']}")}
    # Tous les CS, rien d'autre : 1 061 sur les deux bases ; entrés par l'intitulé seul : 442 sur 0cf2d76283bc, 270 sur la
    # base de contrôle de la PR B (172 reliés par M6c).
    assert dans == cs and len(cs) == 1061 and len(cs - lies) in (442, 270)
