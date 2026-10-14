"""v2m (ordre 2026-10-14-1040, go de Jarvis au point d'arrêt) : outil `calculer`.

Opérations : somme, produit (nombre d'années explicite), ratio, complément à 100, sur des valeurs DÉJÀ rendues dans la
conversation. Le résultat entre dans `etat.valeurs` avec un libellé qui dit l'opération et l'hypothèse : il est adossé
par le vérificateur sans rien y changer. Rejeu du point d'arrêt (docs/v2/mesures/rejeu_calculer_v2l.json) : 7 chiffres
sur 40 des 1ers brouillons v2l relèvent de ces opérations ; ils sont les cas de ce test.
Leviers : `calculer_sans_controle` (un opérande non rendu est accepté), `calcul_faux` (résultat décalé de 1)."""
from __future__ import annotations

import pytest

from src.v2 import calcul
from src.v2 import outils as o
from src.v2 import verificateur as vf


def V(valeur, unite, id_, cle, libelle, portee=None, source_id="page_publique_parcoursup"):
    return {"valeur": float(valeur), "unite": unite, "id": id_, "cle": cle, "source_id": source_id, "portee": portee,
            "libelle": libelle}


# Valeurs relevées dans les traces du banc v2l (results/multiversion/2026-10-13_recette_v2l/v2l__vertical.jsonl).
DROITS = V(178, "eur", "psup:23855", "cout.droits_inscription_eur", "Droits d'inscription annuels")
CVEC = V(105, "eur", "psup:23855", "cout.cvec_eur", "CVEC")
SANS_MENTION = V(16, "pct", "psup:4345", "part_mention_sans_mention@2025", "Part des admis sans mention")
MENTION_B = V(50, "pct", "psup:19164", "part_mention_b@2025", "Part des admis avec mention bien")
MENTION_TB = V(31, "pct", "psup:19164", "part_mention_tb@2025", "Part des admis avec mention très bien")
SORTANTS = V(58, "effectif", "mm:1601962N73AH", "insertion.effectif_sortants", "Diplômés sortis des études")
POURSUIVANTS = V(21, "effectif", "mm:1601962N73AH", "insertion.effectif_poursuivants", "Diplômés poursuivant leurs études")
PLACES = [V(p, "places", i, "places@2025", "Places") for p, i in
          ((60, "psup:30762"), (850, "psup:30790"), (270, "psup:31712"), (60, "psup:30760"), (60, "psup:31711"))]
ETAT = [DROITS, CVEC, SANS_MENTION, MENTION_B, MENTION_TB, SORTANTS, POURSUIVANTS, *PLACES]


def op(operation, *operandes, annees=None):
    return o.Calculer(operation=operation, operandes=[{"id": v["id"], "valeur": v["valeur"]} for v in operandes],
                      annees=annees)


def faire(p, valeurs=ETAT):
    r = calcul.calculer(p, valeurs)
    assert r.erreur is None, r.texte
    return r


# ── V-INF-05.1 : 3 ans de licence = 3 × (178 + 105) = 849 € ─────────────────────────────────────
def test_total_trois_ans_de_licence_849():
    r = faire(op("produit", DROITS, CVEC, annees=3))
    (v,) = r.valeurs
    assert (v["valeur"], v["unite"]) == (849.0, "eur")
    assert "sur 3 ans" in v["libelle"] and "hypothèse" in v["libelle"] and "répété" in v["libelle"]
    assert "849" in r.texte and "hypothèse" in r.texte


def test_le_total_calcule_est_adosse_et_bien_nomme():
    valeurs = ETAT + faire(op("produit", DROITS, CVEC, annees=3)).valeurs
    texte = "La licence coûte 849 € pour les 3 ans (droits et CVEC, tarif d'une année répété)."
    v = vf.verifier(texte, valeurs)
    assert v["non_adosses"] == [] and vf.mal_nommes(texte, v["adosses"], valeurs) == []


def test_un_total_faux_rougit():
    valeurs = ETAT + faire(op("produit", DROITS, CVEC, annees=3)).valeurs
    assert [c["valeur"] for c in vf.verifier("La licence coûte 850 € pour les 3 ans.", valeurs)["non_adosses"]] == [850.0]


def test_un_total_sur_trois_ans_dit_par_an_est_mal_nomme():
    valeurs = ETAT + faire(op("produit", DROITS, CVEC, annees=3)).valeurs
    texte = "La licence coûte 849 € par an."
    v = vf.verifier(texte, valeurs)
    assert [m["valeur"] for m in vf.mal_nommes(texte, v["adosses"], valeurs)] == [849.0]


def test_limite_un_montant_annuel_dit_sur_trois_ans_n_est_pas_releve():
    """Limite publiée : « sur 3 ans » n'est pas dans _CYCLE (essai du 14/10 : 6 relevés neufs, tous faux)."""
    texte = "Les droits d'inscription sont de 178 € sur 3 ans."
    v = vf.verifier(texte, ETAT)
    assert vf.mal_nommes(texte, v["adosses"], ETAT) == []


