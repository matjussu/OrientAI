"""Mémoire de l'élève, côté cerveau (CONTRAT-memoire v1.4 ; version v2w) : le profil de départ d'un tour (4.1 à 4.4).

Reçoit la mémoire déjà lue et filtrée par `src/api/memoire.py` (blocs valides seulement, santé écartée à l'entrée) et
l'état de la conversation. Rend le profil de départ, la règle suivie (`memoire`, `reprise`, `etat`, rendue au site comme
`depart`), d'où vient chaque valeur, et les propositions encore en attente d'un oui.

Ce module ne dépend pas de `src/api` : le cerveau servi reste couvert par `src_v2_sha`.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import date

from src.v2.profil import Profil

# 4.3 : ce qui vieillit au 1er septembre de l'année scolaire en cours.
DATES = ("niveau_actuel", "statut", "voeux")
CHAMPS_DU_COMPTE = ("niveau_actuel", "statut", "voie_bac")

# 4.4, écrit d'après le texte du contrat. Les vecteurs M-P4 le comparent aux listes du site (test du lot M0).
_NIVEAU = {"Seconde": "seconde", "Première": "premiere", "Terminale": "terminale", "Licence 1": "bac+1", "Licence 2": "bac+2",
           "Licence 3": "bac+3", "Master 1": "bac+4", "Master 2": "bac+5"}
_STATUT = {**{c: "lyceen" for c in ("Seconde", "Première", "Terminale")},
           **{c: "etudiant" for c in ("BTS", "BUT", "Prépa", "Licence 1", "Licence 2", "Licence 3", "Master 1", "Master 2")}}
_VOIE = {"Générale": "generale", "Professionnelle": "professionnelle"}


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_MEMOIRE") or None
    return s if s in ("depart_toujours_reprise", "reponses_ignorees") else None


def debut_annee(jour: date) -> date:
    """Le 1er septembre de l'année scolaire de `jour` (mêmes repères que `prompt.note_date`)."""
    return date(jour.year if jour.month >= 9 else jour.year - 1, 9, 1)


def _jour(texte: str) -> date:
    return date.fromisoformat(texte[:10])


def depuis_compte(compte: dict) -> dict:
    """4.4 : ce que la classe et la voie disent du profil."""
    sortie = {}
    if n := _NIVEAU.get(compte.get("classe")):
        sortie["niveau_actuel"] = n
    if s := _STATUT.get(compte.get("classe")):
        sortie["statut"] = s
    if v := _VOIE.get(compte.get("voie")):
        sortie["voie_bac"] = v
    return sortie


def _depuis_memoire(memoire: dict, aujourd_hui: date) -> dict:
    """Règle 1 sans reprise : `profil` et `compte`, la valeur la plus récente champ par champ ; ce qui a vieilli est ignoré."""
    seuil = debut_annee(aujourd_hui)
    plat: dict = {}
    dates: dict = {}
    for champ, brut in (memoire.get("profil") or {}).items():
        if isinstance(brut, list):
            valeurs = [e["valeur"] for e in brut if not (champ in DATES and _jour(e["maj_le"]) < seuil)]
            if valeurs:
                plat[champ] = valeurs
        elif not (champ in DATES and _jour(brut["maj_le"]) < seuil):
            plat[champ], dates[champ] = brut["valeur"], _jour(brut["maj_le"])
    compte = memoire.get("compte")
    if compte:
        le = _jour(compte["classe_le"])
        for champ, valeur in depuis_compte(compte).items():
            if champ in DATES and le < seuil:
                continue
            if champ not in plat or le > dates[champ]:
                plat[champ] = valeur
    return plat


def _vieillir_reprise(profil: dict, le: str, aujourd_hui: date) -> dict:
    """4.3, pour la reprise : la date est `reprise.le`."""
    if _jour(le) >= debut_annee(aujourd_hui):
        return dict(profil)
    return {k: v for k, v in profil.items() if k not in DATES}


def appliquer(profil: Profil, proposition: dict) -> Profil:
    """Une proposition acceptée : `modif` pose la valeur (et `code_insee` pour une commune), `retrait` retire l'élément, ou le
    champ entier quand `valeur` est null."""
    d = profil.model_dump()
    champ, valeur = proposition["champ"], proposition.get("valeur")
    if proposition["type"] == "modif":
        if isinstance(d.get(champ), list) or champ in ("interets", "a_eviter", "voeux", "specialites", "zone_visee"):
            d[champ] = list(dict.fromkeys([*(d.get(champ) or []), valeur]))
        else:
            d[champ] = valeur
        if champ == "commune":
            d["code_insee"] = (proposition.get("lies") or {}).get("code_insee")
    elif valeur is None:
        d[champ] = None
        if champ == "commune":
            d["code_insee"] = None
    else:
        reste = [x for x in (d.get(champ) or []) if x != valeur]
        d[champ] = reste or None
    return Profil(**d)


