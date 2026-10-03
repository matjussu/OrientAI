"""Route de lecture `GET /v2/fiches` : les fiches du panneau, tirées de la base C (lot du panneau, docs/panneau/
CONTRAT-panneau.md v1.0, section 3).

Aucun modèle : lecture SQLite seule, sur la base déjà vérifiée par empreinte au démarrage du v2. Même filtre de
concordance que celui du modèle (`montre_au_modele`, table `champ`), même règle de session que les blocs du lot B
(la plus récente, à égalité la fiche publique), mêmes liens (`forme.lien`).

Seuls les champs des rubriques de la fiche sont lus : la vue `insertion_lue` (ex-table `insertion_ligne`) et le
champ `insertion` ne le sont jamais, les débouchés étant hors du lot (Matteo, 11140 ; garantie G-P5).

Leviers de falsification (`ORIENTIA_SABOTAGE_PROD`, jamais posé en prod) : `fiches_appel_modele`,
`fiche_chiffre_invente`, `fiches_sans_validation`, `fiches_avec_insertion`, `fiches_fichier_hors_image`, et
`lien_invente` (lot B, porté par `forme.lien`).
"""
from __future__ import annotations

import os
import re
import sqlite3
from pathlib import Path

from src.api import domaines, forme
from src.base_c import SANS_SESSION, montre_au_modele

SABOTAGES = ("fiches_appel_modele", "fiche_chiffre_invente", "fiches_sans_validation", "fiches_avec_insertion",
             "fiches_fichier_hors_image")
MAX_IDS = 50
FORMAT_ID = re.compile(r"^(psup|psup_app|mm):[A-Za-z0-9]{1,24}$")

# Rubrique -> champs qui la portent, par espace (contrat, section 2.1). Une rubrique à plusieurs champs (mentions,
# type de bac) est rendue d'une seule session et d'une seule source : celle du premier champ présent.
RUBRIQUES: dict[str, dict[str, tuple[str, ...]]] = {
    "taux_acces": {"psup": ("taux_acces",), "psup_app": (), "mm": ("taux_acces",)},
    "places": {"psup": ("places",), "psup_app": ("places",), "mm": ("capacite_accueil",)},
    "candidats": {"psup": ("candidats_ont_postule",), "psup_app": ("voeux_toutes_phases_bilan_final",),
                  "mm": ("candidatures_campagne_precedente",)},
    "mentions_admis": {"psup": ("part_mention_tbf", "part_mention_tb", "part_mention_b", "part_mention_ab",
                                "part_mention_sans_mention"), "psup_app": (), "mm": ()},
    "bac_admis": {"psup": ("repartition_admis_bac_general", "repartition_admis_bac_techno",
                           "repartition_admis_bac_pro"), "psup_app": (), "mm": ()},
    "cout": {e: ("cout.droits_inscription_eur", "cout.cvec_eur", "cout.scolarite_annuel_eur",
                 "cout.scolarite_total_eur", "cout.fourchette_min_eur", "cout.fourchette_max_eur",
                 "cout.gratuit_pour_l_apprenti", "cout.gratuit_en_apprentissage", "cout.gratuit_boursiers",
                 "cout.texte_source") for e in ("psup", "psup_app", "mm")},
}
MULTIPLES = ("mentions_admis", "bac_admis", "cout")     # rubriques rendues en liste de chiffres
CHAMPS_LUS = tuple(sorted({c for par in RUBRIQUES.values() for champs in par.values() for c in champs}))


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_PROD") or None
    return s if s in SABOTAGES else None


if _sabotage() == "fiches_fichier_hors_image":
    # Levier de G-P6 : un fichier lu à l'import, hors de l'image de prod (docs/ est exclu par le .dockerignore).
    (Path(__file__).resolve().parents[2] / "docs/panneau/CONTRAT-panneau.md").read_bytes()


class IdsInvalides(ValueError):
    pass


def lire_ids(brut: str) -> list[str]:
    """`ids` de la requête : séparés par des virgules, dédoublonnés dans l'ordre, 1 à 50, format `espace:code`."""
    ids = list(dict.fromkeys(i.strip() for i in (brut or "").split(",") if i.strip()))
    if _sabotage() == "fiches_sans_validation":
        return ids
    if not ids:
        raise IdsInvalides("aucun identifiant")
    if len(ids) > MAX_IDS:
        raise IdsInvalides(f"{len(ids)} identifiants, {MAX_IDS} au plus")
    mauvais = [i for i in ids if not FORMAT_ID.match(i)]
    if mauvais:
        raise IdsInvalides(f"format refusé : {mauvais[:3]}")
    return ids


def _rang(session: str, source_id: str | None) -> tuple:
    """Plus grand = préféré : session la plus récente, puis la fiche publique (règle de `forme.chiffres`)."""
    return (session if session != SANS_SESSION else "", str(source_id or "").startswith("page_publique"))


