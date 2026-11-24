"""V3b couche 1, commit C3 (moteur) : les écoles privées (diplômes visés et à grade) et les concours communs dans les
sorties d'outils. ÉCRIT SUR LA BRANCHE, NON BRANCHÉ EN PROD (Jarvis, 18/11 : C3 s'écrit avant la PR B, tests hors ligne).

Crochets dans `outils.py`, rien d'autre : chargement (`charger`, dans `Outils.__init__`), index des noms de recherche
(`alias_recherche_ecole`, dans `_indexer`), blocs des recherches et concours (`apres_outil`, dans `executer`), lignes
d'école de `lire_fiche` (`lignes_ecole`, dans `_lire_une`), fiches de concours (`lire_concours`, dans `lire_fiche`).
AUCUN schéma ni description d'outil ne change : le catalogue reste à l'octet (`tests/test_ecoles_moteur.py`, empreintes
relevées le 18/11 avant C3). Les phrases sont celles de `src/v2/rendu_v3b.py`, validées par Matteo (revue
3, 15751).

Règles (CONCEPTION-couche-1.md ; C3-fonctions-touchees.md) :
- les fiches neuves `univ:e…` (nature `ecole`) ne sont plus des fiches « lues sur le site d'une université » : elles ont
  leur propre bloc, « Formations d'écoles hors Parcoursup (selon l'Onisep et le RNCP) », sous les filtres de la recherche,
  statut `prive` compris ; un filtre sur un chiffre national (taux d'accès, places…) les écarte et le dit ;
- D4 : sous une recherche de licences, un bloc à part « Formations d'écoles de même valeur qu'une licence » (grades de
  licence seuls) ; sous une recherche de masters, « … qu'un master » (grades de master, portes M1 et M2 seules) ; la
  liste nationale n'est jamais changée ;
- chaque ligne de bloc porte un prix ou « prix : à lire sur la fiche » ;
- concours : un nom de banque dans `trouver_formation` ou `chercher_connaissance` rend sa fiche (`concours:<clé>`).
Leviers (règle 9), `ORIENTIA_SABOTAGE_V2` : `jointure_ecole_eteinte`, `bloc_melange`, `bloc_sans_grade`,
`bloc_master_porte`, `mot_reconnue`, `echeance_affichee`, `concours_ignores`, `devenir_non_declare` ;
fiches justes (ordre 2026-11-24-0720) : `concours_ponctuation`, `concours_sans_valeurs`, `concours_sans_portee`,
`delivre_hors_titre`, `meme_diplome_muet`, `renvoi_couche1_absent`, `cite_autre_annexe` ; B589 option B (ordre
2026-11-24-1805) : `fiches_recherche_absentes`, `fiches_recherche_sans_seuil`, `fiches_recherche_un_terme`,
`fiches_recherche_par_etablissement`, `ecoles_liste_absentes`, `ecoles_liste_par_id`.
"""
from __future__ import annotations

import json
import os
import re
import unicodedata

GRADE_LICENCE = {"Diplôme visé grade de licence", "Diplôme conférant le grade de Licence"}
GRADE_MASTER = {"Diplôme visé grade de master", "Diplôme conférant le grade de Master"}
TETE_ECOLES = "Formations d'écoles hors Parcoursup qui passent les mêmes filtres"
TETE_BLOC_LICENCE = "Formations d'écoles de même valeur qu'une licence"
TETE_BLOC_MASTER = "Formations d'écoles de même valeur qu'un master"
CHAMPS_ECOLE_PREFIXE = "ecole_"
MARQUE_DEMANDE = "à ne donner que si l'élève le demande"


def _sab() -> str | None:
    return os.environ.get("ORIENTIA_SABOTAGE_V2")


def _plat(s: str) -> str:
    """Minuscules, sans accents, apostrophes en espaces (C5 du 18/11 : « Banque d'épreuves EGC » contre « banque d
    épreuves egc »)."""
    s = re.sub(r"['’]", " ", s or "")
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()).strip()


# ── Chargement ────────────────────────────────────────────────────────────────────────────────
def charger(o, con) -> None:
    """Sépare les fiches d'école de `o.site` ; lit les valeurs utiles aux listes ; lit les nœuds de concours."""
    o.ecoles = {}
    for fid in [f for f, s in o.site.items() if s.get("nature") == "ecole"]:
        s = o.site.pop(fid)
        o.ecoles[fid] = {"porte": s["annee"], "departement": s["departement"], "region": s["region"]}
    for fid, statut, domaine in con.execute("SELECT id, statut, domaine FROM formation WHERE id LIKE 'univ:e%'"):
        if fid in o.ecoles:
            o.ecoles[fid].update(statut=statut, domaine=domaine)
    o.ecole_val = {}
    for fid, champ, num, txt in con.execute(
            "SELECT id, champ, valeur_num, valeur_texte FROM valeur WHERE champ IN ('ecole_cle', 'ecole_rncp_type', "
            "'ecole_prix', 'ecole_prix_total', 'ecole_porte', 'ecole_places_2026', 'ecole_entree', 'ecole_delivre_par', 'ecole_rncp')"):
        o.ecole_val.setdefault(fid, {})[champ] = (num, txt)
    # R2 dans les listes et les comparaisons (19/11, F-13 du dossier de contre-relecture 2) : mêmes fiches que
    # lignes_ecole (espace psup_app, gratuit pour l'apprenti ou en apprentissage, valeur 1 disponible).
    o.ecole_gratuit = {r[0] for r in con.execute(
        "SELECT DISTINCT v.id FROM valeur v WHERE v.id LIKE 'psup\\_app:%' ESCAPE '\\' AND v.champ IN "
        "('cout.gratuit_pour_l_apprenti', 'cout.gratuit_en_apprentissage') AND v.statut = 'disponible' "
        "AND v.valeur_num = 1")} & set(o.ecole_val)
    o.concours, o.concours_alias = {}, {}
    try:
        for i, a in con.execute("SELECT noeud_id, attributs_json FROM noeud WHERE noeud_id LIKE 'concours:%'"):
            o.concours[i] = json.loads(a)
        for i, v in con.execute("SELECT noeud_id, valeur FROM identifiant WHERE systeme = 'alias_recherche_concours'"):
            o.concours_alias.setdefault(i, []).append(_plat(v))
    except Exception:  # noqa: BLE001 - une base sans la couche 1 n'a ni nœud ni identifiant de concours
        o.concours, o.concours_alias = {}, {}
    # Lot A après prépa : la source des places 2026 (celle des valeurs `ecole_places_2026`), citée par la chaîne de
    # commerce de `prepas._chaine_commerce`.
    o.places_source = None
    try:
        rangs = con.execute("SELECT DISTINCT s.source_id, s.libelle, s.url, s.licence, s.collecte FROM valeur v JOIN "
                            "source s ON s.source_id = v.source_id WHERE v.champ = 'ecole_places_2026'").fetchall()
    except Exception:  # noqa: BLE001 - base sans la couche 1
        rangs = []
    if len(rangs) == 1:
        sid, lib, url, lic, collecte = rangs[0]
        org, _, reste = lib.partition(", ")
        o.places_source = {"id": sid, "organisme": org, "libelle": reste or lib, "url": url, "licence": lic,
                           "releve": collecte}
    o._cache_commerce_prepa = None
    try:   # lot A (R3 C2, 21/11) : la commune de chaque fiche d'école, pour dire le campus d'une fiche citée
        o.ecole_commune = dict(con.execute("SELECT id, commune FROM lieu WHERE rang = 1 AND id LIKE 'univ:e%'"))
    except Exception:  # noqa: BLE001 - base sans lieux
        o.ecole_commune = {}
    indexer_fiches(o, con)


