"""Route de lecture `GET /v2/fiches` : les fiches du panneau, tirées de la base C (lot du panneau, docs/panneau/
CONTRAT-panneau.md v1.0, section 3).

Aucun modèle : lecture SQLite seule, sur la base déjà vérifiée par empreinte au démarrage du v2. Même filtre de
concordance que celui du modèle (`montre_au_modele`, table `champ`), même règle de session que les blocs du lot B
(la plus récente, à égalité la fiche publique), mêmes liens (`forme.lien`).

Ajouts de C5 (fiche formation visuelle de la refonte Clairière, contrat C5-fiche du site, sections 2 et 2 bis) :
`selectivite`, `prepa_integree`, `lieu`, `rubriques.taux_acces_serie`, `rubriques.boursiers`, `rubriques.academie`,
et `insertion` au niveau de l'établissement seulement (C5-bis, décision de Matteo 12803, qui lève 11140 pour la fiche).
Une clé absente vaut « on ne sait pas ». Le chiffre national de la mention n'est jamais lu (garantie G-C5-2, qui
remplace G-P5) ; les champs existants de la route ne changent pas (G-C5-1).

Leviers de falsification (`ORIENTIA_SABOTAGE_PROD`, jamais posé en prod) : `fiches_appel_modele`,
`fiche_chiffre_invente` (aussi sur les chiffres de C5), `fiches_sans_validation`, `fiches_fichier_hors_image`,
`fiches_c5_modifie_existant` (G-C5-1 : un champ existant change), `fiches_insertion_nationale` (G-C5-2 : le chiffre
national de la mention entre dans `insertion`), et `lien_invente` (lot B, porté par `forme.lien`).
"""
from __future__ import annotations

import os
import re
import sqlite3
from pathlib import Path

from src.api import domaines, fiche_ecole, forme
from src.base_c import SANS_SESSION, montre_au_modele
from src.v2 import insertion_m1 as m1

SABOTAGES = ("fiches_appel_modele", "fiche_chiffre_invente", "fiches_sans_validation", "fiches_fichier_hors_image",
             "fiches_c5_modifie_existant", "fiches_insertion_nationale", "selon_absent_panneau", "raison_univ_pour_sise",
             "raison_univ_pour_ecole", "selon_ecole_absent", "consigne_au_panneau",
             # M1 (ordre 2026-12-03-1124) : la route recompose sa phrase d'insertion au lieu de reprendre celle du moteur.
             "fiches_phrase_recomposee")
MAX_IDS = 50
FORMAT_ID = re.compile(r"^(psup|psup_app|mm|univ):[A-Za-z0-9]{1,24}$")
# Lot Dauphine, F1 (CONCEPTION-F1.md, section 2) : une fiche née d'un site n'a aucune rubrique nationale. Ses chiffres
# d'université vont dans le bloc additif `selon_universite`, jamais sous un libellé national (« places »).
RAISON_UNIV = "non publié : formation propre à l'université, hors Parcoursup et MonMaster"
# Vague 2 (conception V2, section 7 ; oubli constaté le 17/11) : une fiche née de SISE n'est pas propre à l'université,
# elle est recensée par le ministère. Levier `raison_univ_pour_sise` : l'ancienne raison pour toutes.
RAISON_SISE = ("non publié dans les données nationales : formation recensée par le ministère (SISE), hors Parcoursup et "
               "MonMaster")
# V3b couche 1, C4 : une fiche neuve d'école (nature « ecole ») n'est ni propre à une université ni recensée par SISE ;
# elle vient de l'Onisep et du RNCP. Levier `raison_univ_pour_ecole` : la raison des sites d'université.
RAISON_ECOLE = ("non publié dans les données nationales : formation d'école décrite par l'Onisep et le RNCP, hors "
                "Parcoursup et MonMaster")      # jamais « jeu » (règle de Jarvis du 18/11, T-JARGON)
# Ordre d'affichage du bloc `selon_universite` (champs du site, src/collect/sites_universite.CHAMPS_SITE).
ORDRE_SITE = ("site_capacite", "site_programme_ue", "site_prerequis", "site_candidature", "site_regime", "site_alternance",
              "site_langue", "site_ects", "site_stage", "site_metiers", "site_metiers_onisep")

