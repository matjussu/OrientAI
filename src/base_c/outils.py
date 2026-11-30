"""Fonctions à filtres fermés sur la base de l'étape C (contrat §8, bornes de la v0.1).

Le modèle n'écrit jamais de SQL : il appelle ces fonctions, dont chaque filtre est typé et borné.
Chaque résultat renvoie les filtres effectivement appliqués (normalisés), pour que l'écran de Matteo
affiche « filtres traduits ».

Bornes, fixées une fois pour toutes :
- `*_min` inclusif (>=), `*_max` strict (<), comparés sur la valeur publiée, sans arrondi ;
- `pres_de` : distance <= rayon, en km non arrondis (l'arrondi à 0,1 km ne sert qu'à l'affichage) ;
- une formation dont le chiffre filtré est « non disponible » ne passe pas le filtre, et elle est
  comptée dans `ecartees_non_disponible`.
"""
from __future__ import annotations

import difflib
import sqlite3
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from src.base_c import SANS_SESSION, haversine_km, montre_au_modele
from src.collect.communes import cle_nom

BASE_DEFAUT = Path(__file__).resolve().parents[2] / "data/processed/base_etape_c.sqlite"

# Types admis par la couche base : lus dans la base à l'ouverture (`types_admis`), plus les types calculés. B29, lot
# ménage (go de Matteo 11950) : la liste tapée qui les précédait était juste sur 943d7a1d9d2d (13 types stockés plus
# « cs »), mais rien ne la gardait contre un type neuf (docs/couverture/menage/CRITERE-menage.md, C3).
# « licence » inclut la LAS : une LAS est une licence avec option accès santé (règle du gate C).
DEPLIAGE_TYPES = {"licence": ("licence", "las")}
# B26 (ordre 2026-10-08-1755, go de Matteo 11929) : « cs » est un type calculé, pas une valeur de formation.type. Ce sont
# les fiches que lien_lu relie par releve_de à un diplôme dn:cs: ; elles gardent le type « autre » dans la base, qui
# en compte 140 dont 58 sans rapport avec les CS (docs/couverture/outils/mesures/etat_autre_943d.json : 82 CS sur
# 943d7a1d9d2d). Seule la v2i expose ce type à son modèle.
TYPES_CALCULES = {"cs": "f.id IN (SELECT de FROM lien_lu WHERE nature = 'releve_de' AND vers LIKE 'dn:cs:%')",
                  # Lot 1 éco-gestion (ordre 2026-10-22-1450) : les DCG gardent le type « autre » (fili Parcoursup « Autre
                  # formation ») ; leur règle d'entrée E07 de la table A les désigne. Mesure du 22/10 (C6,
                  # tests/test_couverture_menage.py) : sans ce type, 200 DCG reliés à des métiers relus n'étaient
                  # atteignables par aucun type filtrable.
                  "dcg": "f.domaine_regle = 'E07'",
                  # Licence pro à part entière (Matteo 15610, Jarvis 17/11, docs/catalogue/CONCEPTION-licence-pro-moteur.md) :
                  # les fiches que Parcoursup et SISE appellent « Licence professionnelle » (type stocké « autre »). Les BUT,
                  # licence professionnelle en IUT par leur nom d'usage (arrêté du 6/12/2019, art. 2), gardent leur type.
                  "licence_pro": "f.type_libelle = 'Licence professionnelle'"}
# Les tris et les seuils peuvent porter sur un champ non montré (open data gardée pour les filtres, contrat de
# concordance du 25/09) ; sa valeur n'est jamais renvoyée.
TRIS_POSTBAC = ("taux_acces", "places", "candidats_ont_postule", "part_bac_general_neobacheliers_bilan_final",
                "part_bac_techno_neobacheliers_bilan_final", "part_bac_pro_neobacheliers_bilan_final", "distance")