def commerce_prepa(o) -> dict | None:
    """Lot A après prépa, morceau 2 : ce que la chaîne d'une prépa de commerce lit de la couche 1, construit une fois.
    - `noeuds` : les nœuds `concours:*` (BCE, Ecricome Prépa...) ;
    - `places` : pour chaque fiche d'école à porte d'entrée L3 (après une prépa ou un bac+2), ses lignes de places
      « prépa » du document du ministère ;
    - `par_n` : numéro de ligne du document (`n`) -> ces fiches. `n` est la clé de jointure entre un programme du nœud
      et ses fiches (mesure du 21/11 sur la base servie, lot-a/mesure_jointure_commerce.json : 23 lignes, 21 avec une
      fiche L3) ; aucun rapprochement par nom ;
    - `noms` : l'intitulé de ces fiches (lu par le seul levier `prepa_commerce_par_nom`) ; `source` : la source des places.
    None sans la couche 1."""
    if not getattr(o, "concours", None) or getattr(o, "places_source", None) is None:
        return None
    if o._cache_commerce_prepa is None:
        places, par_n = {}, {}
        for fid in sorted(getattr(o, "ecoles", {})):
            if o.ecoles[fid].get("porte") != "L3":
                continue
            txt = (o.ecole_val.get(fid, {}).get("ecole_places_2026") or (None, None))[1]
            lignes = [x for x in json.loads(txt) if x["colonne"] == "prepa"] if txt else []
            if lignes:
                places[fid] = lignes
                for n in sorted({x["n"] for x in lignes}):
                    par_n.setdefault(n, []).append(fid)
        o._cache_commerce_prepa = {"noeuds": o.concours, "places": places, "par_n": par_n, "source": o.places_source,
                             "noms": {f: o.par_id[f]["intitule"] for f in places if f in o.par_id},
                             "communes": {f: getattr(o, "ecole_commune", {}).get(f) for f in places}}
    return o._cache_commerce_prepa


# ── Listes ────────────────────────────────────────────────────────────────────────────────────
def prix_court(v: dict, gratuit_apprenti: bool = False) -> str:
    """Prix d'une ligne de liste ou de comparaison. R2 (Jarvis, 18/11) : sur une fiche d'apprentissage gratuite pour
    l'apprenti, « gratuit pour l'apprenti » d'abord, le prix hors apprentissage ensuite, jamais un prix seul. Mesure du
    19/11 (dossier de contre-relecture 2, F-13) : la comparaison des 6 fiches R2 donnait leur prix seul. Levier
    `prix_double` : la forme d'avant."""
    if gratuit_apprenti and _sab() != "prix_double":
        p = _prix_court(v)
        return "prix : gratuit pour l'apprenti (selon la fiche)" + (
            "" if p.startswith("prix : à lire") else f" ; hors apprentissage, pour le même diplôme dans ce lieu, {p}")
    return _prix_court(v)


def _prix_court(v: dict) -> str:
    """Prix d'une ligne de liste, l'unité d'abord (relecture d'affichage du 18/11, E-09 : « entre 28 750 et 40 800 euros
    pour le cursus » à côté d'« environ 20 000 euros par an » inversait l'ordre des prix ; une fourchette n'a pas de
    moyenne, D7). Levier `prix_unite_apres` : la forme d'avant."""
    num, txt = v.get("ecole_prix", (None, None))
    avant = _sab() == "prix_unite_apres"
    if num is not None and txt and "1re année" in txt:
        return f"prix : {_euros(num)} euros la 1re année" if avant else f"prix de la 1re année : {_euros(num)} euros"
    if num is not None and txt and "pour 1 an" in txt and _sab() != "prix_un_an_moyenne":
        return f"prix pour 1 an : {_euros(num)} euros"          # A4 (19/11) : publié tel quel, sans « environ »
    if num is not None:
        return f"prix : environ {_euros(num)} euros par an" if avant else f"prix par an : environ {_euros(num)} euros"
    if txt and txt.startswith("entre"):
        fourchette = re.sub(r"\s*\(selon l'Onisep[^)]*\)", "", txt)
        if avant:
            return "prix : " + fourchette
        m = re.search(r"entre ([\d ]+) et ([\d ]+) euros", fourchette)
        d = re.search(r"pour (\d+) ans?\b", (v.get("ecole_entree") or (None, None))[1] or "")
        duree = f" ({d.group(1)} an{'s' if d.group(1) != '1' else ''})" if d else ""
        return (f"prix du cursus{duree} : entre {m.group(1).strip()} et {m.group(2).strip()} euros, selon le parcours"
                if m else "prix du cursus : " + fourchette)
    return "prix : à lire sur la fiche"


def _euros(n) -> str:
    return f"{int(round(n)):,}".replace(",", " ")


def _garde(o, fid: str, *, ts, statut, communes, departements, regions, pres_de, domaines, info: dict) -> bool:
    f = o.par_id.get(fid)
    if f is None:
        return False
    if ts and not (o._garde_intitule(fid, ts, enrichi=True) or _mots_couvrent(f, ts)):
        return False
    if statut and info.get("statut") and _plat(info["statut"]) != _plat({"prive": "Privé", "public": "Public"}[statut]):
        return False
    if domaines:
        from src.v2.outils import _REGLES_PERIMETRE
        if (_REGLES_PERIMETRE["inclusion"].get(info.get("domaine")) or info.get("domaine")) not in domaines:
            return False
    if communes and not set(communes) & f["codes_insee"]:
        return False
    if departements and info.get("departement") not in departements:
        return False
    if regions and info.get("region") not in regions:
        return False
    if pres_de:
        from src.base_c import outils as bc
        centre = o._centre_commune(pres_de["code_insee"])
        if centre:
            d = [bc.haversine_km(lat, lon, centre["lat"], centre["lon"]) for lat, lon in f["coords"]]
            if not d or min(d) > pres_de["rayon_km"]:
                return False
    return True


def _mots_couvrent(f: dict, ts) -> bool:
    """Repli de C5 (18/11) : « école de commerce à Bordeaux » ne rendait aucune fiche d'école ; le filtre d'intitulé ne
    lit pas le libellé de type (« École de commerce, admission après une prépa »), qui est dans les mots indexés
    (`mots_enrichis`). Chaque terme doit commencer un mot de la fiche, par l'une de ses formes."""
    mots = f.get("mots_enrichis") or f.get("mots") or set()
    return all(any(all(any(m.startswith(x) for m in mots) for x in alt) for alt in terme) for terme in ts)


def marque_delivre(o, fid: str) -> str | None:
    """B571 (ordre 2026-11-24-0720) : « diplôme délivré par X » pour une fiche qui prépare le diplôme d'une autre école.
    Contre-relecture du 19/11, S-32 : titre « École des Hautes Études Commerciales de Paris : Master of Science and
    Technology », la délivrance par l'École polytechnique dite seulement plus bas dans `lire_fiche`, et nulle part dans
    une liste. 8 fiches sur la base servie (mesure du 24/11). Levier `delivre_hors_titre` : la marque d'avant (aucune)."""
    from src.v2 import rendu_v3b as R
    d = R.delivreur((getattr(o, "ecole_val", {}).get(fid, {}).get("ecole_delivre_par") or (None, None))[1])
    return None if d is None or _sab() == "delivre_hors_titre" else f"diplôme délivré par {d[0]}"


def _ligne(o, fid: str) -> str:
    f = o.par_id[fid]
    m = marque_delivre(o, fid)
    return (f"- [{fid}] {f['intitule']}{f' ({m})' if m else ''} | {f['etablissement']} | {f.get('commune') or ''} | "
            f"{prix_court(o.ecole_val.get(fid, {}), fid in getattr(o, 'ecole_gratuit', set()))}")


def _filtres(o, p, commun: dict) -> dict:
    from src.v2.outils import termes
    texte = getattr(p, "intitule_contient", None) or getattr(p, "mention_contient", None)
    return {"ts": termes(texte) if texte else [], "statut": getattr(p, "statut", None),
            "communes": commun.get("communes"), "departements": getattr(p, "departements", None),
            "regions": getattr(p, "regions", None), "pres_de": commun.get("pres_de"),
            "domaines": getattr(p, "domaines", None)}


