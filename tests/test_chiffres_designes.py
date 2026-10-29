"""Chiffres désignés (ordre 2026-10-28-0840, `src/v2/chiffres.py`, `docs/chiffres/CONCEPTION-chiffres-designes.md`).

Chaque garantie a son témoin rouge : le levier `ORIENTIA_SABOTAGE_V2` qui la casse fait échouer la propriété (règle 9).
Les 4 erreurs de fait des bancs (ETAT-DES-LIEUX, section 3) sont rejouées sur les valeurs réelles relevées dans leurs
traces (Saint-Charles et Aix, psup:39214 et psup:39213 ; Beaune et Semur, psup:23083 et psup:23085).
"""
from __future__ import annotations

import json
import re
from types import SimpleNamespace

import httpx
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
    """Jamais un nombre : un identifiant jamais rendu part avec sa phrase ; sinon, B285, le repère de la fiche."""
    texte, ecrites, invalides = ch.rendre(f"Voici {jeton}.", VALEURS, IDS, PAR_ID)
    assert ecrites == [] and motif in invalides[0]["motif"]
    servi = ch.retirer_fragments(texte)[0]
    if motif == "non_rendu":
        assert servi == ""
    else:
        assert servi.endswith(f"{ch.FICHE}.") and not re.search(r"\d", servi.replace("39214", ""))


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
    # B285 : la sienne parmi d'autres, ou aucune désignée, n'est pas suspecte : le code nommera, sans réécriture.
    deux = ch.controler("[[psup:39214]] et [[psup:39213]] : [[psup:39214#Taux d'accès]].", VALEURS, None, IDS, PAR_ID)
    assert "plusieurs" in deux["valeurs_a_nommer"][0]["motif"] and deux["valeurs_hors_phrase"] == []
    seule = ch.controler("Elle accepte [[psup:39214#Taux d'accès]] des candidats.", VALEURS, None, IDS, PAR_ID)
    assert "non désignée" in seule["valeurs_a_nommer"][0]["motif"] and seule["valeurs_hors_phrase"] == []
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
    assert "est dans une phrase qui désigne une autre formation" in modele.recus[2]["messages"][-1]["content"]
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


def test_jeton_date_suivi_de_son_annee_jamais_contredit():
    """B293, recette du lot du 29/10, bras C, V-INF-11.0 : le jeton de 2024 suivi de « en 2024 » était jugé contredit par
    le « 2025 » de la même proposition (phrase juste retirée). Un jeton daté suivi d'une autre année reste relevé."""
    ok = ("Aix [[psup:39214]] : une proposition a été faite à [[psup:39214#Taux d'accès]] des candidats en 2025, contre "
          "[[psup:39214#Taux d'accès@2024]] en 2024.")
    assert ch.valeurs_hors_phrase(ok, VALEURS) == []
    faux = ok.replace("@2024]] en 2024", "@2024]] en 2023")
    assert any("valeur de 2024" in r["motif"] for r in ch.valeurs_hors_phrase(faux, VALEURS))


def test_jeton_date_suivi_de_son_annee_levier(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "annee_propre_contredite")
    ok = ("Aix [[psup:39214]] : une proposition a été faite à [[psup:39214#Taux d'accès]] des candidats en 2025, contre "
          "[[psup:39214#Taux d'accès@2024]] en 2024.")
    assert ch.valeurs_hors_phrase(ok, VALEURS) != []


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


# ── B285 : secours sans perte ─────────────────────────────────────────────────────────────────

def test_b285_valeur_hors_proposition_nommee_par_le_code():
    t, noms = ch.nommer("## Licences\n- Elle accepte [[psup:39213#Taux d'accès]] des candidats.", VALEURS, IDS, PAR_ID)
    assert t.splitlines()[1] == ("- Elle accepte [[psup:39213#Taux d'accès]] des candidats "
                                 "(Aix-Marseille Université - Site d'Aix-en-Provence (Montperrin)).")
    assert noms == [{"id": AIX, "nom": "Aix-Marseille Université - Site d'Aix-en-Provence (Montperrin)"}]