@dataclass
class Depart:
    profil: Profil
    regle: str                                   # `memoire`, `reprise` ou `etat` (4.1 ; `depart` de l'envoi, 5.2)
    sources: dict = field(default_factory=dict)  # champ -> `memoire` | `reprise` (`avant_de`, 5.2)
    en_attente: list = field(default_factory=list)
    tour_propositions: str | None = None


def depart(memoire: dict, etat, aujourd_hui: date) -> Depart:
    """4.1, règles 1 à 4. `etat.dernier_tour` None : état perdu (premier tour, 2 h passées, redémarrage)."""
    reprise, reponses = memoire.get("reprise"), memoire.get("reponses")
    allumee = memoire.get("allumee") is True
    perdu = etat.dernier_tour is None
    sabote = _sabotage()
    if perdu and reprise:                                                  # règle 1 avec reprise
        plat = _vieillir_reprise(reprise["profil"], reprise["le"], aujourd_hui)
        d = Depart(Profil(**plat), "reprise", {k: "reprise" for k in plat}, list(reprise.get("propositions") or []),
                   reprise["tour_id"])
    elif perdu:                                                            # règle 1 sans reprise
        plat = _depuis_memoire(memoire, aujourd_hui) if allumee else {}
        d = Depart(Profil(**plat), "memoire", {k: "memoire" for k in plat})
    elif reprise and reprise["tour_id"] == etat.dernier_tour:              # règle 2
        plat = _vieillir_reprise(reprise["profil"], reprise["le"], aujourd_hui)
        plat["formations_citees"] = list(etat.profil.formations_citees)   # l'état les garde entières
        d = Depart(Profil(**plat), "reprise", {k: "reprise" for k in plat if k != "formations_citees"},
                   list(reprise.get("propositions") or []), reprise["tour_id"])
    else:                                                                  # règle 3
        d = Depart(etat.profil.model_copy(deep=True), "reprise" if sabote == "depart_toujours_reprise" else "etat",
                   dict(etat.sources), list(etat.propositions), etat.dernier_tour)
    # Règle 4 (D2) : les réponses aux boutons du dernier tour, quelle que soit la règle. Oui : la valeur entre au profil de
    # départ, sans changement dans l'envoi (le site l'a rangée). Non : rien. Dans les deux cas, plus en attente.
    if reponses and reponses["tour_id"] == d.tour_propositions and sabote != "reponses_ignorees":
        for r in reponses["items"]:
            p = next((p for p in d.en_attente if p["n"] == r["n"]), None)
            if p is None:
                continue
            d.en_attente.remove(p)
            if r["reponse"] == "oui":
                d.profil = appliquer(d.profil, p)
                d.sources.setdefault(p["champ"], "memoire")
    return d


# ── 5.5 La proposition : un fait retenu ne change qu'après un oui de l'élève ──────────────────────────────────────────
import json as _json
import unicodedata as _ud
from pathlib import Path as _Path

from src.v2 import confirmation as _confirmation

# Textes validés par Matteo (15372, 15378, 15389), recopiés par script depuis PLAN-MOTEUR (docs/memoire/textes_valides.py).
TEXTES = _json.loads((_Path(__file__).with_name("memoire_textes.json")).read_text(encoding="utf-8"))
MAX_PROPOSITIONS = 3            # CONTRAT 5.5.1 : borne de la reprise mesurée (3.3)
LISTES = {"interets": 10, "a_eviter": 10, "voeux": 10, "specialites": 4, "zone_visee": 10}
DEJA_DEMANDE = "déjà demandé ; l'élève peut le corriger lui-même dans Mon compte"
TROP = "trop de changements à la fois"


def _sabotage_prop() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_MEMOIRE") or None
    return s if s in ("proposition_ignoree", "confirmation_libre", "liste_remplace", "liste_libre", "liste_sans_garde") else None


def norme(v):
    """5.5.1 « même valeur » : textes sans casse, sans accents ni espaces en trop (supposé suffisant) ; le reste tel quel."""
    if isinstance(v, str):
        t = _ud.normalize("NFKD", v.replace("œ", "oe").replace("Œ", "OE")).encode("ascii", "ignore").decode("ascii")
        return " ".join(t.casefold().split())
    if isinstance(v, dict):
        return tuple(sorted((k, norme(x)) for k, x in v.items()))
    return v