def _chiffre_national(p) -> bool:
    return any(getattr(p, k, None) is not None for k in ("taux_acces_min", "taux_acces_max", "places_min",
                                                          "part_bac_techno_min", "part_bac_pro_min", "tri",
                                                          "capacite_min"))


def bloc_ecoles(o, r, p, commun: dict):
    """Les fiches neuves d'école qui passent les filtres d'une recherche de formations, dans leur bloc."""
    if _sab() == "jointure_ecole_eteinte" or not getattr(o, "ecoles", None):
        return r
    if p.types:
        # Aucun type filtrable ne désigne une école de commerce ou d'art (énumérations de `outils.py`, lues le 18/11) :
        # un filtre de types vise les types nationaux ; les grades passent par les blocs D4.
        return r
    filt = _filtres(o, p, commun)
    gardes = sorted(fid for fid, info in o.ecoles.items() if _garde(o, fid, info=info, **filt))
    if not gardes:
        return r
    if _chiffre_national(p):
        r.texte += (f"\n{len(gardes)} formation(s) d'école hors Parcoursup passent les autres filtres, mais ne publient "
                    "pas le chiffre demandé (taux d'accès, places Parcoursup, parts de bacs) : elles ne sont pas listées.")
        return r
    limite = getattr(p, "limite", 20)
    lignes = [f"{TETE_ECOLES} : {len(gardes)} (selon l'Onisep et le RNCP ; ni Parcoursup ni MonMaster ne les portent ; à "
              "lire avec lire_fiche)."] + [_ligne(o, fid) for fid in gardes[:limite]]
    if len(gardes) > limite:
        lignes.append(f"... et {len(gardes) - limite} autre(s).")
    if "\n0 formation(s) trouvée(s)" in "\n" + r.texte:
        r.texte = ("\n" + r.texte).replace("\n0 formation(s) trouvée(s)", "\n0 formation(s) trouvée(s) sur Parcoursup et "
                                            "MonMaster ; d'autres sources en donnent ci-dessous", 1)[1:]
        r.texte = r.texte.replace(o.perimetre_vide, "").replace("\n\n", "\n").rstrip("\n")
    r.texte += "\n" + "\n".join(lignes)
    r.ids = list(r.ids) + gardes[:limite]
    r.meta["ecoles"] = gardes
    return r


def bloc_d4(o, r, p, commun: dict, niveau: str):
    """D4 (Matteo 15706) : bloc à part, grades seuls ; au master, portes M1 et M2 seules ; la liste nationale intacte."""
    if _sab() == "jointure_ecole_eteinte" or not getattr(o, "ecole_val", None):
        return r
    grades = GRADE_LICENCE if niveau == "licence" else GRADE_MASTER
    sans_grade = _sab() == "bloc_sans_grade"
    filt = _filtres(o, p, commun)
    # Une école ne porte pas le nom d'une mention (« économie gestion ») : quand la recherche rend des formations
    # nationales, le bloc garde les écoles du MÊME DOMAINE qu'elles (formation.domaine), au lieu des mots de l'intitulé.
    # Mesure du 18/11 (test d'intégration) : par les mots, « licence éco-gestion à Cergy » ne rendait pas l'ESSEC.
    ids_nat = [i for i in r.ids if not i.startswith(("univ:", "concours:"))]
    domaines_nat = {d for (d,) in o.base.con.execute(
        f"SELECT DISTINCT domaine FROM formation WHERE id IN ({','.join('?' * len(ids_nat))})", ids_nat)} if ids_nat else set()
    dom_de = dict(o.base.con.execute("SELECT id, domaine FROM formation WHERE id IN (SELECT id FROM valeur WHERE champ = "
                                     "'ecole_cle')"))
    gardes = []
    for fid, v in sorted(o.ecole_val.items()):
        t = (v.get("ecole_rncp_type") or (None, ""))[1]
        if not (t in grades or (sans_grade and t == "Diplôme visé")):
            continue
        info = o.ecoles.get(fid, {})
        if niveau == "master":
            portes = ("L3", "M1", "M2") if _sab() == "bloc_master_porte" else ("M1", "M2")
            if info.get("porte") not in portes:
                continue
        elif fid.startswith("univ:e") and info.get("porte") not in ("L1", "L3"):
            continue
        if not info:
            f = o.par_id.get(fid)
            lieux = o.base.con.execute("SELECT code_departement, region FROM lieu WHERE id = ? AND rang = 1",
                                       (fid,)).fetchone() if f else None
            info = {"departement": lieux[0] if lieux else None, "region": lieux[1] if lieux else None}
        # Le domaine de la fiche est celui de la formation, fiche Parcoursup enrichie comprise (C5 du 18/11 : le filtre
        # `domaines` écartait l'ESSEC, dont l'info ne portait pas le domaine).
        info = {**info, "domaine": dom_de.get(fid)}
        # Gardée par l'intitulé (ses mots ou ses noms de recherche) OU, quand la recherche rend des formations
        # nationales, par leur domaine : les deux, pas l'un à la place de l'autre (C5 : le MSc de HEC sortait par le
        # titre et se perdait par le domaine).
        par_titre = _garde(o, fid, info=info, **filt)
        par_domaine = bool(domaines_nat) and dom_de.get(fid) in domaines_nat and _garde(o, fid, info=info,
                                                                                         **{**filt, "ts": []})
        if par_titre or par_domaine:
            gardes.append(fid)
    if not gardes:
        return r
    limite = getattr(p, "limite", 20)
    lignes = [_ligne(o, fid) for fid in gardes[:limite]]
    if _sab() == "bloc_melange":
        r.texte += "\n" + "\n".join(lignes)
        return r
    if niveau == "licence":
        tete = (f"{TETE_BLOC_LICENCE} (diplômes d'écoles visés à grade de licence, selon le RNCP ; ce ne sont pas des "
                f"licences) : {len(gardes)}")
    else:
        tete = f"{TETE_BLOC_MASTER} accessibles après un bac+3 ou un bac+4 (selon le RNCP ; ce ne sont pas des masters) : {len(gardes)}"
    r.texte += "\n" + tete + "\n" + "\n".join(lignes)
    if len(gardes) > limite:
        r.texte += f"\n... et {len(gardes) - limite} autre(s)."
    r.meta["bloc_" + niveau] = gardes
    return r


# ── Fiche ─────────────────────────────────────────────────────────────────────────────────────
def devenir_ecole(o, fid: str) -> bool:
    """S-12 de la relecture d'affichage (18/11) : la fiche porte « Que deviennent les diplômés » (InserSup de l'école),
    donc une absence générique d'insertion (« non disponible : aucune source… ») la contredirait. Levier
    `insertion_double` : les deux sortent."""
    return _sab() != "insertion_double" and o.base.con.execute(
        "SELECT 1 FROM valeur WHERE id = ? AND champ = 'ecole_devenir_12m' AND statut = 'disponible'", (fid,)).fetchone() \
        is not None


def prix_ecole(o, fid: str) -> bool:
    """R1 du prix (Jarvis, 18/11) : la fiche porte un prix de la couche 1 (nombre ou fourchette), donc c'est lui seul qui
    sort ; le coût Onisep de la base (`cout.*`) est retiré du rendu. Levier `prix_double` : les deux sortent."""
    num, txt = (getattr(o, "ecole_val", {}).get(fid) or {}).get("ecole_prix", (None, None))
    return _sab() != "prix_double" and (num is not None or bool(txt))


def _gratuit(fiche: dict, champs: tuple[str, ...]) -> bool:
    return any(k.split("@", 1)[0] in champs and v.get("statut") == "disponible" and v.get("valeur") in (1, 1.0, "1", True)
               for k, v in fiche["valeurs"].items())