TRIS_MASTERS = ("candidatures_campagne_precedente", "taux_acces", "acceptes_total", "distance")
LIMITE_MAX = 50
RAYON_MAX_KM = 300.0
CHAMPS_DEFAUT_POSTBAC = ("taux_acces", "places")
# « @* » : la session que porte la formation (capacité de la campagne en cours, ou 2025 sans fiche en cours).
CHAMPS_DEFAUT_MASTERS = ("capacite_accueil@*", "candidatures_campagne_precedente", "taux_acces")


class FiltreInvalide(ValueError):
    """Un filtre hors de la liste fermée : l'erreur nomme les valeurs admises les plus proches."""


@dataclass
class Base:
    con: sqlite3.Connection
    types: tuple[str, ...] | None = field(default=None, repr=False)   # cache de types_admis
    # B183 (lot L1, 27/10) : clé de comparaison de chaque intitulé, calculée une fois par connexion (la base est en
    # lecture seule) au lieu d'une fois par fiche et par recherche.
    cles_intitule: dict[str, str] | None = field(default=None, repr=False)
    # Train P1 (B195, ordre 2026-10-27-1915) : clés de domaine principal admises, lues une fois par connexion. Mesure du
    # 27/10 sur la base L3 : la requête DISTINCT sur la vue récursive rangement_lu prend 53 ms (12 ms sur la v2p), et
    # chaque recherche par domaine la rejouait.
    domaines_admis: list[str] | None = field(default=None, repr=False)

    def cle_intitule(self, id_: str, intitule: str | None) -> str:
        if self.cles_intitule is None:
            self.cles_intitule = {r[0]: cle_nom(r[1] or "") for r in self.con.execute("SELECT id, intitule FROM formation")}
        cle = self.cles_intitule.get(id_)
        return cle if cle is not None else cle_nom(intitule or "")

    @classmethod
    def ouvrir(cls, chemin: Path | str = BASE_DEFAUT) -> "Base":
        uri = f"file:{Path(chemin)}?mode=ro"
        con = sqlite3.connect(uri, uri=True)
        con.row_factory = sqlite3.Row
        return cls(con)

    def fermer(self) -> None:
        self.con.close()


# ── Communes et valeurs admises ────────────────────────────────────────────────────────────
def trouver_commune(base: Base, nom: str, departement: str | None = None) -> list[dict]:
    """Communes dont le nom correspond. Plusieurs candidats = au modèle de choisir ou de demander."""
    sql = "SELECT code_insee, nom, code_departement, region FROM commune WHERE cle = ?"
    args: list = [cle_nom(nom)]
    if departement:
        sql += " AND code_departement = ?"
        args.append(departement)
    return [dict(r) for r in base.con.execute(sql + " ORDER BY code_insee", args)]


def lister_valeurs(base: Base, champ: str, types: list[str] | None = None,
                   types_en_plus: dict[str, str] | None = None) -> list[tuple[str, int]]:
    """Valeurs exactes admises par un filtre, avec le nombre de formations. `types_en_plus` : comme pour la recherche
    (`_filtre_types`), une condition de plus par type passée par l'appelant."""
    colonnes = {"type": "f.type", "filiere": "f.filiere", "region": "l.region", "departement": "l.code_departement",
                "region_academique": "f.region_academique", "secteur_master": "f.domaine_regle"}
    if champ not in colonnes:
        raise FiltreInvalide(f"champ {champ!r} inconnu ; admis : {', '.join(colonnes)}")
    col = colonnes[champ]
    sql = f"SELECT {col} AS v, COUNT(DISTINCT f.id) AS n FROM formation f JOIN lieu l ON l.id = f.id WHERE {col} IS NOT NULL"
    args: list = []
    if types:
        cond, stockes = _filtre_types(base, types, types_en_plus)
        sql += f" AND {cond}"
        args += stockes
    return [(r["v"], r["n"]) for r in base.con.execute(sql + f" GROUP BY {col} ORDER BY {col}", args)]


def types_admis(base: Base) -> tuple[str, ...]:
    """Les valeurs de formation.type de la base, puis les types calculés (TYPES_CALCULES)."""
    if base.types is None:
        stockes = [r[0] for r in base.con.execute("SELECT DISTINCT type FROM formation WHERE type IS NOT NULL ORDER BY type")]
        base.types = (*stockes, *[t for t in TYPES_CALCULES if t not in stockes])
    return base.types


