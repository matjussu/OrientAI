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
    assert t == "Le public coûte de 175 à 178 € (sur ces 2 formations)."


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
    # cas réel V-SAN-20.0 (v2r) : un frais de scolarité de fiche (Onisep), pas le barème national
    vals = VALEURS + [V(BEAUNE, "cout.scolarite_annuel_eur", 175, "eur", "Frais de scolarité par an",
                        source="onisep_ideo_actions_es")]
    t = "Les formations paramédicales publiques coûtent entre 0 et 175 € par an."
    assert ch.controler(t, vals, None, IDS, PAR_ID)["chiffres_libres"]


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


# ── Forme de valeur dans la phrase (Matteo 13716) et nom court (B253) ─────────────────────────

def test_valeur_dans_la_phrase_rend_la_valeur_seule():
    t = rendu("La licence [[psup:39214]] reçoit beaucoup de demandes : elle a fait une proposition à "
              "[[psup:39214#Taux d'accès]] des candidats, pour [[psup:39214#Places]].")
    assert t == ("La licence [[psup:39214]] reçoit beaucoup de demandes : elle a fait une proposition à 44 % des "
                 "candidats, pour 60 places.")
    assert rendu("[[psup:39214]] : [[psup:39214#Taux d'accès@2024~]] candidats") == "[[psup:39214]] : 2 sur 5 candidats"


def test_valeur_d_aix_dans_une_phrase_qui_designe_saint_charles_est_refusee():
    """Témoin de Jarvis (28/10) : la paire n'est acceptée que si la phrase désigne la formation de la valeur, et elle
    seule."""
    v = ch.controler("La licence de Saint-Charles [[psup:39214]] est demandée : elle accepte "
                     "[[psup:39213#Taux d'accès]] des candidats.", VALEURS, None, IDS, PAR_ID)
    assert v["valeurs_hors_phrase"]      # la règle de même identifiant suffit ; le lieu se lit après le marqueur
    deux = ch.controler("[[psup:39214]] et [[psup:39213]] : [[psup:39214#Taux d'accès]].", VALEURS, None, IDS, PAR_ID)
    assert "plusieurs" in deux["valeurs_hors_phrase"][0]["motif"]
    seule = ch.controler("Elle accepte [[psup:39214#Taux d'accès]] des candidats.", VALEURS, None, IDS, PAR_ID)
    assert "non désignée" in seule["valeurs_hors_phrase"][0]["motif"]
    ok = ch.controler("La licence [[psup:39214]] est demandée : elle accepte [[psup:39214#Taux d'accès]] des "
                      "candidats ; à Aix [[psup:39213]], [[psup:39213#Taux d'accès]].", VALEURS, None, IDS, PAR_ID)
    assert ok["valeurs_hors_phrase"] == [] and ok["lieux_concurrents"] == []


def test_sabotage_valeur_hors_phrase_acceptee_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "valeur_hors_phrase_acceptee")
    assert not ch.valeurs_hors_phrase("Elle accepte [[psup:39214#Taux d'accès]] des candidats.")


def test_annee_ecrite_contredite_relevee():
    t = "En 2024, la licence [[psup:39214]] a fait une proposition à [[psup:39214#Taux d'accès]] des candidats."
    assert "2024" in ch.valeurs_hors_phrase(t, VALEURS)[0]["motif"]
    assert ch.valeurs_hors_phrase(t.replace("Taux d'accès]]", "Taux d'accès@2024]]"), VALEURS) == []


def test_nom_court_quand_le_type_est_dit():
    t = rendu("## Licences à Marseille\n- [[psup:39214|Places]]\n- [[psup:39213|Places]]")
    assert t.splitlines()[1] == "- Aix-Marseille Université - Site de Marseille Saint Charles [[psup:39214]] (60 places)"
    assert rendu("Pour toi : [[psup:39214|Places]].").startswith("Pour toi : Licence - Informatique")