def test_b285_nom_hors_des_parentheses_du_modele_et_apres_chaque_formation():
    t = ch.nommer("- Places : (10 places, taux d'accès [[psup:39213#Taux d'accès]]).", VALEURS, IDS, PAR_ID)[0]
    assert t == ("- Places : (10 places, taux d'accès [[psup:39213#Taux d'accès]]) "
                 "(Aix-Marseille Université - Site d'Aix-en-Provence (Montperrin)).")
    deux = ch.nommer("Taux d'accès : [[psup:39214#Taux d'accès]] et [[psup:39213#Taux d'accès]].", VALEURS, IDS,
                     PAR_ID)[0]
    # plusieurs formations : en fin de proposition, dans l'ordre, jamais au milieu de la phrase (Jarvis, 29/10)
    assert deux == ("Taux d'accès : [[psup:39214#Taux d'accès]] et [[psup:39213#Taux d'accès]] (dans l'ordre : "
                    "Aix-Marseille Université - Site de Marseille Saint Charles ; Aix-Marseille Université - Site "
                    "d'Aix-en-Provence (Montperrin)).")


def test_b285_proposition_deja_juste_inchangee():
    t = "La licence [[psup:39214]] accepte [[psup:39214#Taux d'accès]] des candidats."
    assert ch.nommer(t, VALEURS, IDS, PAR_ID) == (t, [])


def test_sabotage_nom_secours_autre_formation_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "nom_secours_autre_formation")
    t = ch.nommer("Elle accepte [[psup:39213#Taux d'accès]] des candidats.", VALEURS, IDS, PAR_ID)[0]
    assert "Saint Charles" in t and "Aix-en-Provence" not in t


class ModeleEcheance(ModeleFaux):
    """La réécriture (3e appel) dépasse le temps : `httpx.TimeoutException`, que le pipeline change en échéance sans
    la rejouer (P1 du lot C), puis secours sur le brouillon."""
    def complete(self, **kw):
        if len(self.recus) == 2:
            self.recus.append(kw)
            raise httpx.ReadTimeout("échéance pendant la réécriture")
        return super().complete(**kw)


def _tour_saint_charles(echeance):
    """Témoin de Jarvis : la valeur d'Aix dans une phrase qui désigne Saint-Charles reste retirée, avec et sans
    échéance pendant la réécriture."""
    brouillon = _msg("La licence de Saint-Charles [[psup:39214]] est demandée : elle accepte [[psup:39213#Taux d'accès]] "
                     "des candidats. Elle accepte aussi [[psup:39214#Places]] étudiants. Bon courage.")
    reponses = [_msg(appels=[("lire_fiche", {"ids": [SC, AIX]})]), brouillon]
    modele = ModeleEcheance(reponses) if echeance else ModeleFaux(reponses + [brouillon])
    p = Pipeline(modele, outils=OutilsFaux(), classifieur=FiltreFaux(), sommeil=lambda s: None, prompt="v9")
    return p.repondre("Une licence info près de Marseille ?", EtatConversation())


@pytest.mark.parametrize("echeance", [False, True])
def test_b285_saint_charles_reste_retiree_avec_et_sans_echeance(echeance):
    r = _tour_saint_charles(echeance)
    assert (r["trace"].get("secours") == "brouillon") is echeance
    assert "47" not in r["reponse"] and "accepte 47" not in r["reponse"]
    # la phrase juste qui suit (valeur hors proposition, sans autre formation désignée) est gardée et nommée
    assert "Elle accepte aussi 60 places étudiants (Aix-Marseille Université - Site de Marseille Saint Charles)." \
        in r["reponse"]
    assert r["trace"]["garantie_adosses"]


