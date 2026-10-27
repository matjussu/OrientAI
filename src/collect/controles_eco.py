"""Contrôles bloquants du lot 1 éco-gestion (ordre 2026-10-22-1450, contrat docs/domaines/eco_gestion/, section 7).

- T-ECO-PERIMETRE : les fiches du domaine (Parcoursup, apprentissage, MonMaster) sont exactement celles de la liste
  attendue (`eco_perimetre_lot1.csv`, tirée de l'oracle du 22/10, indépendant de la table A), et toute fiche de la
  liste est dans la base, quel que soit son domaine (7 y sont déjà par une règle plus haute de la table A).
- T-ECO-RECOUVREMENT : chaque fiche de la base d'avant (`eco_domaines_avant.csv`, base de prod 8f1827b322de) est
  encore là avec le même domaine, sauf les changements décidés (`eco_changements_domaine.csv`), qui doivent avoir lieu.
- T-ECO-AFFICHAGE : toute fiche du domaine a au moins un rangement principal affiché « Économie et gestion » (ajouté
  le 22/10 : T-ECO-ANCIENNES a trouvé 7 licences de gestion en apprentissage rangées « Informatique » par la règle par
  défaut des fiches « autre », qu'aucun contrôle ne voyait).
- T-ECO-METIER : aucun lien métier exposé (statut exact_code ou valide) depuis un diplôme qu'atteint une fiche du
  domaine sans que sa référence relue le permette (R4 du contrat Métiers ; rejets R1 compris).

Leviers (`ORIENTIA_SABOTAGE_C`, contrat de la base, section 11.6), joués sur la base provisoire avant les contrôles :
`eco_perimetre_dcg_absent`, `eco_perimetre_hors_liste`, `eco_recouvrement`, `eco_affichage_hors_domaine`,
`eco_metier_rejete_expose`.
"""
from __future__ import annotations

import sqlite3

SABOTAGES = {
    "eco_perimetre_dcg_absent": "T-ECO-PERIMETRE : les DCG (règle E07) retirés de la base",
    "eco_perimetre_hors_liste": "T-ECO-PERIMETRE : un BTS MCO du lot 2 entré dans la base en éco-gestion",
    "eco_recouvrement": "T-ECO-RECOUVREMENT : une licence d'informatique de la base d'avant passée en éco-gestion",
    "eco_affichage_hors_domaine": "T-ECO-AFFICHAGE : le principal d'une licence de gestion pointé vers le secteur Informatique",
    "eco_metier_rejete_expose": "T-ECO-METIER : un métier retiré par R1 (13393) rendu valide depuis une mention éco",
}


def saboter(con: sqlite3.Connection, nom: str) -> None:
    un = lambda sql, *a: con.execute(sql, a).fetchone()  # noqa: E731
    if nom == "eco_perimetre_dcg_absent":
        con.execute("DELETE FROM formation WHERE domaine_regle = 'E07'")
    elif nom == "eco_perimetre_hors_liste":
        # Une copie d'une fiche du domaine sous l'identifiant d'un BTS : la ligne entre, la liste ne la connaît pas.
        modele = un("SELECT id FROM formation WHERE domaine = 'eco_gestion' AND espace = 'psup' ORDER BY id")[0]
        cols = [r[1] for r in con.execute("PRAGMA table_info(formation)")]
        sel = ", ".join("'psup:9999999'" if c == "id" else "'bts'" if c == "type" else c for c in cols)
        con.execute(f"INSERT INTO formation ({', '.join(cols)}) SELECT {sel} FROM formation WHERE id = ?", (modele,))
    elif nom == "eco_recouvrement":
        fid = un("SELECT id FROM formation WHERE domaine = 'informatique' AND type = 'licence' ORDER BY id")[0]
        con.execute("UPDATE formation SET domaine = 'eco_gestion' WHERE id = ?", (fid,))
    elif nom == "eco_affichage_hors_domaine":
        de = un("SELECT f.id FROM formation f WHERE f.domaine_regle = 'E02' AND f.filiere = 'Gestion' ORDER BY f.id")[0]
        con.execute("UPDATE lien SET vers = 'dom:sise:sect:14' WHERE de = ? AND nature = 'rangee_dans' AND role = "
                    "'principal'", (de,))
    elif nom == "eco_metier_rejete_expose":
        de, vers = un("""SELECT l.de, l.vers FROM lien l WHERE l.nature = 'accessible_avec' AND l.statut = 'rejete'
            AND l.relu_le = '2026-10-22' ORDER BY l.de, l.vers""")
        con.execute("UPDATE lien SET statut = 'valide' WHERE de = ? AND vers = ? AND nature = 'accessible_avec'", (de, vers))
    else:
        raise ValueError(f"sabotage {nom!r} inconnu")
    con.commit()


def controler(con: sqlite3.Connection) -> dict[str, list]:
    """Les quatre contrôles du lot, par le contrôleur générique (lot L0, `controles_domaine.py`, ligne ECO de
    `controles_lots.csv`) : mêmes requêtes, mêmes listes, mêmes noms de fautes."""
    from src.collect import controles_domaine
    return controles_domaine.par_code("ECO").controler(con)
