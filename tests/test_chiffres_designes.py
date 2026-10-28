"""Chiffres désignés (ordre 2026-10-28-0840, `src/v2/chiffres.py`, `docs/chiffres/CONCEPTION-chiffres-designes.md`).

Chaque garantie a son témoin rouge : le levier `ORIENTIA_SABOTAGE_V2` qui la casse fait échouer la propriété (règle 9).
Les 4 erreurs de fait des bancs (ETAT-DES-LIEUX, section 3) sont rejouées sur les valeurs réelles relevées dans leurs
traces (Saint-Charles et Aix, psup:39214 et psup:39213 ; Beaune et Semur, psup:23083 et psup:23085).
"""
from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from src.api import flux_scaleway
from src.api import forme
from src.v2 import chiffres as ch
from src.v2.outils import Resultat
from src.v2.pipeline import EtatConversation, Pipeline


def V(id_, cle, valeur, unite, libelle, portee="formation", source="parcoursup_2025"):
    return {"valeur": float(valeur), "unite": unite, "id": id_, "cle": cle, "source_id": source, "portee": portee,
            "libelle": libelle}


SC, AIX, BEAUNE, SEMUR = "psup:39214", "psup:39213", "psup:23083", "psup:23085"
PAR_ID = {
    SC: {"id": SC, "intitule": "Licence - Informatique - Portail René Descartes", "specialite": "mention Informatique",
         "etablissement": "Aix-Marseille Université - Site de Marseille Saint Charles", "commune": "Marseille",
         "type": "licence", "espace": "psup"},
    AIX: {"id": AIX, "intitule": "Licence - Informatique - Portail René Descartes", "specialite": "mention Informatique",
          "etablissement": "Aix-Marseille Université - Site d'Aix-en-Provence (Montperrin)",
          "commune": "Aix-en-Provence", "type": "licence", "espace": "psup"},
    BEAUNE: {"id": BEAUNE, "intitule": "D.E Infirmier", "etablissement": "IFSI CH Beaune", "commune": "Beaune",
             "type": "ifsi", "espace": "psup"},
    SEMUR: {"id": SEMUR, "intitule": "D.E Infirmier", "etablissement": "IFSI de Semur-en-Auxois",
            "commune": "Semur-en-Auxois", "type": "ifsi", "espace": "psup"},
}
VALEURS = [
    V(SC, "places@2025", 60, "places", "Places"), V(SC, "taux_acces@2025", 44, "pct", "Taux d'accès"),
    V(SC, "taux_acces@2024", 40, "pct", "Taux d'accès"),
    V(AIX, "places@2025", 50, "places", "Places"), V(AIX, "taux_acces@2025", 47, "pct", "Taux d'accès"),
    V(AIX, "candidats_ont_postule@2025", 2947, "effectif", "Candidats ayant postulé"),
    V(BEAUNE, "repartition_admis_bac_techno@2025", 31, "pct", "Répartition des admis, bac technologique"),
    V(SEMUR, "repartition_admis_bac_techno@2025", 40, "pct", "Répartition des admis, bac technologique"),
    V(SC, "cout.droits_inscription_eur", 178, "eur", "Droits d'inscription annuels", source="tableau_droits_2026_2027"),
    V(SC, "cout.cvec_eur", 105, "eur", "CVEC", source="service_public_f36520"),
    V(AIX, "cout.droits_inscription_eur", 175, "eur", "Droits d'inscription annuels"),
    V(SC, "insertion.salaire_median_net_12m_eur", 2347, "eur",
      "Insertion, salaire net mensuel médian à 12 mois (InserSup, promotion 2022, INFORMATIQUE)", portee=None),
    V("s-d2e9d851", "sies.PASS.medecine", 29.4, "pct", "Admis en médecine en un an (national)", portee="national"),
]
IDS = [SC, AIX, BEAUNE, SEMUR]


def rendu(texte):
    return ch.rendre(texte, VALEURS, IDS, PAR_ID)[0]


# ── Rendu ─────────────────────────────────────────────────────────────────────────────────────

def test_jeton_rend_nom_marqueur_et_valeurs_de_la_meme_fiche():
    t = rendu("La plus proche : [[psup:39214|Places|Taux d'accès]].")
    assert t == ("La plus proche : Licence - Informatique - Portail René Descartes, Aix-Marseille "
                 "Université - Site de Marseille Saint Charles [[psup:39214]] (60 places, taux d'accès 44 % en 2025).")