# Rubrique -> champs qui la portent, par espace (contrat, section 2.1). Une rubrique à plusieurs champs (mentions,
# type de bac) est rendue d'une seule session et d'une seule source : celle du premier champ présent.
RUBRIQUES: dict[str, dict[str, tuple[str, ...]]] = {
    "taux_acces": {"psup": ("taux_acces",), "psup_app": (), "mm": ("taux_acces",), "univ": ()},
    "places": {"psup": ("places",), "psup_app": ("places",), "mm": ("capacite_accueil",), "univ": ()},
    "candidats": {"psup": ("candidats_ont_postule",), "psup_app": ("voeux_toutes_phases_bilan_final",),
                  "mm": ("candidatures_campagne_precedente",), "univ": ()},
    "mentions_admis": {"psup": ("part_mention_tbf", "part_mention_tb", "part_mention_b", "part_mention_ab",
                                "part_mention_sans_mention"), "psup_app": (), "mm": (), "univ": ()},
    "bac_admis": {"psup": ("repartition_admis_bac_general", "repartition_admis_bac_techno",
                           "repartition_admis_bac_pro"), "psup_app": (), "mm": (), "univ": ()},
    "cout": {e: ("cout.droits_inscription_eur", "cout.cvec_eur", "cout.scolarite_annuel_eur",
                 "cout.scolarite_total_eur", "cout.fourchette_min_eur", "cout.fourchette_max_eur",
                 "cout.gratuit_pour_l_apprenti", "cout.gratuit_en_apprentissage", "cout.gratuit_boursiers",
                 "cout.texte_source") for e in ("psup", "psup_app", "mm")} | {"univ": ()},
}
MULTIPLES = ("mentions_admis", "bac_admis", "cout")     # rubriques rendues en liste de chiffres
CHAMPS_LUS = tuple(sorted({c for par in RUBRIQUES.values() for champs in par.values() for c in champs}))

# ── C5 (contrat C5-fiche du site, section 2) ──
SELECTIVITE = {"formation sélective": "selective", "formation non sélective": "non_selective"}
# « Prépa intégrée » : aucun champ dans la base ; règle du contrat (11 formations dans la base 8f1827b322de).
FILIERE_PREPA_INTEGREE = "Formation d'ingénieur Bac + 5"
SERIE_MIN = 2                       # la série du taux d'accès est rendue à partir de 2 sessions visibles
PROMO_C5 = (("boursiers", "part_boursiers"), ("academie", "part_meme_academie"))
# C5-bis : chiffres de la ligne d'insertion, par dispositif, non nuls seulement.
GRANULARITE_ETABLISSEMENT = "diplome_etablissement"
INSERTION_CHIFFRES = {
    "InserSup": (("taux_emploi_salarie_fr_12m", "%"), ("effectif_poursuivants", "diplômés"), ("effectif_sortants", "diplômés")),
    "InserJeunes": (("taux_emploi_12m", "%"), ("taux_poursuite_etudes", "%")),
}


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


def noms_departements(con: sqlite3.Connection) -> dict[str, str]:
    """Nom de chaque code de département : le plus fréquent de la base (deux graphies coexistent, « Deux-Sèvres » et
    « Deux-sèvres »), à égalité le premier dans l'ordre alphabétique. Un code sans nom dans la base n'a pas d'entrée."""
    freq: dict[str, dict[str, int]] = {}
    for code, nom, n in con.execute("SELECT code_departement, departement, count(*) FROM lieu "
                                    "WHERE departement IS NOT NULL GROUP BY code_departement, departement"):
        freq.setdefault(code, {})[nom] = n
    return {code: max(sorted(f), key=f.get) for code, f in freq.items()}


def _serie(con, id_: str, champ: str, espace: str, regles: dict, libelles: dict, f: dict) -> list[dict]:
    """Une valeur par session visible, préférée comme la route (fiche publique à égalité), sessions croissantes."""
    par: dict[str, tuple] = {}
    for session, num, sid, statut, unite in con.execute(
            "SELECT session, valeur_num, source_id, statut, unite FROM valeur_lue WHERE id = ? AND champ = ?", (id_, champ)):
        s = session or SANS_SESSION
        if statut != "disponible" or num is None or not montre_au_modele(regles.get(champ, "0"), espace, s):
            continue
        prefere = str(sid or "").startswith("page_publique")
        if s not in par or prefere > par[s][0]:
            par[s] = (prefere, num, sid, unite)
    return [{"champ": champ, "libelle": libelles.get(champ) or champ, "session": None if s == SANS_SESSION else s,
             "valeur": _valeur(num, None), "unite": unite, "source": forme.source(con, sid or "", f)}
            for s, (_, num, sid, unite) in sorted(par.items())]