def _deplier_types(base: Base, types: list[str]) -> list[str]:
    admis = types_admis(base)
    for t in types:
        if t not in admis:
            raise FiltreInvalide(f"type {t!r} inconnu ; admis : {', '.join(admis)}")
    return sorted({x for t in types for x in DEPLIAGE_TYPES.get(t, (t,))})


def _filtre_types(base: Base, types: list[str], en_plus: dict[str, str] | None = None) -> tuple[str, list[str]]:
    """Condition SQL d'un filtre de types et ses arguments : les types stockés par f.type, les types calculés par leur
    condition (TYPES_CALCULES), réunis par OU. `en_plus` : une condition de plus pour un type, passée par l'appelant
    (lot prépas, B31 : la règle vit dans src/v2, sous l'empreinte du cerveau ; sans elle, rien ne change ici)."""
    tt = _deplier_types(base, types)
    stockes = [t for t in tt if t not in TYPES_CALCULES]
    conds = ([f"f.type IN ({','.join('?' * len(stockes))})"] if stockes else []) + \
        [TYPES_CALCULES[t] for t in tt if t in TYPES_CALCULES] + [(en_plus or {})[t] for t in tt if t in (en_plus or {})]
    return "(" + " OR ".join(conds) + ")", stockes


def _verifier_liste(base: Base, champ: str, demandees: list[str], types: list[str] | None = None) -> None:
    admises = {v for v, _ in lister_valeurs(base, champ, types)}
    for d in demandees:
        if d not in admises:
            proches = difflib.get_close_matches(d, sorted(admises), n=5, cutoff=0.5)
            raise FiltreInvalide(f"{champ} {d!r} inconnu ; valeurs proches : {proches}")


# ── Recherche ──────────────────────────────────────────────────────────────────────────────
def _centre(base: Base, code_insee: str) -> tuple[float, float, str]:
    r = base.con.execute("SELECT lat, lon, nom FROM commune WHERE code_insee = ?", (code_insee,)).fetchone()
    if r is None or r["lat"] is None:
        raise FiltreInvalide(f"commune {code_insee!r} inconnue ou sans centre ; utiliser trouver_commune")
    return r["lat"], r["lon"], r["nom"]


def _valeurs(base: Base, ids: list[str], champs: list[tuple[str, str]]) -> dict[str, dict[str, dict]]:
    """{id: {"champ@session" ou "champ": {valeur, unite, statut, raison, portee, source_id, millesime, identifiant}}}"""
    out: dict[str, dict[str, dict]] = {i: {} for i in ids}
    if not ids or not champs:
        return out
    for i in range(0, len(ids), 500):
        lot = ids[i:i + 500]
        for champ, session in champs:
            sql = (f"SELECT * FROM valeur_lue WHERE id IN ({','.join('?' * len(lot))}) AND champ = ?"
                   + ("" if session is None else " AND session = ?"))
            args = [*lot, champ] + ([] if session is None else [session])
            for r in base.con.execute(sql, args):
                cle = champ if r["session"] == SANS_SESSION else f"{champ}@{r['session']}"
                out[r["id"]][cle] = {
                    "valeur": r["valeur_num"] if r["valeur_num"] is not None else r["valeur_texte"],
                    "unite": r["unite"], "statut": r["statut"], "raison": r["raison"], "portee": r["portee"],
                    "source_id": r["source_id"], "millesime": r["millesime"], "identifiant": r["identifiant_source"],
                }
    return out


def _parse_champ(base: Base, texte: str, session_defaut: str) -> tuple[str, str | None]:
    """« taux_acces@2023 » -> ("taux_acces", "2023") ; « taux_acces » -> session par défaut si le champ en a."""
    nom, _, s = texte.partition("@")
    r = base.con.execute("SELECT sessions FROM champ WHERE champ = ?", (nom,)).fetchone()
    if r is None:
        raise FiltreInvalide(f"champ {nom!r} inconnu")
    if r["sessions"] == SANS_SESSION:
        return nom, SANS_SESSION
    if s == "*":
        return nom, None
    return nom, s or session_defaut