def test_sabotage_rendu_decale_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "rendu_decale")
    assert "taux d'accès 45 %" in rendu("[[psup:39214|Taux d'accès]]")


def test_annee_ecrite_seulement_si_plusieurs_annees():
    assert rendu("[[psup:39213|Taux d'accès]]").endswith("(taux d'accès 47 %)")
    assert rendu("[[psup:39214|Taux d'accès@2024]]").endswith("(taux d'accès 40 % en 2024)")


def test_arrondis_de_la_regle_du_14_10():
    assert "environ 2 900 candidats" in rendu("[[psup:39213|Candidats ayant postulé]]")          # >= 1 000
    assert "environ 2 300 €" in rendu("[[psup:39214|salaire net mensuel médian à 12 mois]]")    # salaire
    assert "2 candidats sur 5 ont reçu une proposition en 2024" in rendu("[[psup:39214|Taux d'accès@2024~]]")
    assert "taux d'accès 47 %" in rendu("[[psup:39213|Taux d'accès~]]")      # 47 : à 3 points de 1 sur 2, refusé
    assert "taux d'accès 44 %" in rendu("[[psup:39214|Taux d'accès~]]")                       # 44 : aucune fraction


def test_sabotage_arrondi_hors_regle_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "arrondi_hors_regle")
    assert "taux d'accès 44 %" not in rendu("[[psup:39214|Taux d'accès~]]")


def test_plage_ecrit_sa_portee():
    t = rendu("Le public coûte [[plage:psup:39214,psup:39213|Droits d'inscription annuels]].")
    assert t == "Le public coûte droits d'inscription de 175 à 178 € par an (sur ces 2 formations)."


@pytest.mark.parametrize("jeton, motif", [
    ("[[psup:99999|Places]]", "non_rendu"),
    ("[[psup:39214|Salaire de rêve]]", "libelle_inconnu"),
    ("[[psup:39214|Taux d'accès@2019]]", "annee_inconnue"),
    ("[[plage:psup:39214|Places]]", "une seule formation"),
])
def test_jeton_invalide_jamais_rendu(jeton, motif):
    texte, ecrites, invalides = ch.rendre(f"Voici {jeton}.", VALEURS, IDS, PAR_ID)
    assert ecrites == [] and motif in invalides[0]["motif"]
    assert ch.retirer_fragments(texte)[0] == ""


def test_sabotage_jeton_non_rendu_accepte_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "jeton_non_rendu_accepte")
    vals = VALEURS + [V("psup:99999", "places@2025", 12, "places", "Places")]
    assert ch.rendre("[[psup:99999|Places]]", vals, IDS, PAR_ID)[1]


def test_libelle_ambigu_refuse():
    vals = VALEURS + [V(SC, "insertion.taux_emploi_12m", 62, "pct", "Insertion, taux d'emploi à 12 mois (option A)"),
                      V(SC, "insertion.taux_emploi_12m", 66, "pct", "Insertion, taux d'emploi à 12 mois (option B)")]
    _, ecrites, invalides = ch.rendre("[[psup:39214|taux d'emploi à 12 mois]]", vals, IDS, PAR_ID)
    assert ecrites == [] and "ambigu" in invalides[0]["motif"]


# ── Les 4 erreurs de fait des bancs ───────────────────────────────────────────────────────────

def test_saint_charles_le_jeton_ne_peut_ecrire_que_44():
    assert "44 %" in rendu("[[psup:39214|Taux d'accès]]") and "47" not in rendu("[[psup:39214|Taux d'accès]]")


def test_saint_charles_lieu_concurrent_releve():
    v = ch.controler("Portail René Descartes, Marseille Saint-Charles, [[psup:39213|Taux d'accès]].", VALEURS, None,
                     IDS, PAR_ID)
    assert v["lieux_concurrents"] and "saint charles" in v["lieux_concurrents"][0]["lieux"]
    propre = ch.controler("À Aix, [[psup:39213|Taux d'accès]], et à Saint-Charles [[psup:39214|Taux d'accès]].",
                          VALEURS, None, IDS, PAR_ID)
    assert propre["lieux_concurrents"] == []


def test_sabotage_lieu_concurrent_ignore_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "lieu_concurrent_ignore")
    assert not ch.controler("Marseille Saint-Charles, [[psup:39213|Taux d'accès]].", VALEURS, None, IDS,
                            PAR_ID)["lieux_concurrents"]


