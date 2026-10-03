"""Génère la page « Visite de la base » (ordre 2026-10-03-1928) à partir de la base de l'étape C.

Lecture seule : la base est ouverte en mode=ro&immutable=1, et son sha256 est relu après la génération.
Aucun chiffre n'est écrit à la main : tout ce que la page affiche sort de la base, ou d'une table de
référence du dépôt dont la base porte l'empreinte (meta.entrees), vérifiée ici.

    .venv/bin/python -m scripts.visite.generer_visite --base data/processed/base_etape_c.sqlite \
        --sortie docs/visite/sortie

Sorties : visite.html (page autonome, données principales en ligne) et visite-valeurs.json (les chiffres
de chaque fiche, chargés par la page au premier usage de la recherche).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
GABARIT = Path(__file__).with_name("gabarit.html")
TABLE_TYPES = RACINE / "data/reference/types_etape_c.csv"
V2 = RACINE / "src/api/v2.py"

# Cadres de la carte (lat min, lat max, lon min, lon max). Un lieu est rangé dans le cadre qui contient ses
# coordonnées, pas selon sa région déclarée : la base a un lieu déclaré en Île-de-France placé à Mayotte.
CADRES = {
    "metropole": ("France métropolitaine", 41.2, 51.2, -5.3, 9.7),
    "guadeloupe": ("Guadeloupe", 15.8, 16.55, -61.85, -61.0),
    "martinique": ("Martinique", 14.38, 14.9, -61.25, -60.8),
    "guyane": ("Guyane", 2.1, 5.8, -54.6, -51.6),
    "reunion": ("La Réunion", -21.4, -20.85, 55.2, 55.85),
    "mayotte": ("Mayotte", -13.05, -12.6, 44.98, 45.32),
    "polynesie": ("Polynésie française", -17.9, -17.4, -149.95, -149.1),
}
GRILLE_METROPOLE = 150  # cellules en largeur pour la silhouette tirée des centres de commune


def sha256_fichier(chemin: Path) -> str:
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def sha_epingle() -> str:
    """Le sha que la prod exige (ATTENDU["base_sha256"] de src/api/v2.py), lu dans le code, pas recopié."""
    m = re.search(r'"base_sha256":\s*"([0-9a-f]{64})"', V2.read_text(encoding="utf-8"))
    if not m:
        raise SystemExit("épingle base_sha256 introuvable dans src/api/v2.py")
    return m.group(1)


def ouvrir(base: Path) -> sqlite3.Connection:
    con = sqlite3.connect(f"file:{base}?mode=ro&immutable=1", uri=True)
    con.row_factory = sqlite3.Row
    return con


def empreinte_canonique(con: sqlite3.Connection) -> str:
    """Même calcul que src.collect.base_etape_c.empreinte_canonique, mais sur la connexion en lecture seule."""
    from src.collect.base_etape_c import TOUTES_CLES

    h = hashlib.sha256()
    for table, cles in TOUTES_CLES.items():
        if table == "meta":
            continue
        cur = con.execute(f"SELECT * FROM {table} ORDER BY {', '.join(cles)}")
        cols = [d[0] for d in cur.description]
        h.update(table.encode())
        for row in cur:
            h.update(json.dumps(dict(zip(cols, tuple(row))), ensure_ascii=False, sort_keys=True).encode())
    return h.hexdigest()


def lignes(con, sql, *args):
    return [dict(r) for r in con.execute(sql, args)]


def un(con, sql, *args):
    return con.execute(sql, args).fetchone()[0]


# ── Parties ─────────────────────────────────────────────────────────────────────────────────

def comptes(con) -> dict:
    objets = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type IN ('table','view') ORDER BY name")]
    return {o: un(con, f'SELECT COUNT(*) FROM "{o}"') for o in objets}


def types_formation(con, meta_entrees) -> list[dict]:
    """Libellés des types : table de référence du dépôt, dont la base porte le sha (meta.entrees.table_types)."""
    attendu = meta_entrees["table_types"]["sha256"]
    if sha256_fichier(TABLE_TYPES) != attendu:
        raise SystemExit(f"{TABLE_TYPES} ne correspond pas à la table dont la base a été construite")
    motifs = {}
    for ligne in TABLE_TYPES.read_text(encoding="utf-8").splitlines()[1:]:
        regle, _fili, _tf, code, motif = ligne.split(";", 4)
        motifs.setdefault(code, motif.split(" (")[0])
    sortie = []
    for r in lignes(con, """SELECT type, COUNT(*) n, COUNT(DISTINCT type_libelle) k, MIN(type_libelle) l
                            FROM formation GROUP BY type ORDER BY n DESC"""):
        # Un seul libellé dans la base pour ce type : c'est celui de la base ; sinon le motif de la table des types.
        libelle = r["l"] if r["k"] == 1 else motifs.get(r["type"], r["type"])
        sortie.append({"code": r["type"], "libelle": libelle[:1].upper() + libelle[1:], "n": r["n"]})
    return sortie


def domaines(con) -> list[dict]:
    return lignes(con, """SELECT cle, libelle, COUNT(DISTINCT id) n FROM rangement_lu WHERE role = 'principal'
                          GROUP BY cle, libelle ORDER BY n DESC""")


def cadre_de(lat, lon):
    for cle, (_lib, la0, la1, lo0, lo1) in CADRES.items():
        if la0 <= lat <= la1 and lo0 <= lon <= lo1:
            return cle
    return None


def projeter(cle, lat, lon, largeur):
    """Projection équirectangulaire corrigée de la latitude moyenne du cadre ; renvoie (x, y, hauteur)."""
    _lib, la0, la1, lo0, lo1 = CADRES[cle]
    k = math.cos(math.radians((la0 + la1) / 2))
    echelle = largeur / ((lo1 - lo0) * k)
    hauteur = (la1 - la0) * echelle
    return (lon - lo0) * k * echelle, (la1 - lat) * echelle, hauteur


def silhouettes(con) -> dict:
    """Fond de carte tiré des centres de commune de la table commune : chaque cellule occupée devient un carré."""
    sortie = {}
    largeurs = {"metropole": 600}
    for cle in CADRES:
        largeur = largeurs.get(cle, 160)
        n_col = GRILLE_METROPOLE if cle == "metropole" else 48
        pas = largeur / n_col
        cellules = set()
        n_communes = 0
        _lib, la0, la1, lo0, lo1 = CADRES[cle]
        for lat, lon in con.execute("SELECT lat, lon FROM commune WHERE lat BETWEEN ? AND ? AND lon BETWEEN ? AND ?",
                                    (la0, la1, lo0, lo1)):
            x, y, h = projeter(cle, lat, lon, largeur)
            cellules.add((int(x // pas), int(y // pas)))
            n_communes += 1
        _, _, hauteur = projeter(cle, la0, lo0, largeur)
        if cle != "metropole":
            # Peu de communes outre-mer (de 12 à 34) : des carrés épars ne dessinent rien. On trace l'enveloppe
            # des centres de commune, épaissie par le trait (classe .terre-encart).
            pts = sorted({projeter(cle, lat, lon, largeur)[:2] for lat, lon in con.execute(
                "SELECT lat, lon FROM commune WHERE lat BETWEEN ? AND ? AND lon BETWEEN ? AND ?", (la0, la1, lo0, lo1))})
            enveloppe = _enveloppe(pts)
            d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in enveloppe) + "Z"
            sortie[cle] = {"libelle": CADRES[cle][0], "largeur": largeur, "hauteur": round(hauteur, 1), "d": d,
                           "communes": n_communes, "enveloppe": True}
            continue
        # Fermeture (dilater puis éroder d'une cellule) : bouche les trous entre centres de commune, garde le contour.
        voisins = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
        dilate = {(cx + dx, cy + dy) for cx, cy in cellules for dx, dy in voisins}
        cellules = {c for c in dilate if all((c[0] + dx, c[1] + dy) in dilate for dx, dy in voisins)} | cellules
        # Cellules contiguës d'une même ligne fusionnées en un seul rectangle : le tracé reste léger.
        lignes_ = defaultdict(list)
        for cx, cy in cellules:
            lignes_[cy].append(cx)
        morceaux = []
        for cy, xs in sorted(lignes_.items()):
            xs.sort()
            debut = prec = xs[0]
            for x in xs[1:] + [None]:
                if x is not None and x == prec + 1:
                    prec = x
                    continue
                w = (prec - debut + 1) * pas
                morceaux.append(f"M{debut * pas:.1f} {cy * pas:.1f}h{w:.1f}v{pas:.1f}h-{w:.1f}z")
                if x is not None:
                    debut = prec = x
        d = "".join(morceaux)
        sortie[cle] = {"libelle": CADRES[cle][0], "largeur": largeur, "hauteur": round(hauteur, 1), "d": d,
                       "communes": n_communes}
    return sortie


def _enveloppe(points):
    """Enveloppe convexe (chaîne monotone d'Andrew)."""
    if len(points) < 3:
        return points
    def croix(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    bas, haut = [], []
    for pt in points:
        while len(bas) >= 2 and croix(bas[-2], bas[-1], pt) <= 0:
            bas.pop()
        bas.append(pt)
    for pt in reversed(points):
        while len(haut) >= 2 and croix(haut[-2], haut[-1], pt) <= 0:
            haut.pop()
        haut.append(pt)
    return bas[:-1] + haut[:-1]


def carte(con, index_formation) -> dict:
    points = defaultdict(list)
    sans_position = 0
    hors_cadre = []
    par_precision = Counter()
    for r in con.execute("SELECT id, lat, lon, precision_geo, commune FROM lieu ORDER BY id, rang"):
        par_precision[r["precision_geo"]] += 1
        if r["lat"] is None:
            sans_position += 1
            continue
        cle = cadre_de(r["lat"], r["lon"])
        if cle is None:
            hors_cadre.append(r["id"])
            continue
        largeur = 600 if cle == "metropole" else 160
        x, y, _ = projeter(cle, r["lat"], r["lon"], largeur)
        points[(cle, round(x, 1), round(y, 1))].append((index_formation[r["id"]], r["commune"]))
    liste = [[cle, x, y, sorted({fi for fi, _ in f}), sorted({c for _, c in f if c})]
             for (cle, x, y), f in sorted(points.items())]
    return {"points": liste, "lieux": sum(par_precision.values()), "precision": dict(par_precision),
            "sans_position": sans_position, "hors_cadre": hors_cadre,
            "formations_placees": len({i for p in liste for i in p[3]})}


def plan(con, c) -> dict:
    return {
        "formation": c["formation"], "valeur": c["valeur"], "valeur_lue": c["valeur_lue"], "source": c["source"],
        "champ": c["champ"], "lieu": c["lieu"], "noeud": c["noeud"], "lien": c["lien"], "fait": c["fait"],
        "identifiant": c["identifiant"], "regle": c["regle"], "compatibilite": c["compatibilite"],
        "noeuds": lignes(con, "SELECT type_noeud, COUNT(*) n FROM noeud GROUP BY 1 ORDER BY n DESC"),
        "liens": lignes(con, "SELECT nature, COUNT(*) n FROM lien GROUP BY 1 ORDER BY n DESC"),
        "domaines_affichage": un(con, "SELECT COUNT(*) FROM noeud WHERE noeud_id LIKE 'dom:aff:%'"),
        "valeurs_par_formation": round(c["valeur_lue"] / c["formation"]),
        "espaces": lignes(con, "SELECT espace, COUNT(*) n FROM formation GROUP BY 1 ORDER BY n DESC"),
        "perimetre": lignes(con, "SELECT domaine, COUNT(*) n FROM formation GROUP BY 1 ORDER BY n DESC"),
        "lieux_precision": lignes(con, "SELECT precision_geo, COUNT(*) n FROM lieu GROUP BY 1 ORDER BY n DESC"),
        "identifiants": lignes(con, "SELECT systeme, COUNT(*) n FROM identifiant GROUP BY 1 ORDER BY n DESC"),
    }


CONTRAT_DEBOUCHES = RACINE / "docs/debouches/CONTRAT-donnees-debouches.md"


def niveaux_prevus() -> dict:
    """Niveaux de source que prévoit le contrat des débouchés, lus dans le contrat (ligne « Niveau de source »)."""
    texte = CONTRAT_DEBOUCHES.read_text(encoding="utf-8")
    version = re.search(r"\*\*Version ([0-9.]+) \(([0-9/]+)\)", texte)
    ligne = re.search(r"\*\*Niveau de source\*\* : (.+)", texte)
    return {"contrat": str(CONTRAT_DEBOUCHES.relative_to(RACINE)), "version": version.group(1), "date": version.group(2),
            "niveaux": re.findall(r"`([a-z_]+)`", ligne.group(1))}


def sources(con) -> dict:
    rows = lignes(con, """SELECT s.source_id, s.libelle, s.url, s.licence, s.collecte, s.lignes, s.niveau,
                                 s.licence_statut, s.licence_etablie, s.licence_motif,
                                 (SELECT COUNT(*) FROM valeur v WHERE v.source_id = s.source_id) valeurs,
                                 (SELECT COUNT(*) FROM fait f WHERE f.source_id = s.source_id) faits
                          FROM source s ORDER BY s.niveau = 'etablissement', valeurs + faits DESC, s.source_id""")
    prevus = niveaux_prevus()
    presents = Counter(r["niveau"] for r in rows)
    return {"liste": rows, "niveaux": {n: presents.get(n, 0) for n in prevus["niveaux"]}, "contrat_niveaux": prevus,
            "licence_supposee": sum(1 for r in rows if not r["licence_etablie"]),
            "valeurs_sans_source": un(con, "SELECT COUNT(*) FROM valeur WHERE source_id IS NULL")}


def relecture(con) -> dict:
    """Sépare les liens nommés un par un dans un document de relecture des liens posés par une règle validée.

    Un lien relu est « un par un » si son document de preuve (un fichier du dépôt) contient son identifiant ;
    sinon c'est la ligne de règle qui a été relue (contrat 16.5, docs/domaines/m2/PLAN-M2.md, section 1).
    """
    un_par_un, par_regle = Counter(), Counter()
    regles_lues = defaultdict(int)
    decisions = Counter()
    for r in con.execute("SELECT relu_par, nature, de, preuve, regle_id FROM lien WHERE relu_par IS NOT NULL"):
        decisions[r["relu_par"]] += 1
        fichier = (r["preuve"] or "").split(":")[0]
        candidats = [RACINE / fichier, RACINE / "data/reference/domaines" / fichier,
                     RACINE / "data/reference/debouches" / fichier]
        doc = next((p for p in candidats if fichier and p.is_file()), None)
        if doc is not None and r["de"] in doc.read_text(encoding="utf-8"):
            un_par_un[r["nature"]] += 1
        else:
            par_regle[r["nature"]] += 1
            regles_lues[r["preuve"]] += 1
    statuts = lignes(con, "SELECT nature, statut, COUNT(*) n FROM lien GROUP BY 1, 2 ORDER BY 1, 2")
    plus_large = max(regles_lues.items(), key=lambda kv: kv[1]) if regles_lues else (None, 0)
    return {
        "un_par_un": sum(un_par_un.values()), "un_par_un_detail": dict(un_par_un),
        "par_regle": sum(par_regle.values()), "par_regle_detail": dict(par_regle),
        "lignes_de_regle_lues": len(regles_lues), "regle_la_plus_large": {"preuve": plus_large[0], "liens": plus_large[1]},
        "rejetes": un(con, "SELECT COUNT(*) FROM lien WHERE relu_par IS NOT NULL AND statut = 'rejete'"),
        "decisions": [{"relu_par": k, "liens": v} for k, v in decisions.most_common()],
        "statuts": statuts,
    }


def traitement(con, meta) -> dict:
    controles = meta.get("controles_socle") or {}
    return {
        "bruts": [{"jeu": k, "sha": v[:12]} for k, v in sorted(meta["entrees"]["bruts"].items())],
        "corpus_fiches": meta["entrees"]["corpus"]["fiches"],
        "comptes_construction": meta.get("comptes_construction") or {},
        "exclusions": meta.get("exclusions") or [],
        "regles": lignes(con, "SELECT regle_id, version, nomenclature, description FROM regle ORDER BY regle_id"),
        "relecture": relecture(con),
        "compatibilite": lignes(con, """SELECT espace, type_formation, COUNT(*) n, SUM(autorise) autorises
                                        FROM compatibilite GROUP BY 1, 2 ORDER BY 1, 2"""),
        "compatibilite_lignes": un(con, "SELECT COUNT(*) FROM compatibilite"),
        "alarmes": controles.get("alarmes", []), "fautes": controles.get("fautes", {}),
        "statuts_valeur": lignes(con, "SELECT statut, COUNT(*) n FROM valeur GROUP BY 1"),
        "raisons": lignes(con, """SELECT raison, COUNT(*) n FROM valeur WHERE statut = 'non_disponible'
                                  GROUP BY 1 ORDER BY n DESC LIMIT 6"""),
        "texte_le_plus_long": lignes(con, """SELECT champ, MAX(LENGTH(valeur_texte)) n, COUNT(*) lignes FROM valeur
                                             WHERE valeur_texte IS NOT NULL GROUP BY champ ORDER BY n DESC LIMIT 1""")[0],
        "faits_relies": un(con, "SELECT COUNT(*) FROM fait_expose"),
        "lignes_rattachees": un(con, "SELECT COUNT(*) FROM valeur_lue") - un(con, "SELECT COUNT(*) FROM valeur"),
        "lieux_centre_commune": un(con, "SELECT COUNT(*) FROM lieu WHERE precision_geo = 'commune'"),
    }


# Les fiches d'exemple sont choisies par ces critères, dans l'ordre des identifiants : jamais à la main.
CRITERES_EXEMPLES = [
    ("las", "une LAS, rangée dans un domaine principal et un domaine secondaire",
     """SELECT f.id FROM formation f WHERE f.type = 'las'
        AND EXISTS (SELECT 1 FROM rangement_lu r WHERE r.id = f.id AND r.role = 'secondaire')
        AND EXISTS (SELECT 1 FROM lieu l WHERE l.id = f.id AND l.precision_geo = 'formation')
        ORDER BY f.id LIMIT 1"""),
    ("bts", "un BTS avec un taux d'emploi relié par le graphe",
     """SELECT f.id FROM formation f WHERE f.type = 'bts'
        AND EXISTS (SELECT 1 FROM fait_expose e WHERE e.id = f.id AND e.indicateur = 'taux_emploi'
                    AND e.valeur_num IS NOT NULL)
        ORDER BY f.id LIMIT 1"""),
    ("master", "un master avec un taux d'accès lu sur sa fiche MonMaster",
     """SELECT f.id FROM formation f WHERE f.type = 'master'
        AND EXISTS (SELECT 1 FROM valeur v WHERE v.id = f.id AND v.champ = 'taux_acces' AND v.statut = 'disponible')
        ORDER BY f.id LIMIT 1"""),
    ("ifsi", "un IFSI avec un chiffre non disponible et sa raison",
     """SELECT f.id FROM formation f WHERE f.type = 'ifsi'
        AND EXISTS (SELECT 1 FROM valeur v WHERE v.id = f.id AND v.statut = 'non_disponible' AND v.raison IS NOT NULL)
        ORDER BY f.id LIMIT 1"""),
]


def exemples(con) -> list[dict]:
    sortie = []
    for cle, critere, sql in CRITERES_EXEMPLES:
        row = con.execute(sql).fetchone()
        if row is None:
            continue
        fid = row[0]
        f = dict(con.execute("SELECT * FROM formation WHERE id = ?", (fid,)).fetchone())
        lieu = con.execute("SELECT commune, precision_geo, source_id FROM lieu WHERE id = ? ORDER BY rang LIMIT 1",
                           (fid,)).fetchone()
        rangements = lignes(con, """SELECT l.statut, l.regle_id, l.relu_par, l.preuve, l.role, n.libelle domaine,
                                           a.libelle affichage
                                    FROM lien l JOIN noeud fo ON fo.noeud_id = l.de AND fo.formation_id = ?
                                    JOIN noeud n ON n.noeud_id = l.vers
                                    LEFT JOIN rangement_lu a ON a.id = ? AND a.poste = l.vers
                                    WHERE l.nature = 'rangee_dans' ORDER BY l.role, l.ordre""", fid, fid)
        sources_fiche = lignes(con, """SELECT v.source_id, s.libelle, COUNT(*) n FROM valeur_lue v
                                       LEFT JOIN source s ON s.source_id = v.source_id WHERE v.id = ?
                                       GROUP BY 1 ORDER BY n DESC""", fid)
        dispo = un(con, "SELECT COUNT(*) FROM valeur_lue WHERE id = ? AND statut = 'disponible'", fid)
        non_dispo = lignes(con, """SELECT v.champ, c.libelle, v.raison FROM valeur v JOIN champ c ON c.champ = v.champ
                                   WHERE v.id = ? AND v.statut = 'non_disponible' ORDER BY v.champ LIMIT 2""", fid)
        faits = lignes(con, """SELECT e.indicateur, e.valeur_num, e.unite, e.millesime, e.source_id, e.regle_id,
                                      e.statut_lien, e.horizon_mois
                               FROM fait_expose e WHERE e.id = ? AND e.valeur_num IS NOT NULL
                               ORDER BY e.indicateur, e.horizon_mois LIMIT 3""", fid)
        for fait in faits:
            fait["definition"] = (con.execute("SELECT definition FROM indicateur WHERE indicateur = ?",
                                              (fait["indicateur"],)).fetchone() or [None])[0]
        identifiants = lignes(con, """SELECT i.systeme, COUNT(*) n FROM identifiant i
                                      JOIN noeud n ON n.noeud_id = i.noeud_id AND n.formation_id = ? GROUP BY 1""", fid)
        sortie.append({"cle": cle, "critere": critere, "id": fid, "intitule": f["intitule"],
                       "etablissement": f["etablissement"], "type": f["type"], "espace": f["espace"],
                       "commune": lieu["commune"] if lieu else None,
                       "precision_geo": lieu["precision_geo"] if lieu else None,
                       "source_lieu": lieu["source_id"] if lieu else None,
                       "rangements": rangements, "sources": sources_fiche, "disponibles": dispo,
                       "non_disponibles": non_dispo, "faits": faits, "identifiants": identifiants})
    return sortie


def formations_et_valeurs(con) -> tuple[list, dict, dict]:
    """Liste compacte des formations (pour la carte et la recherche) et valeurs par fiche (fichier à part)."""
    types = {}
    doms = {}
    principaux = defaultdict(list)
    for r in con.execute("SELECT id, cle, libelle FROM rangement_lu WHERE role = 'principal' ORDER BY id, ordre"):
        principaux[r["id"]].append(doms.setdefault(r["cle"], len(doms)))
    villes = {r["id"]: r["commune"] for r in con.execute("SELECT id, commune FROM lieu WHERE rang = 1")}
    liste, index = [], {}
    for r in con.execute("SELECT id, intitule, etablissement, type, espace FROM formation ORDER BY id"):
        index[r["id"]] = len(liste)
        liste.append([r["id"], r["intitule"], r["etablissement"], villes.get(r["id"]) or "",
                      types.setdefault(r["type"], len(types)), principaux.get(r["id"], [])])
    return liste, index, {"types": list(types), "domaines": list(doms)}


def valeurs_par_fiche(con) -> dict:
    """Chiffres de chaque fiche, tels que les lit le produit (vue valeur_lue).

    Les lignes que la vue ajoute depuis le graphe n'ont aucune colonne qui les distingue à coup sûr (session « - » et
    portée « universite » existent aussi dans la table valeur : 18 251 et 1 384 lignes, mesure du 03/10). On les isole
    donc par différence exacte : valeur_lue moins valeur, ligne par ligne.
    """
    cols = "id, champ, session, valeur_num, valeur_texte, unite, statut, raison, source_id, millesime, identifiant_source, rattachement, portee"
    de_la_table = Counter(tuple(r) for r in con.execute(f"SELECT {cols} FROM valeur"))
    lues = [tuple(r) for r in con.execute(f"SELECT {cols} FROM valeur_lue")]
    restant = Counter(de_la_table)
    champs, sources, millesimes, raisons = {}, {}, {}, {}
    par_fiche = defaultdict(list)
    rattachees = 0
    for r in sorted(lues, key=lambda x: (x[0], x[1], str(x[2]))):
        (id_, champ, session, num, texte, unite, statut, raison, source_id, millesime, _ident, rattachement, _portee) = r
        if restant[r] > 0:
            restant[r] -= 1
            du_graphe = False
        else:
            du_graphe = True
            rattachees += 1
        valeur = num if num is not None else texte
        if isinstance(valeur, float) and valeur.is_integer():
            valeur = int(valeur)
        par_fiche[id_].append([
            champs.setdefault(champ, len(champs)), valeur, unite or "",
            sources.setdefault(source_id, len(sources)), millesimes.setdefault(millesime, len(millesimes)),
            1 if statut == "disponible" else 0,
            raisons.setdefault(raison, len(raisons)) if raison else -1,
            (rattachement or "?") if du_graphe else ""])
    if rattachees != len(lues) - sum(de_la_table.values()) or any(restant.values()):
        raise SystemExit("valeur_lue ne contient pas toutes les lignes de valeur : la vue a changé de forme")
    return {"champs": list(champs), "sources": list(sources), "millesimes": list(millesimes),
            "raisons": list(raisons), "fiches": par_fiche, "lignes_rattachees": rattachees}


def glossaire(con) -> list[dict]:
    return lignes(con, """SELECT champ, libelle, definition, ne_dit_pas, unite, portee, parent FROM champ
                          ORDER BY COALESCE(parent, champ), champ""")


# ── Assemblage ──────────────────────────────────────────────────────────────────────────────

def generer(base: Path, sortie: Path, sha_libre: bool = False) -> dict:
    sha_avant = sha256_fichier(base)
    epingle = sha_epingle()
    if sha_avant != epingle and not sha_libre:
        raise SystemExit(f"la base {sha_avant[:12]} n'est pas celle de la prod ({epingle[:12]}) ; --sha-libre pour forcer")
    con = ouvrir(base)
    meta = {r["cle"]: json.loads(r["valeur"]) for r in con.execute("SELECT cle, valeur FROM meta")}
    c = comptes(con)
    formations, index, codes = formations_et_valeurs(con)
    valeurs = valeurs_par_fiche(con)
    donnees = {
        "base": {"sha": sha_avant, "empreinte": empreinte_canonique(con), "epingle_prod": epingle,
                 "est_la_prod": sha_avant == epingle, "genere_le": date.today().isoformat(),
                 "contrat": meta.get("contrat")},
        "comptes": c,
        "types": types_formation(con, meta["entrees"]),
        "domaines": domaines(con),
        "codes": codes,
        "formations": formations,
        "carte": carte(con, index),
        "fonds": silhouettes(con),
        "plan": plan(con, c),
        "sources": sources(con),
        "traitement": traitement(con, meta),
        "exemples": exemples(con),
        "glossaire": glossaire(con),
        "valeurs_lignes_rattachees": valeurs["lignes_rattachees"],
    }
    con.close()
    if sha256_fichier(base) != sha_avant:
        raise SystemExit("la base a changé pendant la génération")

    sortie.mkdir(parents=True, exist_ok=True)
    json_valeurs = json.dumps(valeurs, ensure_ascii=False, separators=(",", ":"))
    (sortie / "visite-valeurs.json").write_text(json_valeurs, encoding="utf-8")
    donnees["valeurs_sha"] = hashlib.sha256(json_valeurs.encode()).hexdigest()[:12]
    en_ligne = json.dumps(donnees, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = GABARIT.read_text(encoding="utf-8").replace("/*__DONNEES__*/null", en_ligne)
    (sortie / "visite.html").write_text(html, encoding="utf-8")
    return donnees


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--base", type=Path, default=RACINE / "data/processed/base_etape_c.sqlite")
    p.add_argument("--sortie", type=Path, default=RACINE / "docs/visite/sortie")
    p.add_argument("--sha-libre", action="store_true", help="accepter une base autre que celle de la prod")
    a = p.parse_args(argv)
    d = generer(a.base.resolve(), a.sortie, a.sha_libre)
    for f in sorted(a.sortie.iterdir()):
        print(f"{f}  {f.stat().st_size / 1e6:.2f} Mo")
    print(f"base {d['base']['sha'][:12]}  empreinte {d['base']['empreinte'][:12]}  prod={d['base']['est_la_prod']}")


if __name__ == "__main__":
    sys.exit(main())
