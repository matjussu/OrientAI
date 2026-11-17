"""Contrôles bloquants d'un lot de couverture, génériques (lot L0 de la couverture totale, ordre 2026-10-27-0900), tirés
des contrôles du lot 1 éco-gestion (`controles_eco.py`, contrat docs/domaines/eco_gestion/, section 7).

Un lot = une ligne de `data/reference/domaines/controles_lots.csv` (code, domaine, clé d'affichage, trois listes) et ses
trois listes dans `data/reference/domaines/`. Pour un lot de code X :
- T-X-PERIMETRE : les fiches du domaine sont exactement celles de la liste attendue (`perimetre`, tirée d'un oracle
  indépendant de la table A), et toute fiche de la liste est dans la base, quel que soit son domaine ;
- T-X-RECOUVREMENT : chaque fiche de la base d'avant (`avant`) est encore là avec le même domaine, sauf les changements
  décidés (`changements`), qui doivent avoir lieu ;
- T-X-AFFICHAGE : toute fiche du domaine a au moins un rangement principal affiché sous la clé du lot ;
- T-X-METIER : aucun lien métier exposé depuis un diplôme qu'atteint une fiche du domaine sans que sa référence relue le
  permette (R4 du contrat Métiers).
Une liste vide est refusée : la preuve porterait sur zéro fiche. Les leviers de sabotage restent propres à chaque lot
(`controles_eco.SABOTAGES`, `SABOTAGES` ci-dessous pour le lot BTS).

Lot L1 (ordre 2026-10-27-1200) : `perimetre` peut joindre plusieurs listes par « + » ; une liste qui porte une colonne
`domaine` ne donne à un lot d'un seul domaine que ses lignes de ce domaine (l'éco reçoit ainsi ses BTS). Un lot de
domaine « * » (les BTS, rangés par groupe NSF) contrôle PAR FICHE : chaque fiche de la liste est en base avec le domaine
de sa ligne ; toute fiche entrée par groupe NSF (`domaine_regle` « NSF:... ») est dans la liste ; AFFICHAGE ne porte que
sur les fiches dont la ligne d'affichage est validée (les autres attendent la relecture).
"""
from __future__ import annotations

import csv
import sqlite3
from dataclasses import dataclass
from pathlib import Path

REFERENCES = Path(__file__).resolve().parents[2] / "data/reference/domaines"
TABLE_LOTS = REFERENCES / "controles_lots.csv"
EXPOSES = ("exact_code", "valide")
SABOTAGES = {
    "bts_mauvais_domaine": "T-BTS-PERIMETRE : un BTS d'éco-gestion (groupe NSF 31x) rangé en sciences de l'ingénieur",
    "mm_mauvais_domaine": "T-MM-PERIMETRE : un master de droit (secteur SISE) rangé en sciences humaines",
    "l3_mauvais_domaine": "T-L3-PERIMETRE : une licence de droit (secteur SISE de sa mention) rangée en sciences humaines",
    "l4_mauvais_domaine": "T-L4-PERIMETRE : un diplôme d'État du travail social (NSF 332) rangé en éco-gestion",
}


def saboter(con: sqlite3.Connection, nom: str) -> None:
    if nom == "bts_mauvais_domaine":
        fid = con.execute("SELECT id FROM formation WHERE domaine_regle LIKE 'NSF:31%' AND domaine = 'eco_gestion' "
                          "ORDER BY id").fetchone()[0]
        con.execute("UPDATE formation SET domaine = 'ingenieur' WHERE id = ?", (fid,))
    elif nom == "mm_mauvais_domaine":
        fid = con.execute("SELECT id FROM formation WHERE espace = 'mm' AND domaine = 'droit' ORDER BY id").fetchone()[0]
        con.execute("UPDATE formation SET domaine = 'sciences_humaines' WHERE id = ?", (fid,))
    elif nom == "l3_mauvais_domaine":
        fid = con.execute("SELECT id FROM formation WHERE type = 'licence' AND domaine_regle LIKE 'MENTION:%' "
                          "AND domaine = 'droit' ORDER BY id").fetchone()[0]
        con.execute("UPDATE formation SET domaine = 'sciences_humaines' WHERE id = ?", (fid,))
    elif nom == "l4_mauvais_domaine":
        fid = con.execute("SELECT id FROM formation WHERE domaine_regle LIKE 'SPEC:efts:%' ORDER BY id").fetchone()[0]
        con.execute("UPDATE formation SET domaine = 'eco_gestion' WHERE id = ?", (fid,))
    else:
        raise ValueError(f"sabotage {nom!r} inconnu")
    con.commit()


def _lire(chemin: Path) -> list[dict]:
    with chemin.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