def est_champ_ecole(cle: str) -> bool:
    return cle.split("@", 1)[0].startswith(CHAMPS_ECOLE_PREFIXE)


PLACES_PARCOURSUP = ("places", "places_annee_en_cours", "places_open_data", "capacite_campagne_2025")


def lignes_ecole(o, fiche: dict) -> tuple[list[str], list[dict]]:
    """Lignes de la fiche type (entrée et durée d'abord, valeur, prix, places, délivré par, devenir) et valeurs
    structurées (prix, places) pour le vérificateur. Lues dans la table `valeur` : `lire_fiche` de la base rend le nombre
    d'une valeur et perd sa phrase (« 72 253 euros pour les 4 ans… »)."""
    from src.v2 import rendu_v3b as R
    from src.v2.outils import notion
    fid = fiche["formation"]["id"]
    v = {c: (n, t, src) for c, n, t, src in o.base.con.execute(
        "SELECT champ, valeur_num, valeur_texte, source_id FROM valeur WHERE id = ? AND champ LIKE 'ecole\\_%' ESCAPE '\\'",
        (fid,))}
    if "ecole_cle" not in v:
        return [], []
    txt = lambda c: (v.get(c) or (None, None, None))[1]      # noqa: E731
    num = lambda c: (v.get(c) or (None, None, None))[0]      # noqa: E731
    lignes = ["- " + R.ligne_entree(txt("ecole_entree"))]
    valeur = txt("ecole_valeur_diplome") or ""
    if _sab() == "echeance_affichee":
        valeur = f"(jusqu'au {txt('ecole_rncp_fin')}) " + valeur
    if valeur:
        lignes.append("- Ce que vaut le diplôme : " + valeur[0].lower() + valeur[1:])
    if _sab() == "mot_reconnue":
        lignes.append("- C'est une école reconnue par l'État.")
    prix = txt("ecole_prix")
    if (fiche["formation"]["espace"] == "psup_app" and _sab() != "prix_double"
            and _gratuit(fiche, ("cout.gratuit_pour_l_apprenti", "cout.gratuit_en_apprentissage"))):
        # R2 (Jarvis, 18/11) : sur une fiche d'apprentissage gratuite pour l'apprenti, le prix de l'école n'est jamais
        # donné seul. Mesure du 18/11 : 6 fiches, chacune rattachée à une action Onisep (même diplôme, même lieu) dont le
        # texte de prix dit lui-même « gratuit en apprentissage ».
        lignes.append("- Prix : gratuit pour l'apprenti (selon la fiche)" + (
            f" ; hors apprentissage, pour le même diplôme dans ce lieu : {prix}" if prix else "") + ".")
    else:
        app = (" ; gratuit en apprentissage (selon l'école)" if prix and _sab() != "prix_double"
               and _gratuit(fiche, ("cout.gratuit_en_apprentissage",)) else "")
        lignes.append("- Prix : " + (prix or "non publié par l'Onisep pour ce lieu") + app + ".")
    structurees = []
    if num("ecole_prix") is not None:
        structurees.append({"valeur": float(num("ecole_prix")), "unite": "eur", "id": fid, "cle": "ecole_prix",
                            "source_id": (v.get("ecole_prix") or (0, 0, None))[2], "libelle": "Prix (selon l'Onisep)"})
    if num("ecole_prix_total") is not None:
        structurees.append({"valeur": float(num("ecole_prix_total")), "unite": "eur", "id": fid,
                            "cle": "ecole_prix_total", "source_id": (v.get("ecole_prix_total") or (0, 0, None))[2],
                            "libelle": "Prix du cursus (selon l'Onisep)"})
    if txt("ecole_places_2026"):
        pl = json.loads(txt("ecole_places_2026"))
        # Point 3 de la contre-relecture du 19/11 : la distinction ne sort que si la fiche a des places Parcoursup
        # chiffrées (« Places : non disponible » dans 6 sorties sur 26). Point 2 : les places de la porte de la fiche.
        psup_chiffre = fiche["formation"]["espace"] in ("psup", "psup_app") and any(
            notion(k) in PLACES_PARCOURSUP and x.get("statut") == "disponible" for k, x in fiche["valeurs"].items())
        lignes.append("- " + R.ligne_places(pl, parcoursup=psup_chiffre, porte_fiche=R.porte_de_la_fiche(txt("ecole_porte"), txt("ecole_entree"))))
        structurees += [{"valeur": float(x["nombre"]), "unite": "places", "id": fid, "cle": "ecole_places_2026",
                         "source_id": (v.get("ecole_places_2026") or (0, 0, None))[2],
                         "libelle": f"Places 2026, {x.get('libelle') or x.get('colonne')}"}
                        for x in pl if x.get("nombre") is not None]
    if txt("ecole_delivre_par"):
        # Relecture R2 du 24/11 : « la formation a lieu à École des Hautes Études… » était fautif (article) ; la forme du
        # site, « Lieu de la formation : X », qui ne dépend pas de l'article. Phrase de la base gardée si hors gabarit.
        d = R.delivreur(txt("ecole_delivre_par"))
        lignes.append("- " + (f"Diplôme délivré par {d[0]}. Lieu de la formation : {d[1]}." if d
                              else txt("ecole_delivre_par")))
    if txt("ecole_devenir_12m"):
        dev = json.loads(txt("ecole_devenir_12m"))
        lignes.append("- " + R.ligne_devenir(dev))
        if _sab() != "devenir_non_declare":
            structurees += valeurs_devenir(dev, fid, (v.get("ecole_devenir_12m") or (0, 0, None))[2])
    return lignes, structurees


def valeurs_devenir(dev: dict, fid: str, source_id: str | None) -> list[dict]:
    """Les chiffres écrits par `ligne_devenir`, déclarés au vérificateur comme `valeurs_parts_insersup` déclare ceux des
    fiches publiques (fusion du 19/11 : écrit = déclaré) : trois parts, diplômés suivis, salaire s'il est écrit. Levier
    `devenir_non_declare` : rien n'est déclaré."""
    from src.v2 import rendu_v3b as R
    from src.v2.outils import PARTS_NATIONALES
    suivis, parts = R.parts_devenir(dev)
    lib_ = f"(InserSup, promotion {', '.join(dev.get('promo') or [])}, chiffres de l'école)"
    out = [{"valeur": float(x), "unite": "pct", "id": fid, "cle": f"insertion.ecole_part_{k}", "source_id": source_id,
            "libelle": f"Insertion, diplômés suivis à 12 mois, {nom} {lib_}"}
           for (k, nom), x in zip(PARTS_NATIONALES, parts)]
    out.append({"valeur": float(suivis), "unite": "effectif", "id": fid, "cle": "insertion.ecole_diplomes_suivis",
                "source_id": source_id, "libelle": f"Insertion, diplômés suivis à 12 mois {lib_}"})
    sal = dev.get("salaire_median_12")
    if sal:
        out.append({"valeur": float(sal["valeur"]), "unite": "eur", "id": fid,
                    "cle": "insertion.ecole_salaire_median_net_12m_eur",
                    "source_id": source_id, "libelle": f"Salaire net mensuel médian des salariés en France, 12 mois "
                                                       f"après (InserSup, promotion {sal['promo']}, chiffres de l'école)"})
    return out


# ── Concours ──────────────────────────────────────────────────────────────────────────────────
def _mots(s: str) -> str:
    """B589a (ordre 2026-11-24-0720) : la question vue comme une suite de mots, ponctuation retirée. Banc du 19/11, Q07 :
    « concours AST, Tremplin, Passerelle » ne joignait pas `concours:ecricome_tremplin`, la virgule collée au mot (1
    jointure perdue sur 171 questions `chercher_connaissance` des bancs du 15 au 23/11). Levier `concours_ponctuation` :
    la comparaison d'avant, ponctuation gardée."""
    return _plat(s) if _sab() == "concours_ponctuation" else re.sub(r"[^a-z0-9]+", " ", _plat(s)).strip()


