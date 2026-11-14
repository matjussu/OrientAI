"""Lot v2l, C1 (V-SAN-10.0 du banc v2k ; décision de Jarvis du 13/10) : le modèle ne recevait aucune date, et se trompait
sur la rentrée d'un élève de terminale. Le code ajoute une note de date, calculée à l'heure de Paris, après le prompt
et le profil ; l'horloge est injectable et la date notée dans la trace. Hors ligne. Levier : ORIENTIA_SABOTAGE_V2 =
`sans_date` (la note disparaît)."""
from __future__ import annotations

from datetime import date

import pytest

from src.v2 import prompt as prompts
from src.v2 import routeur as rt
from src.v2.pipeline import EtatConversation, Pipeline
from tests.test_routeur_v2j import FiltreModele
from tests.test_v2 import ModeleFaux, OutilsFaux, _msg


@pytest.mark.parametrize("jour, annee, rentree", [
    (date(2026, 8, 31), "2025-2026", 2026),     # fin des vacances : la terminale de l'année finie entre en 2026
    (date(2026, 9, 1), "2026-2027", 2027),      # rentrée : nouvelle année scolaire
    (date(2026, 12, 31), "2026-2027", 2027),
    (date(2027, 1, 1), "2026-2027", 2027),      # changement d'année civile, même année scolaire
])
def test_note_date_aux_quatre_bornes(jour, annee, rentree):
    note = prompts.note_date(jour)
    assert f"année scolaire {annee}" in note
    assert f"entre dans le supérieur à la rentrée {rentree}" in note


def test_note_date_du_banc_v2k():
    assert prompts.note_date(date(2026, 10, 13)) == (
        "Repère de date (donné par le système) : nous sommes le 13 octobre 2026, année scolaire 2026-2027. Un élève "
        "en terminale cette année entre dans le supérieur à la rentrée 2027.")
    assert "le 1er septembre 2026" in prompts.note_date(date(2026, 9, 1))


def _systeme(date_du_jour):
    modele = ModeleFaux([_msg("Réponse.")])
    p = Pipeline(modele, outils=OutilsFaux(), classifieur=rt.RouteurV2j(client=FiltreModele()), sommeil=lambda s: None,
                 prompt="v7.1", date_du_jour=date_du_jour)
    r = p.repondre("bonjour, je suis en terminale", EtatConversation())
    return modele.recus[0]["messages"][0]["content"], r["trace"]


def test_note_apres_le_prompt_et_le_profil_et_date_dans_la_trace():
    contenu, trace = _systeme(lambda: date(2026, 10, 13))
    texte = prompts.TEXTES["v7.1"]
    assert contenu.startswith(texte)                       # le prompt reste en tête, à l'octet (préfixe du cache)
    assert contenu.index("Profil de l'élève") < contenu.index("Repère de date")
    assert contenu.endswith(prompts.note_date(date(2026, 10, 13)))
    assert trace["date_du_jour"] == "2026-10-13"


def test_sans_horloge_aucune_note():
    # Les versions antérieures (v2k et avant) ne passent pas d'horloge : message système inchangé.
    contenu, trace = _systeme(None)
    assert "Repère de date" not in contenu and "date_du_jour" not in trace


def test_sabotage_sans_date_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "sans_date")
    contenu, _ = _systeme(lambda: date(2026, 10, 13))
    assert "Repère de date" not in contenu


def test_horloge_par_defaut_heure_de_paris():
    from datetime import datetime, timezone
    from zoneinfo import ZoneInfo

    from src.v2.pipeline import date_de_paris
    # 31/12 à 23h30 UTC = 1er janvier à 00h30 à Paris.
    assert date_de_paris(lambda: datetime(2026, 12, 31, 23, 30, tzinfo=timezone.utc)) == date(2027, 1, 1)
    assert date_de_paris().isoformat() == datetime.now(ZoneInfo("Europe/Paris")).date().isoformat()


def test_la_fabrique_date_la_v2l_seulement_et_le_banc_fige_la_date(monkeypatch):
    from src.api import v2 as sv2

    class OutilsLot:
        conversation = fil = metiers_actif = metiers_v06 = lot_v2 = memoire = True

    monkeypatch.setenv("MISTRAL_API_KEY", "test")
    monkeypatch.delenv("ORIENTIA_DATE_FIGEE", raising=False)
    monkeypatch.setattr(sv2, "VERSION", "v2k")
    assert sv2.fabrique_mistral(OutilsLot())()[1].date_du_jour is None
    monkeypatch.setattr(sv2, "VERSION", "v2l")
    from src.v2.pipeline import date_de_paris
    assert sv2.fabrique_mistral(OutilsLot())()[1].date_du_jour is date_de_paris
    monkeypatch.setenv("ORIENTIA_DATE_FIGEE", "2026-10-13")
    assert sv2.fabrique_mistral(OutilsLot())()[1].date_du_jour() == date(2026, 10, 13)
    monkeypatch.setattr(sv2, "VERSION", "v2o")      # lot vitesse : la v2o garde la note de date de la v2l
    assert sv2.fabrique_mistral(OutilsLot())()[1].date_du_jour() == date(2026, 10, 13)