def _insertion(con, id_: str, espace: str, regles: dict) -> dict | None:
    """C5-bis : la ligne de rang 1 de `insertion_lue` (promotion la plus récente), au niveau de l'établissement
    seulement, chiffres non nuls ; `None` sinon. Le national (`valeur_lue`, `insertion_nationale_*`) n'est pas lu."""
    if not montre_au_modele(regles.get("insertion", "0"), espace, SANS_SESSION):
        return None
    cur = con.execute("SELECT * FROM insertion_lue WHERE id = ? ORDER BY rang LIMIT 1", (id_,))
    r = cur.fetchone()
    if r is None:
        return None
    li = dict(zip([d[0] for d in cur.description], r))
    # Lot 3 M1 (ordre 2026-12-10-1750) : un BTS lit les lignes InserJeunes que lit aussi `lire_fiche` (B859), celles de son
    # option seulement (B858) ; la première avec un chiffre porte `chiffres` et `phrases`, les suivantes `autres_phrases`.
    bts = m1.bts_de(con, id_) if li["dispositif"] == "InserJeunes" else []
    if li["dispositif"] == "InserJeunes":
        if not bts:
            return None
        li = bts[0][0]
    if li["granularite"] != GRANULARITE_ETABLISSEMENT:
        return None
    chiffres = [{"champ": c, "valeur": _valeur(li[c], None), "unite": u}
                for c, u in INSERTION_CHIFFRES.get(li["dispositif"], ()) if li.get(c) is not None]
    if _sabotage() == "fiches_insertion_nationale":
        chiffres += [{"champ": c, "valeur": _valeur(n, None), "unite": u} for c, n, u in con.execute(
            "SELECT champ, valeur_num, unite FROM valeur_lue WHERE id = ? AND champ LIKE 'insertion_nationale%' "
            "AND valeur_num IS NOT NULL", (id_,))]
    if not chiffres:
        return None
    out = {k: li[k] for k in ("dispositif", "promotion", "regime", "etablissement", "diplome", "source_id")} | {
        "chiffres": chiffres}
    # M1 (ordre 2026-12-03-1124) : les phrases que lit l'élève, celles de lire_fiche (src/v2/insertion_m1.py), champ neuf ;
    # `chiffres` reste tel quel tant que le site lit ses tuiles.
    type_ = (con.execute("SELECT type FROM formation WHERE id = ?", (id_,)).fetchone() or (None,))[0]
    ph = bts[0][1] if bts else m1.pour_ligne(con, li, type_)
    if ph is not None:
        taux = next((li[c] for c in ("taux_emploi_salarie_fr_12m", "taux_emploi_12m") if li.get(c) is not None), None)
        if _sabotage() == "fiches_phrase_recomposee" and taux is not None:
            ph = {**ph, "phrase": f"{round(taux)} % en emploi 12 mois après."}
        out["phrases"] = {k: ph[k] for k in ("cas", "phrase", "precision", "perimetre")}
    if len(bts) > 1:
        out["autres_phrases"] = [{k: p[k] for k in ("cas", "phrase", "precision", "perimetre")} for _, p in bts[1:]]
    return out


def ajouts_c5(con: sqlite3.Connection, id_: str, f: dict, regles: dict, libelles: dict,
              departements: dict[str, str]) -> tuple[dict, dict]:
    """(clés ajoutées à la fiche, chiffres ajoutés à `rubriques`) ; chaque clé n'est posée que si la base la porte."""
    espace = f["espace"]
    selectivite, filiere = con.execute("SELECT selectivite, filiere FROM formation WHERE id = ?", (id_,)).fetchone()
    cles: dict = {}
    if SELECTIVITE.get(selectivite):
        cles["selectivite"] = SELECTIVITE[selectivite]
    if filiere == FILIERE_PREPA_INTEGREE:
        cles["prepa_integree"] = True
    r = con.execute("SELECT commune, code_departement, lat, lon, precision_geo FROM lieu WHERE id = ? AND rang = 1",
                    (id_,)).fetchone()
    if r and r[2] is not None:
        cles["lieu"] = dict(zip(("commune", "code_departement", "lat", "lon", "precision"), r))
        if r[1] in departements:
            cles["lieu"]["departement"] = departements[r[1]]
    ins = _insertion(con, id_, espace, regles)
    if ins:
        cles["insertion"] = ins
    rub: dict = {}
    serie = _serie(con, id_, "taux_acces", espace, regles, libelles, f)
    if len(serie) >= SERIE_MIN:
        rub["taux_acces_serie"] = serie
    for cle, champ in PROMO_C5:
        c = _serie(con, id_, champ, espace, regles, libelles, f)
        if c:
            rub[cle] = c[-1]
    return cles, rub