def test_b285_secours_ne_retire_aucune_phrase_prouvee_par_son_identifiant():
    """Échéance pendant la réécriture : le brouillon est servi ; ses valeurs hors proposition sont nommées, son jeton
    invalide devient le repère de la fiche ; aucune phrase n'est retirée."""
    modele = ModeleEcheance([_msg(appels=[("lire_fiche", {"ids": [SC, AIX]})]),
                             _msg("## Licences à Marseille\n- Taux d'accès : [[psup:39214#Taux d'accès]].\n"
                                  "- Salaire : [[psup:39214#Salaire de rêve]].")])
    p = Pipeline(modele, outils=OutilsFaux(), classifieur=FiltreFaux(), sommeil=lambda s: None, prompt="v9")
    r = p.repondre("Une licence info près de Marseille ?", EtatConversation())
    assert r["trace"]["secours"] == "brouillon" and not r["trace"].get("phrases_retirees")
    assert "- Taux d'accès : 44 % (Aix-Marseille Université - Site de Marseille Saint Charles)." in r["reponse"]
    assert f"- Salaire : {ch.FICHE}." in r["reponse"]
    assert r["trace"]["chiffres_designes"]["noms_ecrits"][0]["id"] == SC


# ── Jeton de citation (réserve de Jarvis du 28/10) ────────────────────────────────────────────

EPITA, EFREI = "psup:48341", "psup:31867"
TEXTE_OUTIL = (
    "[fiche psup:48341] Formation Bac + 3 | EPITA Paris | Le Kremlin-Bicêtre (Val-de-Marne) | Privé\n"
    "- Frais de scolarité du cycle : 30260 euros (2024, S3). Définition : Frais de scolarité du cycle\n"
    "- Texte publié par la source : 30260 euros en 2024 (10400 euros en 1re année, 9900 euros en 2e et 3 années) "
    "(2024, S3). Définition : Texte publié par la source (détail du coût)\n"
    "[fiche psup:31867] Formation Bac + 3 | EFREI Paris | Villejuif | Privé\n"
    "- Frais de scolarité du cycle : 26500 euros (2025, S3). Définition : Frais de scolarité du cycle\n"
    "Sources : S1 MESR (SIES), jeu fr-esr-parcoursup-apprentissage ; S3 Onisep, Idéo-Actions de formation initiale, "
    "univers enseignement supérieur")
PAR_ID_C = {EPITA: {"id": EPITA, "intitule": "Formation Bac + 3", "etablissement": "EPITA Paris",
                    "commune": "Le Kremlin-Bicêtre"},
            EFREI: {"id": EFREI, "intitule": "Formation Bac + 3", "etablissement": "EFREI Paris", "commune": "Villejuif"}}


def _citer(texte, textes=(TEXTE_OUTIL,)):
    return ch.rendre(texte, [], [EPITA, EFREI], PAR_ID_C, list(textes))


def test_citation_recopie_le_texte_a_l_octet_avec_sa_source():
    t, ecrites, invalides = _citer("Frais du cycle : [[psup:48341#Texte publié par la source]].")
    assert t == ("Frais du cycle : « 30260 euros en 2024 (10400 euros en 1re année, 9900 euros en 2e et 3 années) » "
                 "(selon l'Onisep, EPITA Paris, 2024).")
    assert ecrites == [] and invalides == []


def test_citation_d_une_fiche_sans_texte_refusee():
    """Témoin de Jarvis : la citation dont l'identifiant ne correspond pas à la fiche du texte est refusée (l'Efrei n'a
    pas de texte publié dans la sortie ; celui de l'EPITA, juste au-dessus, ne lui est jamais prêté)."""
    t, _, invalides = _citer("Frais : [[psup:31867#Texte publié par la source]].")
    assert "aucun texte publié" in invalides[0]["motif"] and t == f"Frais : {ch.FICHE}." and "30260" not in t


def test_sabotage_citation_autre_fiche_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "citation_autre_fiche")
    assert "30260" in _citer("Frais : [[psup:31867#Texte publié par la source]].")[0]