def _regles(base: Base) -> dict[str, str]:
    return {r["champ"]: r["montre_au_modele"] for r in base.con.execute("SELECT champ, montre_au_modele FROM champ")}


def _montrees(regles: dict[str, str], espace: str, valeurs: dict[str, dict]) -> dict[str, dict]:
    """Les seules valeurs qui sortent vers le modèle (une par notion, contrat de concordance §7).

    Levier de falsification du contrôle de concordance : ORIENTIA_SABOTAGE_CONCORDANCE=doublon remet dans la sortie
    un doublon (les admis au bilan final), que `src/eval/concordance.py` doit voir."""
    import os
    if os.environ.get("ORIENTIA_SABOTAGE_CONCORDANCE") == "doublon":
        regles = {**regles, "admis_bilan_final": "1"}
    out = {}
    for cle, v in valeurs.items():
        champ, _, session = cle.partition("@")
        if montre_au_modele(regles.get(champ, "0"), espace, session or SANS_SESSION):
            out[cle] = v
    return out


def _cle(champ: str, session: str | None) -> str:
    return champ if session in (None, SANS_SESSION) else f"{champ}@{session}"


# B722 (ordre 2026-11-29-1625, GO de Matteo 16077) : sans tri ni pres_de, la liste post-bac sort des places les plus
# nombreuses aux plus petites (session de l'appel), puis par id ; les fiches sans chiffre de places publié à la fin.
# Rejeu gratuit sur la base servie 6c6761484548 : 18 cas sur 18 en simulation (29/11, docs/couverture/b722/CONCEPTION.md,
# mesures/2_regles.txt), 17 sur 18 sur ce code contre 10 avec l'ordre des ids (30/11, docs/couverture/train-2026-12-01/
# RAPPORT.md, section 2) : la recherche par intitulé range le bloc enrichi après le littéral, et la fiche attendue de Q18
# (ESSEC, sans « bachelor » dans l'intitulé) y tombe au rang 222 (B746). Les masters gardent l'ordre des ids
# (B740, non mesuré). Levier ORIENTIA_SABOTAGE_V2=ordre_par_id : l'ordre d'avant, sans résumé, donc l'en-tête d'avant.
CHAMP_ORDRE = "places"
# Raison écrite par la construction pour 2 560 des 2 645 fiches post-bac sans places 2025 (relevé du 29/11, même base).
RAISON_NOUVELLE = "nouvelle au catalogue 2026"


def _ordre_par_id() -> bool:
    import os
    return os.environ.get("ORIENTIA_SABOTAGE_V2") == "ordre_par_id"


def _ordre_de(vals: dict[str, dict[str, dict]], ids: list[str], session: str) -> tuple[dict[str, tuple], dict]:
    cle_v, cles, sans, nouvelles = _cle(CHAMP_ORDRE, session), {}, 0, 0
    for i in ids:
        x = vals.get(i, {}).get(cle_v)
        v = x["valeur"] if x and x["statut"] == "disponible" else None
        cles[i] = (v is None, -(v or 0), i)
        if v is None:
            sans += 1
            nouvelles += bool(x and RAISON_NOUVELLE in (x["raison"] or ""))
    return cles, {"champ": CHAMP_ORDRE, "session": session, "sans_chiffre": sans, "nouvelles_2026": nouvelles}


def ordre_places(base: Base, ids: list[str], session: str) -> tuple[dict[str, tuple], dict] | None:
    """Clé de rang de chaque id (places décroissantes, sans chiffre à la fin, puis id) et résumé pour l'en-tête. La
    couche v2 l'applique à ses fusions de plusieurs appels, pour que la base et elle rangent par la même clé. None sous
    le levier `ordre_par_id`."""
    if _ordre_par_id():
        return None
    return _ordre_de(_valeurs(base, ids, [(CHAMP_ORDRE, session)]), ids, session)