def test_710_places_et_21_pourcent_impossible():
    """Un jeton ne rend que les valeurs d'une seule fiche : places et taux viennent du même identifiant."""
    _, ecrites, _ = ch.rendre("[[psup:39213|Places|Taux d'accès]]", VALEURS, IDS, PAR_ID)
    assert {p["id"] for e in ecrites for p in e["porteurs"]} == {AIX}


def test_beaune_fraction_collective_ecrite_a_la_main_est_un_chiffre_libre():
    t = "À Semur-en-Auxois et Beaune, plus d'un admis sur 3 venait d'un bac techno."
    assert ch.controler(t, VALEURS, None, IDS, PAR_ID)["chiffres_libres"]
    deux = rendu("[[psup:23085|Répartition des admis, bac technologique~]] et "
                 "[[psup:23083|Répartition des admis, bac technologique~]].")
    assert "2 admis sur 5" in deux and "3 admis sur 10" in deux      # 31 % : 3 sur 10 (1 point) avant 1 sur 3


def test_fourchette_generalisee_ecrite_a_la_main_est_un_chiffre_libre():
    t = "Les formations publiques coûtent entre 175 et 178 € par an."
    assert ch.controler(t, VALEURS, None, IDS, PAR_ID)["chiffres_libres"]


def test_sabotage_chiffre_libre_laisse_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "chiffre_libre_laisse")
    assert not ch.controler("Saint-Charles : 60 places.", VALEURS, None, IDS, PAR_ID)["chiffres_libres"]


def test_chiffre_national_et_chiffre_de_l_eleve_restent_libres():
    v = ch.controler("Au national, 29 % des inscrits en PASS sont admis en médecine en un an.", VALEURS, None, IDS,
                     PAR_ID)
    assert v["chiffres_libres"] == []
    assert ch.controler("Tu dis 60 places ?", VALEURS, [(60.0, "places")], IDS, PAR_ID)["chiffres_libres"] == []


def test_aucun_nombre_d_un_jeton_n_est_lu_par_les_autres_controles():
    from src.v2 import verificateur as vf
    t = "[[psup:39214|Taux d'accès@2024|Places]] et [[plage:psup:39214,psup:39213|Places]]"
    assert vf.chiffres(ch.masquer(t)) == []


# ── Valeurs calculées à la lecture ────────────────────────────────────────────────────────────

def test_derives_cout_et_mentions():
    vals = VALEURS + [V(SC, f"part_mention_{x}@2025", n, "pct", f"Part {x}") for x, n in
                      (("sans_mention", 20), ("b", 20), ("tb", 4), ("tbf", 1))]
    nouvelles, lignes = ch.derives(vals, PAR_ID)
    par_cle = {v["cle"]: v["valeur"] for v in nouvelles}
    assert par_cle["derive.cout_diplome"] == (178 + 105) * 3
    assert par_cle["derive.part_avec_mention@2025"] == 80 and par_cle["derive.part_bien_ou_mieux@2025"] == 25
    assert AIX not in {v["id"] for v in nouvelles}          # pas de CVEC : pas de coût calculé
    t = ch.rendre("[[psup:39214|Coût du diplôme sur 3 ans]]", vals + nouvelles, IDS, PAR_ID)[0]
    assert "environ 850 €" in t and len(lignes) == 3


def test_sabotage_derives_absents_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "derives_absents")
    assert ch.derives(VALEURS, PAR_ID) == ([], [])


# ── Flux : un jeton n'est jamais servi brut ───────────────────────────────────────────────────

def test_jeton_coupe_entre_deux_morceaux_du_flux_est_recolle_puis_rendu():
    morceaux = [{"choices": [{"delta": {"content": x}}]} for x in
                ("Voici [[psup:39", "214|Pla", "ces|Taux d'a", "ccès]].")]
    texte = flux_scaleway._rassembler(morceaux)["choices"][0]["message"]["content"]
    sortie = ch.retirer_fragments(rendu(texte))[0]
    assert "|" not in sortie and "60 places" in sortie


def test_jeton_tronque_jamais_servi():
    sortie, retirees = ch.retirer_fragments(rendu("Le bon choix. Voici [[psup:39214|Places|Tau"))
    assert sortie == "Le bon choix." and retirees


def test_sabotage_jeton_brut_garde_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "jeton_brut_garde")
    assert "[[psup:39214|Places|Tau" in ch.retirer_fragments(rendu("Le bon choix. Voici [[psup:39214|Places|Tau"))[0]


# ── Pipeline complet (doublures), trames inchangées ───────────────────────────────────────────