def test_citation_longue_coupee_a_la_phrase_du_premier_montant():
    long = TEXTE_OUTIL.replace("9900 euros en 2e et 3 années)", "9900 euros en 2e et 3 années). " + "Détail. " * 40 + ")")
    t = _citer("[[psup:48341#Texte publié par la source]]", [long])[0]
    assert t.startswith("« 30260 euros en 2024 (10400 euros en 1re année, 9900 euros en 2e et 3 années). […] »")


def test_citation_hors_regle_de_proposition_et_non_lue_par_les_controles():
    v = ch.controler("Frais : [[psup:48341#Texte publié par la source]].", [], None, [EPITA], PAR_ID_C, [TEXTE_OUTIL])
    assert v["valeurs_hors_phrase"] == v["valeurs_a_nommer"] == v["chiffres_libres"] == v["jetons_invalides"] == []


def test_pipeline_citation_rendue_apres_les_controles():
    class OutilsCitation(OutilsFaux):
        par_id = PAR_ID_C

        def executer(self, nom, arguments, etat=None):
            return Resultat(texte=TEXTE_OUTIL, ids=[EPITA, EFREI], valeurs=[])
    modele = ModeleFaux([_msg(appels=[("lire_fiche", {"ids": [EPITA]})]),
                         _msg("**EPITA** [[psup:48341]]\n- Frais du cycle : [[psup:48341#Texte publié par la source]].")])
    p = Pipeline(modele, outils=OutilsCitation(), classifieur=FiltreFaux(), sommeil=lambda s: None, prompt="v9")
    r = p.repondre("Combien coûte l'EPITA ?", EtatConversation())
    assert len(modele.recus) == 2                         # aucune réécriture
    assert "« 30260 euros en 2024 (10400 euros en 1re année" in r["reponse"]
    assert "(selon l'Onisep, EPITA Paris, 2024)" in r["reponse"] and r["trace"]["chiffres_designes"]["citations"] == 1


# ── B281 à B283 : chiffres libres lus ou exemptés (reprise de l'éclaireur du 28/10) ───────────

def test_b281_fraction_apres_de_ses_lue():
    t = "La licence [[psup:39214]] : un tiers de ses admis viennent d'un bac technologique."
    assert ch.controler(t, VALEURS, None, IDS, PAR_ID)["chiffres_libres"]
    assert ch.controler(t.replace("de ses", "des"), VALEURS, None, IDS, PAR_ID)["chiffres_libres"]   # déjà lu avant


def test_sabotage_fraction_de_ses_ignoree_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "fraction_de_ses_ignoree")
    t = "La licence [[psup:39214]] : un tiers de ses admis viennent d'un bac technologique."
    assert ch.controler(t, VALEURS, None, IDS, PAR_ID)["chiffres_libres"] == []


ELEVE_9_SUR_10 = [(90.0, "frac~:1")]       # vf.chiffres_eleve(["On m'a dit que 9 diplômés sur 10 ont un emploi"])


def test_b283_fraction_redite_de_l_eleve_exemptee_et_fraction_inventee_relevee():
    from src.v2 import verificateur as vf
    assert vf.chiffres_eleve(["On m'a dit que 9 diplômés sur 10 ont un emploi, c'est vrai ?"]) == ELEVE_9_SUR_10
    redite = "Non, pas neuf sur dix ; si tu as lu « 90 % », c'est une autre mesure."
    assert ch.libres(redite, VALEURS, ELEVE_9_SUR_10) == []
    inventee = "Non, plutôt sept sur dix."
    assert ch.libres(inventee, VALEURS, ELEVE_9_SUR_10)                       # l'élève n'a pas dit 7 sur 10
    assert ch.libres(redite, VALEURS, [])                                       # ni rien


def test_sabotage_fraction_eleve_large_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "fraction_eleve_large")
    assert ch.libres("Non, plutôt sept sur dix.", VALEURS, ELEVE_9_SUR_10) == []


