"""La mémoire de l'élève reçue du site (CONTRAT-memoire v1.4, sections 3 et 4 ; lot M0).

Le site compose `memoire` depuis sa base et l'ajoute au corps de `POST /v2/answer/stream`. Ce module la lit **bloc par
bloc** : un bloc hors borne ou mal formé est écarté seul et nommé dans `blocs_ecartes` (3.3 : « le moteur ne tronque
jamais en silence »), les autres sont lus. Une mémoire invalide ne bloque jamais un tour.

Ce que ce lot ne fait pas encore : profil de départ, vieillissement, santé, outils (lot M2) ; envoi et `done.memoire`
(lot M3). Rien ici n'est branché sur le cerveau : `ORIENTIA_MEMOIRE` absent ou `off`, `lire` rend None et le tour est
celui d'aujourd'hui.
"""
from __future__ import annotations

import json
import logging
import os
import re
from dataclasses import dataclass, field
from datetime import date
from typing import Any

from pydantic import Field, ValidationError, field_validator

from src.v2.profil import Profil

logger = logging.getLogger(__name__)

V = 1
BORNE = 6000                   # CONTRAT 3.3, supposée (section 10)
ETATS = ("off", "on")
MOTIFS = ("absente", "forme", "trop_long", "trop_longs", "sans_compte", "memoire_coupee")
DROITS = ("gratuit", "premium", "temoin")   # 3.2 ; `sans_compte` n'a aucune mémoire
BLOCS = ("allumee", "compte", "profil", "liste", "liste_pleine", "resumes", "echeances", "reprise", "reponses")
BLOCS_DU_COMPTE = ("compte", "profil", "liste", "liste_pleine", "resumes", "echeances")   # lus mémoire allumée seulement

MAX_RESUMES, MAX_RESUME = 5, 240
MAX_LISTE = 30
MAX_ECHEANCES, MAX_LIBELLE, MAX_SOURCE = 3, 160, 120
MAX_REPONSES = MAX_PROPOSITIONS = 3
MAX_CITEES_REPRISE = 27        # part jamais coupée sous 6 000 caractères : mesures/memoire_incoupable_v13.txt (5 982)
MAX_VALEUR_PROPOSITION = 120   # même borne que la mesure de la part jamais coupée (valeur de 120 caractères)

ID_FICHE = re.compile(r"^(psup|psup_app|mm|univ):[A-Za-z0-9]{1,20}$")   # 3.3, mesuré sur la base v2t (0 hors motif)
TOUR_ID = re.compile(r"^[A-Za-z0-9_-]{8,64}$")                           # motif du contrat des comptes
ECHEANCE_ID = re.compile(r"^[a-z0-9-]{1,60}$")
JOUR = re.compile(r"^\d{4}-\d{2}-\d{2}$")
INSTANT = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")            # `le`, donné par le moteur lui-même (5.2)
CODE_INSEE = re.compile(r"^[0-9][0-9AB][0-9]{3}$")

# Listes fermées du site (`src/lib/comptes/listes.ts`, origin/main 3e24542). Le test les compare aux vecteurs, que le
# générateur relève dans listes.ts même : une valeur ajoutée d'un côté seulement rougit.
CLASSES_COMPTE = ("Seconde", "Première", "Terminale", "BTS", "BUT", "Prépa", "Licence 1", "Licence 2", "Licence 3",
                  "Master 1", "Master 2", "Autre")
VOIES_COMPTE = ("Générale et technologique", "Professionnelle", "Générale", "Technologique", "Sciences et techno", "Santé",
                "Droit", "Économie, gestion", "Lettres, langues", "Sciences humaines", "Arts", "Autre")