def selectivite_et_prepa(con: sqlite3.Connection, id_: str) -> dict:
    """Ajouts de C5 à une formation de la trame `formations` (Q16), hors coût."""
    r = con.execute("SELECT selectivite, filiere FROM formation WHERE id = ?", (id_,)).fetchone()
    if not r:
        return {}
    out: dict = {}
    if SELECTIVITE.get(r[0]):
        out["selectivite"] = SELECTIVITE[r[0]]
    if r[1] == FILIERE_PREPA_INTEGREE:
        out["prepa_integree"] = True
    return out


def fiche(con: sqlite3.Connection, id_: str, regles: dict[str, str], libelles: dict[str, str],
          departements: dict[str, str] | None = None, base_sha: str | None = None) -> dict | None:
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
            raison_univ = RAISON_SISE if f.get("nature") == "sise" and _sabotage() != "raison_univ_pour_sise" \
                else RAISON_ECOLE if f.get("nature") == "ecole" and _sabotage() != "raison_univ_pour_ecole" \
                else RAISON_UNIV
            absences.append({"rubrique": rub, "raison": raisons[0] if raisons else (raison_univ if espace == "univ"
                                                                                     else None)})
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

    sortie = {"id": f["id"], "espace": espace, "plateforme": forme.plateforme(f),
              "nom": forme.nom_affiche(f), "specialite": f.get("specialite"), "etablissement": f.get("etablissement"),
              "commune": f.get("commune"), "statut": statut,
              "apprentissage": espace == "psup_app" or bool(f.get("apprentissage")),
              "type": f.get("type"), "type_libelle": f.get("type_libelle"),
              "domaine": None if f.get("domaine") in forme.DOMAINES_INTERNES else f.get("domaine"),
              "lien": forme.lien(f), "rubriques": rubriques, "absences": absences}
    if f.get("annee"):
        sortie["annee"] = f["annee"]
    if f.get("site_nom"):
        sortie["site_nom"] = f["site_nom"]
    selon = selon_universite(con, id_, f, libelles)
    if selon:
        sortie["selon_universite"] = selon
    ecole = selon_ecole(con, id_, espace)
    if ecole:
        sortie["selon_ecole"] = ecole
        # Fiche d'école, variante B (ordre 2026-11-21-1625) : bloc structuré du site, à côté de `selon_ecole` inchangé.
        b = fiche_ecole.bloc(con, id_, sortie["nom"], f.get("etablissement"), base_sha)
        if b:
            sortie["ecole"] = b
    if _sabotage() == "fiches_c5_modifie_existant":
        sortie["nom"] = f"{sortie['nom']} "
    if espace == "psup_app":
        # M1, C1 (ordre 2026-12-03-1124) : phrase et note de l'apprentissage, celles de lire_fiche.
        ap = m1.apprentissage_de(con, id_)
        if ap:
            sortie["apprentissage_phrases"] = ap
    cles, rub = ajouts_c5(con, id_, f, regles, libelles, departements if departements is not None else noms_departements(con))
    sortie.update(cles)
    rubriques.update(rub)
    return sortie


