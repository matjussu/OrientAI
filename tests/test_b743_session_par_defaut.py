"""B743 (décision de Jarvis, 30/11) : la liste de `chercher_formations` se range sur les places de la session de l'appel
(`bc.ordre_places`). Un appel sans session prend la session par défaut de `ChercherFormations` : elle doit porter des
places pour au moins la moitié des fiches post-bac, sinon l'ordre retombe sans bruit sur celui des ids. Mesure du 30/11
(base 9956b97769a3, `docs/couverture/train-2026-12-01/RAPPORT.md`, section 3) : en session 2026, 29 fiches sans chiffre
sur 29 dans la liste de B732, qui passe du rang 2 au rang 23. Témoin dans le même test : le même critère, sur une session
sans places, doit refuser. Base de travail par `V3B_BASE_TRAVAIL` ; sauté sans elle. Le repli dans `_ordre_de` est B747."""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path

import pytest

BASE = os.environ.get("V3B_BASE_TRAVAIL")
avec_base = pytest.mark.skipif(not BASE or not Path(BASE).is_file(), reason="V3B_BASE_TRAVAIL absente (aucune construction)")
SEUIL = 0.5


def part_avec_places(con, session: str) -> tuple[int, int]:
    """(fiches post-bac avec un nombre de places publié pour cette session, fiches post-bac). Post-bac : espaces
    Parcoursup (`psup`, `psup_app`), ceux que range `ordre_places`. Le champ est celui de l'ordre (`CHAMP_ORDRE`)."""
    from src.base_c.outils import CHAMP_ORDRE
    total = con.execute("SELECT count(*) FROM formation WHERE espace IN ('psup', 'psup_app')").fetchone()[0]
    avec = con.execute(
        "SELECT count(DISTINCT v.id) FROM valeur_lue v JOIN formation f ON f.id = v.id WHERE f.espace IN ('psup', 'psup_app') "
        "AND v.champ = ? AND v.session = ? AND v.statut = 'disponible' AND v.valeur_num IS NOT NULL",
        (CHAMP_ORDRE, session)).fetchone()[0]
    return avec, total


@avec_base
def test_la_session_par_defaut_porte_des_places():
    from src.v2.outils import ChercherFormations
    defaut = ChercherFormations.model_fields["session"].default
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    avec, total = part_avec_places(con, defaut)
    assert total > 1000, "trop peu de fiches post-bac : la base n'est pas une base de travail"
    assert avec >= SEUIL * total, f"session par défaut {defaut} : {avec} fiches avec places sur {total}"
    # Témoin : une session sans places (la campagne suivante, jamais publiée dans cette base) refuse le même critère.
    temoin = str(int(defaut) + 1)
    avec_t, _ = part_avec_places(con, temoin)
    assert avec_t < SEUIL * total, f"témoin {temoin} : le critère ne refuse rien"