def test_somme_annuelle_droits_et_cvec():
    (v,) = faire(op("somme", DROITS, CVEC)).valeurs
    # « Total annuel » seulement si tous les libellés le disent : celui de la CVEC (« CVEC ») ne le dit pas.
    assert v["valeur"] == 283.0 and v["libelle"] == "Total : Droits d'inscription annuels + CVEC"
    texte = "La fac coûte 283 € par an."
    w = vf.verifier(texte, ETAT + [v])
    assert w["non_adosses"] == [] and vf.mal_nommes(texte, w["adosses"], ETAT + [v]) == []


# ── autres cas du rejeu ────────────────────────────────────────────────────────────────────────
def test_complement_a_100():
    (v,) = faire(op("complement", SANS_MENTION)).valeurs
    assert (v["valeur"], v["unite"]) == (84.0, "pct")
    assert vf.verifier("84 % des admis avaient une mention au bac.", ETAT + [v])["non_adosses"] == []


def test_somme_de_parts_et_fraction_garde_sa_notion():
    """« 8 sur 10 avec bien ou très bien » : fraction d'admis, adossée à la somme de deux parts d'admis."""
    (v,) = faire(op("somme", MENTION_B, MENTION_TB)).valeurs
    assert v["valeur"] == 81.0
    assert vf.verifier("8 admis sur 10 avaient une mention bien ou très bien.", ETAT + [v])["non_adosses"] == []
    # La notion suit les opérandes : la même somme faite de taux d'accès ne porte pas une fraction d'admis.
    autre = {**v, "operandes": [{**x, "cle": "taux_acces@2025"} for x in v["operandes"]]}
    assert vf.verifier("8 admis sur 10 avaient une mention.", [autre])["non_adosses"]


def test_somme_de_places_de_plusieurs_options():
    (v,) = faire(op("somme", *PLACES)).valeurs
    assert (v["valeur"], v["unite"]) == (1300.0, "places")


def test_ratio_et_enchainement():
    total = faire(op("somme", SORTANTS, POURSUIVANTS)).valeurs[0]
    assert total["valeur"] == 79.0
    part = faire(op("ratio", SORTANTS, total), ETAT + [total]).valeurs[0]
    assert (part["valeur"], part["unite"]) == (73.4, "pct")
    assert vf.verifier("73 % des diplômés étaient sortis des études.", ETAT + [total, part])["non_adosses"] == []


# ── refus ─────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("params,motif", [
    (lambda: o.Calculer(operation="somme", operandes=[{"id": "psup:23855", "valeur": 178}, {"id": "psup:23855",
                                                                                          "valeur": 999}]),
     "non rendu"),
    (lambda: op("produit", DROITS, CVEC), "nombre d'années"),
    (lambda: op("somme", DROITS, SANS_MENTION), "unités"),
    (lambda: op("somme", SANS_MENTION, MENTION_B), "même formation"),
    (lambda: op("produit", *PLACES[:2], annees=3), "euros"),
    (lambda: op("ratio", SANS_MENTION, MENTION_B), "effectifs"),
    (lambda: op("complement", DROITS), "pourcentage"),
    (lambda: op("complement", SANS_MENTION, MENTION_B), "un seul"),
])
def test_refus(params, motif):
    r = calcul.calculer(params(), ETAT)
    assert r.erreur == "calcul_refuse" and motif in r.texte and r.valeurs == []


def test_annees_bornees():
    with pytest.raises(ValueError):
        op("produit", DROITS, annees=1)


# ── places / candidats et moyenne entre établissements (v8 corrigée, demande de Jarvis du 14/10) ──────
CANDIDATS = V(976, "effectif", "psup:7596", "candidats_ont_postule@2025", "Candidats ayant postulé")
PLACES_7596 = V(96, "places", "psup:7596", "places@2025", "Places")
TAUX_A = V(34, "pct", "psup:7596", "taux_acces@2025", "Taux d'accès")
TAUX_B = V(96, "pct", "psup:30989", "taux_acces@2025", "Taux d'accès")
EFF_B = V(853, "effectif", "psup:30989", "candidats_ont_postule@2025", "Candidats ayant postulé")
ETAT2 = ETAT + [CANDIDATS, PLACES_7596, TAUX_A, TAUX_B, EFF_B]


@pytest.mark.parametrize("a,b", [(PLACES_7596, CANDIDATS), (CANDIDATS, PLACES_7596)])
def test_places_divisees_par_candidats_refuse(a, b):
    r = calcul.calculer(op("ratio", a, b), ETAT2)
    assert r.erreur == "calcul_refuse" and "pas un taux d'accès" in r.texte