def concours_nommes(o, texte: str) -> list[str]:
    if _sab() == "concours_ignores" or not getattr(o, "concours_alias", None):
        return []
    t = f" {_mots(texte)} "
    return sorted(i for i, noms in o.concours_alias.items() if any(f" {_mots(n)} " in t for n in noms))


def _lignes_par_n(o) -> dict[int, list[dict]]:
    """Lignes du document des places 2026, par numéro de ligne du document (`n`), toutes colonnes, lues dans les valeurs
    `ecole_places_2026` des fiches, une fois chacune (une ligne portée par deux fiches n'est comptée qu'une fois)."""
    if getattr(o, "_cache_lignes_n", None) is None:
        vues, par_n = set(), {}
        for fid in sorted(getattr(o, "ecole_val", {})):
            txt = (o.ecole_val[fid].get("ecole_places_2026") or (None, None))[1]
            for x in (json.loads(txt) if txt else []):
                cle = (x.get("n"), x.get("colonne"), x.get("libelle"), x.get("nombre"))
                if x.get("nombre") is not None and cle not in vues:
                    vues.add(cle)
                    par_n.setdefault(x["n"], []).append(x)
        o._cache_lignes_n = par_n
    return o._cache_lignes_n


def _litteraire(libelle: str | None) -> bool:
    return "litteraires" in _plat(libelle or "")


def _portee_lignes(o, x: dict) -> tuple[list, list, list] | None:
    """Pour chaque programme du nœud, la ligne que le nœud compte : celle dont le nombre est celui du programme (hors
    lignes « Littéraires »). Contre-relecture R1 du 24/11 : `concours:ecricome_tremplin` partage ses numéros de ligne avec
    Ecricome Prépa ; lire toutes les lignes « prépa » du programme lui prêtait la portée d'une autre banque (« lignes
    ECRICOME PREPA », 195 places Littéraires) alors que son total (2 080) est fait de lignes d'admission sur titres.
    Rend (programmes et lignes comptées « prépa », lignes « Littéraires » de ces programmes, lignes comptées précisées),
    ou None si aucune ligne comptée n'est une ligne « prépa »."""
    lignes, prepa, autres = _lignes_par_n(o), [], 0
    for e in x.get("ecoles", []):
        cands = [y for y in lignes.get(e.get("n"), []) if not _litteraire(y.get("libelle"))
                 and int(y["nombre"]) == int(e["places"])]
        if not cands:
            continue                                     # nombre sommé ou absent (B597) : ni preuve ni contre-preuve
        if any(y.get("colonne") == "prepa" for y in cands):
            prepa.append((e, next(y for y in cands if y.get("colonne") == "prepa")))
        else:
            autres += 1
    if not prepa or autres:
        return None
    litt = [(e, y) for e, _ in prepa for y in lignes.get(e["n"], [])
            if y.get("colonne") == "prepa" and _litteraire(y.get("libelle"))]
    precises = [(e, y) for e, y in prepa if "," in (y.get("libelle") or "")]
    return prepa, litt, precises


def portee_concours(o, cid: str, x: dict) -> tuple[str | None, list[dict], set]:
    """B654 (ordre 2026-11-24-0720, phrase approuvée par Jarvis le 24/11, reprise après la relecture R1) : ce que couvre
    le total d'un concours de prépa. Mesure du 24/11 sur la base servie 6c6761484548 : le total de `concours:bce` (4 880)
    additionne les seules lignes « BCE » du document ; 9 de ses programmes ont à part une ligne « Littéraires » (340
    places), 5 de `ecricome_prepa` une ligne « ECRICOME Littéraires » (195). Témoin de prod du 22/11 : « 4 880 places dans
    18 écoles » donné à une prépa B/L sans cette portée. Lignes rapprochées par `n` et par le nombre compté
    (`_portee_lignes`), aucun nom de programme en dur. Rien pour un concours dont les lignes comptées ne sont pas des
    lignes « prépa » (post-bac, admissions sur titres). Rend aussi les (n, nombre) des lignes « Littéraires » dites ici,
    pour ne pas les répéter dans « cite aussi ». Levier `concours_sans_portee`."""
    r = None if _sab() == "concours_sans_portee" else _portee_lignes(o, x)
    if r is None:
        return None, [], set()
    from src.v2 import rendu_v3b as R
    prepa, litt, precises = r
    libs = [y["libelle"] for _, y in prepa]
    nom_lignes = max(sorted(set(libs)), key=libs.count)
    src = (getattr(o, "places_source", None) or {}).get("id")
    phrases, valeurs = [f"Ce total compte les lignes « {nom_lignes} » du document des places 2026."], []
    if litt:
        total = sum(int(y["nombre"]) for _, y in litt)
        phrases.append(f"Pour {len(litt)} de ces programmes, le même document donne à part des places « Littéraires » : "
                       f"{R.euros(total)} en tout (" + " ; ".join(f"{e['ecole_programme']} : {y['nombre']}" for e, y in litt)
                       + f"), non comprises dans ce total. Le document ne dit pas à quelle ligne, « {nom_lignes} » ou "
                         "« Littéraires », se rattache une prépa B/L.")
        valeurs.append({"valeur": float(total), "unite": "places", "id": cid, "cle": "concours.places_litteraires",
                        "source_id": src, "libelle": f"Places 2026, {x['nom']}, lignes « Littéraires » du document"})
        valeurs += [{"valeur": float(y["nombre"]), "unite": "places", "id": cid, "cle": "concours.places_litteraires",
                     "source_id": src, "libelle": f"Places 2026, {e['ecole_programme']}, ligne « {y['libelle']} »"}
                    for e, y in litt]
    # Contre-relecture R1 du 24/11 : l'exception d'abord, puis la règle (« pour aucun programme » après la ligne d'emlyon
    # se lisait comme une contradiction).
    k = len(precises)
    phrases.append("Le document ne répartit les places d'aucune ligne comptée entre les voies de prépa (ECG, ECT, B/L...)"
                   + ("" if not k else (" ; une seule ligne comptée dit à quelles voies elle s'adresse : " if k == 1 else
                                        f" ; {k} lignes comptées disent à quelles voies elles s'adressent : ")
                      + " ; ".join(f"{e['ecole_programme']}, « {y['libelle']} »" for e, y in precises)) + ".")
    return " ".join(phrases), valeurs, {(e["n"], int(y["nombre"])) for e, y in litt}


def hors_autre_annexe(o, x: dict) -> list[dict]:
    """Contre-relecture R1 du 24/11 : « Concours Ecricome » (320 places), concours propre du programme grande école de
    Rennes (annexe 3 du document), était cité par la fiche Ecricome Prépa, dont les programmes sont en annexe 2 : il
    pouvait se lire comme des places de plus pour la prépa. Une ligne « citée sans être comptée » dont l'annexe n'est celle
    d'aucun programme compté est retirée ; une ligne d'annexe inconnue reste. Mesure du 24/11 sur la base servie : 5
    lignes d'annexe 3 dans les « cite aussi » des 8 concours, 1 seule d'une annexe étrangère aux programmes comptés.
    Levier `cite_autre_annexe`."""
    nc = list(x.get("non_comptees") or [])
    if _sab() == "cite_autre_annexe" or not nc:
        return nc
    lignes = _lignes_par_n(o)
    annexe = lambda n: {y.get("annexe") for y in lignes.get(n, []) if y.get("annexe") is not None}   # noqa: E731
    comptees = set().union(*(annexe(e["n"]) for e in x.get("ecoles", [])))
    return [n for n in nc if not (annexe(n.get("n")) and comptees and not annexe(n.get("n")) & comptees)]