# 8.6 : libellés français des codes des listes fermées, pour les boutons de proposition et Mon compte. **Brouillon du
# lot M0, à faire valider** (texte vu par l'élève) : ni tu ni vous, des groupes nominaux.
LIBELLES: dict[str, dict] = {
    "statut": {"lyceen": "lycéen", "etudiant": "étudiant", "parent": "parent", "reorientation": "en réorientation"},
    "niveau_actuel": {"seconde": "seconde", "premiere": "première", "terminale": "terminale", "bac_obtenu": "bac obtenu",
                      "bac+1": "1re année après le bac", "bac+2": "2e année après le bac", "bac+3": "3e année après le bac",
                      "bac+4": "4e année après le bac", "bac+5": "5e année après le bac"},
    "voie_bac": {"generale": "bac général", "sti2d": "bac STI2D", "st2s": "bac ST2S", "stmg": "bac STMG", "stl": "bac STL",
                 "std2a": "bac STD2A", "stav": "bac STAV", "sthr": "bac STHR", "s2tmd": "bac S2TMD",
                 "professionnelle": "bac professionnel"},
    "specialites": {"mathematiques": "mathématiques", "physique_chimie": "physique-chimie", "svt": "SVT", "nsi": "NSI",
                    "ses": "SES", "hggsp": "HGGSP", "hlp": "HLP", "llcer": "LLCER", "llca": "LLCA",
                    "sciences_ingenieur": "sciences de l'ingénieur", "biologie_ecologie": "biologie-écologie", "arts": "arts",
                    "eppcs": "EPPCS", "maths_complementaires": "maths complémentaires", "maths_expertes": "maths expertes"},
    "budget": {"serre": "budget serré", "moyen": "budget moyen", "indifferent": "budget sans contrainte"},
    "alternance": {"souhaitee": "alternance souhaitée", "indifferente": "alternance indifférente", "exclue": "alternance exclue"},
    "pret_a_partir": {True: "prêt à partir loin", False: "rester près de chez soi"},
}


def _sabotage() -> str | None:
    """Leviers de falsification (règle 9), jamais en prod. Ceux des lots suivants s'ajoutent ici."""
    s = os.environ.get("ORIENTIA_SABOTAGE_MEMOIRE") or None
    return s if s in ("sans_compte_lu", "borne_ignoree") else None


def etat_memoire() -> dict:
    """`ORIENTIA_MEMOIRE` : absente, `off`, pour qu'une fusion seule ne change rien au service. Valeur inconnue : `off` et
    une anomalie. `on` n'agit que si `ORIENTIA_RELECTURE` vaut `comptage` ou `copie` (CONTRAT 3.2 : sans avis v2, il ne
    resterait qu'une barrière santé) ; sinon la mémoire est coupée et l'anomalie le dit."""
    brut = (os.environ.get("ORIENTIA_MEMOIRE") or "").strip()
    if not brut or brut == "off":
        return {"etat": "off", "effectif": False, "anomalie": None}
    if brut not in ETATS:
        return {"etat": "off", "effectif": False, "anomalie": f"ORIENTIA_MEMOIRE={brut!r} inconnue ; connues : {', '.join(ETATS)}"}
    from src.relecture.classement import etat_relecture
    relecture = etat_relecture()["etat"]
    if relecture not in ("comptage", "copie"):
        return {"etat": "on", "effectif": False,
                "anomalie": f"ORIENTIA_MEMOIRE=on sans comptage (ORIENTIA_RELECTURE vaut {relecture}) : mémoire coupée"}
    return {"etat": "on", "effectif": True, "anomalie": None}


def taille(d: Any) -> int:
    """La taille du contrat (3.3) : JSON compact, accents non échappés, en caractères (mesures/memoire_incoupable_v13.py)."""
    return len(json.dumps(d, ensure_ascii=False, separators=(",", ":")))


class ProfilReprise(Profil):
    """Le profil plat d'une reprise (CONTRAT 5.2) : celui de la conversation (`projet` et `voeux` compris depuis le lot
    M2), `formations_citees` bornées à 27 et identifiants au motif."""

    formations_citees: list[str] = Field(default_factory=list, max_length=MAX_CITEES_REPRISE)

    @field_validator("zone_visee")
    @classmethod
    def _zones(cls, v):
        for z in v or []:
            if not _zone_valide(z):
                raise ValueError("lieu mal formé")
        return v

    @field_validator("formations_citees")
    @classmethod
    def _ids(cls, v):
        if any(not isinstance(i, str) or not ID_FICHE.fullmatch(i) for i in v):
            raise ValueError("identifiant de fiche hors motif")
        return v