@dataclass(frozen=True)
class ControlesDomaine:
    code: str
    domaine: str
    affichage: str
    perimetre: str
    avant: str
    changements: str
    references: Path = REFERENCES
    # « admis » : aucun lien métier exposé n'est pas une faute, parce que les métiers du lot attendent leur relecture
    # (colonne `metier_vide` du registre, avec sa raison) ; par défaut, zéro lien exposé est une faute.
    metier_vide: str = "faute"
    # Lot « * » : condition SQL sur `formation f` des fiches qui doivent toutes être dans la liste (BTS : entrées par
    # groupe NSF ; masters : tout l'espace mm). Colonne `selection` du registre.
    selection: str = "f.domaine_regle LIKE 'NSF:%'"

    def lignes_attendues(self) -> dict[str, dict]:
        out: dict[str, dict] = {}
        for nom in self.perimetre.split("+"):
            for x in _lire(self.references / nom):
                if self.domaine == "*" or "domaine" not in x or x["domaine"] == self.domaine:
                    out[x["id"]] = x
        if not out:
            raise ValueError(f"{self.perimetre} vide : la preuve porterait sur zéro fiche")
        return out

    def controler(self, con: sqlite3.Connection) -> dict[str, list]:
        q = lambda sql, *a: [tuple(r) for r in con.execute(sql, a).fetchall()]  # noqa: E731
        t = f"T-{self.code}"
        lignes = self.lignes_attendues()
        attendus = set(lignes)
        en_base = {r[0] for r in q("SELECT id FROM formation")}
        # Vague 1, catalogue neuf (docs/catalogue/CONCEPTION-repetition-2026.md) : une fiche attendue que le catalogue a
        # fait sortir n'est pas une absence fautive ; une fiche hors des listes n'est admise que si elle est une neuve
        # que ce catalogue a classée. Tout le reste (fiche ancienne qui change de domaine, fiche ni attendue ni neuve)
        # reste une faute. Sans catalogue demandé, `cat` vaut None et rien ne change.
        from src.collect.session_catalogue import catalogue_de_la_base, fiches_du_catalogue
        cat = fiches_du_catalogue(con)
        sorties, neuves = (cat["sorties"], cat["neuves"]) if cat else (set(), set())
        attendus_presents = attendus - sorties
        # Changements de domaine décidés : une ligne qui porte une colonne `catalogue` ne vaut que pour la base construite
        # sur ce catalogue (formation renommée au catalogue 2026, décision Jarvis du 16/11) ; sans catalogue demandé, ou
        # sur un autre, la fiche garde le domaine de la liste. Une ligne sans `catalogue` vaut toujours (lots d'avant).
        courant = (catalogue_de_la_base(con) or {}).get("annee") or ""     # celui de la base (17/11)
        changes = {x["id"]: x for x in _lire(self.references / self.changements)
                   if not (x.get("catalogue") or "").strip() or x["catalogue"].strip() == courant}

        def attendu_liste(i: str) -> str:
            c = changes.get(i)
            return c["apres"] if c and c["avant"] == lignes[i]["domaine"] else lignes[i]["domaine"]

        if self.domaine == "*":
            domaine_base = dict(q("SELECT id, domaine FROM formation"))
            par_nsf = {r[0] for r in q(f"SELECT f.id FROM formation f WHERE {self.selection}")}
            fautes: dict[str, list] = {f"{t}-PERIMETRE": (
                [(i, "attendue, absente de la base") for i in sorted(attendus_presents - en_base)]
                + [(i, f"domaine {domaine_base[i]!r}, attendu {attendu_liste(i)!r}") for i in sorted(attendus & en_base)
                   if domaine_base[i] != attendu_liste(i)]
                + [(i, "fiche du lot hors de la liste attendue") for i in sorted(par_nsf - attendus - neuves)])[:5]}
        else:
            du_domaine = {r[0] for r in q("SELECT id FROM formation WHERE domaine = ?", self.domaine)}
            fautes = {
                f"{t}-PERIMETRE": ([(i, "attendue, absente de la base") for i in sorted(attendus_presents - en_base)]
                                   + [(i, f"{self.libelle_domaine()}, hors de la liste attendue")
                                      for i in sorted(du_domaine - attendus - neuves)])[:5],
            }
        avant = {x["id"]: x["domaine"] for x in _lire(self.references / self.avant)}
        if not avant:
            raise ValueError(f"{self.avant} vide : la preuve porterait sur zéro fiche")
        domaine = dict(q("SELECT id, domaine FROM formation"))
        recouvrement = []
        for fid, dom in sorted(avant.items()):
            if fid in sorties and fid not in domaine:
                continue
            c = changes.get(fid)
            attendu = c["apres"] if c and c["avant"] == dom else dom
            if domaine.get(fid) != attendu:
                recouvrement.append((fid, dom, domaine.get(fid, "absente"), "décidé" if c else "non décidé"))
        fautes[f"{t}-RECOUVREMENT"] = recouvrement[:5]
        from src.collect.graphe_domaines import AFFICHE
        if self.domaine == "*":
            valides = sorted(i for i, x in lignes.items() if x.get("statut_affichage") == "valide" and i in en_base)
            affiches = {(r[0], r[1]) for r in q(f"""{AFFICHE} SELECT l.de, a.aff FROM lien l JOIN affiche a ON a.poste = l.vers
                WHERE l.nature = 'rangee_dans' AND l.role = 'principal' AND l.statut <> 'rejete'""")}
            # Colonne `affichage` de la liste quand le domaine n'est pas une clé d'affichage (informatique -> info).
            def aff(i: str) -> str:
                c = changes.get(i)
                if c and c["avant"] == lignes[i]["domaine"] and (c.get("affichage_apres") or "").strip():
                    return c["affichage_apres"].strip()
                return lignes[i].get("affichage") or lignes[i]["domaine"]

            sans = [(i,) for i in valides if (i, f"dom:aff:{aff(i)}") not in affiches]
        else:
            sans = q(f"""{AFFICHE} SELECT f.id FROM formation f WHERE f.domaine = ? AND NOT EXISTS (
                SELECT 1 FROM lien l JOIN affiche a ON a.poste = l.vers WHERE l.de = f.id AND l.nature = 'rangee_dans'
                AND l.role = 'principal' AND l.statut <> 'rejete' AND a.aff = ?) ORDER BY f.id""",
                     self.domaine, f"dom:aff:{self.affichage}")
        fautes[f"{t}-AFFICHAGE"] = sans[:5]
        from src.collect import graphe_metiers
        refs = graphe_metiers.ReferencesMetiers.charger()
        condition = (self.selection, ()) if self.domaine == "*" else ("f.domaine = ?", (self.domaine,))
        exposes = q(f"""SELECT DISTINCT l.de, l.vers FROM lien l WHERE l.nature = 'accessible_avec'
            AND l.statut IN ({', '.join(repr(s) for s in EXPOSES)}) AND l.de LIKE 'dn:%' AND EXISTS (
                SELECT 1 FROM lien r JOIN formation f ON f.id = r.de WHERE r.vers = l.de AND r.nature = 'releve_de'
                AND {condition[0]})""", *condition[1])
        metier = []
        # Un lien ajouté sur un texte officiel (`liens_metiers_ajoutes.csv`, lot 4) a sa propre ligne relue, lue par
        # `statut_ajout` comme à la construction (lot L3 : deux BUT Science des données d'apprentissage le rendaient
        # « propose » ici alors que la ligne est validée en 11821).
        ajouts = {(x["de"], x["vers"]): x for x in refs.ajouts}
        for de, vers in exposes:
            attendu = (graphe_metiers.statut_ajout(refs, ajouts[(de, vers)]) if (de, vers) in ajouts
                       else graphe_metiers.statut_lien_mention(refs, de, de in refs.alias, vers))["statut"]
            if attendu not in EXPOSES:
                metier.append((de, vers, attendu))
        fautes[f"{t}-METIER"] = metier[:5]
        if not exposes and self.metier_vide != "admis":
            fautes[f"{t}-METIER"] = [("aucun lien métier exposé depuis le domaine : la preuve porterait sur zéro lien",)]
        return {k: v for k, v in fautes.items() if v}

    def libelle_domaine(self) -> str:
        # Libellé des fautes d'avant la généralisation, gardé à l'identique pour l'éco-gestion.
        return "éco-gestion" if self.domaine == "eco_gestion" else self.domaine


def lots(chemin: Path = TABLE_LOTS) -> list[ControlesDomaine]:
    out = [ControlesDomaine(r["code"], r["domaine"], r["affichage"], r["perimetre"], r["avant"], r["changements"],
                            metier_vide=r.get("metier_vide") or "faute",
                            selection=r.get("selection") or "f.domaine_regle LIKE 'NSF:%'")
           for r in _lire(chemin)]
    if len({c.code for c in out}) != len(out):
        raise ValueError(f"{chemin.name} : code de lot en double")
    return out


def par_code(code: str) -> ControlesDomaine:
    return next(c for c in lots() if c.code == code)


def controler_tous(con: sqlite3.Connection) -> dict[str, list]:
    fautes: dict[str, list] = {}
    for c in lots():
        fautes.update(c.controler(con))
    return fautes