def test_nom_complet_si_deux_noms_courts_identiques():
    vals = VALEURS + [V("psup:39999", "places@2025", 10, "places", "Places")]
    par_id = dict(PAR_ID, **{"psup:39999": dict(PAR_ID[SC], id="psup:39999", intitule="Licence - Mathématiques")})
    t = ch.rendre("## Licences\n- [[psup:39214|Places]]\n- [[psup:39999|Places]]", vals, IDS + ["psup:39999"], par_id)[0]
    assert "Licence - Informatique" in t and "Licence - Mathématiques" in t


def test_sabotage_nom_toujours_complet_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "nom_toujours_complet")
    assert "Licence - Informatique" in rendu("## Licences à Marseille\n- [[psup:39214|Places]]")


def test_pipeline_valeur_hors_phrase_reecrite_puis_retiree():
    r, modele = _tour([_msg(appels=[("lire_fiche", {"ids": [SC, AIX]})]),
                       _msg("La licence [[psup:39214]] est demandée : elle accepte [[psup:39213#Taux d'accès]] des "
                            "candidats. Bon courage."),
                       _msg("La licence [[psup:39214]] est demandée : elle accepte [[psup:39213#Taux d'accès]] des "
                            "candidats. Bon courage.")])
    assert "n'est pas dans la phrase qui désigne sa formation" in modele.recus[2]["messages"][-1]["content"]
    assert r["reponse"] == "Bon courage." and "47" not in r["reponse"]


def test_trames_avec_valeur_dans_la_phrase():
    r, _ = _tour([_msg(appels=[("lire_fiche", {"ids": [SC]})]),
                  _msg("La licence [[psup:39214]] reçoit beaucoup de demandes : elle a fait une proposition à "
                       "[[psup:39214#Taux d'accès]] des candidats.")])
    assert "proposition à 44 % des candidats" in r["reponse"] and "[[" not in r["reponse"]
    assert r["trace"]["designees"] == [SC] and r["trace"]["garantie_adosses"]
    assert forme.verification(r["trace"], r["reponse"])["chiffres_verifies"] == 1


def test_bareme_national_des_droits_et_cvec_reste_libre():
    """Risque de Matteo 13723, mesure du 28/10 : « 178 € de droits + 105 € de CVEC » dit en général est juste et n'est
    pas un chiffre d'une formation (sources nationales) ; un frais d'école reste un chiffre de formation."""
    assert ch.controler("Dans le public : 178 € de droits et 105 € de CVEC par an.", VALEURS, None, IDS,
                        PAR_ID)["chiffres_libres"] == []
    assert ch.controler("Aix : 175 € de droits.", VALEURS, None, IDS, PAR_ID)["chiffres_libres"]


# ── B243 : marqueur mal fermé ─────────────────────────────────────────────────────────────────

def test_b243_marqueur_mal_ferme_ramene_au_marqueur():
    from src.v2 import designation as des
    t = "A [[mm:1406214EXJZQ] et B [psup:48327], C [[psup:1]], D [[psup:2|Places]], E [[psup:3#Places]]."
    assert des.normaliser_marqueurs(t) == ("A [[mm:1406214EXJZQ]] et B [[psup:48327]], C [[psup:1]], D [[psup:2|Places]], "
                                          "E [[psup:3#Places]].")


def test_b243_pipeline_ne_sert_jamais_un_marqueur_mal_ferme():
    r, _ = _tour([_msg(appels=[("lire_fiche", {"ids": [SC]})]), _msg("La licence de Saint-Charles [psup:39214] est proche.")],
                 prompt="v8")
    assert "[" not in r["reponse"] and r["trace"]["designees"] == [SC]


def test_sabotage_marqueur_mal_ferme_garde_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "marqueur_mal_ferme_garde")
    r, _ = _tour([_msg(appels=[("lire_fiche", {"ids": [SC]})]), _msg("La licence de Saint-Charles [psup:39214] est proche.")],
                 prompt="v8")
    assert "[psup:39214]" in r["reponse"]