def selon_universite(con: sqlite3.Connection, id_: str, f: dict, libelles: dict[str, str]) -> list[dict]:
    """Bloc additif F1 : les valeurs lues sur le site de l'université (champs `site_*`, portée universite), chacune avec
    sa page en source. Rendu pour toute fiche qui en a : une fiche `univ:` comme les 21 fiches Parcoursup ou MonMaster
    présentes sur le site. Levier `selon_absent_panneau` : une valeur sans sa source."""
    lignes = {c: (num, texte, unite, sid) for c, num, texte, unite, sid in con.execute(
        "SELECT champ, valeur_num, valeur_texte, unite, source_id FROM valeur_lue WHERE id = ? AND statut = 'disponible' "
        "AND champ LIKE 'site\\_%' ESCAPE '\\'", (id_,))}   # site_* : portée universite par construction
    out = []
    for c in sorted(lignes, key=lambda c: (ORDRE_SITE.index(c) if c in ORDRE_SITE else len(ORDRE_SITE), c)):
        num, texte, unite, sid = lignes[c]
        source = None if _sabotage() == "selon_absent_panneau" else forme.source(con, sid or "", f)
        out.append({"champ": c, "libelle": libelles.get(c) or c, "valeur": texte if texte else _valeur(num, None),
                    "nombre": _valeur(num, None) if num is not None else None, "unite": unite, "source": source})
    return out


def selon_ecole(con: sqlite3.Connection, id_: str, espace: str) -> dict | None:
    """V3b couche 1, C4 : bloc additif d'une fiche d'école (enrichie ou neuve), les lignes mêmes que le modèle lit
    (`src/v2/ecoles.lignes_ecole` : entrée et durée, valeur du diplôme, prix selon R1 et R2, places, délivré par, devenir),
    et les sources citées. Absent sur une fiche sans couche 1. Levier `selon_ecole_absent` : le bloc n'est pas rendu."""
    if _sabotage() == "selon_ecole_absent":
        return None
    if not con.execute("SELECT 1 FROM valeur WHERE id = ? AND champ = 'ecole_cle'", (id_,)).fetchone():
        return None
    from types import SimpleNamespace
    from src.v2 import ecoles
    valeurs = {f"{c}@{s}": {"statut": st, "valeur": n if n is not None else t} for c, s, st, n, t in con.execute(
        "SELECT champ, session, statut, valeur_num, valeur_texte FROM valeur WHERE id = ? AND champ LIKE 'cout.gratuit%'",
        (id_,))}
    lignes, _ = ecoles.lignes_ecole(SimpleNamespace(base=SimpleNamespace(con=con)),
                                    {"formation": {"id": id_, "espace": espace}, "valeurs": valeurs})
    sids = sorted({r[0] for r in con.execute("SELECT DISTINCT source_id FROM valeur WHERE id = ? AND champ LIKE "
                                             "'ecole\\_%' ESCAPE '\\' AND source_id IS NOT NULL", (id_,))})
    # D2 : la date du visa et le mot officiel sont réservés au modèle (« à ne donner que si l'élève le demande ») ; le
    # panneau, que l'élève lit, ne reçoit pas cette partie ni la consigne. Levier `consigne_au_panneau`.
    from src.collect.controles_v3b import MARQUE_DEMANDE

    def pour_eleve(l: str) -> str:
        l = l[2:] if l.startswith("- ") else l
        if _sabotage() != "consigne_au_panneau" and MARQUE_DEMANDE in l:
            l = l[:l.index("Mot officiel et date")].rstrip() if "Mot officiel et date" in l else l
        return l
    return {"lignes": [pour_eleve(l) for l in lignes],
            "sources": [forme.source(con, s) for s in sids]}


def lire(con: sqlite3.Connection, ids: list[str], appeler_modele=None, base_sha: str | None = None) -> dict:
    """`{fiches, inconnus}` dans l'ordre de `ids`. `appeler_modele` n'est utilisé que par le levier G-P1."""
    if _sabotage() == "fiches_appel_modele" and appeler_modele is not None:
        appeler_modele()
    regles = dict(con.execute("SELECT champ, montre_au_modele FROM champ").fetchall())
    libelles = dict(con.execute("SELECT champ, libelle FROM champ").fetchall())
    departements = noms_departements(con)
    fiches, inconnus = [], []
    for i in ids:
        fi = fiche(con, i, regles, libelles, departements, base_sha=base_sha)
        (fiches.append(fi) if fi else inconnus.append(i))
    # Domaines (marche M2, trame v1.3) : bloc absent quand aucun principal n'est relu ; le front garde `domaine`.
    blocs = domaines.lire(con, [fi["id"] for fi in fiches])
    for fi in fiches:
        if blocs.get(fi["id"]):
            fi["domaines"] = blocs[fi["id"]]
    return {"fiches": fiches, "inconnus": inconnus}