def _rechercher(base: Base, *, espaces: tuple[str, ...], types, filieres, intitule_contient, apprentissage, statut,
                communes, departements, regions, regions_academiques, pres_de, seuils, session, champs, tri, limite,
                champs_defaut, tris_admis, secteurs=None, domaines=None, types_en_plus=None,
                ordre_places: bool = False) -> dict:
    if limite is not None and (limite < 1 or limite > LIMITE_MAX):
        raise FiltreInvalide(f"limite {limite} hors de [1, {LIMITE_MAX}]")
    appliques: dict = {"session": session}
    sql = ["SELECT f.* FROM formation f WHERE f.espace IN (%s)" % ",".join("?" * len(espaces))]
    args: list = list(espaces)
    if types:
        cond, stockes = _filtre_types(base, types, types_en_plus)
        sql.append(f"AND {cond}")
        args += stockes
        appliques["types"] = _deplier_types(base, types)
    if filieres:
        _verifier_liste(base, "filiere", filieres)
        sql.append(f"AND f.filiere IN ({','.join('?' * len(filieres))})")
        args += filieres
        appliques["filieres"] = list(filieres)
    if apprentissage is not None:
        sql.append("AND f.apprentissage = ?")
        args.append(1 if apprentissage else 0)
        appliques["apprentissage"] = bool(apprentissage)
    if statut is not None:
        if statut not in ("public", "prive"):
            raise FiltreInvalide("statut : « public » ou « prive »")
        sql.append("AND f.statut = ?")
        args.append("Public" if statut == "public" else "Privé")
        appliques["statut"] = statut
    if secteurs:
        sql.append(f"AND f.domaine_regle IN ({','.join('?' * len(secteurs))})")
        args += [f"MM:{x}" for x in secteurs]
        appliques["secteurs"] = list(secteurs)
    if regions_academiques:
        _verifier_liste(base, "region_academique", regions_academiques)
        sql.append(f"AND f.region_academique IN ({','.join('?' * len(regions_academiques))})")
        args += regions_academiques
        appliques["regions_academiques"] = list(regions_academiques)
    if domaines:
        # Domaines (marche M3, ordre 2026-10-04-1548) : le rangement PRINCIPAL lu par la vue rangement_lu (P5), jamais
        # un secondaire. Mesure du 04/10 sur la base a49826ee3c9f : « maths » en principal = 554 fiches, 740 avec les
        # secondaires, dont 58 LAS et 23 PASS.
        if base.domaines_admis is None:
            base.domaines_admis = [r[0] for r in base.con.execute(
                "SELECT DISTINCT cle FROM rangement_lu WHERE role = 'principal' ORDER BY cle")]
        admis = base.domaines_admis
        inconnus = [d for d in domaines if d not in admis]
        if inconnus:
            raise FiltreInvalide(f"domaines inconnus {inconnus} ; admis : {', '.join(admis)}")
        # B183 (lot L1, 27/10) : sous-requête non corrélée, calculée une fois. La forme EXISTS corrélée rejouait la vue
        # récursive rangement_lu pour chaque formation : coût en produit des deux tailles (mesures dans
        # docs/couverture/l1/RAPPORT-L1.md). Même ensemble de fiches par construction (EXISTS corrélé sur r.id = f.id).
        sql.append("AND f.id IN (SELECT r.id FROM rangement_lu r WHERE r.role = 'principal' "
                   f"AND r.cle IN ({','.join('?' * len(domaines))}))")
        args += list(domaines)
        appliques["domaines"] = list(domaines)
    for nom_filtre, col, liste in (("communes", "code_insee", communes), ("departements", "code_departement", departements),
                                   ("regions", "region", regions)):
        if liste:
            if nom_filtre == "regions":
                _verifier_liste(base, "region", liste)
            # B183 : même réécriture (SQLite cherchait les lieux de la commune pour chaque formation, par lieu_insee).
            sql.append(f"AND f.id IN (SELECT l.id FROM lieu l WHERE l.{col} IN ({','.join('?' * len(liste))}))")
            args += list(liste)
            appliques[nom_filtre] = list(liste)
    curseur = base.con.execute(" ".join(sql) + " ORDER BY f.id", args)
    if intitule_contient:
        # B183 : filtre sur la ligne brute, dictionnaire construit pour les seules fiches gardées.
        motif = cle_nom(intitule_contient)
        lignes = [dict(r) for r in curseur if motif in base.cle_intitule(r["id"], r["intitule"])]
        appliques["intitule_contient"] = intitule_contient
    else:
        lignes = [dict(r) for r in curseur]

    distances: dict[str, float | None] = {}
    if pres_de:
        rayon = float(pres_de["rayon_km"])
        if rayon <= 0 or rayon > RAYON_MAX_KM:
            raise FiltreInvalide(f"rayon {rayon} hors de ]0, {RAYON_MAX_KM}]")
        lat0, lon0, nom0 = _centre(base, pres_de["code_insee"])
        appliques["pres_de"] = {"code_insee": pres_de["code_insee"], "commune": nom0, "rayon_km": rayon,
                                "mesure": "à vol d'oiseau, jusqu'au centre de la commune"}
        gardees = []
        for r in lignes:
            d = [haversine_km(l["lat"], l["lon"], lat0, lon0)
                 for l in base.con.execute("SELECT lat, lon FROM lieu WHERE id = ? AND lat IS NOT NULL", (r["id"],))]
            distances[r["id"]] = min(d) if d else None
            if d and min(d) <= rayon:
                gardees.append(r)
        lignes = gardees

    # Seuils : *_min inclusif, *_max strict, valeur publiée sans arrondi.
    ecartees = 0
    champs_seuils = sorted({c for c, _, _ in seuils})
    vals = _valeurs(base, [r["id"] for r in lignes], [(c, session) for c in champs_seuils])
    for champ, sens, borne in seuils:
        appliques[f"{champ}_{sens}"] = borne
        gardees = []
        for r in lignes:
            v = vals[r["id"]].get(_cle(champ, session))
            if v is None or v["statut"] != "disponible":
                ecartees += 1
                continue
            if (sens == "min" and v["valeur"] >= borne) or (sens == "max" and v["valeur"] < borne):
                gardees.append(r)
        lignes = gardees

    demandes = [_parse_champ(base, c, session) for c in (champs or [])]
    defaut = [_parse_champ(base, c, session) for c in champs_defaut]
    a_rendre = list(dict.fromkeys(defaut + demandes + [(c, session) for c in champs_seuils]))
    if tri and tri["champ"] != "distance":
        a_rendre.append((tri["champ"], session))
        a_rendre = list(dict.fromkeys(a_rendre))
    vals = _valeurs(base, [r["id"] for r in lignes], a_rendre)

    if tri:
        if tri["champ"] not in tris_admis or tri.get("sens", "desc") not in ("asc", "desc"):
            raise FiltreInvalide(f"tri {tri!r} ; champs admis : {', '.join(tris_admis)}, sens asc ou desc")
        if tri["champ"] == "distance" and not pres_de:
            raise FiltreInvalide("tri par distance sans pres_de")
        desc = tri.get("sens", "desc") == "desc"

        def cle_tri(r):
            if tri["champ"] == "distance":
                v = distances.get(r["id"])
            else:
                x = vals[r["id"]].get(_cle(tri["champ"], session))
                v = x["valeur"] if x and x["statut"] == "disponible" else None
            # Non disponible toujours en dernier ; ex aequo départagés par l'identifiant.
            return (v is None, -(v or 0) if desc else (v or 0), r["id"])
        lignes.sort(key=cle_tri)
        appliques["tri"] = {"champ": tri["champ"], "sens": "desc" if desc else "asc"}
    elif pres_de:
        lignes.sort(key=lambda r: (distances.get(r["id"]) is None, distances.get(r["id"]) or 0, r["id"]))
    resume_ordre = None
    if ordre_places and not tri and not pres_de and not _ordre_par_id():
        # B722 : `vals` porte déjà les places de la session (CHAMPS_DEFAUT_POSTBAC) ; à défaut, _ordre_de les lit absentes.
        if (CHAMP_ORDRE, session) not in a_rendre:
            vals = {i: {**vals[i], **v} for i, v in _valeurs(base, list(vals), [(CHAMP_ORDRE, session)]).items()}
        cles, resume_ordre = _ordre_de(vals, [r["id"] for r in lignes], session)
        lignes.sort(key=lambda r: cles[r["id"]])

    total = len(lignes)
    par_type = dict(sorted(Counter(r["type"] for r in lignes).items(), key=lambda x: (-x[1], x[0])))
    lignes = lignes[:limite]
    ids = [r["id"] for r in lignes]
    lieux = {i: [dict(l) for l in base.con.execute("SELECT commune, code_insee, code_departement, region, precision_geo "
                                                   "FROM lieu WHERE id = ? ORDER BY rang", (i,))] for i in ids}
    resultats = []
    regles = _regles(base)
    for r in lignes:
        item = {"id": r["id"], "intitule": r["intitule"], "etablissement": r["etablissement"], "type": r["type"],
                "filiere": r["filiere"], "apprentissage": bool(r["apprentissage"]),
                "commune": (lieux[r["id"]] or [{}])[0].get("commune"), "lieux": lieux[r["id"]],
                "lien_officiel": r["lien_officiel"], "valeurs": _montrees(regles, r["espace"], vals[r["id"]])}
        if pres_de:
            item["distance_km"] = round(distances[r["id"]], 1) if distances.get(r["id"]) is not None else None
        resultats.append(item)
    sources_ids = sorted({v["source_id"] for x in resultats for v in x["valeurs"].values() if v["source_id"]})
    sources = {r["source_id"]: {"libelle": r["libelle"], "url": r["url"]}
               for r in base.con.execute(f"SELECT * FROM source WHERE source_id IN ({','.join('?' * len(sources_ids))})", sources_ids)}
    res = {"filtres_appliques": appliques, "nb_resultats": total, "tronque": limite is not None and total > limite,
           "limite": limite,
           "ecartees_non_disponible": ecartees, "resultats": resultats, "sources": sources}
    if domaines:
        res["par_type"] = par_type   # décompte avant la troncature : rendu seulement avec le filtre domaines
    if resume_ordre:
        res["ordre"] = resume_ordre  # décompte avant la troncature : la ligne d'en-tête de la v2 (B722)
    return res