def _zone_valide(z: Any) -> bool:
    """Formes rendues par l'outil (`profil.py`, commentaire de `Profil.zone_visee`)."""
    if not isinstance(z, dict):
        return False
    if set(z) == {"region"}:
        return isinstance(z["region"], str) and 0 < len(z["region"]) <= 80
    if set(z) == {"departement"}:
        return isinstance(z["departement"], str) and bool(re.fullmatch(r"[0-9][0-9AB][0-9]?", z["departement"]))
    if set(z) == {"commune", "code_insee"}:
        return (isinstance(z["commune"], str) and 0 < len(z["commune"]) <= 80 and isinstance(z["code_insee"], str)
                and bool(CODE_INSEE.fullmatch(z["code_insee"])))
    return False


CHAMPS_MEMOIRE = tuple(c for c in ProfilReprise.model_fields if c not in ("formations_citees", "code_insee"))
CHAMPS_LISTE = tuple(c for c in CHAMPS_MEMOIRE
                     if "list" in str(ProfilReprise.model_fields[c].annotation))


class _Ecart(Exception):
    def __init__(self, motif: str):
        super().__init__(motif)
        self.motif = motif


@dataclass
class Lecture:
    lue: bool = False
    allumee: bool = False
    blocs_ecartes: list[dict] = field(default_factory=list)
    blocs_lus: list[str] = field(default_factory=list)
    envoi_permis: bool = False
    compte: dict | None = None
    profil: dict = field(default_factory=dict)
    liste: list[str] = field(default_factory=list)
    liste_pleine: bool = False
    resumes: list[dict] = field(default_factory=list)
    echeances: list[dict] = field(default_factory=list)
    reprise: dict | None = None
    reponses: dict | None = None

    def ecarter(self, bloc: str, motif: str) -> None:
        self.blocs_ecartes.append({"bloc": bloc, "motif": motif})


def _jour(x: Any) -> bool:
    if not isinstance(x, str) or not JOUR.fullmatch(x):
        return False
    try:
        date.fromisoformat(x)
    except ValueError:
        return False
    return True


def _champ_valide(champ: str, valeur: Any) -> bool:
    try:
        ProfilReprise.model_validate({champ: valeur})
    except ValidationError:
        return False
    return True


def _lire_compte(b: Any) -> dict:
    if (not isinstance(b, dict) or not set(b) <= {"classe", "voie", "classe_le"} or b.get("classe") not in CLASSES_COMPTE
            or not _jour(b.get("classe_le")) or ("voie" in b and b["voie"] not in VOIES_COMPTE)):
        raise _Ecart("forme")
    return dict(b)


def _lire_profil(b: Any, lecture: Lecture) -> dict:
    if not isinstance(b, dict):
        raise _Ecart("forme")
    lu = {}
    for champ, brut in b.items():
        if champ not in CHAMPS_MEMOIRE:
            lecture.ecarter(f"profil.{champ}", "forme")     # M-F5 : ignoré, mais nommé
            continue
        if champ in CHAMPS_LISTE:
            ok = isinstance(brut, list) and all(isinstance(e, dict) and set(e) == {"valeur", "maj_le"} and _jour(e["maj_le"])
                                                for e in brut)
            ok = ok and _champ_valide(champ, [e["valeur"] for e in brut])
        else:
            ok = isinstance(brut, dict) and set(brut) == {"valeur", "maj_le"} and _jour(brut["maj_le"]) and brut["valeur"] is not None
            ok = ok and _champ_valide(champ, brut["valeur"])
        if not ok:
            lecture.ecarter(f"profil.{champ}", "forme")     # M-F6 : champ écarté, le reste lu
            continue
        lu[champ] = brut
    return lu


def _lire_liste(b: Any, lecture: Lecture) -> list[str]:
    if not isinstance(b, list):
        raise _Ecart("forme")
    if len(b) > MAX_LISTE:
        raise _Ecart("trop_long")
    bons = [i for i in b if isinstance(i, str) and ID_FICHE.fullmatch(i)]
    if len(bons) != len(b):
        lecture.ecarter("liste", "forme")                  # M-F13 : l'identifiant hors motif seul est refusé
    return bons


def _lire_resumes(b: Any) -> list[dict]:
    if not isinstance(b, list):
        raise _Ecart("forme")
    if len(b) > MAX_RESUMES:
        raise _Ecart("trop_longs")
    for r in b:
        if not isinstance(r, dict) or set(r) != {"date", "texte"} or not _jour(r["date"]) or not isinstance(r["texte"], str):
            raise _Ecart("forme")
        if len(r["texte"]) > MAX_RESUME:
            raise _Ecart("trop_longs")
    return list(b)


