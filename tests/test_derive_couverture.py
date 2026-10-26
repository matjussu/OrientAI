"""B137, décision de Matteo 13521 (26/10, option B) : T-DERIVE rougit tant qu'un fait de la base est hors de la référence
de dérive. Base minimale en mémoire, aucune donnée du dépôt : la couverture complète est verte, un fait ajouté hors de la
référence la fait rougir (témoin), et la réécriture par le geste nommé la remet au vert."""
import sqlite3
from types import SimpleNamespace

from src.collect import graphe_debouches as gd

COLONNES = ("fait_id", "source_id", "millesime", "portee", "indicateur", "horizon_mois", "valeur_num", "valeur_texte",
            "non_diffuse", "unite")


def _base(faits):
    con = sqlite3.connect(":memory:")
    con.execute(f"CREATE TABLE fait ({', '.join(COLONNES)})")
    con.executemany(f"INSERT INTO fait VALUES ({', '.join('?' * len(COLONNES))})", faits)
    return con


def _refs(con, tmp_path):
    cible = tmp_path / "derive_reference.csv"
    gd.ecrire_reference_derive(con, cible)
    return SimpleNamespace(derive=gd.lire_csv(cible), acquittements=[])


F1 = (1, "insersup", "2024", "m-1", "taux_emploi_salarie_fr", 12, 63.8, None, 0, "%")
F2 = (2, "insersup", "2024", "m-2", "taux_emploi_salarie_fr", 12, 71.0, None, 0, "%")


def test_couverture_complete_verte(tmp_path):
    con = _base([F1, F2])
    assert gd.controle_derive(con, _refs(con, tmp_path)) == []


def test_fait_hors_reference_rougit_puis_le_geste_remet_au_vert(tmp_path):
    con = _base([F1])
    refs = _refs(con, tmp_path)
    con.execute(f"INSERT INTO fait VALUES ({', '.join('?' * len(COLONNES))})", F2)
    fautes = gd.controle_derive(con, refs)
    assert fautes and fautes[0][0] == "couverture" and fautes[0][1].startswith("1 faits sur 2 hors"), fautes
    assert gd.controle_derive(con, _refs(con, tmp_path)) == []