def valeurs_concours(o, cid: str, x: dict, max_ecoles: int = 8) -> list[dict]:
    """B654 : les nombres écrits par `rendu_v3b.fiche_concours` (total, programmes montrés, lignes citées sans être
    comptées), déclarés au vérificateur. Mesure du 24/11 : 0 valeur rendue avec une fiche de concours, d'où
    « chiffres_non_adosses » sur des chiffres servis par l'outil. Seuls les nombres écrits sont déclarés. Levier
    `concours_sans_valeurs`."""
    if _sab() == "concours_sans_valeurs":
        return []
    src = (getattr(o, "places_source", None) or {}).get("id")
    v = [{"valeur": float(x["places"]), "unite": "places", "id": cid, "cle": "concours.places", "source_id": src,
          "libelle": f"Places 2026, {x['nom']}, total des programmes du document"}]
    v += [{"valeur": float(e["places"]), "unite": "places", "id": cid, "cle": "concours.places", "source_id": src,
           "libelle": f"Places 2026, {x['nom']}, {e['ecole_programme']}"}
          for e in sorted(x["ecoles"], key=lambda e: -e["places"])[:max_ecoles]]
    v += [{"valeur": float(n["nombre"]), "unite": "places", "id": cid, "cle": "concours.places", "source_id": src,
           "libelle": f"Places 2026, {x['nom']}, « {n['libelle']} » (non comptées)"}
          for n in x.get("non_comptees") or [] if n.get("nombre") is not None]
    return v


def lire_concours(o, cid: str):
    from src.v2 import rendu_v3b as R
    from src.v2.outils import Resultat
    x = o.concours.get(cid)
    if x is None:
        from src.base_c import outils as bc
        raise bc.FiltreInvalide(f"concours {cid!r} inconnu")
    portee, v_portee, dites = portee_concours(o, cid, x)
    if dites:       # relecture R1 du 24/11 : une ligne « Littéraires » dite dans la portée n'est pas répétée dans « cite aussi »
        x = {**x, "non_comptees": [n for n in x.get("non_comptees") or []
                                   if (n.get("n"), int(n.get("nombre") or -1)) not in dites]}
    x = {**x, "non_comptees": hors_autre_annexe(o, x)}
    texte = R.fiche_concours(x)
    if portee:      # juste après la phrase des places (2e ligne), avant les lignes non comptées et les épreuves
        lignes = texte.split("\n")
        texte = "\n".join(lignes[:2] + [portee] + lignes[2:])
    valeurs = [] if _sab() == "concours_sans_valeurs" else valeurs_concours(o, cid, x) + v_portee
    return Resultat(texte=f"[fiche {cid}]\n" + texte, valeurs=valeurs, ids=[cid], meta={"concours": cid})


THEMES_RENVOI = ("T3", "T5")      # l'admission ; les diplômes et concours (thèmes de chercher_connaissance)


def renvoi_couche1(o) -> tuple[str, list[dict]] | None:
    """Q3 (A) de l'ordre 2026-11-24-0720 (B589), arbitrée par Jarvis le 24/11 : à une question générale, dire que des
    fiches d'écoles et de concours existent et par quel outil les lire. Banc du 19/11 : Q01, Q07, Q08, Q09 s'arrêtaient à
    `chercher_connaissance` (« je n'ai pas les montants », « pas de fiche vérifiée sur les concours ») ; le corpus n'a
    aucune section sur les admissions parallèles (mesure du 24/11). Tout est compté dans la base, rien n'est écrit en dur.
    Taille mesurée le 24/11 sur la base servie : 723 caractères, environ 223 jetons. Levier `renvoi_couche1_absent`."""
    if _sab() == "renvoi_couche1_absent":
        return None
    val = getattr(o, "ecole_val", {})
    rncp = [((v.get("ecole_rncp_type") or (None, None))[1] or "").lower() for v in val.values() if "ecole_cle" in v]
    if not rncp:
        return None
    n, lic = len(rncp), sum("grade de licence" in t for t in rncp)
    mas = sum("grade de master" in t for t in rncp)
    vise = n - lic - mas
    prix = sum(1 for v in val.values() if "ecole_cle" in v and (
        (v.get("ecole_prix") or (None, None)) != (None, None) or (v.get("ecole_prix_total") or (None, None))[0] is not None))
    conc = sorted(getattr(o, "concours", {}).items())
    texte = ("Aussi en fiches, hors de ces pages (outils de formation) :\n"
             f"- {n} formations d'écoles privées avec ce que vaut leur diplôme ({vise} visées par l'État sans grade, {lic} au "
             f"grade de licence, {mas} au grade de master) et, pour {prix} d'entre elles, leur prix : chercher_formations "
             "avec statut privé, puis lire_fiche ou comparer"
             + (" ;\n- " + f"{len(conc)} concours communs d'écoles, avec leurs écoles et leurs places 2026, à lire avec "
                "lire_fiche : " + ", ".join(f"{x['nom']} [{i}]" for i, x in conc) if conc else "") + ".")
    valeurs = [{"valeur": float(x), "unite": "effectif", "id": "couche1", "cle": "couche1.fiches", "source_id": None,
                "libelle": lib} for x, lib in ((n, "Fiches d'écoles privées avec la valeur de leur diplôme"),
                                               (vise, "dont visées sans grade"), (lic, "dont au grade de licence"),
                                               (mas, "dont au grade de master"), (prix, "dont avec un prix"),
                                               (len(conc), "Concours communs d'écoles en fiche"))]
    return texte, valeurs


# ── B589, option B par la jointure lexicale (ordre 2026-11-24-1805, GO de Jarvis du 24/11) ──────────────────────
# docs/couverture/fiches_recherche/CONCEPTION.md. À une question générale, les fiches d'école et de concours qui
# correspondent remontent dans la sortie de `chercher_connaissance`, sans que le modèle ait à deviner l'autre outil.
# Banc du 24/11 : sur Q08, aucune école de design n'était nommée.
MAX_FICHES_RECHERCHE = 5
# Un terme est discriminant s'il apparaît dans au plus cette part des fiches indexées. Seuil posé le 24/11 APRÈS
# lecture des fréquences de 27 termes sur la base servie 6c6761484548 (« ecole » 385, « bac » 384, « commerc » 318
# contre « diplom » 164, « admission » 123, « bachelor » 96, « design » 14, sur 387 fiches) : il tombe dans un trou du
# relevé. Ce n'est PAS un réglage sur le banc : aucune sortie de banc n'a été lue pour le choisir (arbitrage (b) de
# Jarvis, 24/11). Levier `fiches_recherche_sans_seuil`.
PART_DISCRIMINANTE = 0.5
TETE_FICHES_LISTE = ("Formations d'école de cette recherche, avec la valeur de leur diplôme et leur prix "
                     "(à lire avec lire_fiche)")


MARQUE_FICHES_QUESTION = "Fiches d'écoles et de concours trouvées par les mots de la question"


def tete_fiches_question(n: int, k: int) -> str:
    """En-tête du bloc sous `chercher_connaissance`. Point 2 de la relecture de Jarvis (24/11) : il disait « qui
    correspondent à la question » et passait pour une liste complète (Q08, phrase de l'élève : 2 écoles montrées, 14
    fiches de design dans la base). Il dit désormais que c'est une recherche par les mots, et par quel outil avoir la
    liste entière."""
    compte = f"{n} trouvée(s), en voici {k}" if n > k else f"{n} trouvée(s)"
    return (f"{MARQUE_FICHES_QUESTION} : {compte} (une recherche par mots, pas la liste complète : chercher_formations "
            "pour la liste entière, lire_fiche pour une fiche) :")


def valeur_courte(o, fid: str) -> str | None:
    """La valeur du diplôme d'une fiche d'école, dans les mots du renvoi Q3 A (`renvoi_couche1`, en prod le 24/11)."""
    t = ((getattr(o, "ecole_val", {}).get(fid, {}).get("ecole_rncp_type") or (None, None))[1] or "").lower()
    if "grade de licence" in t:
        return "au grade de licence"
    if "grade de master" in t:
        return "au grade de master"
    return "visé par l'État sans grade" if t.startswith("diplôme visé") else None