def _valeur(num, texte):
    if num is None:
        return texte
    v = float(num) + (1 if _sabotage() == "fiche_chiffre_invente" else 0)
    return int(v) if v.is_integer() else v


def fiche(con: sqlite3.Connection, id_: str, regles: dict[str, str], libelles: dict[str, str]) -> dict | None:
    f = forme.fiche(con, id_)
    if f is None:
        return None
    statut = con.execute("SELECT statut FROM formation WHERE id = ?", (id_,)).fetchone()[0]
    espace = f["espace"]
    lignes = con.execute(
        f"SELECT champ, session, valeur_num, valeur_texte, unite, statut, raison, source_id FROM valeur_lue "
        f"WHERE id = ? AND champ IN ({','.join('?' * len(CHAMPS_LUS))})", (id_, *CHAMPS_LUS)).fetchall()
    # Par champ : la valeur disponible préférée, sinon la raison de la session la plus récente.
    dispo: dict[str, tuple[tuple, tuple]] = {}
    absent: dict[str, tuple[tuple, str | None]] = {}
    for champ, session, num, texte, unite, st, raison, sid in lignes:
        if not montre_au_modele(regles.get(champ, "0"), espace, session or SANS_SESSION):
            continue
        r = _rang(session or SANS_SESSION, sid)
        if st == "disponible":
            if champ not in dispo or r > dispo[champ][0]:
                dispo[champ] = (r, (champ, session, num, texte, unite, sid))
        elif champ not in absent or r > absent[champ][0]:
            absent[champ] = (r, raison)

    def chiffre(ligne) -> dict:
        champ, session, num, texte, unite, sid = ligne
        return {"champ": champ, "libelle": libelles.get(champ) or champ,
                "session": None if session in (None, SANS_SESSION) else session,
                "valeur": _valeur(num, texte), "unite": unite, "source": forme.source(con, sid or "", f)}

    rubriques: dict = {}
    absences: list[dict] = []
    for rub, par in RUBRIQUES.items():
        champs = par[espace]
        presents = [c for c in champs if c in dispo]
        if not presents:
            raisons = [absent[c][1] for c in champs if c in absent and absent[c][1]]
            absences.append({"rubrique": rub, "raison": raisons[0] if raisons else None})
            continue
        if rub in MULTIPLES and rub != "cout":
            # Une seule session et une seule source pour toute la répartition : celles du premier champ présent.
            ref = dispo[presents[0]][1]
            rubriques[rub] = [chiffre(dispo[c][1]) for c in presents
                              if (dispo[c][1][1], dispo[c][1][5]) == (ref[1], ref[5])]
        elif rub == "cout":
            rubriques[rub] = [chiffre(dispo[c][1]) for c in presents]
        else:
            rubriques[rub] = chiffre(dispo[presents[0]][1])

    sortie = {"id": f["id"], "espace": espace, "plateforme": forme.PLATEFORME.get(espace, "parcoursup"),
              "nom": forme.nom_affiche(f), "specialite": f.get("specialite"), "etablissement": f.get("etablissement"),
              "commune": f.get("commune"), "statut": statut,
              "apprentissage": espace == "psup_app" or bool(f.get("apprentissage")),
              "type": f.get("type"), "type_libelle": f.get("type_libelle"), "domaine": f.get("domaine"),
              "lien": forme.lien(f), "rubriques": rubriques, "absences": absences}
    if _sabotage() == "fiches_avec_insertion":
        sortie["insertion"] = [dict(zip(("taux_emploi_12m", "taux_poursuite_etudes"), r)) for r in con.execute(
            "SELECT taux_emploi_12m, taux_poursuite_etudes FROM insertion_lue WHERE id = ?", (id_,))]
    return sortie


def lire(con: sqlite3.Connection, ids: list[str], appeler_modele=None) -> dict:
    """`{fiches, inconnus}` dans l'ordre de `ids`. `appeler_modele` n'est utilisé que par le levier G-P1."""
    if _sabotage() == "fiches_appel_modele" and appeler_modele is not None:
        appeler_modele()
    regles = dict(con.execute("SELECT champ, montre_au_modele FROM champ").fetchall())
    libelles = dict(con.execute("SELECT champ, libelle FROM champ").fetchall())
    fiches, inconnus = [], []
    for i in ids:
        fi = fiche(con, i, regles, libelles)
        (fiches.append(fi) if fi else inconnus.append(i))
    # Domaines (marche M2, trame v1.3) : bloc absent quand aucun principal n'est relu ; le front garde `domaine`.
    blocs = domaines.lire(con, [fi["id"] for fi in fiches])
    for fi in fiches:
        if blocs.get(fi["id"]):
            fi["domaines"] = blocs[fi["id"]]
    return {"fiches": fiches, "inconnus": inconnus}