def _lire_echeances(b: Any) -> list[dict]:
    if not isinstance(b, list):
        raise _Ecart("forme")
    if len(b) > MAX_ECHEANCES:
        raise _Ecart("trop_longs")
    for e in b:
        if (not isinstance(e, dict) or set(e) != {"id", "date", "libelle", "source"} or not isinstance(e["id"], str)
                or not ECHEANCE_ID.fullmatch(e["id"]) or not _jour(e["date"])
                or not isinstance(e["libelle"], str) or not isinstance(e["source"], str)):
            raise _Ecart("forme")
        if len(e["libelle"]) > MAX_LIBELLE or len(e["source"]) > MAX_SOURCE:
            raise _Ecart("trop_longs")
    return list(b)


def _lire_reponses(b: Any) -> dict:
    if not isinstance(b, dict) or set(b) != {"tour_id", "items"} or not isinstance(b["tour_id"], str) \
            or not TOUR_ID.fullmatch(b["tour_id"]) or not isinstance(b["items"], list):
        raise _Ecart("forme")
    if len(b["items"]) > MAX_REPONSES:
        raise _Ecart("trop_longs")
    for r in b["items"]:
        if not isinstance(r, dict) or set(r) != {"n", "reponse"} or type(r["n"]) is not int or not 1 <= r["n"] <= 3 \
                or r["reponse"] not in ("oui", "non"):
            raise _Ecart("forme")
    return dict(b)


def _proposition_valide(p: Any) -> bool:
    if not isinstance(p, dict) or not {"n", "champ", "type", "valeur"} <= set(p) <= {"n", "champ", "type", "valeur", "lies"}:
        return False
    if type(p["n"]) is not int or not 1 <= p["n"] <= MAX_PROPOSITIONS or p["champ"] not in CHAMPS_MEMOIRE \
            or p["type"] not in ("modif", "retrait"):
        return False
    v = p["valeur"]
    if not (v is None or isinstance(v, (bool, int, float)) or (isinstance(v, str) and len(v) <= MAX_VALEUR_PROPOSITION)
            or (isinstance(v, dict) and _zone_valide(v))):
        return False
    if "lies" in p:
        lies = p["lies"]
        if not isinstance(lies, dict) or set(lies) != {"code_insee"} or not isinstance(lies["code_insee"], str) \
                or not CODE_INSEE.fullmatch(lies["code_insee"]):
            return False
    return True


def _lire_reprise(b: Any) -> dict:
    if not isinstance(b, dict) or not {"le", "tour_id", "profil"} <= set(b) <= {"le", "tour_id", "profil", "propositions"}:
        raise _Ecart("forme")
    if not isinstance(b["le"], str) or not INSTANT.fullmatch(b["le"]) or not isinstance(b["tour_id"], str) \
            or not TOUR_ID.fullmatch(b["tour_id"]):
        raise _Ecart("forme")
    if not isinstance(b["profil"], dict):
        raise _Ecart("forme")
    try:
        ProfilReprise.model_validate(b["profil"])
    except ValidationError as exc:
        raise _Ecart("forme") from exc
    props = b.get("propositions", [])
    if not isinstance(props, list) or len(props) > MAX_PROPOSITIONS or not all(_proposition_valide(p) for p in props) \
            or len({p["n"] for p in props}) != len(props):
        raise _Ecart("forme")
    return {"le": b["le"], "tour_id": b["tour_id"], "profil": dict(b["profil"]), "propositions": list(props)}


def _journal(lecture: Lecture, request_id: str | None) -> None:
    if lecture.blocs_ecartes:
        # Noms et motifs seulement, jamais une valeur : le journal ne porte aucune donnée d'élève.
        logger.warning(json.dumps({"memoire": "blocs_ecartes", "request_id": request_id, "blocs": lecture.blocs_ecartes},
                                  ensure_ascii=False))