def test_b282_compte_de_voeux_egal_aux_formations_listees_exempte():
    vals = VALEURS + [V("psup:26835", "taux_acces@2025", 30, "pct", "Taux d'accès"),
                      V("psup:26838", "taux_acces@2025", 40, "pct", "Taux d'accès")]
    ids = IDS + ["psup:26835", "psup:26838"]
    juste = "Je trouve 3 vœux de licence, aux taux d'accès [[plage:psup:26835,psup:26838,psup:39214|Taux d'accès]]."
    assert ch.controler(juste, vals, None, ids, PAR_ID)["chiffres_libres"] == []
    faux = juste.replace("3 vœux", "4 vœux")                                    # ne compte pas ce qui est listé
    assert ch.controler(faux, vals, None, ids, PAR_ID)["chiffres_libres"]
    assert ch.controler("Cette licence reçoit 3 vœux par place.", vals, None, ids, PAR_ID)["chiffres_libres"]


def test_sabotage_compte_voeux_large_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "compte_voeux_large")
    assert ch.controler("Cette licence reçoit 3 vœux par place.", VALEURS, None, IDS, PAR_ID)["chiffres_libres"] == []


# ── Lot du vérificateur (décision de Jarvis du 29/10, après l'éclaireur ciblé) : portée et forme ─────

MIAGE, MATHS = "mm:1602749UV67P", "psup:19305"
PAR_ID_P = dict(PAR_ID, **{
    MIAGE: {"id": MIAGE, "intitule": "Master MIAGE", "etablissement": "Université Toulouse Capitole",
            "commune": "Toulouse", "type": "master", "espace": "mm"},
    MATHS: {"id": MATHS, "intitule": "Licence - Portail Portail Mathématiques et applications",
            "etablissement": "Université de Rennes (EPE)", "commune": "Rennes", "type": "licence", "espace": "psup"}})
VALEURS_P = VALEURS + [   # valeurs réelles relevées dans les traces de l'éclaireur ciblé (PIE-02.0, V-MAT-02.0)
    V(MIAGE, "insertion_nationale_emploi_salarie_fr", 65.12, "pct", "Emploi salarié en France à 12 mois, chiffre "
      "national (toutes les formations de cette mention en France)", portee="nationale", source="insersup"),
    V(MATHS, "insertion_nationale_poursuivants", 2688, "effectif", "Diplômés qui poursuivent leurs études, chiffre "
      "national (toutes les formations de cette mention en France)", portee="nationale", source="insersup"),
    V(MATHS, "insertion_nationale_sortants", 193, "effectif", "Diplômés sortis des études, chiffre national (toutes "
      "les formations de cette mention en France)", portee="nationale", source="insersup"),
    V(SC, "insertion.taux_emploi_12m", 70, "pct", "Insertion, taux d'emploi à 12 mois (InserJeunes, BTS SN "
      "(prédécesseur))", portee="predecesseur")]
IDS_P = IDS + [MIAGE, MATHS]
PHRASES_NATIONALES = [   # recopiées à l'octet des brouillons servis (RAPPORT de l'éclaireur ciblé, section 3)
    "- À l'échelle nationale, toutes les MIAGE de France : [[mm:1602749UV67P#Emploi salarié en France à 12 mois, "
    "chiffre national]] en emploi salarié en France à 12 mois (diplômés 2024, chiffre national).",
    "Et nationalement, c'est surtout une étape : [[psup:19305#Diplômés qui poursuivent leurs études, chiffre national "
    "(toutes les formations de cette mention en France)]] diplômés poursuivent leurs études, contre [[psup:19305#"
    "Diplômés sortis des études, chiffre national (toutes les formations de cette mention en France)]] sortis des "
    "études (promotion 2024, chiffre national)."]


@pytest.mark.parametrize("phrase", PHRASES_NATIONALES)
def test_chiffre_national_jamais_nomme_ni_soumis_a_la_regle(phrase):
    assert ch.nommer(phrase, VALEURS_P, IDS_P, PAR_ID_P) == (phrase, [])
    v = ch.controler(phrase, VALEURS_P, None, IDS_P, PAR_ID_P)
    assert v["valeurs_hors_phrase"] == v["valeurs_a_nommer"] == []