@dataclass
class TourMemoire:
    """Ce que le cerveau sait de la mémoire pendant un tour : le départ, le message de l'élève, l'avis du tour d'avant."""
    depart: Depart
    message: str
    avis_precedent_sur: bool
    changements: dict = field(default_factory=dict)     # clé -> entrée (5.2), dans l'ordre des appels
    propositions: list = field(default_factory=list)    # forme de l'envoi (5.5.2), `avant` gardé à part
    avants: dict = field(default_factory=dict)          # n -> avant (pour `done.memoire.propositions`)
    journal: list = field(default_factory=list)         # événements sans contenu (5.5.3)
    liste: list = field(default_factory=list)           # Ma liste reçue (30 plus récents), mémoire allumée seulement
    liste_pleine: bool = False
    liste_ajouts: list = field(default_factory=list)
    liste_retraits: list = field(default_factory=list)
    liste_offerte: bool = False                         # `ma_liste` dans le catalogue du tour (5.5.5, D5)
    resumes: list = field(default_factory=list)         # résumés reçus, pour la 2e ligne du bloc de la consigne
    sensible: bool = False                              # tour de détresse (routeur) : rien ne s'écrit, rien ne se propose
    echeances: list = field(default_factory=list)       # M5 (R1) : échéances proches reçues, pas encore dites

    def liste_changements(self) -> list:
        return list(self.changements.values())


def _cle_prop(p: dict) -> tuple:
    return (p["champ"], p["type"], norme(p.get("valeur")), (p.get("lies") or {}).get("code_insee"))


def _en_attente(tour: TourMemoire, prop: dict) -> dict | None:
    if _sabotage_prop() == "confirmation_libre":
        return prop                                     # condition 1 coupée
    return next((p for p in tour.depart.en_attente if _cle_prop(p) == _cle_prop(prop)), None)


def _motif_refus(tour: TourMemoire, prop: dict) -> str | None:
    """Conditions 2 à 4 de 5.5.3 ; None : le oui écrit vaut. Les mots permis comprennent ceux de la valeur proposée."""
    if _sabotage_prop() == "confirmation_libre":
        return None
    motif = _confirmation.lire(tour.message, prop.get("valeur"))
    if motif:
        return motif
    return None if tour.avis_precedent_sur else "avis_non_sur"


class _Ecriture:
    """Les écritures d'un appel sur l'état et le tour (une seule entrée par champ ou élément)."""

    def __init__(self, tour: TourMemoire, etat):
        self.tour, self.etat, self.textes = tour, etat, []

    def poser(self, champ, valeur, code=None):
        maj = {champ: valeur}
        if champ == "commune":
            maj["code_insee"] = code
        self.etat.profil = self.etat.profil.model_copy(update=maj)

    def changer(self, cle, entree):
        self.tour.changements.pop(cle, None)
        self.tour.changements[cle] = entree

    def proposer(self, prop: dict, avant) -> None:
        cle = _cle_prop(prop)
        meme_champ = next((p for p in self.tour.propositions if (p["champ"], p["type"]) == (prop["champ"], prop["type"])
                           and (prop["champ"] not in LISTES or norme(p["valeur"]) == norme(prop["valeur"]))), None)
        if cle in {tuple(k) for k in self.etat.propositions_faites}:
            self.tour.journal.append("confirmation_refusee:deja_demande")
            self.textes.append(f"{prop['champ']} : {DEJA_DEMANDE}")
            return
        if meme_champ is not None:                       # le dernier appel du tour compte (5.5.1)
            prop = {**prop, "n": meme_champ["n"]}
            self.tour.propositions[self.tour.propositions.index(meme_champ)] = prop
        elif len(self.tour.propositions) >= MAX_PROPOSITIONS:
            self.textes.append(f"{prop['champ']} non proposé : {TROP}")
            return
        else:
            prop = {**prop, "n": len(self.tour.propositions) + 1}
            self.tour.propositions.append(prop)
            self.tour.journal.append("proposition_faite")
        self.tour.avants[prop["n"]] = avant
        valeur = "(retirer)" if prop["type"] == "retrait" and prop["valeur"] is None else prop["valeur"]
        if prop["type"] == "retrait" and prop["valeur"] is not None:
            valeur = f"retirer « {prop['valeur']} »"
        self.textes.append(TEXTES["proposition"].format(avant=_affiche(avant), valeur=_affiche(valeur)))


def _affiche(v) -> str:
    if isinstance(v, list):
        return ", ".join(_affiche(x) for x in v)
    if isinstance(v, dict):
        return v.get("commune") or v.get("region") or v.get("departement") or _json.dumps(v, ensure_ascii=False)
    return str(v)