def chercher_formations(base: Base, *, types: list[str] | None = None, filieres: list[str] | None = None,
                        intitule_contient: str | None = None, apprentissage: bool | None = None,
                        statut: str | None = None, communes: list[str] | None = None,
                        departements: list[str] | None = None, regions: list[str] | None = None,
                        pres_de: dict | None = None,
                        taux_acces_min: float | None = None,   # >= (inclusif)
                        taux_acces_max: float | None = None,   # <  (strict)
                        places_min: float | None = None,       # >=
                        part_bac_techno_min: float | None = None,  # >=, part parmi les admis néo-bacheliers
                        part_bac_pro_min: float | None = None,     # >=, idem
                        session: str = "2025", champs: list[str] | None = None, tri: dict | None = None,
                        limite: int | None = 20, domaines: list[str] | None = None,
                        types_en_plus: dict[str, str] | None = None) -> dict:
    """Formations post-bac (Parcoursup et apprentissage) qui passent tous les filtres. `limite=None` : toutes, sans
    plafond (usage interne : le pré-filtre de la recherche par intitulé, B24 ; le modèle reste borné par son schéma)."""
    if session not in ("2023", "2024", "2025"):
        raise FiltreInvalide("session : 2023, 2024 ou 2025")
    seuils = [(c, s, b) for c, s, b in (("taux_acces", "min", taux_acces_min), ("taux_acces", "max", taux_acces_max),
                                         ("places", "min", places_min), ("part_bac_techno_neobacheliers_bilan_final", "min", part_bac_techno_min),
                                         ("part_bac_pro_neobacheliers_bilan_final", "min", part_bac_pro_min)) if b is not None]
    return _rechercher(base, espaces=("psup", "psup_app"), types=types, filieres=filieres,
                       intitule_contient=intitule_contient, apprentissage=apprentissage, statut=statut,
                       communes=communes, departements=departements, regions=regions, regions_academiques=None,
                       pres_de=pres_de, seuils=seuils, session=session, champs=champs, tri=tri, limite=limite,
                       champs_defaut=CHAMPS_DEFAUT_POSTBAC, tris_admis=TRIS_POSTBAC, domaines=domaines,
                       types_en_plus=types_en_plus, ordre_places=True)