def test_sabotage_portee_nationale_nommee_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "portee_nationale_nommee")
    assert "(Université Toulouse Capitole)" in ch.nommer(PHRASES_NATIONALES[0], VALEURS_P, IDS_P, PAR_ID_P)[0]


def test_insertion_de_la_formation_nommee_predecesseur_jamais():
    """Raffinement validé par Jarvis (29/10) : InserSup de la mention dans l'établissement (sans portée, `insertion.*`)
    est le chiffre de la formation ; l'insertion du prédécesseur ne se nomme jamais, sa paire reste à prouver."""
    t, noms = ch.nommer("Salaire médian : [[psup:39214#salaire net mensuel médian à 12 mois]].", VALEURS_P, IDS_P,
                        PAR_ID_P)
    assert noms and noms[0]["id"] == SC
    pred = "Pour l'ancien BTS : [[psup:39214#taux d'emploi à 12 mois]]."
    assert ch.nommer(pred, VALEURS_P, IDS_P, PAR_ID_P) == (pred, [])
    assert ch.controler(pred, VALEURS_P, None, IDS_P, PAR_ID_P)["valeurs_hors_phrase"]      # suspecte : réécriture
    # même quand le bloc parle de sa formation (V-INF-03.0, Bréquigny) : B292, la tolérance du bloc acceptait en silence
    # 11,0 % des paires fausses fabriquées ; la paire reste à prouver dans sa proposition
    bloc = "- À Saint-Charles [[psup:39214]], pour l'ancien BTS ; [[psup:39214#taux d'emploi à 12 mois]] en emploi."
    assert ch.controler(bloc, VALEURS_P, None, IDS_P, PAR_ID_P)["valeurs_hors_phrase"]
    assert ch.nommer(bloc, VALEURS_P, IDS_P, PAR_ID_P) == (bloc, [])


BLOC = ("## Saint-Charles\n- La licence [[psup:39214]] est demandée.\n- Elle accepte [[psup:39214#Taux d'accès]] des "
        "candidats.\n- Elle ouvre [[psup:39214#Places]].")


def test_un_nom_a_chaque_proposition_meme_dans_le_bloc_de_sa_formation():
    """B292 (29/10) : « un nom par bloc » acceptait en silence 11,0 % des paires fausses fabriquées (0 avec un nom par
    proposition) ; la règle est retirée, ce témoin empêche son retour."""
    t, noms = ch.nommer(BLOC, VALEURS, IDS, PAR_ID)
    assert [n["id"] for n in noms] == [SC, SC]
    assert t.endswith("- Elle ouvre [[psup:39214#Places]] (Aix-Marseille Université - Site de Marseille Saint Charles).")


def test_forme_orale_suivie_de_son_nom():
    t = rendu("[[psup:39214]] : c'est plutôt [[psup:39214#Taux d'accès@2024~]] des candidats.")
    assert t == "[[psup:39214]] : c'est plutôt 2 candidats sur 5."
    assert rendu("[[psup:39214]] : [[psup:39214#Taux d'accès@2024~]] des lycéens.") == "[[psup:39214]] : 40 % des lycéens."
    assert rendu("[[psup:39214]] : [[psup:39214#Taux d'accès@2024~]] ont reçu une proposition.") == (
        "[[psup:39214]] : 2 sur 5 ont reçu une proposition.")


def test_sabotage_fraction_des_brute_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "fraction_des_brute")
    assert "2 sur 5 des candidats" in rendu("[[psup:39214]] : c'est plutôt [[psup:39214#Taux d'accès@2024~]] des candidats.")


DEFI, EPITA1, EPITA2 = "psup:19164", "psup:48340", "psup:48341"
PAR_ID_N = dict(PAR_ID_P, **{
    DEFI: {"id": DEFI, "intitule": "Licence - Mathématiques - Parcours DEFI Mathématiques",
           "etablissement": "Université de Rennes (EPE)", "commune": "Rennes", "type": "licence", "espace": "psup"},
    EPITA1: {"id": EPITA1, "intitule": "Formation Bac + 3", "etablissement": "EPITA Paris",
             "commune": "Le Kremlin-Bicêtre", "type": "ecole_ingenieur", "espace": "psup", "apprentissage": 0},
    EPITA2: {"id": EPITA2, "intitule": "Formation Bac + 3", "etablissement": "EPITA Paris",
             "commune": "Le Kremlin-Bicêtre", "type": "ecole_ingenieur", "espace": "psup", "apprentissage": 0}})