def _ajouter_elements(w: _Ecriture, champ: str, elements: list, depart_liste: list) -> None:
    actuels = list(getattr(w.etat.profil, champ) or [])
    if _sabotage_prop() == "liste_remplace":            # l'ancienne fusion : la liste donnée remplace
        w.poser(champ, list(elements))
        return
    for e in elements:
        if norme(e) in {norme(x) for x in depart_liste} or norme(e) in {norme(x) for x in actuels}:
            continue
        if len(actuels) >= LISTES[champ]:
            w.textes.append(f"{champ} : refusé, au plus {LISTES[champ]} ; demande à l'élève lequel retirer")
            continue
        actuels.append(e)
        w.changer((champ, norme(e)), {"champ": champ, "type": "ajout", "valeur": e, "avant": None, "avant_de": None,
                                     "confirme": None})
    w.poser(champ, actuels or None)


def _juger(w: _Ecriture, champ: str, type_: str, valeur, code=None) -> None:
    """Un appel sur un champ simple, ou un `oublier`, jugé contre le profil de départ (jamais contre le même tour)."""
    dep = getattr(w.tour.depart.profil, champ)
    dep_code = w.tour.depart.profil.code_insee if champ == "commune" else None
    lies = {"code_insee": code} if champ == "commune" and type_ == "modif" and code else None
    if type_ == "modif":
        if dep is None:                                  # case vide : écrite directement
            w.poser(champ, valeur, code)
            w.changer(champ, {"champ": champ, "type": "ajout", "valeur": valeur, **({"lies": lies} if lies else {}),
                              "avant": None, "avant_de": None, "confirme": None})
            return
        if (champ == "commune" and code and code == dep_code) or norme(dep) == norme(valeur):
            return                                       # même valeur : rien
    elif dep is None or (champ in LISTES and norme(valeur) not in {norme(x) for x in dep}):
        return                                           # oublier une case vide ou un élément absent : rien
    prop = {"champ": champ, "type": type_, "valeur": valeur, **({"lies": lies} if lies else {})}
    if _sabotage_prop() == "proposition_ignoree":        # l'écriture directe revient
        _ecrire_confirme(w, prop, dep, confirme=None)
        return
    if _en_attente(w.tour, prop) is not None:
        motif = _motif_refus(w.tour, prop)
        if motif is None:
            _ecrire_confirme(w, prop, dep, confirme="ecrit")
            w.tour.journal.append("proposition_confirmee")
        else:
            # Puis jugé comme un appel neuf (5.5.3) : une proposition déjà faite, donc rien, et l'outil le dit.
            w.tour.journal.append(f"confirmation_refusee:{motif}")
            w.textes.append(f"{champ} : {DEJA_DEMANDE}")
        return
    w.proposer(prop, dep)


def _ecrire_confirme(w: _Ecriture, prop: dict, dep, confirme) -> None:
    champ, valeur = prop["champ"], prop["valeur"]
    if prop["type"] == "retrait":
        w.etat.profil = appliquer(w.etat.profil, prop)
    else:
        w.poser(champ, valeur, (prop.get("lies") or {}).get("code_insee"))
    entree = {"champ": champ, "type": prop["type"], "valeur": valeur, **({"lies": prop["lies"]} if prop.get("lies") else {}),
              "avant": dep, "avant_de": w.tour.depart.sources.get(champ), "confirme": confirme}
    w.changer((champ, prop["type"], norme(valeur)), entree)


def executer_profil(p, tour: TourMemoire, etat, code: str | None = None, zones: list | None = None) -> list[str]:
    """`mettre_a_jour_profil` de la v2w sur un appel déjà validé (`p`, schéma `MettreAJourMemoire`). Rend les textes à
    ajouter à la réponse de l'outil (propositions, refus) ; l'état et le tour portent les écritures."""
    if tour.sensible:
        return []                                        # 5.5.1 : tour sensible, aucune proposition, aucun changement
    w = _Ecriture(tour, etat)
    for champ, valeur in p.model_dump(exclude_none=True).items():
        if champ in ("oublier", "zone_visee"):
            continue
        if champ in LISTES:
            _ajouter_elements(w, champ, valeur, list(getattr(tour.depart.profil, champ) or []))
        else:
            _juger(w, champ, "modif", valeur, code if champ == "commune" else None)
    if zones:
        _ajouter_elements(w, "zone_visee", zones, list(tour.depart.profil.zone_visee or []))
    for cible in p.oublier or []:
        champ, _, element = cible.partition(":")
        champ = champ.strip()
        if champ not in Profil.model_fields or champ in ("formations_citees", "code_insee"):
            w.textes.append(f"oublier : champ {champ!r} inconnu")
            continue
        _juger(w, champ, "retrait", element.strip() if element and champ in LISTES else None)
    return w.textes