# ── Correctifs de l'éclaireur du 28/10 ────────────────────────────────────────────────────────

def test_regle_stricte_sans_tolerance_de_bloc_ni_de_nom_en_clair():
    """Test de falsification du 28/10 : les deux tolérances acceptaient des paires fausses, elles sont retirées."""
    assert ch.valeurs_hors_phrase("**Licence de Saint-Charles** [[psup:39214]]\n- [[psup:39214#Places]].", VALEURS)
    assert ch.valeurs_hors_phrase("À Beaune, [[psup:23083#Répartition des admis, bac technologique]].", VALEURS)
    assert ch.valeurs_hors_phrase("- Saint-Charles [[psup:39214]] : [[psup:39214#Places]] ; [[psup:39214#Taux d'accès]].",
                                  VALEURS)          # la 2e proposition (après « ; ») ne désigne rien
    assert ch.valeurs_hors_phrase("- Saint-Charles [[psup:39214]] : [[psup:39214#Places]], "
                                  "[[psup:39214#Taux d'accès]].", VALEURS) == []


def test_libelle_a_parenthese_imbriquee_resolu():
    lib = ("Insertion, taux d'emploi à 6 mois (InserJeunes, promotion cumul 2023-2024, BTS systemes numeriques option a "
           "(prédécesseur du BTS CIEL option A, dernière session en 2024 ; arrêté du 25/01/2023, art. 5))")
    vals = VALEURS + [V(SC, "insertion.taux_emploi_6m", 41, "pct", lib, portee="predecesseur")]
    v, motif, _ = ch.resoudre(SC, {"libelle": "taux d'emploi à 6 mois", "annee": None, "fraction": False}, vals)
    assert motif is None and v["valeur"] == 41


# ── B241 : valeur d'ensemble (format de Claudette 1, `Outils._bornes_ensemble`) ───────────────

ENS = "ens:1a2b3c4d"
PORTEE = "ensemble : sur les 245 formations de cette recherche, 30 renseignées"
VALS_ENS = VALEURS + [
    {"valeur": 2972.0, "unite": "eur", "id": ENS, "cle": "cout.scolarite_annuel_eur:min", "source_id": "onisep",
     "portee": PORTEE, "libelle": "Coût de scolarité annuel, minimum sur les 245 formations de cette recherche"},
    {"valeur": 5562.0, "unite": "eur", "id": ENS, "cle": "cout.scolarite_annuel_eur:max", "source_id": "onisep",
     "portee": PORTEE, "libelle": "Coût de scolarité annuel, maximum sur les 245 formations de cette recherche"},
    {"valeur": 30.0, "unite": "effectif", "id": ENS, "cle": "cout.scolarite_annuel_eur:n", "source_id": None,
     "portee": PORTEE, "libelle": "Formations renseignées pour coût de scolarité annuel"}]


def test_ensemble_rend_la_fourchette_avec_sa_portee():
    t, ecrites, inv = ch.rendre(f"Le privé coûte [[{ENS}#coût de scolarité annuel]].", VALS_ENS, IDS, PAR_ID)
    assert t == ("Le privé coûte de 2 972 € à 5 562 € (sur les 245 formations de cette recherche, 30 renseignées).")
    assert len(ecrites) == 2 and inv == []
    t2 = ch.rendre(f"Au plus : [[{ENS}#coût de scolarité annuel:max]].", VALS_ENS, IDS, PAR_ID)[0]
    assert t2 == "Au plus : 5 562 € (maximum sur les 245 formations de cette recherche, 30 renseignées)."


