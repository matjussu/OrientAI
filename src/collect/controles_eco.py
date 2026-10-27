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

import csv
import sqlite3
from pathlib import Path

REFERENCES = Path(__file__).resolve().parents[2] / "data/reference/domaines"
EXPOSES = ("exact_code", "valide")
SABOTAGES = {
    "eco_perimetre_dcg_absent": "T-ECO-PERIMETRE : les DCG (règle E07) retirés de la base",
    "eco_perimetre_hors_liste": "T-ECO-PERIMETRE : un BTS MCO du lot 2 entré dans la base en éco-gestion",
    "eco_recouvrement": "T-ECO-RECOUVREMENT : une licence d'informatique de la base d'avant passée en éco-gestion",
    "eco_affichage_hors_domaine": "T-ECO-AFFICHAGE : le principal d'une licence de gestion pointé vers le secteur Informatique",
    "eco_metier_rejete_expose": "T-ECO-METIER : un métier retiré par R1 (13393) rendu valide depuis une mention éco",
}


def _lire(nom: str) -> list[dict]:
    with (REFERENCES / nom).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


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
    q = lambda sql, *a: [tuple(r) for r in con.execute(sql, a).fetchall()]  # noqa: E731
    attendus = {x["id"] for x in _lire("eco_perimetre_lot1.csv")}
    if not attendus:
        raise ValueError("eco_perimetre_lot1.csv vide : la preuve porterait sur zéro fiche")
    en_base = {r[0] for r in q("SELECT id FROM formation")}
    du_domaine = {r[0] for r in q("SELECT id FROM formation WHERE domaine = 'eco_gestion'")}
    fautes: dict[str, list] = {
        "T-ECO-PERIMETRE": ([(i, "attendue, absente de la base") for i in sorted(attendus - en_base)]
                            + [(i, "éco-gestion, hors de la liste attendue") for i in sorted(du_domaine - attendus)])[:5],
    }
    avant = {x["id"]: x["domaine"] for x in _lire("eco_domaines_avant.csv")}
    changes = {x["id"]: x for x in _lire("eco_changements_domaine.csv")}
    if not avant:
        raise ValueError("eco_domaines_avant.csv vide : la preuve porterait sur zéro fiche")
    domaine = dict(q("SELECT id, domaine FROM formation"))
    recouvrement = []
    for fid, dom in sorted(avant.items()):
        c = changes.get(fid)
        attendu = c["apres"] if c and c["avant"] == dom else dom
        if domaine.get(fid) != attendu:
            recouvrement.append((fid, dom, domaine.get(fid, "absente"), "décidé" if c else "non décidé"))
    fautes["T-ECO-RECOUVREMENT"] = recouvrement[:5]
    from src.collect.graphe_domaines import AFFICHE
    sans = q(f"""{AFFICHE} SELECT f.id FROM formation f WHERE f.domaine = 'eco_gestion' AND NOT EXISTS (
        SELECT 1 FROM lien l JOIN affiche a ON a.poste = l.vers WHERE l.de = f.id AND l.nature = 'rangee_dans'
        AND l.role = 'principal' AND l.statut <> 'rejete' AND a.aff = 'dom:aff:eco_gestion') ORDER BY f.id""")
    fautes["T-ECO-AFFICHAGE"] = sans[:5]
    # Statut que les références imposent à chaque lien métier exposé depuis un noeud atteint par une fiche du domaine.
    from src.collect import graphe_metiers
    refs = graphe_metiers.ReferencesMetiers.charger()
    exposes = q(f"""SELECT DISTINCT l.de, l.vers FROM lien l WHERE l.nature = 'accessible_avec'
        AND l.statut IN ({', '.join(repr(s) for s in EXPOSES)}) AND l.de LIKE 'dn:%' AND EXISTS (
            SELECT 1 FROM lien r JOIN formation f ON f.id = r.de WHERE r.vers = l.de AND r.nature = 'releve_de'
            AND f.domaine = 'eco_gestion')""")
    metier = []
    for de, vers in exposes:
        alias = de in refs.alias
        attendu = graphe_metiers.statut_lien_mention(refs, de, alias, vers)["statut"]
        if attendu not in EXPOSES:
            metier.append((de, vers, attendu))
    fautes["T-ECO-METIER"] = metier[:5]
    if not exposes:
        fautes["T-ECO-METIER"] = [("aucun lien métier exposé depuis le domaine : la preuve porterait sur zéro lien",)]
    return {k: v for k, v in fautes.items() if v}