# ── M5, relance R1 (RELANCES-partie-moteur, tranché par Matteo 15376 ; B408) ───────────────────────────────────────
# BROUILLON, à valider par Matteo avant la fusion (texte de consigne neuf : ni dans la v11 ni dans le bloc validé 15389).
ECHEANCE = ("Échéance proche pour cet élève : {libelle}, le {jour} ({source}). Si sa question touche à son orientation, "
            "dis-le-lui en une phrase à la fin de ta réponse, une seule fois dans cette conversation ; sinon, n'en parle pas.")
JOURS = ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche")
MOIS = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre")


def jour_en_lettres(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{JOURS[d.weekday()]} {'1er' if d.day == 1 else d.day} {MOIS[d.month - 1]} {d.year}"


def echeances_a_dire(echeances: list, etat) -> list:
    """Les échéances reçues que Claire n'a pas encore dites dans cette conversation (une fois par conversation)."""
    return [e for e in echeances or [] if e["id"] not in etat.echeances_dites]


def lignes_echeances(echeances: list) -> list[str]:
    return [ECHEANCE.format(libelle=e["libelle"], jour=jour_en_lettres(e["date"]), source=e["source"]) for e in echeances]


def _dite(echeance: dict, reponse: str) -> bool:
    """La réponse a dit l'échéance : son jour et son mois y sont (« 11 mars », « 1er avril » ou « 1 avril »)."""
    d = date.fromisoformat(echeance["date"])
    t = norme(reponse)
    jours = ("1er", "1") if d.day == 1 else (str(d.day),)
    return any(f"{j} {norme(MOIS[d.month - 1])}" in t for j in jours)


def finir_tour(tour: TourMemoire, etat, tour_id: str | None, reponse: str = "") -> None:
    """Fin du tour servi : ses propositions deviennent celles en attente du tour suivant ; ce qui n'est pas confirmé au tour
    suivant est abandonné (5.5.3). Les valeurs écrites viennent de cette conversation (`avant_de` : `reprise`)."""
    etat.propositions = list(tour.propositions)
    etat.propositions_faites += [list(_cle_prop(p)) for p in tour.propositions
                                 if list(_cle_prop(p)) not in etat.propositions_faites]
    for entree in tour.changements.values():
        etat.sources[entree["champ"]] = "reprise"
    etat.dernier_tour = tour_id
    etat.echeances_dites += [e["id"] for e in tour.echeances if _dite(e, reponse) and e["id"] not in etat.echeances_dites]


# ── 5.5.5 Ma liste : la demande vaut confirmation, le code borne l'outil ─────────────────────────────────────────────
MAX_MOUVEMENTS = 3
PLEINE = "Ma liste est pleine : l'élève doit d'abord en retirer une"


def executer_liste(p, tour: TourMemoire, etat) -> list[str]:
    """`ma_liste` (schéma `MaListe`). Un ajout n'accepte qu'un identifiant déjà rendu par un outil dans la conversation
    (`etat.ids_rendus`) ; un retrait, un identifiant de la liste reçue ou ajouté dans la conversation ; 3 mouvements par
    tour ; liste pleine : ajout refusé, retrait permis."""
    textes = []
    sabote = _sabotage_prop()
    for i in p.ids:
        if len(tour.liste_ajouts) + len(tour.liste_retraits) >= MAX_MOUVEMENTS:
            textes.append(f"{i} : refusé, 3 mouvements de Ma liste par réponse au plus")
            continue
        if p.action == "ajouter":
            if tour.liste_pleine and sabote != "liste_sans_garde":
                textes.append(PLEINE)
            elif i not in etat.ids_rendus and sabote != "liste_libre":
                textes.append(f"{i} : refusé, identifiant jamais rendu par un outil dans cette conversation")
            elif i in tour.liste or i in etat.liste_ajoutes:
                textes.append(f"{i} : déjà dans Ma liste")
            else:
                tour.liste_ajouts.append(i)
                etat.liste_ajoutes.append(i)
                textes.append(f"{i} : ajouté à Ma liste")
        else:
            if i in tour.liste or i in etat.liste_ajoutes:
                tour.liste_retraits.append(i)
                if i in etat.liste_ajoutes:
                    etat.liste_ajoutes.remove(i)
                textes.append(f"{i} : retiré de Ma liste")
            else:
                textes.append(f"{i} : refusé, pas dans Ma liste")
    return textes