def test_ensemble_hors_regle_de_proposition_et_borne_libre_relevee():
    v = ch.controler(f"Le privé coûte [[{ENS}#coût de scolarité annuel]].", VALS_ENS, None, IDS, PAR_ID)
    assert v["valeurs_hors_phrase"] == [] and v["lieux_concurrents"] == [] and v["jetons_invalides"] == []
    libre = ch.controler("Le privé coûte jusqu'à 5 562 € par an.", VALS_ENS, None, IDS, PAR_ID)
    assert libre["chiffres_libres"]


def test_ensemble_inconnu_refuse():
    _, _, inv = ch.rendre(f"[[{ENS}#taux d'accès]]", VALS_ENS, IDS, PAR_ID)
    assert "ensemble inconnu" in inv[0]["motif"]


def test_pipeline_montre_l_identifiant_de_l_ensemble():
    class OutilsEns(OutilsFaux):
        def executer(self, nom, arguments, etat=None):
            return Resultat(texte="Sur les 245 formations de cette recherche : coût ...", ids=[SC, AIX],
                            valeurs=[dict(v) for v in VALS_ENS if v["id"] in (SC, AIX, ENS)], meta={"bornes": ENS})
    modele = ModeleFaux([_msg(appels=[("chercher_formations", {"types": ["bts"]})]),
                         _msg(f"Le privé coûte [[{ENS}#coût de scolarité annuel]].")])
    p = Pipeline(modele, outils=OutilsEns(), classifieur=FiltreFaux(), sommeil=lambda s: None, prompt="v9")
    r = p.repondre("Combien coûte un BTS privé ?", EtatConversation())
    assert f"[{ENS}]" in modele.recus[1]["messages"][-1]["content"]
    assert r["reponse"] == "Le privé coûte de 2 972 € à 5 562 € (sur les 245 formations de cette recherche, 30 renseignées)."
    assert r["trace"]["garantie_adosses"]


def test_sabotage_portee_absente_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "portee_absente")
    t = ch.rendre(f"Le privé coûte [[{ENS}#coût de scolarité annuel]].", VALS_ENS, IDS, PAR_ID)[0]
    assert "sur les 245 formations" not in t


def test_annee_d_un_jeton_date_ne_contredit_pas_les_autres():
    """Reprise de l'éclaireur du 28/10, V-INF-11.0 : « [[id#Taux d'accès]] (il était de [[id#Taux d'accès@2024]] en
    2024) » était refusé ; une année écrite sans jeton de cette année reste relevée."""
    ok = ("La licence [[psup:39214]] : taux d'accès [[psup:39214#Taux d'accès]] (il était de "
          "[[psup:39214#Taux d'accès@2024]] en 2024).")
    assert ch.valeurs_hors_phrase(ok, VALEURS) == []
    faux = "La licence [[psup:39214]] avait en 2024 un taux d'accès de [[psup:39214#Taux d'accès]]."
    assert "2024" in ch.valeurs_hors_phrase(faux, VALEURS)[0]["motif"]


def test_unite_jamais_redoublee():
    """Reprise de l'éclaireur du 28/10, V-INF-11.0 : « 56 places places », « va de part sans mention : de 32 à 36 % »."""
    assert rendu("Arles [[psup:39213]] : [[psup:39213#Places]] places.") == "Arles [[psup:39213]] : 50 places."
    assert rendu("Arles [[psup:39213]] : [[psup:39213#Places]].") == "Arles [[psup:39213]] : 50 places."
    assert rendu("Arles [[psup:39213]] : [[psup:39213#Taux d'accès]] %.") == "Arles [[psup:39213]] : 47 %."
    t = rendu("Le taux va [[plage:psup:39214,psup:39213|Taux d'accès]] selon le site.")
    assert t == "Le taux va de 44 à 47 % (sur ces 2 formations) selon le site."


def test_fourchette_apres_de_sans_redoublement():
    t = rendu("La part va de [[plage:psup:39214,psup:39213|Taux d'accès]] selon le site.")
    assert t == "La part va de 44 à 47 % (sur ces 2 formations) selon le site."