def _msg(texte="", appels=()):
    calls = [SimpleNamespace(id=f"c{i}", function=SimpleNamespace(name=n, arguments=json.dumps(a)))
             for i, (n, a) in enumerate(appels)]
    return SimpleNamespace(model="zai-glm-5-3", choices=[SimpleNamespace(
        message=SimpleNamespace(content=texte, tool_calls=calls or None), finish_reason="stop")])


class ModeleFaux:
    def __init__(self, reponses):
        self.reponses, self.recus = list(reponses), []
        self.chat = self

    def complete(self, **kw):
        self.recus.append(kw)
        return self.reponses.pop(0)


class OutilsFaux:
    index: list = []
    par_id = PAR_ID
    perimetre = SimpleNamespace(phrase=lambda: "Tes sources couvrent l'informatique.")

    def executer(self, nom, arguments, etat=None):
        return Resultat(texte="[psup:39214] Places : 60 ; Taux d'accès : 44 %", ids=[SC, AIX],
                        valeurs=[dict(v) for v in VALEURS if v["id"] in (SC, AIX)])


class FiltreFaux:
    def classify(self, message, history=None):
        return SimpleNamespace(label="in_scope", via="faux", reason="test", pre_written_response=None)


def _tour(reponses, prompt="v9"):
    modele = ModeleFaux(reponses)
    p = Pipeline(modele, outils=OutilsFaux(), classifieur=FiltreFaux(), sommeil=lambda s: None, prompt=prompt)
    return p.repondre("Une licence info près de Marseille ?", EtatConversation()), modele


def test_pipeline_rend_le_jeton_et_garde_la_garantie():
    r, modele = _tour([_msg(appels=[("lire_fiche", {"ids": [SC]})]),
                       _msg("La plus proche : [[psup:39214|Places|Taux d'accès]].")])
    assert "60 places, taux d'accès 44 %" in r["reponse"] and "[[" not in r["reponse"]
    t = r["trace"]
    assert t["designees"] == [SC] and t["garantie_adosses"] and len(modele.recus) == 2       # aucune réécriture
    assert {s["id"] for s in r["sources"]} == {SC}
    assert t["chiffres_designes"]["ecrits"] == 2 and not t["chiffres_designes"]["fragments_retires"]
    # les valeurs calculées sont lues par le modèle
    assert "Valeurs calculées par Clairière" in modele.recus[1]["messages"][-1]["content"]


def test_pipeline_chiffre_libre_reecrit_puis_retire():
    r, modele = _tour([_msg(appels=[("lire_fiche", {"ids": [AIX]})]),
                       _msg("Saint-Charles a un taux d'accès de 47 %. Bon courage."),
                       _msg("Saint-Charles a un taux d'accès de 47 %. Bon courage.")])
    assert "écrits à la main" in modele.recus[2]["messages"][-1]["content"]
    assert r["reponse"] == "Bon courage." and r["trace"]["garantie_adosses"]


def test_pipeline_lieu_concurrent_reecrit():
    r, modele = _tour([_msg(appels=[("lire_fiche", {"ids": [AIX, SC]})]),
                       _msg("Marseille Saint-Charles, [[psup:39213|Taux d'accès]]."),
                       _msg("[[psup:39214|Taux d'accès]].")])
    assert "ne désigne pas la formation" in modele.recus[2]["messages"][-1]["content"]
    assert "44 %" in r["reponse"] and "47" not in r["reponse"]


def test_trames_du_front_gardent_leur_forme():
    """`done.verification` et le bloc `formations` ont les mêmes clés qu'avec un chiffre écrit à la main (v8)."""
    jeton, _ = _tour([_msg(appels=[("lire_fiche", {"ids": [SC]})]),
                      _msg("La plus proche : [[psup:39214|Places|Taux d'accès]].")])
    main, _ = _tour([_msg(appels=[("lire_fiche", {"ids": [SC]})]),
                     _msg("La plus proche : Saint-Charles [[psup:39214]], 60 places, taux d'accès 44 %.")], prompt="v8")
    vj, vm = forme.verification(jeton["trace"], jeton["reponse"]), forme.verification(main["trace"], main["reponse"])
    assert vj.keys() == vm.keys() and vj["chiffres_verifies"] == vm["chiffres_verifies"] == 2
    assert jeton["trace"]["designees"] == main["trace"]["designees"] == [SC]
    assert jeton["trace"]["valeurs_designees"] and jeton.keys() == main.keys()


def test_prompt_v8_inchange_sans_rendu():
    r, _ = _tour([_msg("Voici [[psup:39214]].")], prompt="v8")
    assert "chiffres_designes" not in r["trace"]