def lire(brut: Any, *, classe: str | None, avec_billet: bool, request_id: str | None = None) -> Lecture | None:
    """Lit `memoire` (CONTRAT 3). None : interrupteur coupé, la mémoire ne change rien et `done` n'a pas de clé `memoire`
    (M-F0). Sinon une `Lecture`, dont `blocs_ecartes` nomme tout ce qui n'a pas été lu."""
    etat = etat_memoire()
    if etat["etat"] == "off":
        return None
    lecture = Lecture()
    if not etat["effectif"]:
        lecture.ecarter("memoire", "memoire_coupee")                  # M-F9
        return _fini(lecture, request_id)
    if brut is None:
        lecture.ecarter("memoire", "absente")                         # M-F1
        lecture.envoi_permis = avec_billet and classe in DROITS
        return _fini(lecture, request_id)
    if (not avec_billet or classe not in DROITS) and _sabotage() != "sans_compte_lu":
        lecture.ecarter("memoire", "sans_compte")                     # M-F7 : ignorée, tour servi, aucun envoi
        logger.info(json.dumps({"memoire": "memoire_sans_compte", "request_id": request_id, "classe": classe}))
        return _fini(lecture, request_id)
    lecture.envoi_permis = True
    if not isinstance(brut, dict) or brut.get("v") != V:
        lecture.ecarter("memoire", "forme")
        return _fini(lecture, request_id)
    if taille(brut) > BORNE and _sabotage() != "borne_ignoree":
        lecture.ecarter("memoire", "trop_long")                       # M-F3 : rien lu
        return _fini(lecture, request_id)

    # M-F14 : l'état de la mémoire se lit dans `allumee`, jamais dans les blocs présents. Absent ou non booléen : éteinte.
    if isinstance(brut.get("allumee"), bool):
        lecture.allumee = brut["allumee"]
        lecture.blocs_lus.append("allumee")
    else:
        lecture.ecarter("allumee", "forme")

    lecteurs = {"compte": lambda b: _lire_compte(b), "profil": lambda b: _lire_profil(b, lecture),
                "liste": lambda b: _lire_liste(b, lecture), "resumes": _lire_resumes, "echeances": _lire_echeances,
                "reprise": _lire_reprise, "reponses": _lire_reponses}
    for bloc in BLOCS[1:]:
        if bloc not in brut:
            continue
        if bloc in BLOCS_DU_COMPTE and not lecture.allumee:
            lecture.ecarter(bloc, "forme")                            # 3.1 : mémoire éteinte, `reprise` seule
            continue
        if bloc == "liste_pleine":
            if isinstance(brut[bloc], bool):
                lecture.liste_pleine = brut[bloc]
                lecture.blocs_lus.append(bloc)
            else:
                lecture.ecarter(bloc, "forme")
            continue
        try:
            valeur = lecteurs[bloc](brut[bloc])
        except _Ecart as e:
            lecture.ecarter(bloc, e.motif)
            continue
        setattr(lecture, bloc, valeur)
        lecture.blocs_lus.append(bloc)
    return _fini(lecture, request_id)


def _fini(lecture: Lecture, request_id: str | None) -> Lecture:
    lecture.lue = bool(lecture.blocs_lus)
    _journal(lecture, request_id)
    return lecture


def depuis_compte(compte: dict) -> dict:
    """CONTRAT 4.4 : une seule table, celle du cerveau (`src/v2/memoire.py`, couverte par `src_v2_sha`)."""
    from src.v2.memoire import depuis_compte as table
    return table(compte)


# ── Lot M3 : ce que le cerveau reçoit, ce que le moteur rend (CONTRAT 3, 5.2, 5.3, 7) ─────────────────────────────────
CHAMPS_SANTE = ("specialite_bac_pro", "moyenne_detail", "interets", "a_eviter", "projet", "voeux")   # 4 : « filtré santé »


def _sante(valeur) -> bool:
    from src.api.memoire_sante import touche_la_sante
    return isinstance(valeur, str) and touche_la_sante(valeur)


def _sabotage_m3() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_MEMOIRE") or None
    return s if s in ("sensible_retenu", "reprise_ignoree", "memoire_ignoree") else None