VALEURS_N = VALEURS_P + [V(DEFI, "places@2025", 48, "places", "Places"), V(MATHS, "places@2025", 175, "places", "Places"),
                         V(EPITA1, "places@2025", 95, "places", "Places"), V(EPITA2, "places@2025", 20, "places", "Places")]
IDS_N = IDS_P + [DEFI, EPITA1, EPITA2]


def test_nom_distinctif_plus_court_que_le_nom_complet():
    """V-MAT-02.1 : le parcours DEFI et le portail partagent leur nom court ; le code écrit ce qui les distingue."""
    t = ("Le portail [[psup:19305]] est ouvert. Le parcours, lui, offre [[psup:19164#Places]].")
    rendu_n, noms = ch.nommer(t, VALEURS_N, IDS_N, PAR_ID_N)
    assert noms == [{"id": DEFI, "nom": "Parcours DEFI Mathématiques, Université de Rennes (EPE)"}]


def test_nom_ambigu_jamais_ecrit_la_valeur_suit_la_regle_stricte():
    """Deux fiches EPITA aux attributs publics identiques (mesure du 29/10 : 43 formations sur 2 108) : aucun nom ne
    les sépare ; le code n'en écrit aucun, et la valeur hors proposition est suspecte (réécriture, puis retrait)."""
    t = "L'EPITA a deux entrées [[psup:48340]] et [[psup:48341]]. La seconde offre [[psup:48341#Places]]."
    assert ch.noms_ambigus(t, PAR_ID_N) == {EPITA1, EPITA2}
    assert ch.nommer(t, VALEURS_N, IDS_N, PAR_ID_N) == (t, [])
    v = ch.controler(t, VALEURS_N, None, IDS_N, PAR_ID_N)
    assert v["valeurs_a_nommer"] == [] and "ambigu" in v["valeurs_hors_phrase"][0]["motif"]


def test_sabotage_nom_ambigu_ecrit_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "nom_ambigu_ecrit")
    t = "L'EPITA a deux entrées [[psup:48340]] et [[psup:48341]]. La seconde offre [[psup:48341#Places]]."
    assert ch.nommer(t, VALEURS_N, IDS_N, PAR_ID_N)[1]


SERIE_PLACES = [V(SC, "places@2023", 60, "places", "Places"), V(SC, "places@2024", 60, "places", "Places")]
DEPUIS = "Saint-Charles [[psup:39214]] : [[psup:39214#Places]], inchangées depuis 2023."


def test_b302_depuis_une_annee_serie_constante_pas_de_contradiction():
    """Éclaireur 2 de la voie (b), 29/10, V-INF-13.0 : « 104 places, inchangées depuis 2023 », juste (104 en 2023, 2024
    et 2025), était relevé « année écrite 2023, valeur de 2025 »."""
    assert ch.valeurs_hors_phrase(DEPUIS, VALEURS + SERIE_PLACES) == []


@pytest.mark.parametrize("serie", [
    [V(SC, "places@2023", 60, "places", "Places"), V(SC, "places@2024", 55, "places", "Places")],   # une année diffère
    [V(SC, "places@2023", 60, "places", "Places")]])                                             # une année manque
def test_b302_depuis_une_annee_serie_non_constante_reste_relevee(serie):
    assert any("valeur de 2025" in r["motif"] for r in ch.valeurs_hors_phrase(DEPUIS, VALEURS + serie))


def test_b302_levier(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "depuis_annee_contredite")
    assert any("valeur de 2025" in r["motif"] for r in ch.valeurs_hors_phrase(DEPUIS, VALEURS + SERIE_PLACES))