def chercher_masters(base: Base, *, mention_contient: str | None = None, secteurs: list[str] | None = None,
                     regions_academiques: list[str] | None = None, departements: list[str] | None = None,
                     pres_de: dict | None = None, alternance: bool | None = None,
                     capacite_min: float | None = None,  # >=
                     champs: list[str] | None = None, tri: dict | None = None, limite: int = 20,
                     domaines: list[str] | None = None) -> dict:
    """Masters MonMaster 2025 (informatique et maths) qui passent tous les filtres."""
    res = _rechercher(base, espaces=("mm",), types=None, filieres=None, intitule_contient=mention_contient,
                      apprentissage=alternance, statut=None, communes=None, departements=departements, regions=None,
                      regions_academiques=regions_academiques, pres_de=pres_de,
                      seuils=[("capacite_campagne_2025", "min", capacite_min)] if capacite_min is not None else [],
                      session="2025", champs=champs, tri=tri, limite=limite,
                      champs_defaut=CHAMPS_DEFAUT_MASTERS, tris_admis=TRIS_MASTERS, secteurs=secteurs,
                      domaines=domaines)
    if "apprentissage" in res["filtres_appliques"]:
        res["filtres_appliques"]["alternance"] = res["filtres_appliques"].pop("apprentissage")
    if "intitule_contient" in res["filtres_appliques"]:
        res["filtres_appliques"]["mention_contient"] = res["filtres_appliques"].pop("intitule_contient")
    return res