def pour_le_cerveau(lecture: Lecture | None) -> dict:
    """Les blocs lus, pour `src/v2/memoire.py`, avec la santé écartée champ par champ à l'entrée (Q6 A, M-S5) : défense
    en profondeur, une valeur reçue qui touche la santé n'entre jamais dans la consigne. Rien n'est nommé du contenu."""
    if lecture is None or _sabotage_m3() == "memoire_ignoree":
        return {}
    m: dict = {"allumee": lecture.allumee}
    for bloc in ("compte", "liste", "liste_pleine", "resumes", "echeances", "reponses"):
        if bloc in lecture.blocs_lus:
            m[bloc] = getattr(lecture, bloc)
    if "profil" in lecture.blocs_lus:
        profil = {}
        for champ, brut in lecture.profil.items():
            if champ in CHAMPS_SANTE and isinstance(brut, list):
                garde = [e for e in brut if not _sante(e["valeur"])]
                if garde:
                    profil[champ] = garde
            elif not (champ in CHAMPS_SANTE and _sante(brut["valeur"])):
                profil[champ] = brut
        m["profil"] = profil
    if "resumes" in m:
        m["resumes"] = [r for r in m["resumes"] if not _sante(r["texte"])]
    if "reprise" in lecture.blocs_lus and _sabotage_m3() != "reprise_ignoree":
        r = dict(lecture.reprise)
        r["profil"] = _profil_sans_sante(r["profil"])[0]
        r["propositions"] = [p for p in r["propositions"] if not (p["champ"] in CHAMPS_SANTE and _sante(p.get("valeur")))]
        m["reprise"] = r
    return m


def _profil_sans_sante(profil: dict) -> tuple[dict, list[str]]:
    """Le profil plat sans ce qui touche la santé ; rend aussi les champs touchés."""
    sortie, touches = {}, []
    for champ, v in profil.items():
        if champ in CHAMPS_SANTE and isinstance(v, list):
            garde = [x for x in v if not _sante(x)]
            if len(garde) != len(v):
                touches.append(champ)
            if garde:
                sortie[champ] = garde
        elif champ in CHAMPS_SANTE and _sante(v):
            touches.append(champ)
        else:
            sortie[champ] = v
    return sortie, touches


def _sortie(tour) -> tuple[list, list, list]:
    """Changements et propositions du tour sans ce qui touche la santé ; `ecartes` : les champs dont une valeur NOUVELLE
    de ce tour a été retirée (5.2), jamais leur contenu."""
    ecartes = []
    changements = []
    for c in tour.liste_changements():
        if c["champ"] in CHAMPS_SANTE and _sante(c.get("valeur")):
            ecartes.append(c["champ"])
        else:
            changements.append(c)
    propositions = []
    for p in tour.propositions:
        if p["champ"] in CHAMPS_SANTE and _sante(p.get("valeur")):
            ecartes.append(p["champ"])
        else:
            propositions.append(p)
    return changements, propositions, sorted(set(ecartes))


def controler_valeurs(tour, etat, appeler=None) -> float:
    """v1.6 : les valeurs texte nouvelles du tour (champs filtrés santé), passées au contrôle par le modèle ; une valeur
    refusée sort du tour (changements, propositions), de l'état du moteur (profil, propositions en attente : le « oui »
    écrit du tour suivant ne la confirme pas) et part en `ecartes`. Rend le coût."""
    from src.api.memoire_sante import controler
    lexique, cibles = [], []
    for genre, liste in (("c", tour.liste_changements()), ("p", list(tour.propositions))):
        for x in liste:
            if x["champ"] in CHAMPS_SANTE and isinstance(x.get("valeur"), str):
                # Le lexique reste le premier filtre : ce qu'il voit est refusé sans appel au modèle.
                (lexique if _sante(x["valeur"]) else cibles).append((genre, x))
    refus, cout = controler([x[1]["valeur"] for x in cibles], appeler)
    for (genre, x), refuse in [*((y, True) for y in lexique), *zip(cibles, refus)]:
        if not refuse:
            continue
        tour.ecartes_modele.append(x["champ"])
        if genre == "c":
            for cle in [k for k, v in tour.changements.items() if v is x]:
                del tour.changements[cle]
            _retirer_du_profil(etat, x["champ"], x["valeur"])
        else:
            tour.propositions[:] = [p for p in tour.propositions if p is not x]
            etat.propositions[:] = [p for p in etat.propositions if (p["n"], p["champ"]) != (x["n"], x["champ"])]
    return cout


