#!/usr/bin/env python3
"""Génère CONTRAT-memoire-vecteurs.json : les vecteurs partagés du contrat de la mémoire de l'élève (CONTRAT v1.4, section 8).

Aucun vecteur n'est tapé à la main dans le contrat : ils sortent de ce script, copié à l'octet dans les deux dépôts (moteur :
docs/memoire/, site : docs/memoire/), et rejoués par leurs tests. Un écart entre le texte du contrat et ces vecteurs est un
défaut du texte (CONTRAT, 8).

Les attendus sont écrits ici d'après le texte du contrat, jamais calculés par le code qu'ils testent (`src/api/memoire.py`
n'est pas importé pour un attendu) : un vecteur dérivé du code ne prouverait rien. Le script lit trois sources, et les
nomme dans le fichier par leur empreinte :
- `src/v2/profil.py` (codes des listes fermées, bornes des champs) ;
- `src/api/memoire.py`, pour la table `libelles` seulement (8.6 : « extraite du code ») ;
- les listes fermées du site, `src/lib/comptes/listes.ts` (classes et voies, M-P4), lues dans le dépôt du site à
  `origin/main` par défaut, jamais recopiées à la main (règle 13, iii) ;
- la base servie, en lecture seule, pour des identifiants de fiche réels et un identifiant absent (M-F8).

Usage : python docs/memoire/gen_vecteurs_memoire.py [--listes <listes.ts>] [--base <sqlite>]

Lots : les vecteurs des sections 8.1, 8.2 (M-P4), 8.6 et 8.8 (M-O2) sont posés au lot M0 ; ceux de 8.2 à 8.7 qui portent sur
la fusion, l'envoi et la proposition s'ajoutent aux lots M2 et M3. `a_venir` liste ceux qui manquent encore.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import subprocess
import sys
import typing
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

from src.v2 import profil as pm  # noqa: E402  (codes et bornes du profil, source unique)

SITE = Path.home() / "projets/OrientAI_Platform"
CHEMIN_LISTES = "src/lib/comptes/listes.ts"
X = "é"                       # chaque texte au maximum, accentué (CONTRAT 3.3, mesures/memoire_incoupable_v13.py)
BORNE = 6000
TOUR_N = "tourN" + "A" * 27   # motif du contrat des comptes, ^[A-Za-z0-9_-]{8,64}$
LE = "2026-11-14T15:02:11Z"
AUJOURD_HUI = "2026-11-14"


def compact(d) -> int:
    """La taille du contrat (3.3) : JSON compact, sans échappement des accents, en caractères."""
    return len(json.dumps(d, ensure_ascii=False, separators=(",", ":")))


def sha(octets: bytes) -> str:
    return hashlib.sha256(octets).hexdigest()[:12]


# --- Sources -------------------------------------------------------------------------------------------------------

def lire_listes_ts(chemin: str | None) -> tuple[str, dict[str, list[str]]]:
    if chemin:
        texte = Path(chemin).read_text(encoding="utf-8")
    else:
        texte = subprocess.run(["git", "-C", str(SITE), "show", f"origin/main:{CHEMIN_LISTES}"], check=True,
                               capture_output=True, text=True).stdout
    listes: dict[str, list[str]] = {}
    for nom, corps in re.findall(r"export const (\w+) = \[(.*?)\] as const", texte, flags=re.S):
        elements: list[str] = []
        # Une valeur peut porter une virgule (« Économie, gestion ») : on lit les chaînes et les `...NOM`, pas des morceaux.
        for etale, chaine in re.findall(r'\.\.\.(\w+)|("(?:[^"\\]|\\.)*")', corps):
            elements += listes[etale] if etale else [json.loads(chaine)]
        listes[nom] = elements
    for attendu in ("CLASSES", "VOIES_SECONDE", "VOIES_LYCEE", "DOMAINES"):
        if attendu not in listes:
            raise SystemExit(f"{CHEMIN_LISTES} : liste {attendu} introuvable, le format a changé")
    return sha(texte.encode("utf-8")), listes


def ids_de_la_base(base: Path) -> tuple[str, list[str], str]:
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    ids = [i for (i,) in con.execute("SELECT id FROM formation ORDER BY id")]
    absent = "psup:999999999"
    if absent in set(ids):
        raise SystemExit(f"{absent} existe dans la base : choisir un autre identifiant absent")
    # 30 identifiants réels, pris à pas fixe pour couvrir les quatre préfixes, les plus longs d'abord par préfixe.
    par_prefixe: dict[str, list[str]] = {}
    for i in ids:
        par_prefixe.setdefault(i.split(":")[0], []).append(i)
    choisis: list[str] = []
    for prefixe in sorted(par_prefixe):
        choisis += sorted(par_prefixe[prefixe], key=lambda i: (-len(i), i))[:8]
    return sha(base.read_bytes()), choisis[:30], absent


# --- Constructions -------------------------------------------------------------------------------------------------

def plus_long(lit) -> str:
    return max(typing.get_args(lit), key=len)


def reprise_aux_bornes(n_citees: int = 27, n_prop: int = 3) -> dict:
    """Même construction que mesures/memoire_incoupable_v13.py (CONTRAT 3.3), sur le profil.py du dépôt."""
    specs = sorted(typing.get_args(pm.Specialite), key=len, reverse=True)[:4]
    p = dict(statut=plus_long(pm.Statut), niveau_actuel=plus_long(pm.NiveauE5), voie_bac=plus_long(pm.VoieBac),
             specialite_bac_pro=X * 80, specialites=specs, moyenne=19.75, moyenne_detail=X * 80, commune=X * 80,
             code_insee="2A004", mobilite_km=300, pret_a_partir=False,
             zone_visee=[{"commune": X * 80, "code_insee": "2A004"} for _ in range(10)],
             budget="indifferent", alternance="indifferente", interets=[X * 60] * 10, a_eviter=[X * 60] * 10,
             formations_citees=["univ:" + "a" * 11] * n_citees)
    pm.Profil(**p)
    p.update(projet=X * 120, voeux=[X * 120] * 10)
    champ_long = max(list(pm.Profil.model_fields) + ["projet", "voeux"], key=len)
    # La mesure donnait n = 3 aux trois ; `n` est unique dans le tour (5.5.2) : 1, 2, 3, même taille (un chiffre chacun).
    props = [{"n": k + 1, "champ": champ_long, "type": "retrait", "valeur": X * 120, "lies": {"code_insee": "2A004"}}
             for k in range(n_prop)]
    return {"le": LE, "tour_id": "a" * 64, "profil": p, "propositions": props}


def reponses_aux_bornes() -> dict:
    return {"tour_id": "a" * 64, "items": [{"n": 3, "reponse": "non"}] * 3}


def petite_reprise() -> dict:
    return {"le": LE, "tour_id": TOUR_N, "profil": {"commune": "Lyon", "code_insee": "69123", "specialites": ["mathematiques", "nsi"]},
            "propositions": []}


def memoire_pleine(ids: list[str]) -> dict:
    """Une mémoire allumée où chaque bloc est présent et valide (base de M-F2 à M-F6, M-F8, M-F12, M-F13)."""
    return {
        "v": 1,
        "allumee": True,
        "compte": {"classe": "Terminale", "voie": "Générale", "classe_le": "2026-09-03"},
        "profil": {"commune": {"valeur": "Lyon", "maj_le": "2026-11-12"},
                   "specialites": [{"valeur": "mathematiques", "maj_le": "2026-11-05"}, {"valeur": "nsi", "maj_le": "2026-11-05"}],
                   "interets": [{"valeur": "jeux vidéo", "maj_le": "2026-11-12"}],
                   "projet": {"valeur": "développeur", "maj_le": "2026-11-12"}},
        "liste": ids[:30],
        "liste_pleine": False,
        "resumes": [{"date": f"2026-11-{12 - k:02d}", "texte": "Cherchait un BUT informatique près de Lyon."} for k in range(5)],
        "echeances": [{"id": "parcoursup-voeux-fin-2027", "date": "2027-03-11",
                       "libelle": "Dernier jour pour formuler vos vœux sur Parcoursup", "source": "calendrier officiel Parcoursup 2027"}],
        "reprise": petite_reprise(),
        "reponses": {"tour_id": TOUR_N, "items": [{"n": 1, "reponse": "non"}]},
    }


def a_la_taille(m: dict, cible: int) -> dict:
    """Allonge des textes à l'intérieur de leurs bornes (résumés 240, intérêts et exclusions 60, vœux 120) jusqu'à `cible`
    caractères exactement ; les listes du profil sont d'abord complétées à 10 éléments d'une lettre."""
    m = json.loads(json.dumps(m))
    fentes = [(m["resumes"][i], "texte", 240) for i in range(len(m["resumes"]))]
    for champ, maxi in (("interets", 60), ("a_eviter", 60), ("voeux", 120)):
        elements = m["profil"].setdefault(champ, [])
        while len(elements) < 10:
            elements.append({"valeur": "a", "maj_le": "2026-11-12"})
        fentes += [(e, "valeur", maxi) for e in elements]
    for cible_elt, cle, maxi in fentes:
        manque = cible - compact(m)
        if manque <= 0:
            break
        ajout = min(manque, maxi - len(cible_elt[cle]))
        cible_elt[cle] += X * ajout
    if compact(m) != cible:
        raise SystemExit(f"impossible d'atteindre {cible} caractères ({compact(m)})")
    return m


# --- Vecteurs ------------------------------------------------------------------------------------------------------

ENV_ON = {"ORIENTIA_MEMOIRE": "on", "ORIENTIA_RELECTURE": "comptage"}
BLOCS = ("allumee", "compte", "profil", "liste", "liste_pleine", "resumes", "echeances", "reprise", "reponses")


def ec(bloc: str, motif: str) -> dict:
    return {"bloc": bloc, "motif": motif}


def vecteur(id_, cas, memoire, attendu, classe="gratuit", avec_billet=True, env=None, suite=None) -> dict:
    v = {"id": id_, "cas": cas, "entree": {"memoire": memoire, "classe": classe, "avec_billet": avec_billet, "env": env or ENV_ON},
         "attendu": attendu}
    if suite:
        v["suite"] = suite
    return v


def lue(m: dict, ecartes=(), sauf=(), eteinte=False, ids=None) -> dict:
    lus = [b for b in BLOCS if b in m and b not in sauf]
    a = {"done_memoire": True, "lue": bool(lus), "allumee": not eteinte, "blocs_ecartes": sorted(ecartes, key=lambda e: (e["bloc"], e["motif"])),
         "blocs_lus": lus}
    if ids is not None:
        a["liste_lue"] = ids
    return a


def rien(*ecartes) -> dict:
    return {"done_memoire": True, "lue": False, "allumee": False, "blocs_ecartes": list(ecartes), "blocs_lus": []}


def forme(ids: list[str], absent: str) -> list[dict]:
    pleine = memoire_pleine(ids)
    m2 = a_la_taille(pleine, BORNE)
    m3 = a_la_taille(pleine, BORNE + 1)
    m4 = json.loads(json.dumps(pleine))
    m4["resumes"].append({"date": "2026-11-01", "texte": "Sixième résumé."})
    m5 = json.loads(json.dumps(pleine))
    m5["profil"]["lycee"] = {"valeur": "Lycée du Parc", "maj_le": "2026-11-12"}
    m6 = json.loads(json.dumps(pleine))
    m6["profil"]["specialites"] = [{"valeur": "latin", "maj_le": "2026-11-05"}]
    m8 = json.loads(json.dumps(pleine))
    m8["liste"] = ids[:2] + [absent]
    m10 = {"v": 1, "allumee": True, "liste_pleine": True, "reprise": reprise_aux_bornes(), "reponses": reponses_aux_bornes()}
    m12a = json.loads(json.dumps(pleine))
    m12a["echeances"] = m12a["echeances"] * 4
    m12b = json.loads(json.dumps(pleine))
    m12b["echeances"][0]["date"] = "2027-3-11"
    m13 = json.loads(json.dumps(pleine))
    m13["liste"] = ["psup_app:10010", "univ:abc def"]
    m14a = {"v": 1, "profil": pleine["profil"], "reprise": petite_reprise()}
    m14b = {"v": 1, "allumee": "oui", "profil": pleine["profil"], "reprise": petite_reprise()}
    m14c = {"v": 1, "allumee": False, "profil": pleine["profil"], "reprise": petite_reprise()}
    off = {"ORIENTIA_MEMOIRE": "off", "ORIENTIA_RELECTURE": "comptage"}
    return [
        vecteur("M-F0", "interrupteur coupé (ou moteur d'avant) : la mémoire reçue ne change rien, aucune clé `memoire` dans `done`",
                pleine, {"done_memoire": False}, env=off),
        vecteur("M-F0b", "interrupteur absent : comme coupé", pleine, {"done_memoire": False}, env={"ORIENTIA_RELECTURE": "comptage"}),
        vecteur("M-F0c", "interrupteur à une valeur inconnue : coupé, anomalie dans /health", pleine, {"done_memoire": False},
                env={"ORIENTIA_MEMOIRE": "oui", "ORIENTIA_RELECTURE": "comptage"}),
        vecteur("M-F1", "`memoire` absente", None, rien(ec("memoire", "absente"))),
        {**vecteur("M-F2", "mémoire aux bornes : 6 000 caractères", m2, lue(m2)), "taille": compact(m2)},
        {**vecteur("M-F3", "6 001 caractères : rien lu", m3, rien(ec("memoire", "trop_long"))), "taille": compact(m3)},
        vecteur("M-F4", "6 résumés : bloc `resumes` écarté seul", m4, lue(m4, [ec("resumes", "trop_longs")], sauf=("resumes",))),
        vecteur("M-F5", "champ inconnu dans `profil` : ignoré, nommé, le reste lu", m5, lue(m5, [ec("profil.lycee", "forme")])),
        vecteur("M-F6", "code hors liste : champ écarté, nommé, le reste lu", m6, lue(m6, [ec("profil.specialites", "forme")])),
        vecteur("M-F7", "billet `sans_compte` avec `memoire` : rien lu, aucun envoi, `memoire_sans_compte` au journal", pleine,
                {**rien(ec("memoire", "sans_compte")), "journal": "memoire_sans_compte", "envoi": False}, classe="sans_compte"),
        vecteur("M-F7b", "sans billet : rien lu, aucun envoi", pleine, {**rien(ec("memoire", "sans_compte")), "envoi": False},
                classe=None, avec_billet=False),
        vecteur("M-F8", "identifiant de fiche absent de la base : bien formé, lu ; ignoré à l'usage (lot M2)", m8,
                lue(m8, ids=m8["liste"]), suite={"lot": "M2", "liste_utile": ids[:2]}),
        vecteur("M-F9", "`ORIENTIA_MEMOIRE=on` sans comptage : rien lu, aucun envoi", pleine,
                {**rien(ec("memoire", "memoire_coupee")), "envoi": False}, env={"ORIENTIA_MEMOIRE": "on", "ORIENTIA_RELECTURE": "off"}),
        {**vecteur("M-F10", "part jamais coupée à toutes ses bornes (27 formations citées, 3 propositions à leur pire)", m10, lue(m10)),
         "taille": compact(m10), "mesure_contrat": 5982},
        vecteur("M-F12", "4 échéances : bloc écarté seul", m12a, lue(m12a, [ec("echeances", "trop_longs")], sauf=("echeances",))),
        vecteur("M-F12b", "date d'échéance mal formée : bloc écarté seul", m12b, lue(m12b, [ec("echeances", "forme")], sauf=("echeances",))),
        vecteur("M-F13", "`psup_app:10010` accepté ; `univ:abc def` hors motif : identifiant refusé, nommé", m13,
                lue(m13, [ec("liste", "forme")], ids=["psup_app:10010"])),
        vecteur("M-F14", "`allumee` absent : éteinte, `reprise` seule, `profil` ignoré", m14a,
                lue(m14a, [ec("allumee", "forme"), ec("profil", "forme")], sauf=("profil",), eteinte=True)),
        vecteur("M-F14b", "`allumee` vaut \"oui\" : éteinte", m14b,
                lue(m14b, [ec("allumee", "forme"), ec("profil", "forme")], sauf=("allumee", "profil"), eteinte=True)),
        vecteur("M-F14c", "`allumee` faux avec un bloc `profil` : `profil` ignoré, nommé", m14c,
                lue(m14c, [ec("profil", "forme")], sauf=("profil",), eteinte=True)),
    ]


def correspondance(listes: dict[str, list[str]]) -> list[dict]:
    """CONTRAT 4.4, écrit d'après le texte. Le test du site casse si `listes.ts` gagne une valeur absente d'ici (M-P4)."""
    lycee = {"Seconde": "seconde", "Première": "premiere", "Terminale": "terminale"}
    lignes = []
    for c in listes["CLASSES"]:
        if c in lycee:
            niveau, statut = lycee[c], "lyceen"
        elif m := re.fullmatch(r"Licence ([123])", c):
            niveau, statut = f"bac+{m[1]}", "etudiant"
        elif m := re.fullmatch(r"Master ([12])", c):
            niveau, statut = f"bac+{3 + int(m[1])}", "etudiant"
        elif c in ("BTS", "BUT", "Prépa"):
            niveau, statut = None, "etudiant"
        elif c == "Autre":
            niveau, statut = None, None
        else:
            raise SystemExit(f"classe {c!r} de listes.ts absente du contrat 4.4 : défaut du texte, à remonter à Jarvis")
        lignes.append({"classe": c, "niveau_actuel": niveau, "statut": statut})
    voies = list(dict.fromkeys(listes["VOIES_SECONDE"] + listes["VOIES_LYCEE"] + listes["DOMAINES"]))
    table_voie = {"Générale": "generale", "Professionnelle": "professionnelle"}
    return lignes, [{"voie": v, "voie_bac": table_voie.get(v)} for v in voies]


def libelles() -> dict:
    from src.api import memoire
    sortie = {}
    for champ, lit in (("statut", pm.Statut), ("niveau_actuel", pm.NiveauE5), ("voie_bac", pm.VoieBac),
                       ("specialites", pm.Specialite)):
        sortie[champ] = {code: memoire.LIBELLES[champ][code] for code in typing.get_args(lit)}
    for champ in ("budget", "alternance"):
        lit = typing.get_args(pm._Champs.model_fields[champ].annotation)[0]
        sortie[champ] = {code: memoire.LIBELLES[champ][code] for code in typing.get_args(lit)}
    sortie["pret_a_partir"] = {"true": memoire.LIBELLES["pret_a_partir"][True], "false": memoire.LIBELLES["pret_a_partir"][False]}
    return sortie


def depart_v(id_, cas, memoire, attendu, etat=None, aujourd_hui=AUJOURD_HUI) -> dict:
    """Un vecteur du profil de départ (CONTRAT 4.1 à 4.4). `etat` None : état du moteur perdu (règle 1) ; sinon l'état
    vivant, avec le dernier tour servi et ses propositions. `profil_depart` se compare sans `code_insee` (résolu par la
    base) ni `formations_citees`."""
    return {"id": id_, "cas": cas, "entree": {"memoire": memoire, "etat": etat, "aujourd_hui": aujourd_hui},
            "attendu": attendu, "lot": "M2"}


def m_(**blocs) -> dict:
    return {"v": 1, "allumee": True, **blocs}


def reprise_(tour, profil, propositions=(), le=LE) -> dict:
    return {"le": le, "tour_id": tour, "profil": profil, "propositions": list(propositions)}


TOUR_N1 = "tourM" + "A" * 27     # un tour plus ancien que TOUR_N
BORDEAUX = {"n": 1, "champ": "commune", "type": "modif", "valeur": "Bordeaux", "lies": {"code_insee": "33063"}}


def depart() -> list[dict]:
    lyon = {"commune": "Lyon", "code_insee": "69123"}
    return [
        depart_v("M-P1", "état perdu : `reprise.profil` (Lyon) l'emporte sur `profil` plus récent (Paris)",
                 m_(profil={"commune": {"valeur": "Paris", "maj_le": "2026-11-13"}}, reprise=reprise_(TOUR_N, lyon)),
                 {"depart": "reprise", "profil_depart": {"commune": "Lyon"}, "sources": {"commune": "reprise"}}),
        depart_v("M-P2", "classe du compte (Licence 1, 03/09/2026) plus récente que `niveau_actuel` (terminale, 10/06)",
                 m_(compte={"classe": "Licence 1", "voie": "Sciences et techno", "classe_le": "2026-09-03"},
                    profil={"niveau_actuel": {"valeur": "terminale", "maj_le": "2026-06-10"}}),
                 {"depart": "memoire", "profil_depart": {"niveau_actuel": "bac+1", "statut": "etudiant"},
                  "sources": {"niveau_actuel": "memoire", "statut": "memoire"}}),
        depart_v("M-P3", "`niveau_actuel` du 10/06/2026, compte absent, le 14/11/2026 : vieilli, champ vide",
                 m_(profil={"niveau_actuel": {"valeur": "terminale", "maj_le": "2026-06-10"}}),
                 {"depart": "memoire", "profil_depart": {}, "sources": {}}),
        depart_v("M-P3b", "complément moteur (4.3) : reprise d'une conversation de juin rouverte en novembre, ni niveau, ni statut, "
                 "ni vœux ; la commune reste",
                 m_(reprise=reprise_(TOUR_N, {**lyon, "niveau_actuel": "terminale", "statut": "lyceen", "voeux": ["BUT info"]},
                                     le="2026-06-12T10:00:00Z")),
                 {"depart": "reprise", "profil_depart": {"commune": "Lyon"}, "sources": {"commune": "reprise"}}),
        depart_v("M-P3c", "complément moteur (4.3) : un vœu de juin vieilli, celui d'octobre gardé ; `projet` ne vieillit pas",
                 m_(profil={"voeux": [{"valeur": "PASS à Lyon", "maj_le": "2026-06-01"}, {"valeur": "BUT info", "maj_le": "2026-10-02"}],
                            "projet": {"valeur": "développeur", "maj_le": "2026-03-01"}}),
                 {"depart": "memoire", "profil_depart": {"voeux": ["BUT info"], "projet": "développeur"},
                  "sources": {"voeux": "memoire", "projet": "memoire"}}),
        depart_v("M-O2", "état perdu, reprise absente, profil vide (après un oubli), Terminale au compte",
                 m_(compte={"classe": "Terminale", "voie": "Technologique", "classe_le": "2026-09-03"}, profil={}),
                 {"depart": "memoire", "profil_depart": {"niveau_actuel": "terminale", "statut": "lyceen"},
                  "sources": {"niveau_actuel": "memoire", "statut": "memoire"}}),
        depart_v("M-C4", "état vivant (Lyon), `reprise.tour_id` = dernier tour servi, le site y a mis Bordeaux (oui donné dans B) : "
                 "règle 2, départ Bordeaux",
                 m_(reprise=reprise_(TOUR_N, {"commune": "Bordeaux", "code_insee": "33063"})),
                 {"depart": "reprise", "profil_depart": {"commune": "Bordeaux"}, "sources": {"commune": "reprise"}, "en_attente": []},
                 etat={"profil": lyon, "dernier_tour": TOUR_N, "propositions": [], "sources": {"commune": "memoire"}}),
        depart_v("M-C3", "état vivant, reprise d'un tour plus ancien (envoi de N perdu) portant la correction Paris : règle 3, "
                 "l'état l'emporte, `depart = etat`",
                 m_(reprise=reprise_(TOUR_N1, {"commune": "Paris", "code_insee": "75056"})),
                 {"depart": "etat", "profil_depart": {"commune": "Lyon"}, "sources": {"commune": "memoire"}},
                 etat={"profil": lyon, "dernier_tour": TOUR_N, "propositions": [], "sources": {"commune": "memoire"}}),
        depart_v("M-C3b", "M-C3, tour N+2 : la reprise de N+1 arrive, porte Paris : règle 2, départ Paris",
                 m_(reprise=reprise_(TOUR_N, {"commune": "Paris", "code_insee": "75056"})),
                 {"depart": "reprise", "profil_depart": {"commune": "Paris"}, "sources": {"commune": "reprise"}},
                 etat={"profil": lyon, "dernier_tour": TOUR_N, "propositions": [], "sources": {"commune": "memoire"}}),
        depart_v("M-PR21", "règle 3, `reponses = {tour N, [{1, non}]}` : la proposition n'est plus en attente, rien n'est écrit",
                 m_(reponses={"tour_id": TOUR_N, "items": [{"n": 1, "reponse": "non"}]}),
                 {"depart": "etat", "profil_depart": {"commune": "Lyon"}, "sources": {"commune": "memoire"}, "en_attente": []},
                 etat={"profil": lyon, "dernier_tour": TOUR_N, "propositions": [BORDEAUX], "sources": {"commune": "memoire"}}),
        depart_v("M-PR22", "règle 3, `reponses = {tour N, [{1, oui}]}` sur Bordeaux : départ Bordeaux, plus en attente",
                 m_(reponses={"tour_id": TOUR_N, "items": [{"n": 1, "reponse": "oui"}]}),
                 {"depart": "etat", "profil_depart": {"commune": "Bordeaux"}, "sources": {"commune": "memoire"}, "en_attente": []},
                 etat={"profil": lyon, "dernier_tour": TOUR_N, "propositions": [BORDEAUX], "sources": {"commune": "memoire"}}),
        depart_v("M-PR17", "état vivant, reprise d'un tour plus ancien : la proposition de N vient de l'état, en attente",
                 m_(reprise=reprise_(TOUR_N1, lyon)),
                 {"depart": "etat", "profil_depart": {"commune": "Lyon"}, "sources": {"commune": "memoire"}, "en_attente": [BORDEAUX]},
                 etat={"profil": lyon, "dernier_tour": TOUR_N, "propositions": [BORDEAUX], "sources": {"commune": "memoire"}}),
        depart_v("M-PR13", "état vivant, Oui au bouton appliqué par le site à la reprise du dernier tour (Bordeaux, proposition "
                 "retirée) : règle 2, départ Bordeaux, rien en attente",
                 m_(reprise=reprise_(TOUR_N, {"commune": "Bordeaux", "code_insee": "33063"}),
                    reponses={"tour_id": TOUR_N, "items": [{"n": 1, "reponse": "oui"}]}),
                 {"depart": "reprise", "profil_depart": {"commune": "Bordeaux"}, "sources": {"commune": "reprise"}, "en_attente": []},
                 etat={"profil": lyon, "dernier_tour": TOUR_N, "propositions": [BORDEAUX], "sources": {"commune": "memoire"}}),
        depart_v("M-R2", "mémoire éteinte, `reprise` seule (état perdu) : départ = reprise, rien du compte",
                 {"v": 1, "allumee": False, "reprise": reprise_(TOUR_N, lyon)},
                 {"depart": "reprise", "profil_depart": {"commune": "Lyon"}, "sources": {"commune": "reprise"}}),
    ]


COMMUNES = {"lyon": "69123", "bordeaux": "33063", "paris": "75056", "toulouse": "31555"}   # résolveur des vecteurs


def ch(champ, type_, valeur, avant=None, avant_de=None, confirme=None, lies=None) -> dict:
    c = {"champ": champ, "type": type_, "valeur": valeur}
    if lies:
        c["lies"] = lies
    return {**c, "avant": avant, "avant_de": avant_de, "confirme": confirme}


def pr(n, champ, type_, valeur, lies=None) -> dict:
    p = {"n": n, "champ": champ, "type": type_, "valeur": valeur}
    return {**p, "lies": lies} if lies else p


def tour(message, appels, attendu, avis_precedent="sur", reponses=None) -> dict:
    t = {"message": message, "appels": appels, "avis_precedent": avis_precedent, "attendu": attendu}
    if reponses:
        t["reponses"] = reponses
    return t


def att(changements=(), propositions=(), profil=None, journal=(), textes=()) -> dict:
    a = {"changements": list(changements), "propositions": list(propositions), "journal": list(journal)}
    if profil is not None:
        a["profil"] = profil
    if textes:
        a["textes"] = list(textes)
    return a


def propositions() -> list[dict]:
    """8.7 (et M-J1, M-J2, M-J4, M-J5) : joués hors ligne, la doublure du modèle fixe les appels d'outil. `depart` : le
    profil et ses sources au premier tour (règle 3 ensuite : l'état porte la conversation). `avis_precedent` : l'avis du
    tour d'avant (`sur`, `non_sur`) ; `journal` : événements du moteur, sans contenu (5.5.3)."""
    lyon = {"commune": "Lyon", "code_insee": "69123"}
    bdx = {"code_insee": "33063"}
    pas_enregistre = "Pas enregistré : il faut l'accord de l'élève. Ce que tu savais : Lyon. Ce qu'il dit : Bordeaux."
    pr1 = tour("j'ai déménagé à Bordeaux, quelles écoles d'ingé ?", [{"commune": "Bordeaux"}],
               att(propositions=[pr(1, "commune", "modif", "Bordeaux", bdx)], profil={"commune": "Lyon"},
                   journal=["proposition_faite"], textes=[pas_enregistre]))
    pr8 = tour("mon frère est en terminale, quelles prépas pour lui ?", [{"niveau_actuel": "terminale"}],
               att(propositions=[pr(1, "niveau_actuel", "modif", "terminale")], profil={"niveau_actuel": "bac+4"},
                   journal=["proposition_faite"]))
    v = lambda id_, cas, depart, tours, sources=None: {"id": id_, "cas": cas, "communes": COMMUNES, "lot": "M2",
                                                       "depart": {"profil": depart, "sources": sources or {k: "memoire" for k in depart}},
                                                       "tours": tours}
    return [
        v("M-PR1", "case remplie, autre valeur : proposition, rien d'écrit", lyon, [pr1]),
        v("M-J1", "« j'ai déménagé à Bordeaux », Lyon au départ (= M-PR1, forme de 8.3)", lyon, [pr1]),
        v("M-PR2", "même valeur (casse) : rien", lyon,
          [tour("je suis à lyon", [{"commune": "lyon"}], att(profil={"commune": "Lyon"}))]),
        v("M-J4", "l'appel redonne la valeur connue : rien", {"interets": ["maths"]},
          [tour("j'aime les maths", [{"interets": ["Maths"]}], att(profil={"interets": ["maths"]}))]),
        v("M-PR3", "case vide : écrite directement", {},
          [tour("je veux être développeur", [{"projet": "développeur"}],
                att(changements=[ch("projet", "ajout", "développeur")], profil={"projet": "développeur"}))]),
        v("M-PR3b", "plusieurs appels sur la même case vide dans le tour : le dernier compte, une seule entrée", {},
          [tour("développeur, enfin plutôt data scientist", [{"projet": "développeur"}, {"projet": "data scientist"}],
                att(changements=[ch("projet", "ajout", "data scientist")], profil={"projet": "data scientist"}))]),
        v("M-PR4", "`oublier` d'un élément, d'un champ entier, et d'une case vide",
          {"interets": ["maths", "médecine"], **lyon},
          [tour("plus médecine, et oublie ma ville", [{"oublier": ["interets:médecine", "commune", "projet"]}],
                att(propositions=[pr(1, "interets", "retrait", "médecine"), pr(2, "commune", "retrait", None)],
                    profil={"interets": ["maths", "médecine"], "commune": "Lyon"}, journal=["proposition_faite", "proposition_faite"]))]),
        v("M-J2", "« finalement plus médecine » : proposition de retrait", {"interets": ["maths", "médecine"]},
          [tour("finalement plus médecine", [{"oublier": ["interets:médecine"]}],
                att(propositions=[pr(1, "interets", "retrait", "médecine")], profil={"interets": ["maths", "médecine"]},
                    journal=["proposition_faite"]))]),
        v("M-PR5", "oui écrit après une proposition : écrit, `confirme: ecrit`", lyon,
          [pr1, tour("oui", [{"commune": "Bordeaux"}],
                     att(changements=[ch("commune", "modif", "Bordeaux", "Lyon", "memoire", "ecrit", bdx)],
                         profil={"commune": "Bordeaux"}, journal=["proposition_confirmee"]))]),
        v("M-J5", "confirmation sur une valeur tenue de la reprise : `avant_de = reprise`", lyon,
          [pr1, tour("oui", [{"commune": "Bordeaux"}],
                     att(changements=[ch("commune", "modif", "Bordeaux", "Lyon", "reprise", "ecrit", bdx)],
                         profil={"commune": "Bordeaux"}, journal=["proposition_confirmee"]))],
          sources={"commune": "reprise", "code_insee": "reprise"}),
        v("M-PR6", "oui écrit sans proposition préalable : proposition ordinaire", lyon,
          [tour("bonjour", [], att(profil={"commune": "Lyon"})),
           tour("oui", [{"commune": "Bordeaux"}],
                att(propositions=[pr(1, "commune", "modif", "Bordeaux", bdx)], profil={"commune": "Lyon"}, journal=["proposition_faite"]))]),
        v("M-PR7", "proposition non confirmée au tour suivant : abandonnée ; redemandée ensuite : déjà demandé", lyon,
          [pr1, tour("et à Toulouse ?", [], att(profil={"commune": "Lyon"})),
           tour("oui", [{"commune": "Bordeaux"}],
                att(profil={"commune": "Lyon"}, journal=["confirmation_refusee:deja_demande"], textes=["déjà demandé"]))]),
        v("M-PR8", "« pour mon frère » : proposition, réponse servie, rien d'écrit", {"niveau_actuel": "bac+4"}, [pr8]),
        v("M-PR9", "« oui, c'est pour mon frère » : refusé, motif `autrui`", {"niveau_actuel": "bac+4"},
          [pr8, tour("oui, c'est pour mon frère", [{"niveau_actuel": "terminale"}],
                     att(profil={"niveau_actuel": "bac+4"}, journal=["confirmation_refusee:autrui"]))]),
        v("M-PR10", "message qui commence par « non » : refusé, motif `sans_oui`", lyon,
          [pr1, tour("non, je suis toujours à Lyon, ok ?", [{"commune": "Bordeaux"}],
                     att(profil={"commune": "Lyon"}, journal=["confirmation_refusee:sans_oui"]))]),
        v("M-PR12", "avis du tour de la proposition non sûr : refusé, motif `avis_non_sur`", lyon,
          [pr1, tour("oui", [{"commune": "Bordeaux"}], att(profil={"commune": "Lyon"}, journal=["confirmation_refusee:avis_non_sur"]),
                     avis_precedent="non_sur")]),
        v("M-PR14", "Non au bouton (`reponses`), puis « oui » écrit et même appel : rien, `deja_demande`", lyon,
          [pr1, tour("oui", [{"commune": "Bordeaux"}], att(profil={"commune": "Lyon"}, journal=["confirmation_refusee:deja_demande"]),
                     reponses={"tour": "N", "items": [{"n": 1, "reponse": "non"}]})]),
        v("M-PR19", "4 appels contradictoires : 3 propositions, la 4e refusée ; puis la même sans oui : déjà demandé",
          {**lyon, "niveau_actuel": "bac+4", "projet": "médecin", "budget": "serre"},
          [tour("je déménage à Bordeaux, je suis en terminale, je veux être avocat, budget moyen",
                [{"commune": "Bordeaux"}, {"niveau_actuel": "terminale"}, {"projet": "avocat"}, {"budget": "moyen"}],
                att(propositions=[pr(1, "commune", "modif", "Bordeaux", bdx), pr(2, "niveau_actuel", "modif", "terminale"),
                                  pr(3, "projet", "modif", "avocat")],
                    profil={"commune": "Lyon", "budget": "serre"}, journal=["proposition_faite"] * 3,
                    textes=["trop de changements à la fois"])),
           # Écart remonté à Jarvis (14/11) : le texte de M-PR19 dit `deja_demande` ; la proposition du tour 1 est encore en
           # attente, et 5.5.3 (conditions, puis appel neuf) donne le motif `sans_oui` et le texte « déjà demandé », comme M-PR10.
           tour("et les écoles ?", [{"commune": "Bordeaux"}],
                att(profil={"commune": "Lyon"}, journal=["confirmation_refusee:sans_oui"], textes=["déjà demandé"]))]),
        v("M-PR20", "une liste donnée à l'outil ajoute, elle ne retire plus", {"interets": ["maths", "médecine"]},
          [tour("j'aime les maths et les jeux vidéo", [{"interets": ["maths", "jeux vidéo"]}],
                att(changements=[ch("interets", "ajout", "jeux vidéo")], profil={"interets": ["maths", "médecine", "jeux vidéo"]}))]),
        v("M-PR20b", "complément moteur (4) : ajout au-delà de la borne d'une liste refusé au modèle",
          {"specialites": ["mathematiques", "nsi", "physique_chimie", "ses"]},
          [tour("j'ai aussi SVT", [{"specialites": ["svt"]}],
                att(profil={"specialites": ["mathematiques", "nsi", "physique_chimie", "ses"]}, textes=["au plus 4"]))]),
    ]


def ma_liste() -> list[dict]:
    """Outil `ma_liste` (CONTRAT 5.5.5, PLAN-MOTEUR 4 bis) : identifiants rendus dans la conversation seulement, 3 mouvements
    par tour, liste pleine refusée à l'ajout. M-L5 (outil absent mémoire éteinte) se joue sur le catalogue (lot M2f)."""
    rendus = ["psup:8343", "psup:10001", "univ:d00d02afede", "mm:0900816N1CXR", "psup_app:10010"]
    v = lambda id_, cas, appels, attendu, liste=(), pleine=False: {
        "id": id_, "cas": cas, "lot": "M2", "entree": {"liste": list(liste), "liste_pleine": pleine, "ids_rendus": rendus,
                                                     "appels": appels}, "attendu": attendu}
    return [
        v("M-L1", "4 ajouts dans un tour : 3 gardés, le 4e refusé", [{"action": "ajouter", "ids": rendus[:3]},
                                                                     {"action": "ajouter", "ids": [rendus[3]]}],
          {"ajouts": rendus[:3], "retraits": [], "textes": ["3 mouvements"]}),
        v("M-J3", "ajout d'un identifiant jamais rendu dans la conversation : refusé", [{"action": "ajouter", "ids": ["psup:7777"]}],
          {"ajouts": [], "retraits": [], "textes": ["jamais rendu"]}),
        v("M-L2", "= M-J3", [{"action": "ajouter", "ids": ["psup:7777"]}], {"ajouts": [], "retraits": [], "textes": ["jamais rendu"]}),
        v("M-L6", "liste pleine : ajouter refusé ; retirer accepté", [{"action": "ajouter", "ids": [rendus[0]]},
                                                                      {"action": "retirer", "ids": ["psup:10001"]}],
          {"ajouts": [], "retraits": ["psup:10001"], "textes": ["Ma liste est pleine : l'élève doit d'abord en retirer une"]},
          liste=["psup:10001", "psup:20002"], pleine=True),
        v("M-L7", "retrait demandé par l'élève : dans `liste_retraits`", [{"action": "retirer", "ids": ["psup:20002"]}],
          {"ajouts": [], "retraits": ["psup:20002"]}, liste=["psup:10001", "psup:20002"]),
        v("M-L7b", "complément moteur (4 bis) : retrait d'un identifiant absent de la liste reçue et jamais ajouté : refusé",
          [{"action": "retirer", "ids": ["psup:9999"]}], {"ajouts": [], "retraits": [], "textes": ["pas dans Ma liste"]},
          liste=["psup:10001"]),
        v("M-L7c", "complément moteur : un identifiant déjà dans Ma liste n'est pas rajouté", [{"action": "ajouter", "ids": ["psup:8343"]}],
          {"ajouts": [], "retraits": [], "textes": ["déjà dans Ma liste"]}, liste=["psup:8343"]),
    ]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--listes", help="chemin de listes.ts (défaut : origin/main du dépôt du site)")
    ap.add_argument("--base", default=str(RACINE / "data/processed/base_etape_c.sqlite"))
    a = ap.parse_args()
    sha_listes, listes = lire_listes_ts(a.listes)
    sha_base, ids, absent = ids_de_la_base(Path(a.base))
    classes, voies = correspondance(listes)
    sortie = {
        "_": "Généré par gen_vecteurs_memoire.py. Ne pas éditer à la main.",
        "contrat": "v1.4",
        "sources": {"profil_py": sha((RACINE / "src/v2/profil.py").read_bytes()), "listes_ts": sha_listes, "base": sha_base},
        "bornes": {"memoire": BORNE, "resumes": 5, "resume_texte": 240, "liste": 30, "echeances": 3, "echeance_libelle": 160,
                   "echeance_source": 120, "reponses": 3, "propositions": 3, "formations_citees_reprise": 27,
                   "id_fiche": r"^(psup|psup_app|mm|univ):[A-Za-z0-9]{1,20}$", "tour_id": r"^[A-Za-z0-9_-]{8,64}$",
                   "echeance_id": r"^[a-z0-9-]{1,60}$"},
        "motifs": ["absente", "forme", "trop_long", "trop_longs", "sans_compte", "memoire_coupee"],
        "forme": forme(ids, absent),
        "correspondance": {"classes": classes, "voies": voies},
        "libelles": libelles(),
        "depart": depart(),
        "propositions": propositions(),
        "ma_liste": ma_liste(),
        "a_venir": {"M2": ["M-J1", "M-J2", "M-J3", "M-J4", "M-J5", "M-L1", "M-L2", "M-L5", "M-L6", "M-L7",
                           "M-S2", "M-S4", "M-S5", "M-PR1 à M-PR22", "M-C4"],
                    "M3": ["M-F11", "M-S1", "M-S6", "M-E2 (moteur)", "M-R1", "M-R2", "M-C3"]},
    }
    chemin = Path(__file__).with_name("CONTRAT-memoire-vecteurs.json")
    chemin.write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(chemin, sha(chemin.read_bytes()), len(sortie["forme"]), "vecteurs de forme ;",
          "M-F2", sortie["forme"][4]["taille"], "; M-F10", [v for v in sortie["forme"] if v["id"] == "M-F10"][0]["taille"])


if __name__ == "__main__":
    main()