def lire_fiche(base: Base, id_: str) -> dict:
    """Tout ce que la base sait d'une formation, chaque chiffre avec sa source, sa portée et sa raison."""
    f = base.con.execute("SELECT * FROM formation WHERE id = ?", (id_,)).fetchone()
    if f is None:
        raise FiltreInvalide(f"formation {id_!r} inconnue")
    valeurs = {}
    for r in base.con.execute("SELECT * FROM valeur_lue WHERE id = ? ORDER BY champ, session", (id_,)):
        valeurs[_cle(r["champ"], r["session"])] = {
            "valeur": r["valeur_num"] if r["valeur_num"] is not None else r["valeur_texte"], "unite": r["unite"],
            "statut": r["statut"], "raison": r["raison"], "portee": r["portee"], "source_id": r["source_id"],
            "millesime": r["millesime"], "identifiant": r["identifiant_source"], "rattachement": r["rattachement"]}
    valeurs = _montrees(_regles(base), f["espace"], valeurs)
    sids = sorted({v["source_id"] for v in valeurs.values() if v["source_id"]})
    return {
        "formation": dict(f),
        "lieux": [dict(r) for r in base.con.execute("SELECT * FROM lieu WHERE id = ? ORDER BY rang", (id_,))],
        "valeurs": valeurs,
        "insertion": [dict(r) for r in base.con.execute("SELECT * FROM insertion_lue WHERE id = ? ORDER BY rang", (id_,))],
        "alternance_liens": [dict(r) for r in base.con.execute("SELECT * FROM alternance_lien WHERE id = ?", (id_,))],
        "sources": {r["source_id"]: dict(r) for r in base.con.execute(
            f"SELECT * FROM source WHERE source_id IN ({','.join('?' * len(sids))})", sids)},
    }