def test_falsification_places_candidats(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "ratio_places_candidats")
    r = calcul.calculer(op("ratio", PLACES_7596, CANDIDATS), ETAT2)
    assert r.erreur is None and r.valeurs[0]["valeur"] == 9.8      # le levier laisse passer : le refus rougirait


def test_moyenne_entre_etablissements_impossible_par_chaque_chemin():
    """Garantie structurelle : aucune opération ne produit une moyenne de deux formations."""
    with pytest.raises(ValueError):
        o.Calculer(operation="moyenne", operandes=[{"id": "psup:7596", "valeur": 34}])
    assert calcul.calculer(op("somme", TAUX_A, TAUX_B), ETAT2).erreur == "calcul_refuse"         # somme de parts
    total = faire(op("somme", CANDIDATS, EFF_B), ETAT2).valeurs[0]                                # total : permis
    assert total["valeur"] == 1829.0
    for operandes in ((total, CANDIDATS), (CANDIDATS, EFF_B)):                                    # division d'un total
        assert calcul.calculer(op("ratio", *operandes), ETAT2 + [total]).erreur == "calcul_refuse"
    assert calcul.calculer(op("produit", V(178, "eur", "psup:1", "cout.droits_inscription_eur", "Droits"),
                                V(243, "eur", "psup:2", "cout.droits_inscription_eur", "Droits"), annees=2),
                           ETAT2 + [V(178, "eur", "psup:1", "cout.droits_inscription_eur", "Droits"),
                                    V(243, "eur", "psup:2", "cout.droits_inscription_eur", "Droits")]).erreur == "calcul_refuse"


# ── falsification (règle 9) ───────────────────────────────────────────────────────────────────
def test_falsification_controle_des_operandes(monkeypatch):
    p = o.Calculer(operation="somme", operandes=[{"id": "psup:23855", "valeur": 178}, {"id": "psup:23855", "valeur": 999}])
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "calculer_sans_controle")
    assert calcul.calculer(p, ETAT).erreur is None          # le levier laisse passer : le refus ci-dessus rougirait


def test_falsification_calcul_faux(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "calcul_faux")
    valeurs = ETAT + calcul.calculer(op("produit", DROITS, CVEC, annees=3), ETAT).valeurs
    assert vf.verifier("849 € pour les 3 ans.", valeurs)["non_adosses"]   # le 849 juste n'est plus adossé


# ── catalogue : l'outil n'existe que pour la v2m ──────────────────────────────────────────────
def test_catalogue_sans_calculer_par_defaut():
    for kw in ({}, {"connaissance": True, "conversation": True, "fil": True, "metiers": True, "metiers_v06": True,
                    "lot_v2": True}):
        assert "calculer" not in [f["function"]["name"] for f in o.catalogue(**kw)]


def test_catalogue_v2m_ajoute_calculer_a_la_fin():
    kw = {"connaissance": True, "conversation": True, "fil": True, "metiers": True, "metiers_v06": True, "lot_v2": True}
    avant = o.catalogue(**kw)
    apres = o.catalogue(**kw, calculer=True)
    assert apres[:-1] == avant and apres[-1]["function"]["name"] == "calculer"


def test_sources_d_un_chiffre_calcule_sont_ses_operandes():
    from src.v2.pipeline import sources_des_adosses
    v = faire(op("produit", DROITS, CVEC, annees=3)).valeurs[0]
    adosses = vf.verifier("849 € pour les 3 ans.", ETAT + [v])["adosses"]
    assert sources_des_adosses(adosses) == [{"id": "psup:23855", "source_id": "page_publique_parcoursup"}]


# ── intégration sur la vraie base : lire_fiche puis calculer par Outils.executer ─────────────
def test_integration_lire_fiche_puis_calculer_sur_la_base():
    from pathlib import Path

    from src.v2.conversations import EtatConversation
    from src.v2.pipeline import noter_resultat
    base = Path(__file__).resolve().parents[1] / "data/processed/base_etape_c.sqlite"
    if not base.exists():
        pytest.skip("base C absente")
    x = o.Outils(chemin_base=str(base), conversation=True, fil=True)
    etat = EtatConversation()
    r = x.executer("lire_fiche", {"ids": ["psup:23855"], "detail": True}, etat)
    noter_resultat("lire_fiche", r, etat, True, False)
    args = {"operation": "produit", "annees": 3, "operandes": [{"id": "psup:23855", "valeur": 178},
                                                               {"id": "psup:23855", "valeur": 105}]}
    assert x.executer("calculer", args, etat).erreur == "outil_inconnu"      # hors v2m : l'outil n'existe pas
    x.activer_calculer()
    c = x.executer("calculer", args, etat)
    assert c.erreur is None and c.valeurs[0]["valeur"] == 849.0, c.texte
    noter_resultat("calculer", c, etat, True, False)
    assert vf.verifier("La licence coûte 849 € pour les 3 ans.", etat.valeurs)["non_adosses"] == []