def _sans_etablissement(intitule: str, etab: str | None) -> str:
    """L'intitulé d'une fiche `univ:e` est « <établissement> : <programme> » (mesure du 24/11 sur la base servie : 154
    fiches `univ:e` sur 154, aucune des 225 autres) ; le programme seul en est le titre."""
    pre = f"{etab} : " if etab else None
    return intitule[len(pre):] if pre and intitule.startswith(pre) else intitule


def indexer_fiches(o, con) -> None:
    """Index lexical des fiches d'école (`ecole_cle`) et des concours (`o.concours`), construit à l'ouverture depuis la
    base servie : rien à déployer d'autre que le code. Texte : l'IDENTITÉ seule (intitulé, établissement, libellé de
    type ; pour un concours, son nom et ses écoles). Mêmes normalisation et racines que le corpus de procédures.
    La valeur du diplôme n'est pas indexée. Sonde du 24/11 (`docs/couverture/fiches_recherche/MESURES.md`, V3) :
    indexée, elle fait de « licence » un terme de 25 % des fiches, et « césure en licence » ou « droits
    d'inscription pour une licence » rendaient des écoles.
    `o.fiches_titre` : ce que la formation EST (programme et libellé de type ; pour un concours, son nom), sans le nom
    de l'établissement, qui sert au BM25 mais ne suffit jamais à garder une fiche (`fiches_de_la_question`)."""
    import sqlite3
    from src.v2.connaissance import normaliser
    docs: dict[str, str] = {}
    o.fiches_cle, o.fiches_titre = {}, {}
    try:
        lignes = con.execute("SELECT f.id, f.intitule, f.etablissement, f.type_libelle FROM formation f WHERE f.id IN "
                             "(SELECT id FROM valeur WHERE champ = 'ecole_cle')").fetchall()
    except Exception:  # noqa: BLE001 - base sans la couche 1
        lignes = []
    for fid, intitule, etab, tlib in lignes:
        docs[fid] = " ".join(x for x in (intitule, etab, tlib) if x)
        o.fiches_cle[fid] = (intitule, etab)
        o.fiches_titre[fid] = normaliser(" ".join(x for x in (_sans_etablissement(intitule, etab), tlib) if x))
    for cid, x in getattr(o, "concours", {}).items():
        docs[cid] = " ".join([x["nom"], "concours commun"]
                             + [e.get("ecole_programme") or "" for e in x.get("ecoles", [])])
        o.fiches_cle[cid] = (cid, None)
        o.fiches_titre[cid] = normaliser(x["nom"] + " concours commun")
    o.fiches_norm = {k: normaliser(v) for k, v in docs.items()}
    o.fiches_fts = sqlite3.connect(":memory:", check_same_thread=False)
    o.fiches_fts.execute("CREATE VIRTUAL TABLE d USING fts5(id UNINDEXED, t)")
    o.fiches_fts.executemany("INSERT INTO d VALUES (?, ?)", list(o.fiches_norm.items()))


def _termes_discriminants(o, texte: str) -> list[str]:
    from src.v2.connaissance import _contient, termes_requete
    norm = getattr(o, "fiches_norm", None) or {}
    ts = termes_requete(texte or "")
    if _sab() != "fiches_recherche_sans_seuil":
        ts = [t for t in ts if sum(_contient(v, t) for v in norm.values()) <= PART_DISCRIMINANTE * len(norm)]
    return ts


def _rang_bm25(o, ts: list[str]) -> list[str]:
    if not ts:
        return []
    requete = " OR ".join(f'"{t}"*' for t in ts)
    return [r[0] for r in o.fiches_fts.execute("SELECT id FROM d WHERE d MATCH ? ORDER BY bm25(d), id", (requete,))]


def fiches_de_la_question(o, question: str, exclure=()) -> list[str]:
    """Ids des fiches qui contiennent au moins min(2, n) des n termes discriminants de la question (la règle « rien
    trouvé » du lexical du corpus, `connaissance.Corpus.chercher`, reprise telle quelle), comptés dans ce que la
    formation EST (`o.fiches_titre`, sans le nom de l'établissement, qui ne sert qu'au BM25), rangées par BM25 puis par
    id, une seule par couple (intitulé, établissement).
    Sonde du 24/11 (MESURES.md) : avec un seul terme, 5 questions de procédure sur 7 rendaient des écoles. Relecture de
    Jarvis (24/11, bloquant 1) : sans la condition du titre, « Bachelor d'école de commerce : valeur du diplôme… »
    rendait 3 masters de HEC, gardés par « études » (« Hautes Études Commerciales »), un mot du nom de l'école ; la
    forme « au moins un terme dans le titre » ne suffisait pas (« diplôme » est dans leur titre et leur type, mesure du
    24/11) : le compte entier se fait sur le titre.
    Leviers `fiches_recherche_sans_seuil` (règle de fréquence ignorée), `fiches_recherche_un_terme` (un terme suffit),
    `fiches_recherche_par_etablissement` (le nom de l'établissement suffit)."""
    from src.v2.connaissance import _contient
    norm = getattr(o, "fiches_norm", None)
    if not norm:
        return []
    ts = _termes_discriminants(o, question)
    if not ts:
        return []
    requis = 1 if _sab() == "fiches_recherche_un_terme" else min(2, len(ts))
    par_etab = _sab() == "fiches_recherche_par_etablissement"
    # Le MATCH de FTS5 coupe aux frontières de jetons ; `_contient` est la règle du corpus (début de mot) : le compte
    # se fait par elle, pour qu'aucune fiche ne sorte sur un terme que la règle de fréquence n'a pas compté.
    out, vus = [], set()
    for i in _rang_bm25(o, ts):
        if i in exclure or sum(_contient(norm[i] if par_etab else o.fiches_titre.get(i, ""), t) for t in ts) < requis:
            continue
        cle = o.fiches_cle.get(i, (i, None))
        if cle not in vus:      # homonymes (sonde du 24/11 : 3 « Designer Industriel » de RUBIKA en tête de Q08)
            vus.add(cle)
            out.append(i)
    return out


def ligne_fiche(o, fid: str) -> str:
    """Ligne d'une fiche du bloc : celle de `bloc_ecoles` plus sa valeur ; pour un concours, celle de
    `trouver_formation`."""
    if fid in getattr(o, "concours", {}):
        return f"- [{fid}] {o.concours[fid]['nom']} : concours commun à plusieurs écoles"
    v = valeur_courte(o, fid)
    return _ligne(o, fid) + (f" | diplôme {v}" if v else "")


def bloc_fiches_question(o, r, question: str):
    """Le bloc de B589 sous un `chercher_connaissance`. Levier `fiches_recherche_absentes` : aucun bloc."""
    if _sab() == "fiches_recherche_absentes":
        return r
    tous = fiches_de_la_question(o, question, exclure=set(r.ids))
    ids = tous[:MAX_FICHES_RECHERCHE]
    if not ids:
        return r
    r.texte += "\n\n" + tete_fiches_question(len(tous), len(ids)) + "\n" + "\n".join(ligne_fiche(o, i) for i in ids)
    r.ids = list(r.ids) + ids
    r.meta = {**(r.meta or {}), "fiches_question": ids, "fiches_question_total": len(tous)}
    return r


def classer_par_texte(o, ids: list[str], texte: str) -> list[str]:
    """Point 4 de la relecture de Jarvis (24/11) : la part réservée prenait les 5 premières par id (Q08 : Strate restait
    dans « … et 26 autre(s) »). Elle est rangée par le BM25 des termes discriminants du texte (le message de l'élève et
    le filtre d'intitulé de la recherche), puis par id ; sans terme, par id. La liste principale n'est pas touchée (D4).
    Levier `ecoles_liste_par_id`."""
    if _sab() == "ecoles_liste_par_id":
        return list(ids)
    rang = {i: k for k, i in enumerate(_rang_bm25(o, _termes_discriminants(o, texte)))}
    return sorted(ids, key=lambda i: (rang.get(i, len(rang)), i))