def _retirer_du_profil(etat, champ: str, valeur: str) -> None:
    actuel = getattr(etat.profil, champ)
    if isinstance(actuel, list):
        reste = [v for v in actuel if v != valeur]
        etat.profil = etat.profil.model_copy(update={champ: reste or None})
    elif actuel == valeur:
        etat.profil = etat.profil.model_copy(update={champ: None})


def done_memoire(lecture: Lecture, tour, sensible: bool) -> dict:
    """5.3 : marques d'affichage seulement. Aucune valeur du profil, sauf celles des propositions (« X devient Y »)."""
    d = {"v": V, "lue": lecture.lue, "blocs_ecartes": list(lecture.blocs_ecartes), "a_change": False, "liste_ajouts": [],
         "liste_retraits": [], "propositions": []}
    if tour is None or (sensible and _sabotage_m3() != "sensible_retenu"):
        return d
    changements, propositions, _ = _sortie(tour)
    d["a_change"] = bool(changements)
    d["liste_ajouts"], d["liste_retraits"] = list(tour.liste_ajouts), list(tour.liste_retraits)
    d["propositions"] = [{**p, "avant": tour.avants.get(p["n"])} for p in propositions]
    return d


def corps_envoi(tour_id: str, le: str, tour, profil: dict) -> str:
    """5.2 : le corps de l'envoi signé. `profil` : celui de la conversation après le tour (plat). Formations citées coupées
    aux 27 plus récentes (3.3, M-F11) ; l'état les garde toutes."""
    changements, propositions, ecartes = _sortie(tour)
    ecartes = list(ecartes) + list(getattr(tour, "ecartes_modele", []))
    plat, touches = _profil_sans_sante({k: v for k, v in profil.items() if v not in (None, [], "")})
    if "formations_citees" in plat:
        plat["formations_citees"] = plat["formations_citees"][-MAX_CITEES_REPRISE:]
    corps = {"v": V, "tour_id": tour_id, "le": le, "depart": tour.depart.regle, "profil": plat, "changements": changements,
             "propositions": propositions, "ecartes": sorted(set(ecartes) | set(touches)),
             "liste": {"ajouts": list(tour.liste_ajouts), "retraits": list(tour.liste_retraits)}}
    return json.dumps(corps, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def doit_envoyer(lecture: Lecture | None, tour, statut_avis: int | None, sensible: bool, sante: bool) -> bool:
    """5.1 : avis rendu 200 ; tour non sensible ; `sante_ecartee` faux (un classement en panne compte comme santé) ; classe
    qui a droit à la mémoire ; une mémoire ou un changement existe."""
    if lecture is None or tour is None or not lecture.envoi_permis or statut_avis != 200 or sante:
        return False
    if sensible and _sabotage_m3() != "sensible_retenu":
        return False
    return lecture.lue or bool(tour.changements) or bool(tour.propositions) or bool(tour.liste_ajouts or tour.liste_retraits)


def envoyer(corps: str, attendre=None) -> int | None:
    """Sur le modèle de la copie (`src/relecture/copie.py`) : un essai, un second à 5 s sur erreur réseau ou 5xx, puis
    `memoire_perdue` au journal ; secret dédié `CLAIRIERE_MEMOIRE_SECRET`. Rend le statut final."""
    import time

    from src.relecture.copie import _poster, signature
    attendre = attendre or time.sleep
    site, secret = os.environ.get("CLAIRIERE_SITE_URL"), os.environ.get("CLAIRIERE_MEMOIRE_SECRET")
    if not site or not secret:
        logger.warning(json.dumps({"memoire": "memoire_perdue", "motif": "secret_absent"}))
        return None
    url = f"{site.rstrip('/')}/api/v1/moteur/memoire"
    statut = None
    for pause in (0.0, 5.0):
        attendre(pause)
        try:
            statut = _poster(url, corps, signature(corps, int(time.time()), secret))
        except Exception as exc:  # noqa: BLE001 (réseau : un second essai, puis l'oubli)
            logger.warning("memoire : essai en échec (%s)", type(exc).__name__)
            statut = None
            continue
        if statut < 500:
            break
    if statut != 204:
        logger.warning(json.dumps({"memoire": "memoire_perdue", "statut": statut}))
    return statut
