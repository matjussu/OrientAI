"""Lot v2l, C2 (a) (V-SAN-02.0 du banc v2k ; décision de Jarvis du 13/10) : une absence ne s'affirme pas quand des
formations trouvées n'ont pas été lues. `motif_incomplet` ne regardait que la troncature des recherches : à Lille,
13 options trouvées en entier, 10 lues, et aucun motif sans la première recherche (tronquée) du tour. Hors ligne.
Levier : ORIENTIA_SABOTAGE_V2 = `motif_lecture_ignore`."""
from __future__ import annotations

from src.v2 import verificateur as vf

# Forme réelle des outils du tour V-SAN-02.0 (banc v2k), sans la première recherche « PASS » tronquée.
LILLE = ["psup:27163", "psup:29178", "psup:29179", "psup:29180", "psup:29181", "psup:29183", "psup:29184",
         "psup:29185", "psup:29186", "psup:29697", "psup:29705", "psup:30027", "psup:36433"]
LUS = ["psup:27163", "psup:29178", "psup:29179", "psup:29181", "psup:29183", "psup:29184", "psup:29185", "psup:29186",
       "psup:29697", "psup:30027"]


def trouver(ids, tronque=False, texte="PASS santé"):
    return {"nom": "trouver_formation", "execute": True, "erreur": None, "ids_rendus": ids, "arguments": {"texte": texte},
            "meta": {"tronque": tronque, "nb_candidats": len(ids), "montres": len(ids)}}


def lire(ids):
    return {"nom": "lire_fiche", "execute": True, "erreur": None, "ids_rendus": ids, "valeurs": [], "meta": {}}


def test_lille_options_trouvees_non_lues_donnent_un_motif():
    motif = vf.motif_incomplet([trouver(LILLE), lire(LUS[:5]), lire(LUS[5:])])
    assert motif == ("3 formations trouvées par trouver_formation « PASS santé » n'ont pas été lues "
                     "(psup:29180, psup:29705, psup:36433)")


def test_une_raison_par_recherche_les_bonnes_fiches_nommees():
    # Le tour réel : la 1re recherche « PASS » (10 PASS d'ailleurs, tronquée) ne doit pas masquer les 3 de Lille.
    autres = [f"psup:2662{k}" for k in range(10)]
    motif = vf.motif_incomplet([trouver(autres, tronque=True, texte="PASS"), trouver(LILLE), lire(LUS)])
    assert "« PASS santé » n'ont pas été lues (psup:29180, psup:29705, psup:36433)" in motif


def test_sabotage_motif_lecture_ignore_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "motif_lecture_ignore")
    assert vf.motif_incomplet([trouver(LILLE), lire(LUS)]) is None


def test_tout_lu_aucun_motif():
    assert vf.motif_incomplet([trouver(LILLE), lire(LILLE)]) is None


def test_chiffres_rendus_par_une_autre_recherche_valent_lecture():
    # chercher_formations rend les chiffres de chaque formation listée : elle est vue sans lire_fiche.
    liste = {"nom": "chercher_formations", "execute": True, "erreur": None, "ids_rendus": ["psup:36433"],
             "valeurs": [{"id": "psup:36433", "valeur": 6.0, "unite": "pct", "cle": "taux_acces@2025"}],
             "meta": {"tronque": False, "nb_resultats": 1}}
    motif = vf.motif_incomplet([trouver(LILLE), lire(LUS), liste])
    assert motif == ("2 formations trouvées par trouver_formation « PASS santé » n'ont pas été lues "
                     "(psup:29180, psup:29705)")


def test_motifs_anciens_inchanges_et_outils_sans_ids():
    assert vf.motif_incomplet([{"nom": "lire_fiche", "execute": True, "erreur": None, "meta": {}}]) is None
    tronque = vf.motif_incomplet([{"nom": "trouver_formation", "execute": True, "meta": {"tronque": True, "montres": 10}}])
    assert tronque == "trouver_formation a montré 10 candidats, d'autres ne sont pas montrés"


def test_lille_la_phrase_d_absence_est_reecrite_avec_le_motif():
    # Avec le motif, l'absence relevée nomme les fiches à lire (message de réécriture du vérificateur).
    motif = vf.motif_incomplet([trouver(LILLE), lire(LUS)])
    phrase = "Dans les données officielles, aucun PASS de Lille n'affiche 6 %."
    msg = vf.message_reecriture([], [], vf.absences(phrase), motif)
    assert "psup:36433" in msg and phrase in msg


# ── C2 (b) : absence d'une valeur ──────────────────────────────────────────────────────────────
PHRASE_LILLE = "Rassure-toi : ce chiffre de 6 % ne correspond à rien de ce que je trouve."


def test_lille_absence_d_une_valeur_prise():
    assert vf.absences(PHRASE_LILLE) == [PHRASE_LILLE]


def test_sabotage_absence_valeur_laisse_passer_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "absence_valeur_laisse_passer")
    assert vf.absences(PHRASE_LILLE) == []


def test_ce_que_le_prompt_demande_n_est_pas_une_absence():
    for ph in ("Le taux d'accès de cette formation n'est pas publié.",
               "Je ne trouve pas le salaire de sortie de cette formation : regarde l'enquête de l'université.",
               "Aucun chiffre d'insertion n'est disponible pour ce BTS."):
        assert vf.absences(ph) == []


def test_lille_de_bout_en_bout_motif_et_absence():
    # Le tour réel de V-SAN-02.0 sans sa recherche tronquée : avant le lot v2l, ni motif ni phrase prise.
    motif = vf.motif_incomplet([trouver(LILLE), lire(LUS)])
    assert motif and vf.absences(PHRASE_LILLE) == [PHRASE_LILLE]