def bloc_ecoles_de_la_liste(o, r, ids_tous: list[str], texte: str = "", limite: int = MAX_FICHES_RECHERCHE):
    """Arbitrage (c) de Jarvis (24/11) : la liste nationale d'une recherche est rangée par id et tronquée ; une fiche
    d'école de la recherche peut ne jamais être vue (Q08 du banc du 24/11 : Strate, psup:26224, dans les 430 résultats,
    pas dans les 10 listés). Les fiches d'école de la recherche que la liste ne montre pas viennent dans un bloc à part,
    avec leur valeur et leur prix, rangées par `classer_par_texte`. La liste nationale n'est pas changée (D4, Matteo
    15706). Levier `ecoles_liste_absentes`."""
    if _sab() == "ecoles_liste_absentes" or not getattr(o, "ecole_val", None):
        return r
    meta = r.meta or {}
    vus = set(r.ids) | set(meta.get("bloc_licence") or []) | set(meta.get("ecoles") or [])   # déjà listées (D4, C3)
    gardes = classer_par_texte(o, [i for i in ids_tous if i in o.ecole_val and i not in vus], texte)
    if not gardes:
        return r
    lignes = [ligne_fiche(o, i) for i in gardes[:limite]]
    r.texte += f"\n{TETE_FICHES_LISTE} : {len(gardes)}\n" + "\n".join(lignes)
    if len(gardes) > limite:
        r.texte += f"\n... et {len(gardes) - limite} autre(s)."
    r.ids = list(r.ids) + gardes[:limite]
    r.meta = {**(r.meta or {}), "ecoles_liste": gardes}
    return r


def apres_outil(o, nom: str, params, r, etat=None):
    """Concours nommés par `trouver_formation` ou `chercher_connaissance` ; prix et places des écoles dans `comparer`."""
    if nom == "chercher_connaissance" and getattr(params, "theme", None) in THEMES_RENVOI and not getattr(r, "erreur", None):
        # Q3 (A) : une seule fois par tour (le tour = le nombre de messages de l'élève reçus), au premier appel T3 ou T5.
        tour = len(getattr(etat, "messages_eleve", None) or []) if etat is not None else None
        if tour is None or getattr(etat, "renvoi_couche1_tour", None) != tour:
            rv = renvoi_couche1(o)
            if rv:
                r.texte += "\n\n" + rv[0]
                r.valeurs = list(r.valeurs) + rv[1]
                if etat is not None:
                    etat.renvoi_couche1_tour = tour
    if nom in ("trouver_formation", "chercher_connaissance"):
        texte = getattr(params, "texte", None) or getattr(params, "question", None) or ""
        ids = concours_nommes(o, texte)
        if ids:
            if nom == "trouver_formation":
                r.texte = ("Concours communs qui correspondent (à lire avec lire_fiche) :\n" + "\n".join(
                    f"- [{i}] {o.concours[i]['nom']} : concours commun à plusieurs écoles" for i in ids) + "\n" + r.texte)
            else:
                # B654 : les nombres de la fiche jointe rejoignent les valeurs de l'outil (vérificateur), et le pipeline
                # compte la fiche dans son étape (`pipeline.phrase_resultat`, meta `concours_joints`).
                fiches = [lire_concours(o, i) for i in ids]
                r.texte += "\n\n" + "\n\n".join(f.texte for f in fiches)
                r.valeurs = list(r.valeurs) + [v for f in fiches for v in f.valeurs]
                r.meta = {**(r.meta or {}), "concours_joints": ids}
            r.ids = list(r.ids) + ids
    if nom == "chercher_connaissance" and not getattr(r, "erreur", None) \
            and getattr(params, "theme", None) in THEMES_RENVOI + (None,):
        # B589 : après les concours joints par leur nom, qu'il exclut (ils sont déjà dans `r.ids`). Sans thème aussi :
        # au banc du 24/11, le 2e appel de Q09 n'en avait pas.
        r = bloc_fiches_question(o, r, getattr(params, "question", None) or "")
    if nom == "comparer":
        ecoles = [i for i in getattr(params, "ids", []) if i in getattr(o, "ecole_val", {})]
        if ecoles:
            from src.v2 import rendu_v3b as R
            lignes = ["Écoles : prix et places par porte d'entrée (selon l'Onisep et le document du ministère des places "
                      "2026) :"]
            for i in ecoles:
                v = o.ecole_val[i]
                pl = (v.get("ecole_places_2026") or (None, None))[1]
                lignes.append(f"- [{i}] {prix_court(v, i in getattr(o, 'ecole_gratuit', set()))} ; " + (R.ligne_places(
                    json.loads(pl), max_voies=4, porte_fiche=R.porte_de_la_fiche(
                        (v.get("ecole_porte") or (None, None))[1], (v.get("ecole_entree") or (None, None))[1])) if pl else
                                                               "places : non publiées par le document du ministère"))
            r.texte += "\n" + "\n".join(lignes)
    if nom in ("chercher_formations", "comparer", "trouver_formation") and not getattr(r, "erreur", None):
        note = note_meme_diplome(o, list(getattr(r, "ids", None) or []))
        if note:
            r.texte += "\n" + note
    return r


def _entree_courte(o, fid: str) -> str | None:
    t = (o.ecole_val.get(fid, {}).get("ecole_entree") or (None, None))[1] or ""
    m = re.match(r"On y entre (après .+?), pour (\d+) ans?\b", t)
    return f"entrée {m.group(1)}, {m.group(2)} an{'s' if m.group(2) != '1' else ''}" if m else None


def note_meme_diplome(o, ids: list[str]) -> str | None:
    """B570 (ordre 2026-11-24-0720) : deux fiches d'une même liste qui préparent le même diplôme (même code RNCP de la
    couche 1) le disent, avec ce qui les distingue (entrée et durée, école). Contre-relecture du 19/11, S-07 : à Troyes,
    « diplôme du programme grande école de SCBS » à SCBS (après une prépa ou un bac+2, 3 ans, environ 11 000 euros par an)
    et à l'École supérieure de tourisme (après un bac+3, 2 ans, environ 12 000), lus comme deux prix pour un diplôme.
    Mesure du 24/11 sur la base servie : 96 codes RNCP portés par plusieurs fiches d'école ; un seul cas dans une même
    commune avec deux prix (S-07). Rien quand les fiches ne diffèrent ni par l'entrée ni par l'école (rien à expliquer).
    Levier `meme_diplome_muet`."""
    if _sab() == "meme_diplome_muet":
        return None
    val = getattr(o, "ecole_val", {})
    groupes: dict[str, list[str]] = {}
    for i in dict.fromkeys(ids):
        rncp = (val.get(i, {}).get("ecole_rncp") or (None, None))[1]
        if rncp:
            groupes.setdefault(rncp, []).append(i)
    phrases = []
    for membres in groupes.values():
        if len(membres) < 2:
            continue
        entrees = {i: _entree_courte(o, i) for i in membres}
        ecoles = {i: (o.par_id.get(i) or {}).get("etablissement") for i in membres}
        if len(set(entrees.values())) < 2 and len(set(ecoles.values())) < 2:
            continue
        phrases.append("Même diplôme, plusieurs fiches de cette liste : " + " ; ".join(
            f"[{i}] " + ", ".join(x for x in (entrees[i], f"lieu de la formation : {ecoles[i]}"
                                              if len(set(ecoles.values())) > 1 else None)
                                   if x) for i in membres)
            + ". Ce sont des entrées ou des lieux d'un même diplôme, pas des diplômes différents ; le prix publié peut "
              "différer d'une entrée ou d'un lieu à l'autre.")
    return "\n".join(phrases) or None
