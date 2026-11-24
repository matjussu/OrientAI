"""Le pipeline v2 (contrat du cerveau, section 2 ; CONTRAT-etape3, section 2) : 4 étages, une boucle écrite par nous.

    message -> 1. filtre (ScopeClassifier du v1, inchangé)
            -> 2. cerveau : GLM 5.3 + outils, au plus 6 appels d'outils par message
            -> 3. vérificateur de chiffres (1 réécriture, puis phrase retirée et tracée ; en mode `observation`, il
                  note seulement ce qu'il aurait fait : voir `MODES_VERIFICATEUR`)
            -> 4. réponse, émise une fois vérifiée

Lot C (docs/cerveau/lotC/CONTRAT-lotC.md) : une échéance de 120 s par message ; un dépassement de temps n'est pas
rejoué ; à l'échéance, une réponse de secours écrite par le code remplace la panne.

Étape 6 (docs/cerveau/etape6/CONTRAT-etape6.md), seulement quand `connaissance=True` (version v2e6) : l'outil
`chercher_connaissance` au catalogue, les contrôles C1 (citation) et C2 (nombres de la phrase citée) dans la
réécriture, C3 tracé, et le rendu des citations en sources lisibles à la fin. Sans lui, rien ne change.

Étape 5 (docs/cerveau/etape5/CONTRAT-etape5.md), seulement quand `conversation=True` (version v2e5) : le schéma
`MettreAJourProfilE5` au catalogue (zone visée, niveau « seconde », descriptions validées par Matteo, 10922), avec des
outils construits en `Outils(conversation=True)`. L'état d'une conversation vit dans `src/v2/conversations.py`.

Pas de framework d'agents (Matteo 10708). Chaque étape est tracée au format « État des lieux » (section 7 du parent).
"""
from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from typing import Callable
from zoneinfo import ZoneInfo

import httpx

from src.eval.grille_d import texte_reponse
from src.rag.models import MISTRAL_SMALL
from src.v2 import prompt as prompts
from src.v2 import designation as des
from src.v2 import verificateur as vf
from src.v2.connaissance import MODELE_EMBED, embedder
from src.v2.outils import TYPES_PHRASE, Outils, catalogue
from src.v2.profil import Profil
from src.v2.verificateur import REPONSE_VIDE, chiffres_eleve, message_reecriture, retirer_phrases, verifier

MODELE = "zai-glm-5-3"          # banc E, PR #186 ; identifiant exact, jamais l'alias zai-glm-5 / zai-glm-latest
MODELE_FILTRE = MISTRAL_SMALL   # « mistral-small-2603 », passé en paramètre au ScopeClassifier (non modifié)
SERVEUR = "https://api.eu.mistral.ai"
PLAFOND_OUTILS = 6              # choix Q5 du parent
# B74 (ordre 2026-10-13-1117, go de Matteo 12275) : le plafond ne compte que les recherches exécutées sans erreur ;
# `mettre_a_jour_profil` et les appels en erreur sont gratuits, au plus GRATUITS_MAX par message, puis recomptent.
# Mesure du 13/10 (docs/couverture/fiches_non_trouvees/DIAGNOSTIC.md, M1) : sur 1 170 tours v2 archivés, au plus 3
# appels de profil ou en erreur dans 1 169 tours, 5 dans 1 ; au plus 8 appels au modèle par tour. Avec 4, un message
# exécute au plus 10 outils, sous la borne MAX_APPELS_MODELE (14) même appel par appel.
GRATUITS_MAX = 4
# Timeout par appel au modèle, pour le client qui sert ce pipeline (lanceur et, plus tard, route d'API). Amendement
# v1.1 du CONTRAT-etape4 (Jarvis, 26/09) : 60 s -> 120 s. Mesure du 26/09, 16h40 : F-NINF-01 est tombé en panne après
# 3 appels de plus de 60 s, l'API rendant alors 11 à 21 s par millier de jetons de sortie (4,4 à l'étape 3) ; rejoué,
# le tour a pris 100 s. Une panne n'est pas une mesure de qualité.
TIMEOUT_MS = 120_000
MAX_APPELS_MODELE = 14          # garde-fou : 6 outils + réécriture laissent de la marge ; au-delà, panne tracée
TEMPERATURE = 0.3               # celle des bancs D et E (src/eval/grille_d.py)
FENETRE_HISTORIQUE = 6          # messages rejoués, comme la plateforme (src/eval/battery/config.py HISTORY_WINDOW)
MESSAGE_PLAFOND = ("plafond de 6 recherches atteint pour ce message : cet appel n'a pas été exécuté. Réponds avec ce "
                   "que tu as déjà, et dis-le à l'élève.")
IDS_CITES = ("trouver_formation", "lire_fiche", "comparer")
RELANCE_VIDE = "Rédige maintenant ta réponse à l'élève avec ce que tu as, sans appeler d'outil."
# B1 (CONTRAT-etape4, section 7) : quand le 6e outil passe pile, l'appel suivant part sans outils ; sans cette consigne,
# le modèle ne le savait pas (16 tours sur 78 au vertical de l'étape 3) et V-INF-09 a rendu sa phrase d'intention.
MESSAGE_FIN = ("Tu as utilisé tes 6 recherches pour ce message : tu ne peux plus appeler d'outil. Rédige maintenant ta "
               "réponse finale à l'élève avec ce que tu as, sans annoncer de recherche à venir.")
# D5 (Matteo 10808) : une absence encore affirmée au 2e brouillon est retirée seulement si la précision du détecteur,
# mesurée sur le lot 0, est d'au moins 95 %. Mesure du 26/09 : 3 vraies absences sur 4 déclenchements, 75 %
# (docs/cerveau/etape4/mesures/etalonnage_absence.json) : elle est donc seulement tracée.
RETIRER_ABSENCE = False
# Mode du vérificateur (ordre 2026-11-02-1515, décision de Matteo 14020 et 14022, option A ; conception :
# docs/verificateur/CONCEPTION-observation.md).
# - `actif` : le comportement d'avant, inchangé (réécriture, retrait, lecture d'office).
# - `observation` : les contrôles tournent sur le brouillon comme avant, mais n'agissent plus : ni réécriture, ni retrait
#   de phrase, ni lecture d'office (elle n'agit qu'à travers une réécriture). Le brouillon est servi ; ce que le
#   vérificateur aurait fait est noté dans `trace["verificateur"]` (`_observer`).
# Pourquoi : recette v2t du 30/10, 23 réécritures pour rien sur 28 (360 s sur 460) ; bancs v2s, v2t et v2u, 72 sur 97
# (1 212 s), pour 4 vrais défauts arrêtés en 382 tours (`_orientai-ref/seance-moteur-2026-11-02/etude-architecture/
# sorties/bilan_v.json`, relu le 02/11). Le mode est choisi par le service (`src/api/mode_verificateur.py`, variable
# ORIENTIA_VERIFICATEUR, lue au démarrage) ; le pipeline le reçoit en paramètre et ne lit aucune variable.
MODES_VERIFICATEUR = ("actif", "observation")
# Lot C, C1 = c et C2 = b (Matteo 10846) : une échéance par message de l'élève, qui remplace le timeout fixe par appel.
# Mesure (docs/cerveau/lotC/CONTRAT-lotC.md, section 1.1) : un appel au-delà de 120 s était rejoué 2 fois à l'identique,
# 382 à 402 s par tour, sans réponse. À l'échéance, pas de nouvel appel : une réponse de secours écrite par le code.
ECHEANCE_S = 120.0
SECOURS_TETE = "Je n'ai pas pu terminer ma réponse à temps. Voici ce que j'ai déjà vérifié dans les données officielles :"
SECOURS_RIEN = "Je n'ai pas pu terminer ma réponse à temps."
SECOURS_FIN = "Repose-moi la question, ou précise-la (une formation, une ville), et je reprends."
SECOURS_MAX_FORMATIONS = 8
SABOTAGES = ("concours_non_compte",   # B654, ordre 2026-11-24-0720 : fiche de concours jointe non comptée
             "fin_non_annoncee", "secours_absent", "appel_coupe_non_trace", "etiquette_compte", "sources_doublees",
             "plafond_compte_tout", "lecture_office_absente", "sans_date",
             # Lot vitesse, L3 (ordre 2026-10-26-1425) : l'appel coupé par le plafond est rendu tel quel, sans repli ;
             # la coupure n'est vue qu'à la raison de fin « length » (pas à la sortie égale au plafond).
             "plafond_sans_repli", "coupure_fin_seule",
             # Ordre 2026-11-02-1515 : en mode observation, le vérificateur agit quand même (réécriture et retrait).
             "observation_agit",
             # Ordre 2026-11-02-1710 : un appel reste coupé à TIMEOUT_MS même si le tour a plus de temps.
             "appel_plafonne",
             # Ordre 2026-11-02-1710 : une réponse vide après relance part telle quelle (erreur REPONSE_VIDE), sans secours.
             "vide_sans_secours")
# Lot vitesse, L3 (ordre 2026-10-26-1425) : plafond de sortie par appel au cerveau, raisonnement compris, et un repli si
# l'appel est coupé. Valeur lue sur les traces des bancs (docs/vitesse/lot1/mesures/plafond_sur_traces.txt) : 12 000
# jetons coupent 5,5 % des rédactions du vertical v2l (6/109) et 6,9 % en v2n (7/102), 0 à 1,5 % des appels de recherche,
# aucun appel du lot v2 ; la queue seulement (rédaction médiane : 3 428 et 3 956 jetons).
PLAFOND_SORTIE = 12_000
# L3 ÉTEINT (décision de Jarvis du 26/10, après le banc vertical de la v2o, `results/multiversion/2026-10-26_recette_v2o/
# point_etape_vertical.json`) : chez Mistral, 11 des 16 échéances venaient du plafond (11 appels coupés après 31 à 88 s,
# 5 replis sur 6 coupés à leur tour : couper jette le raisonnement déjà attendu, et `low` y raisonne autant). Le code et
# ses tests restent ; la v2o ne pose plus de plafond tant que ce drapeau est faux. BACKLOG B149.
PLAFOND_ACTIF = False
# Repli : le même appel rejoué une fois, `reasoning_effort="low"`, sans outils dès qu'une recherche a été exécutée dans
# le tour. Chez Scaleway, `low` n'écrit aucun raisonnement (Q5 du 26/10 : repli en 4,4 s, un seul cas mesuré) ; chez
# Mistral, `low` raisonne autant que le défaut et `none` est refusé (docs/vitesse/lot1/sondes/repli_mistral.json, 26/10 :
# 3 000 jetons de raisonnement sur 3 000, aucun texte). Plafond du repli : 6 000, pour laisser chez Mistral la place
# d'un raisonnement de rédaction ordinaire (70 % des rédactions des verticaux v2l et v2n sous 6 000 jetons, 148 sur
# 211, même mesure que le plafond).
# Un repli coupé à son tour mène au secours de l'échéance.
REPLI_SORTIE = 6_000
REPLI_EFFORT = "low"
# v2j, M5 (B78 ; DIAGNOSTIC des fiches non trouvées, M5 : 6 tours sur 13, dont 3 où des fiches trouvées et désignées
# n'ont jamais été lues) : après le premier brouillon, le code lit lui-même, en détail, les formations que le brouillon
# désigne sans les avoir lues (au plus LECTURE_OFFICE_MAX), et les donne au modèle dans la réécriture. Base locale,
# aucun appel de plus si une réécriture était déjà due ; sinon, un appel au modèle de plus. Le plafond des recherches du
# modèle n'est pas touché. Levier `lecture_office_absente`.
LECTURE_OFFICE_MAX = 3
# Déclencheur (mesure du 13/10, docs/v2/mesures/m5_lecture_office.txt, recette v2i de 79 tours) : « désignée et jamais
# lue » seul déclenchait 32 fois (une fiche listée par chercher_formations arrive avec ses chiffres) ; retenu : désignée,
# jamais lue, ET sans aucun chiffre rendu pour elle, OU l'élève a parlé dans la conversation de ce que seule la fiche en
# détail donne (coût, budget, alternance). 10 tours sur 79, dont 3 avaient déjà une réécriture ; couvre V-MAT-10.0,
# V-SAN-08.0 et V-SAN-20.1 du DIAGNOSTIC M5 (pas les 3 tours sans aucune recherche, laissés à la consigne v7).
DETAIL_DEMANDE = re.compile(r"co[uû]t|frais|prix|cher\b|payant|gratuit|budget|alternance|apprentissage|par an|€|euros?",
                            re.IGNORECASE)
MESSAGE_LECTURE_OFFICE = ("Tu as désigné des formations sans avoir lu leur fiche : je les ai lues pour toi, les voici. "
                          "Appuie ta réponse sur elles pour ce que l'élève demande (coût, places, taux d'accès, "
                          "alternance, insertion), sans ajouter de chiffre qu'elles ne donnent pas.\n\n{texte}")


def date_de_paris(maintenant: Callable[[], datetime] | None = None) -> date:
    """Lot v2l, C1 : la date du jour à l'heure de Paris (horloge par défaut de la note de date)."""
    instant = maintenant() if maintenant else datetime.now(timezone.utc)
    return instant.astimezone(ZoneInfo("Europe/Paris")).date()


def _sabotage() -> str | None:
    import os
    s = os.environ.get("ORIENTIA_SABOTAGE_V2") or None
    return s if s in SABOTAGES else None


@dataclass
class EtatConversation:
    profil: Profil = field(default_factory=Profil)
    historique: list[dict] = field(default_factory=list)   # messages affichés (élève, assistant)
    valeurs: list[dict] = field(default_factory=list)      # valeurs chiffrées rendues par les outils, tous tours
    messages_eleve: list[str] = field(default_factory=list)
    ids_rendus: list[str] = field(default_factory=list)
    sections: dict = field(default_factory=dict)            # sections de procédures rendues, tous tours (étape 6)
    mentions_suites: list[str] = field(default_factory=list)  # v2g : mentions de master rendues par suites (C4)
    metiers_rendus: list[str] = field(default_factory=list)   # v2h : noeuds métier rendus par metiers (C5)
    metiers_attribution: dict = field(default_factory=dict)  # v2h (v0.4 ter) : lignes de source rendues par metiers
    metiers_sens: list[str] = field(default_factory=list)    # v2h (v0.4 bis) : phrase de sens d'un lien Onisep rendu
    metiers_sources: dict = field(default_factory=dict)      # v2h (v0.4 ter) : métier -> sources du lien qui l'a rendu
    metiers_minimale: list[str] = field(default_factory=list)  # v2h (v0.4 ter) : métiers rendus par un lien Onisep
    # v2h (v0.5, contrat Métiers 14) : ce que l'outil a rendu pour chaque métier, lu par C5 (G3, G4, M4).
    metiers_couples: dict = field(default_factory=dict)      # métier -> diplômes rendus (niveau, mention, source, via)
    metiers_niveaux: dict = field(default_factory=dict)      # métier -> niveau d'accès rendu
    metiers_textes: dict = field(default_factory=dict)       # métier -> source -> texte rendu sous cette source
    # v2i (contrat Métiers v0.6) : enregistrements citables rendus par metiers, et textes de tous les outils (F2).
    metiers_enregistrements: dict = field(default_factory=dict)
    textes_outils: list = field(default_factory=list)
    # v2j (M5, B78) : fiches lues par lire_fiche ou comparer, tous tours (la lecture d'office lit les autres).
    ids_lus: list = field(default_factory=list)
    # v2w, mémoire de l'élève (CONTRAT-memoire v1.4, 4.1 et 5.5) : le dernier tour servi (None : état neuf ou perdu),
    # les propositions de ce tour en attente d'un oui, d'où vient chaque valeur du profil (`memoire` ou `reprise`, pour
    # `avant_de`), et les propositions déjà faites dans la conversation (une fois par conversation).
    dernier_tour: str | None = None
    propositions: list = field(default_factory=list)
    sources: dict = field(default_factory=dict)
    propositions_faites: list = field(default_factory=list)
    liste_ajoutes: list = field(default_factory=list)          # v2w : ajoutés à Ma liste par Claire dans la conversation
    avis_surs: list = field(default_factory=list)              # v2w : tours dont l'avis est parti v2, sans sensible ni santé
    tour_memoire: object = None                                 # v2w : contexte du tour en cours (src/v2/memoire.py)
    echeances_dites: list = field(default_factory=list)        # v2w, M5 : échéances déjà dites (une fois par conversation)


def noter_resultat(nom: str, res, etat: EtatConversation, fil: bool, metiers: bool) -> None:
    """Mise à jour de l'état de conversation après un résultat d'outil : le seul chemin, appelé par la boucle du
    cerveau, par les tests et par les reproductions (contrat Métiers v0.5, 14.0 : les scripts de l'audit recopiaient ces
    lignes, et une recopie qui diverge teste autre chose que le code servi)."""
    etat.valeurs += res.valeurs
    etat.ids_rendus += [i for i in res.ids if i not in etat.ids_rendus]
    if res.erreur:
        return
    if nom in ("lire_fiche", "comparer"):
        etat.ids_lus += [i for i in res.ids if i not in etat.ids_lus]
    etat.textes_outils.append(res.texte)
    etat.metiers_enregistrements.update(res.meta.get("enregistrements") or {})
    if metiers and nom == "metiers":
        etat.metiers_rendus += [m for m in res.meta.get("metiers_ids", []) if m not in etat.metiers_rendus]
        etat.metiers_attribution.update(res.meta.get("attributions", {}))
        etat.metiers_sens += [x for x in res.meta.get("sens", []) if x not in etat.metiers_sens]
        for m, srcs in res.meta.get("sources_metiers", {}).items():
            etat.metiers_sources[m] = sorted(set(etat.metiers_sources.get(m, [])) | set(srcs))
        etat.metiers_minimale += [m for m in res.meta.get("minimale", []) if m not in etat.metiers_minimale]
        for m, cs in res.meta.get("couples", {}).items():
            deja = etat.metiers_couples.setdefault(m, [])
            deja += [c for c in cs if c not in deja]
        etat.metiers_niveaux.update(res.meta.get("niveaux", {}))
        for m, par_source in res.meta.get("textes_source", {}).items():
            for s, texte in par_source.items():
                d = etat.metiers_textes.setdefault(m, {})
                if texte not in d.get(s, ""):
                    d[s] = f"{d[s]} {texte}" if s in d else texte
        # G2 (contrat Métiers v0.5) : un master rendu par metiers est une suite adossée pour C4.
        if fil and vf._sabotage() != "c4_ignore_metiers":     # registre des leviers du vérificateur
            etat.mentions_suites += [x for x in res.meta.get("mentions_master", []) if x not in etat.mentions_suites]
    if fil and nom == "suites":
        etat.mentions_suites += [m for m in res.meta.get("mentions_master", []) if m not in etat.mentions_suites]


# Relevés de C5 dont la phrase est retirée si elle reste après la réécriture (contrat Métiers 6.5 et 14.2).
RETIRES_C5 = ("metiers_non_adosses", "formulations_interdites", "fausses_absences", "attribution_fautive",
              "couples_non_rendus", "niveaux_faux", "voie_hors_discipline", "exhaustivite", "temps_eleve")


class PanneModele(RuntimeError):
    pass


class Echeance(RuntimeError):
    """L'échéance du message est atteinte : plus aucun appel au modèle, la réponse de secours prend le relais."""


def _est_depassement(e: Exception) -> bool:
    return isinstance(e, httpx.TimeoutException)


CHAMPS_PHRASE = {"type": "les types de formation", "filiere": "les filières", "region": "les régions",
                 "departement": "les départements", "region_academique": "les régions académiques",
                 "secteur_master": "les secteurs de master"}
THEMES_PHRASE = {"T1": "Parcoursup", "T2": "MonMaster", "T3": "l'admission", "T4": "les études de santé",
                 "T5": "les diplômes et concours", "T6": "la réorientation", "T7": "les bourses et aides",
                 "T8": "la césure", "T9": "le handicap, l'apprentissage et la mobilité"}
QUESTION_MAX = 60
PHRASE_ERREUR = "recherche refusée, je la reformule"
# v2g : libellés affichés des 12 domaines, ceux de la vue rangement_lu (base a49826ee3c9f, extraits par script le 04/10).
DOMAINES_PHRASE = {"arts": "arts, design et image", "droit": "droit", "eco_gestion": "économie et gestion",
                   "info": "informatique", "ingenieur": "sciences de l'ingénieur",
                   "lettres_com": "lettres, langues et communication", "maths": "maths",
                   "physique_chimie": "physique-chimie", "sante": "santé", "sciences_humaines": "sciences humaines",
                   "sport": "sport", "vie": "sciences de la vie"}


def _court(texte: str, n: int = QUESTION_MAX) -> str:
    texte = " ".join(str(texte or "").split())
    if len(texte) <= n:
        return texte
    coupe = texte[:n].rsplit(" ", 1)[0] or texte[:n]
    return coupe + "…"


def phrase_etape(nom: str, args: dict, outils: Outils | None = None, precedente: str | None = None) -> str:
    """Phrase affichée pendant l'attente (choix Q2), construite par le code, jamais par le modèle. Une phrase égale à
    la précédente du tour devient « je … encore » (18 répétitions sur 301 étapes v2e5, contrat 4.2)."""
    phrase = _phrase(nom, args, outils)
    if precedente is not None and phrase == re.sub(r"^je (\S+) encore ", r"je \1 ", precedente):
        phrase = re.sub(r"^je (\S+) ", r"je \1 encore ", phrase, count=1)
    return phrase


def _phrase(nom: str, args: dict, outils: Outils | None) -> str:
    a = args if isinstance(args, dict) else {}
    lieu = ""
    if isinstance(a.get("pres_de"), dict):
        lieu = f" près de {a['pres_de'].get('commune')} ({a['pres_de'].get('rayon_km')} km)"
    elif a.get("communes"):
        lieu = " à " + ", ".join(map(str, a["communes"]))
    elif a.get("departements"):
        lieu = " dans le département " + ", ".join(map(str, a["departements"]))
    if nom == "chercher_formations":
        types = [TYPES_PHRASE.get(str(x), str(x)) for x in a.get("types") or []]
        quoi = " ".join(filter(None, [", ".join(types), " ".join(map(str, a.get("filieres") or [])),
                                      a.get("intitule_contient")]))
        if a.get("domaines"):   # v2g seulement
            quoi = " ".join(filter(None, [quoi, "en " + ", ".join(DOMAINES_PHRASE.get(str(d), str(d))
                                                                   for d in a["domaines"])]))
        return " ".join(f"je cherche les formations {quoi}{lieu}".split())
    if nom == "chercher_masters":
        dom = ("en " + ", ".join(DOMAINES_PHRASE.get(str(d), str(d)) for d in a["domaines"])) if a.get("domaines") else ""
        return " ".join(f"je cherche les masters {a.get('mention_contient') or ''} {dom}{lieu}".split())
    if nom == "suites":
        return (f"je cherche les suites officielles de la licence {_court(str(a['mention']))}" if a.get("mention")
                else "je cherche les suites officielles de cette licence")
    if nom == "metiers":   # v2h
        if a.get("metier"):
            return f"je cherche le chemin vers le métier {_court(str(a['metier']))}"
        return (f"je cherche les métiers du {_court(str(a['mention']))}" if a.get("mention")
                else "je cherche les métiers de cette formation")
    if nom == "trouver_formation":
        return f"je retrouve « {_court(a.get('texte', ''))} »"
    if nom == "lire_fiche":
        if a.get("ids"):
            return f"je lis {len(a['ids'])} fiches"
        f = next((x for x in (outils.index if outils else []) if x["id"] == str(a.get("id", "")).strip("[] ")), None)
        return f"je lis la fiche {f['intitule']}, {f['etablissement']}" if f else "je lis une fiche"
    if nom == "comparer":
        return f"je compare {len(a.get('ids') or [])} formations"
    if nom == "trouver_commune":
        return f"je cherche la commune {_court(a.get('nom', ''))}"
    if nom == "lister_valeurs":
        return f"je regarde {CHAMPS_PHRASE.get(a.get('champ'), 'les valeurs possibles')}"
    if nom == "mettre_a_jour_profil":
        return "je note ce que tu m'as dit"
    if nom == "chercher_connaissance":
        sujet = THEMES_PHRASE.get(a.get("theme")) or f"« {_court(a.get('question', ''))} »"
        return f"je cherche dans les procédures officielles : {sujet}"
    return f"j'utilise {nom}"


def trouve(nom: str, res) -> int | None:
    """Nombre de résultats d'un outil, quand il en rend un (étape lisible, contrat 4.1)."""
    if res.erreur:
        return None
    m = res.meta or {}
    if nom in ("chercher_formations", "chercher_masters"):
        return m.get("nb_resultats")
    if nom == "trouver_formation":
        # Les candidats montrés, pas `nb_candidats` (toutes les correspondances) : palier 0 du lot B, « je retrouve
        # « PASS Limoges » » suivi de « 287 formations trouvées » pour 10 candidats rendus (F-HSAN-21, 01/10).
        return len(res.ids)
    if nom in ("lire_fiche", "comparer"):
        return len(res.ids)
    if nom == "chercher_connaissance":
        return len(m.get("sections") or [])
    if nom in ("trouver_commune", "lister_valeurs", "suites", "metiers"):
        return m.get("nb")
    return None


def _pluriel(n: int, mot: str, verbe: str) -> str:
    return f"{n} {mot}{'s' if n > 1 else ''} {verbe}{'s' if n > 1 else ''}"


def _chaine_servie(res, branche: str) -> bool:
    """Lot rendu propre, R4 (B57, D4 de Matteo 12154) : l'outil a servi une chaîne (santé, prépa) avec des
    enregistrements citables mais un compte nul ; l'étiquette dit ce qui a été servi, pas « aucun ». Rejeu du 12/10 sur
    121 appels archivés : 3 cas (sage-femme, kiné, un CUPGE). Levier `etiquette_compte`."""
    m = res.meta or {}
    return _sabotage() != "etiquette_compte" and bool(m.get(branche)) and bool(m.get("enregistrements"))


def phrase_resultat(nom: str, res, n: int | None) -> str:
    """Phrase de fin d'étape (contrat 4.2). Une erreur est dite comme une erreur, jamais comme « aucune trouvée »."""
    if res.erreur:
        return PHRASE_ERREUR
    if n is None or nom == "mettre_a_jour_profil":
        return ""
    if nom in ("chercher_formations", "chercher_masters"):
        return "aucune formation ne passe ces filtres" if n == 0 else _pluriel(n, "formation", "trouvée")
    if nom == "trouver_formation":
        return "aucune formation ne correspond" if n == 0 else f"{n} formation{'s' if n > 1 else ''} proche{'s' if n > 1 else ''}"
    if nom in ("lire_fiche", "comparer"):
        return _pluriel(n, "fiche", "lue")
    if nom == "chercher_connaissance":
        # B654 (ordre 2026-11-24-0720) : une fiche de concours jointe est dite. Témoin de prod du 22/11 : « aucune page
        # officielle ne couvre la question » à l'écran pendant que la réponse citait la fiche BCE jointe. Levier
        # `concours_non_compte`.
        k = 0 if _sabotage() == "concours_non_compte" else len((res.meta or {}).get("concours_joints") or [])
        fiches = f"{k} fiche{'s' if k > 1 else ''} de concours"
        if n == 0:
            return f"{fiches} trouvée{'s' if k > 1 else ''}" if k else "aucune page officielle ne couvre la question"
        return _pluriel(n, "extrait", "trouvé") + " dans les pages officielles" + (f", et {fiches}" if k else "")
    if nom == "suites":
        if n == 0 and _chaine_servie(res, "prepa"):
            return "suite déclarée par l'établissement"
        if n and (res.meta or {}).get("poursuites_onisep"):     # M11 (relecture de la prod) : poursuites Onisep
            return f"{n} poursuite{'s' if n > 1 else ''} citée{'s' if n > 1 else ''} par l'Onisep"
        return "aucune suite connue dans mes sources" if n == 0 else f"{n} mention{'s' if n > 1 else ''} de master"
    if nom == "metiers":
        # v0.5 (contrat 17, audit C m3) : un nom porté par plusieurs fiches, ou proche de noms reliés, n'est pas
        # « aucun métier relié » ; l'outil rend des fiches à préciser.
        if n == 0 and (res.meta or {}).get("candidats"):
            return "nom de métier à préciser"
        if n == 0 and _chaine_servie(res, "sante"):
            return "voie d'accès au métier trouvée"
        return "aucun métier relié dans mes sources" if n == 0 else _pluriel(n, "métier", "trouvé")
    return ""


class Pipeline:
    def __init__(self, client, outils: Outils | None = None, classifieur=None, modele: str = MODELE,
                 sommeil: Callable[[float], None] = time.sleep, prompt: str = "v1",
                 reasoning_effort: str | None = None, echeance_s: float | None = ECHEANCE_S,
                 horloge: Callable[[], float] = time.time, connaissance: bool = False, conversation: bool = False,
                 fil: bool = False, metiers: bool = False, sources_par_lien: bool = False, routeur_v2j: bool = False,
                 lecture_office: bool = False, date_du_jour: Callable[[], date] | None = None,
                 compact: bool = False, plafond_sortie: int | None = None, verificateur: str = "actif",
                 memoire: bool = False):
        from src.rag.scope_classifier import ScopeClassifier
        from src.v2.routeur import RouteurV2j
        self.client = client
        self.outils = outils or Outils()
        # v2j (lot v2, Matteo 12275 et 12305) : routeur à trois niveaux de détresse, aide ajoutée par le code.
        self.routeur_v2j = routeur_v2j
        self.lecture_office = lecture_office     # v2j, M5
        # v2l, C1 : horloge de la note de date (None : pas de note, comme jusqu'à la v2k).
        self.date_du_jour = date_du_jour
        self.classifieur = classifieur or (RouteurV2j(client=client, model=MODELE_FILTRE) if routeur_v2j
                                           else ScopeClassifier(client=client, model=MODELE_FILTRE))
        self.modele = modele
        self.connaissance = connaissance
        if conversation and not getattr(self.outils, "conversation", False):
            raise ValueError("conversation=True demande des outils construits avec Outils(conversation=True)")
        self.conversation = conversation
        if fil and not getattr(self.outils, "fil", False):
            raise ValueError("fil=True demande des outils construits avec Outils(fil=True)")
        self.fil = fil      # v2g (fil des maths, F2) : domaines, suites, contrôle C4
        if metiers and not getattr(self.outils, "metiers_actif", False):
            raise ValueError("metiers=True demande des outils dont activer_metiers a été appelé")
        self.metiers = metiers   # v2h (contrat Métiers) : outil metiers, contrôle C5
        if sources_par_lien and not (metiers and connaissance and getattr(self.outils, "metiers_v06", False)):
            raise ValueError("sources_par_lien=True demande metiers, connaissance et activer_metiers(v06=True)")
        # v2i (contrat Métiers v0.6) : enregistrements cités [[id]], rendus par le code, contrôles de fait F1 à F8.
        self.sources_par_lien = sources_par_lien
        if routeur_v2j and connaissance and not getattr(self.outils, "lot_v2", False):
            raise ValueError("routeur_v2j=True demande des outils dont activer_lot_v2 a été appelé")
        # v2n : outils du lot éco ; v2o, lot vitesse : L2 (catalogue compacté) et L3 (plafond de sortie par appel, None :
        # aucun plafond envoyé).
        self.catalogue = catalogue(connaissance, conversation, fil, metiers, sources_par_lien, lot_v2=routeur_v2j,
                                   eco=getattr(self.outils, "perimetre", None) is not None, compact=compact,
                                   l4=getattr(self.outils, "l4", False))
        # v2w (CONTRAT-memoire v1.4) : deux catalogues, figés chacun par le test du catalogue ; `ma_liste` n'est offert que
        # mémoire allumée et liste lue (5.5.5, D5). Sans `memoire`, le catalogue de la v2v à l'octet.
        if memoire and not getattr(self.outils, "memoire", False):
            raise ValueError("memoire=True demande des outils dont activer_memoire a été appelé")
        self.memoire = memoire
        if memoire:
            kw_cat = dict(lot_v2=routeur_v2j, eco=getattr(self.outils, "perimetre", None) is not None, compact=compact,
                          l4=getattr(self.outils, "l4", False), memoire=True,
                          licence_pro=getattr(self.outils, "licence_pro", False))
            self.catalogue = catalogue(connaissance, conversation, fil, metiers, sources_par_lien, **kw_cat)
            self.catalogue_liste = catalogue(connaissance, conversation, fil, metiers, sources_par_lien, **kw_cat, ma_liste=True)
        self._catalogue_tour = None
        self.plafond_sortie = plafond_sortie
        if verificateur not in MODES_VERIFICATEUR:
            raise ValueError(f"verificateur={verificateur!r} inconnu ; connus : {', '.join(MODES_VERIFICATEUR)}")
        if verificateur == "observation" and metiers and not sources_par_lien:
            # La v2h complète au nettoyage la source et le sens omis (contrat Métiers v0.4) : l'observation n'est définie
            # que pour la v0.6 et les versions sans métiers.
            raise ValueError("verificateur='observation' n'est pas défini pour la v2h (metiers sans sources_par_lien)")
        self.verificateur = verificateur    # MODES_VERIFICATEUR ; seul `_cerveau` le lit
        self.sommeil = sommeil
        self.prompt = prompt
        # D3 (Matteo 10808) : « none » testé au palier 0 puis sur le gate F ; None = paramètre non envoyé.
        self.reasoning_effort = reasoning_effort
        # None : comportement de l'étape 4 (timeout du client par appel, 3 essais y compris après un dépassement).
        self.echeance_s = echeance_s
        # Ordre 2026-11-02-1710 : le tour peut durer plus que TIMEOUT_MS (échéance réglée par le service,
        # `src/api/limite_tour.py`) ; un appel ne doit pas être coupé avant la fin du tour. À 120 s, rien ne change.
        self.timeout_appel_ms = max(TIMEOUT_MS, int((echeance_s or 0) * 1000))
        self.horloge = horloge
        self._fin_tour: float | None = None

    # appel au modèle, avec nouvelles tentatives (429 mesuré sur GLM au banc D : attente plus longue)
    def _appel(self, messages: list[dict], outils: bool, trace: dict, repli: bool = False):
        kw = {"tools": self._catalogue_tour or self.catalogue, "tool_choice": "auto"} if outils else {}
        if self.reasoning_effort:
            kw["reasoning_effort"] = self.reasoning_effort
        plafond = (REPLI_SORTIE if repli else self.plafond_sortie) if self.plafond_sortie else None
        if plafond:
            kw["max_tokens"] = plafond
        if repli:
            kw["reasoning_effort"] = REPLI_EFFORT
        essais = 0
        while True:
            essais += 1
            if self._fin_tour is not None:
                reste = self._fin_tour - self.horloge()
                if reste <= 0:
                    raise Echeance("échéance atteinte avant l'appel")
                plafond_appel = TIMEOUT_MS if _sabotage() == "appel_plafonne" else self.timeout_appel_ms
                kw["timeout_ms"] = int(min(reste * 1000, plafond_appel))
            try:
                t0 = time.time()
                r = self.client.chat.complete(model=self.modele, messages=messages, temperature=TEMPERATURE, **kw)
                trace["appels_modele"].append({"secondes": round(time.time() - t0, 2), "outils_permis": outils,
                                               "finish_reason": r.choices[0].finish_reason, "modele_rendu": r.model,
                                               "essais": essais})
                if r.model and r.model != self.modele:
                    raise PanneModele(f"modèle rendu {r.model!r} différent du modèle demandé {self.modele!r}")
                break
            except PanneModele:
                raise
            except Exception as e:  # noqa: BLE001 - nouvelle tentative bornée, puis panne remontée au lanceur
                # Amendement v1.2 du lot C : un appel qui n'aboutit pas est inscrit à part (il n'a pas de jetons, et
                # `appels_modele` reste apparié au relevé du client). Au palier 1, les 97 s de l'appel coupé de
                # F-NINF-07 n'apparaissaient qu'en déduction.
                if _sabotage() != "appel_coupe_non_trace":
                    trace.setdefault("appels_coupes", []).append({
                        "secondes": round(time.time() - t0, 2), "outils_permis": outils, "essais": essais,
                        "motif": f"{type(e).__name__}: {e}"[:200]})
                if self._fin_tour is not None and _est_depassement(e):
                    # P1 : un dépassement de temps ne se rejoue pas (même demande, même emballement, section 1.1).
                    raise Echeance(f"{type(e).__name__}: {e}") from e
                limite = "429" in str(e)
                if essais < (7 if limite else 3):
                    attente = min(120, 10 * 2 ** (essais - 1)) if limite else 5 * essais
                    if self._fin_tour is not None and self.horloge() + attente >= self._fin_tour:
                        raise Echeance(f"attente de {attente} s au-delà de l'échéance après {type(e).__name__}") from e
                    self.sommeil(attente)
                    continue
                raise PanneModele(f"{type(e).__name__}: {e}") from e
        # Hors de la boucle des essais : l'échéance du repli et ses pannes ne sont pas rejouées comme un appel en échec.
        return self._plafond(r, plafond, messages, outils, trace, repli) if plafond else r

    def _plafond(self, r, plafond: int, messages: list[dict], outils: bool, trace: dict, repli: bool):
        """L3 : un appel coupé par le plafond est rejoué une fois en repli ; un repli coupé mène au secours.

        Coupure : raison de fin « length », OU sortie égale au plafond. Q5 du 26/10 chez Scaleway s'est arrêtée à 6 000
        jetons pile avec la raison « stop » (`_orientai-ref/vitesse-cout-2026-10-26/RAPPORT.md`, 4.2, cause non établie) :
        la seule raison de fin ne suffit pas."""
        sortie = getattr(getattr(r, "usage", None), "completion_tokens", None)
        coupe = r.choices[0].finish_reason == "length" or (
            _sabotage() != "coupure_fin_seule" and isinstance(sortie, int) and sortie >= plafond)
        a = trace["appels_modele"][-1]
        a["plafond"] = plafond
        if repli:
            a["repli"] = True
        if not coupe or _sabotage() == "plafond_sans_repli":
            return r
        a["coupe_par_plafond"] = True
        if repli:
            trace["repli_coupe"] = True
            raise Echeance(f"repli coupé à son plafond de {plafond} jetons")
        # Sans outils dès qu'une recherche a été faite : le repli rédige avec ce qui est lu ; avant toute recherche, il
        # garde les outils pour ne pas répondre sans données (au 20/10, `low` partout sautait toutes les recherches).
        recherche = any(o.get("execute") and not o.get("erreur") and o["nom"] != "mettre_a_jour_profil"
                        for o in trace["outils"])
        avec_outils = outils and not recherche
        trace.setdefault("replis", []).append({"sortie_coupee": sortie, "outils": avec_outils})
        return self._appel(messages, avec_outils, trace, repli=True)

    def _embed(self, question: str) -> list[float]:
        """Embedding de la requête de chercher_connaissance, par le client du fil (compté par `ClientCompte`)."""
        return embedder(self.client, [question])[0]

    def _boucle(self, msgs: list[dict], etat: EtatConversation, trace: dict, compteur: dict,
                on_etape: Callable[[dict], None] | None) -> str:
        """Tant que le modèle demande des outils : exécuter (au plus 6 par message), rendre, rappeler."""
        while True:
            if len(trace["appels_modele"]) >= MAX_APPELS_MODELE:
                raise PanneModele(f"plus de {MAX_APPELS_MODELE} appels au modèle pour un message")
            permis = compteur.get("recherches", 0) < PLAFOND_OUTILS
            if not permis and not compteur.get("fin_annoncee") and _sabotage() != "fin_non_annoncee":
                msgs.append({"role": "user", "content": MESSAGE_FIN})
                compteur["fin_annoncee"] = True
                trace["fin_annoncee"] = True   # plafond_atteint garde son sens de l'étape 3 : un appel refusé
            r = self._appel(msgs, permis, trace)
            m = r.choices[0].message
            texte, pensee = texte_reponse(m)
            trace["appels_modele"][-1]["caracteres_texte"], trace["appels_modele"][-1]["raisonnement"] = len(texte), pensee
            if not m.tool_calls or not permis:
                if texte.strip() or trace.get("relance_vide"):
                    return texte
                # Réponse vide sans appel d'outil (constaté au palier 0 du 25/09, après le plafond) : une relance.
                trace["relance_vide"] = True
                msgs.append({"role": "user", "content": RELANCE_VIDE})
                continue
            msgs.append({"role": "assistant", "content": texte, "tool_calls": m.tool_calls})
            for tc in m.tool_calls:
                nom, brut = tc.function.name, tc.function.arguments
                if compteur.get("recherches", 0) >= PLAFOND_OUTILS:
                    trace["plafond_atteint"] = True
                    trace["outils"].append({"nom": nom, "arguments": brut, "execute": False, "erreur": "plafond"})
                    msgs.append({"role": "tool", "name": nom, "tool_call_id": tc.id, "content": MESSAGE_PLAFOND})
                    continue
                compteur["outils"] += 1
                try:
                    args = json.loads(brut) if isinstance(brut, str) else (brut or {})
                except ValueError:
                    args = {}
                n = compteur["outils"]
                etape = phrase_etape(nom, args, self.outils, trace["etapes"][-1] if trace["etapes"] else None)
                trace["etapes"].append(etape)
                if on_etape:
                    # Lot B (contrat 4.1) : un dict ; le rappel ne rend rien au pipeline (G9, structurelle).
                    on_etape({"moment": "debut", "n": n, "outil": nom, "texte": etape})
                t0 = time.time()
                if nom == "chercher_connaissance":
                    res = self.outils.executer(nom, brut, etat, embed=self._embed)
                    if not res.erreur:
                        etat.sections.update({i: self.outils.corpus.par_id[i] for i in res.meta.get("sections", [])})
                else:
                    res = self.outils.executer(nom, brut, etat)
                noter_resultat(nom, res, etat, self.fil, self.metiers)
                # B74 : seules les recherches exécutées sans erreur comptent ; le profil et les erreurs sont gratuits,
                # au plus GRATUITS_MAX par message (levier `plafond_compte_tout` : l'ancien compte, tout appel compte).
                gratuit = ((nom == "mettre_a_jour_profil" or bool(res.erreur))
                           and compteur.get("gratuits", 0) < GRATUITS_MAX and _sabotage() != "plafond_compte_tout")
                cle = "gratuits" if gratuit else "recherches"
                compteur[cle] = compteur.get(cle, 0) + 1
                if nom in IDS_CITES and not res.erreur:
                    etat.profil.citer(res.ids)
                trace["outils"].append({"nom": nom, "arguments": args if args else brut, "execute": True,
                                        "ids_rendus": res.ids, "valeurs": res.valeurs, "meta": res.meta,
                                        "texte": res.texte,
                                        "erreur": res.erreur, "secondes": round(time.time() - t0, 3)})
                nb = trouve(nom, res)
                detail = {"n": n, "outil": nom, "texte": etape, "trouve": nb, "erreur": res.erreur,
                          "texte_fin": phrase_resultat(nom, res, nb)}
                trace.setdefault("etapes_detail", []).append(detail)
                if on_etape:
                    on_etape({"moment": "fin", "n": n, "trouve": nb, "erreur": res.erreur, "texte": detail["texte_fin"]})
                msgs.append({"role": "tool", "name": nom, "tool_call_id": tc.id, "content": res.texte})

    def _controler(self, texte: str, etat: EtatConversation, eleve, trace: dict) -> dict:
        """Vérification d'un brouillon : chiffres (étape 3), libellés et absences (CONTRAT-etape4, 6.1 et 6.2)."""
        v = verifier(texte, etat.valeurs, eleve)
        v["mal_nommes"] = vf.mal_nommes(texte, v["adosses"], etat.valeurs)
        motif = vf.motif_incomplet(trace["outils"])
        v["absences"] = vf.absences(texte) if motif else []
        v["motif_absence"] = motif
        if self.connaissance:
            rendues = {**etat.sections, **etat.metiers_enregistrements} if self.sources_par_lien else etat.sections
            v["citations_invalides"] = vf.citations_invalides(texte, rendues)
            v["nombres_cites"] = vf.nombres_hors_section(texte, etat.sections, etat.messages_eleve)
            v["signal_c3"] = vf.faits_non_cites(
                texte, [o.get("texte") or "" for o in trace["outils"]] + [s["texte"] for s in etat.sections.values()],
                etat.messages_eleve)
        if self.fil:
            v["suites_non_adossees"] = self._suites_non_adossees(texte, etat)
        if self.sources_par_lien:
            v.update(self._f06(texte, etat))
            v["comptes_non_adosses"] = vf.comptes_non_adosses(texte, [o.get("texte") or "" for o in trace["outils"]])
        elif self.metiers:
            v.update(self._c5(texte, etat))
        trace["verifications"].append(v)
        return v

    def _mesures_prepa(self, texte: str, etat: EtatConversation) -> dict:
        from src.v2 import prepas
        ecoles = prepas.formes_ecoles()
        return {"F9_prepa_metier": vf.prepa_metiers(texte, self.outils.lexique_metiers),
                "prepa_mene_a": vf.prepa_mene_a(texte, ecoles),
                "ecole_non_adossee": vf.ecoles_non_adossees(texte, ecoles, etat.textes_outils)}

    def _f06(self, texte: str, etat: EtatConversation) -> dict:
        """Contrôles de fait de la v0.6 (contrat Métiers v0.6, 4.2), lus contre ce que les outils ont rendu."""
        lex = self.outils.lexique_metiers
        a = vf.AnalyseC5(texte, lex, getattr(self.outils, "lexique_diplomes", None))
        couples, _ = vf.couples_et_niveaux(a, etat.metiers_couples, etat.metiers_niveaux, etat.metiers_textes)
        # F3 (b) lit les phrases SANS citation (contrat v0.6, 4.2) ; une phrase qui cite relève de F3 (a), `F3_cite`.
        couples = [x for x in couples if not vf.CITATION.search(x["phrase"])]
        return {"F2_metier": vf.metiers_non_adosses_v06(texte, lex, set(etat.metiers_rendus), etat.textes_outils),
                "F3_couple": couples, "F3_cite": vf.couples_cites_v06(a, etat.metiers_enregistrements),
                "F4_niveau": vf.niveaux_v06(a, etat.metiers_niveaux),
                "F6_sens": vf.sens_v06(texte, lex),
                "F7_voie": vf.voie_v06(a, vf.voies_reliees(etat.metiers_couples, lex)),
                "F8_temps": vf.temps_eleve(a), "absence_metier": vf.fausses_absences(texte, lex),
                "mention_inconnue": vf.mentions_inconnues(texte, self.outils.lexique_masters,
                                                          getattr(self.outils, "lexique_diplomes", None), lex)}

    def _c5(self, texte: str, etat: EtatConversation) -> dict:
        """C5 entier (contrat Métiers v0.4 à v0.5) : une analyse de la réponse, lue contre ce que l'outil metiers a rendu
        dans la conversation. Même appel au contrôle du brouillon, au nettoyage et à la garantie finale."""
        lex = self.outils.lexique_metiers
        a = vf.AnalyseC5(texte, lex, getattr(self.outils, "lexique_diplomes", None))
        minimale = set(etat.metiers_minimale)
        # Lignes de source et de sens de l'outil reprises telles quelles (ajout du code, v0.4) : elles valent pour toute
        # la réponse (contrat 14.0).
        lignes = [x for x in etat.metiers_attribution.values() if x in texte] + vf.lignes_source(texte)
        globales = set().union(*(vf.sources_citees(x) for x in lignes)) if lignes else set()
        couples, niveaux = vf.couples_et_niveaux(a, etat.metiers_couples, etat.metiers_niveaux, etat.metiers_textes)
        return {"metiers_non_adosses": vf.metiers_non_adosses(texte, lex, set(etat.metiers_rendus)),
                "formulations_interdites": vf.formulations_interdites(texte, lex) + vf.r2_v05(a),
                "sans_attribution": vf.attribution_portee(a, etat.metiers_sources, globales),
                "sans_sens": (vf.sens_portee(a, minimale, any(s in texte for s in etat.metiers_sens))
                              if etat.metiers_sens else []),
                "fausses_absences": vf.fausses_absences(texte, lex) + vf.absence_remuneration(a, etat.metiers_textes),
                "attribution_fautive": vf.sens_hors_onisep(a, minimale, set(etat.metiers_rendus))
                + vf.attributions_v05(a, etat.metiers_couples, etat.metiers_textes, minimale),
                "couples_non_rendus": couples, "niveaux_faux": niveaux,
                "voie_hors_discipline": vf.voie_hors_discipline(a), "exhaustivite": vf.exhaustivite(a),
                "temps_eleve": vf.temps_eleve(a)}

    def _suites_non_adossees(self, texte: str, etat: EtatConversation) -> list[dict]:
        """C4 (v2g) : adossée = rendue par suites, ou mention d'un master rendu dans la conversation ; en v2i, aussi un
        master écrit dans une voie d'accès Onisep rendue par metiers (ordre 2026-10-07-1423, point 2)."""
        rendues = set(etat.mentions_suites) | {self.outils.mention_de[i] for i in etat.ids_rendus
                                               if i in self.outils.mention_de}
        if self.sources_par_lien:
            voies = [e.get("texte") or "" for e in etat.metiers_enregistrements.values()
                     if e.get("relation") == "voie_acces"]
            rendues |= vf.masters_des_voies(voies, self.outils.lexique_masters)
        return vf.suites_non_adossees(texte, self.outils.lexique_masters, rendues)

    def repondre(self, message: str, etat: EtatConversation,
                 on_etape: Callable[[dict], None] | None = None, memoire: dict | None = None) -> dict:
        t0 = time.time()
        if self.memoire:
            self._ouvrir_memoire(message, etat, memoire or {})
        trace: dict = {"profil_avant": etat.profil.pour_le_modele(), "outils": [], "etapes": [], "appels_modele": [],
                       "brouillons": [], "verifications": [], "phrases_retirees": [], "plafond_atteint": False,
                       "latence_s": {}}
        if self.echeance_s:
            self._fin_tour = self.horloge() + self.echeance_s
            trace["echeance_s"] = self.echeance_s
        try:
            return self._repondre(message, etat, on_etape, trace, t0)
        except PanneModele as e:
            # Lot C, section 1.1 : la trace d'un tour en panne était perdue ; le lanceur lit `e.trace`.
            e.trace = trace
            raise
        finally:
            self._fin_tour = None
            self._catalogue_tour = None

    def _ouvrir_memoire(self, message: str, etat: EtatConversation, memoire: dict) -> None:
        """v2w : profil de départ du tour (CONTRAT-memoire 4.1), puis le contexte de la mémoire pour l'outil et la consigne.
        `memoire` : les blocs lus par `src/api/memoire.py` (valides, santé écartée), ou {} sans mémoire."""
        from src.v2 import memoire as vm
        jour = self.date_du_jour() if self.date_du_jour is not None else date_de_paris()
        d = vm.depart(memoire, etat, jour)
        etat.profil, etat.sources = d.profil, dict(d.sources)
        offerte = (memoire.get("allumee") is True and memoire.get("liste") is not None) or vm._sabotage_prop() == "liste_sans_garde"
        tour = vm.TourMemoire(d, message, etat.dernier_tour in etat.avis_surs, liste=list(memoire.get("liste") or []),
                              liste_pleine=bool(memoire.get("liste_pleine")))
        tour.liste_offerte, tour.resumes = offerte, list(memoire.get("resumes") or [])
        tour.echeances = vm.echeances_a_dire(memoire.get("echeances"), etat)
        etat.tour_memoire = tour
        self._catalogue_tour = self.catalogue_liste if offerte else self.catalogue

    def _contexte_memoire(self, etat: EtatConversation) -> dict | None:
        """Ce que le bloc de mémoire de la consigne porte (PLAN-MOTEUR 3.1 et 4 bis)."""
        tour = getattr(etat, "tour_memoire", None)
        if not self.memoire or tour is None:
            return None
        from src.v2.memoire import _affiche
        attente = []
        for p in tour.depart.en_attente:
            avant = getattr(tour.depart.profil, p["champ"], None)
            valeur = "(retiré)" if p["type"] == "retrait" else p["valeur"]
            attente.append((p["champ"], _affiche(p["valeur"] if p["type"] == "retrait" and p["valeur"] else avant), _affiche(valeur)))
        liste = []
        if tour.liste_offerte:
            par_id = getattr(self.outils, "par_id", None) or {}
            for i in tour.liste:
                if i in par_id:                          # M-F8 : un identifiant absent de la base est ignoré
                    liste.append((self._nom_formation(i), i))
        from src.v2.memoire import lignes_echeances
        return {"resumes": tour.resumes, "en_attente": attente, "liste": liste, "echeances": lignes_echeances(tour.echeances)}

    def _textes_eleve(self, etat: EtatConversation) -> list[str]:
        """Ce que le vérificateur tient pour dit par l'élève. v2w (B407) : aussi ses messages repris par l'historique après
        une perte d'état, sinon un chiffre dit avant la perte devient non adossé. Les valeurs du profil n'y sont pas : le
        vérificateur ne lit que des pourcentages, des euros, des places et des effectifs (`chiffres`, mesuré le 14/11 :
        « 14 de moyenne », « 80 km », « 16 en maths » ne sont pas des chiffres contrôlés), et le motif de B401 (PLAN-MOTEUR
        3.3) ne tient donc pas."""
        textes = list(etat.messages_eleve)
        if self.memoire:
            textes += [m.get("content") or "" for m in etat.historique if m.get("role") == "user"]
        return textes

    def _repondre(self, message: str, etat: EtatConversation, on_etape: Callable[[dict], None] | None, trace: dict,
                  t0: float) -> dict:
        historique = etat.historique[-FENETRE_HISTORIQUE:]
        etat.messages_eleve.append(message)

        # 1. filtre
        scope = self.classifieur.classify(message, history=historique or None)
        trace["filtre"] = {"label": scope.label, "via": scope.via, "reason": scope.reason}
        if self.routeur_v2j:
            trace["filtre"]["mal_etre"] = getattr(scope, "mal_etre", "aucun")
            trace["filtre"]["motifs"] = list(getattr(scope, "motifs", ()))
            trace["filtre"]["encart"] = getattr(scope, "encart", None)      # v2k (12358) : complet ou doux
        trace["latence_s"]["filtre"] = round(time.time() - t0, 2)
        if scope.label != "in_scope":
            return self._fin(message, scope.pre_written_response, etat, trace, t0, court_circuit=True)

        # 2. cerveau, puis 3. vérificateur : une réécriture (chiffres non adossés, mal nommés, absences), puis retrait
        t1 = time.time()
        eleve = chiffres_eleve(self._textes_eleve(etat))
        try:
            final = self._cerveau(message, etat, eleve, trace, on_etape, historique)
        except Echeance as e:
            if _sabotage() == "secours_absent":
                raise PanneModele(f"échéance sans secours : {e}") from e
            trace["echeance"] = {"motif": str(e)[:300], "a_s": round(time.time() - t0, 2)}
            final = self._secours(etat, trace, eleve)
        trace["latence_s"]["cerveau_et_verification"] = round(time.time() - t1, 2)
        return self._fin(message, final, etat, trace, t0)

    def _cerveau(self, message: str, etat: EtatConversation, eleve, trace: dict,
                 on_etape: Callable[[dict], None] | None, historique: list[dict]) -> str:
        # v8 (lot 1 éco-gestion, B119) : la phrase de périmètre vient des outils, calculée depuis la base.
        perimetre = getattr(self.outils, "perimetre", None)
        systeme = prompts.systeme(etat.profil.pour_le_modele(), self.prompt,
                                  perimetre.phrase() if perimetre is not None else None, memoire=self._contexte_memoire(etat))
        if self.date_du_jour is not None:
            jour = self.date_du_jour()
            trace["date_du_jour"] = jour.isoformat()
            if _sabotage() != "sans_date":
                systeme = f"{systeme}\n\n{prompts.note_date(jour)}"     # après le prompt : préfixe du cache inchangé
        msgs = [{"role": "system", "content": systeme}, *historique, {"role": "user", "content": message}]
        niveau = (trace.get("filtre") or {}).get("mal_etre", "aucun") if self.routeur_v2j else "aucun"
        if self.memoire and getattr(etat, "tour_memoire", None) is not None and niveau in ("leger", "fort"):
            # CONTRAT-memoire 5.5.1 et 7 : tour sensible, aucune proposition ni changement, et Claire ne reçoit pas le texte
            # qui lui ferait demander « je mets à jour ? » pendant une détresse.
            etat.tour_memoire.sensible = True
        if niveau != "aucun":
            from src.v2.routeur import NOTE_MODELE
            doux = (trace.get("filtre") or {}).get("encart") == "doux"
            msgs.insert(1, {"role": "system", "content": NOTE_MODELE["leger_doux" if doux else niveau]})
        compteur = {"outils": 0}
        brouillon = self._substituer_r2(self._boucle(msgs, etat, trace, compteur, on_etape), etat, trace)
        if not brouillon.strip() and _sabotage() != "vide_sans_secours":
            # Rejeu à 210 s du 02/11 (results/demo/2026-11-02-v2v-rejeu-210/, V-INF-04.1) : deux appels finis sur `length`, 16 384
            # jetons de réflexion sans texte, puis une erreur pour l'élève à 173 s, là où l'échéance de 120 s servait le secours.
            raise Echeance("réponse vide après la relance")
        trace["brouillons"].append(brouillon)
        v = self._controler(brouillon, etat, eleve, trace)
        procedure, motifs = self._consignes(v, trace)
        a_lire = self._a_lire_d_office(brouillon, etat)
        if a_lire:
            motifs.append("lecture_office")
        # Le seul endroit où le mode du vérificateur change le comportement (ordre 2026-11-02-1515, Matteo 14020 et
        # 14022) : en observation, tout ce qui précède a tourné, rien de ce qui suit n'agit.
        if self.verificateur == "observation" and _sabotage() != "observation_agit":
            return self._observer(brouillon, v, procedure, motifs, a_lire, etat, eleve, trace)
        procedure = " ".join(filter(None, [procedure, self._lire_d_office(a_lire, etat, trace)]))
        reecrire = bool(v["non_adosses"] or v["mal_nommes"] or v["absences"] or procedure)
        trace["verificateur"] = {"mode": "actif", "motifs": motifs, "reecriture": reecrire}
        final = brouillon
        if reecrire:
            msgs += [{"role": "assistant", "content": brouillon},
                     {"role": "user", "content": message_reecriture(v["non_adosses"], v["mal_nommes"], v["absences"],
                                                                    v["motif_absence"], procedure)}]
            final = self._substituer_r2(self._boucle(msgs, etat, trace, compteur, on_etape), etat, trace)
            trace["brouillons"].append(final)
            v2 = self._controler(final, etat, eleve, trace)
            final = self._nettoyer(final, v2, etat, eleve, trace, absences=True)
        elif self.metiers and not self.sources_par_lien:
            # Sans réécriture, le brouillon passe quand même par le nettoyage, qui n'y retire rien (tout relevé à
            # retirer aurait déclenché la réécriture) et y ajoute la source et le sens omis.
            final = self._nettoyer(brouillon, v, etat, eleve, trace, absences=False)
        return final

    def _consignes(self, v: dict, trace: dict) -> tuple[str, list[str]]:
        """Ce que les contrôles d'un brouillon demandent à la réécriture, hors lecture d'office : la consigne jointe au
        message de réécriture (citations, suites, F06, comptes, C5), et le nom de chaque contrôle qui la déclenche."""
        motifs = [m for m, k in (("chiffres_non_adosses", "non_adosses"), ("libelles", "mal_nommes"),
                                 ("absences", "absences")) if v[k]]
        procedure = ((vf.message_citations_v06(v["citations_invalides"]) if self.sources_par_lien
                      else vf.message_citations(v["citations_invalides"], v["nombres_cites"]))
                     if self.connaissance else "")
        if procedure:
            motifs.append("citations")
        if self.fil:
            suites = vf.message_suites(v["suites_non_adossees"])
            procedure = " ".join(filter(None, [procedure, suites]))
            # F3 (demande de Jarvis, 04/10) : la réécriture déclenchée par C4 se compte à part.
            trace["c4_declenche"] = bool(suites)
            trace["c4_seul"] = bool(suites) and not (v["non_adosses"] or v["mal_nommes"] or v["absences"]
                                                    or v.get("citations_invalides") or v.get("nombres_cites"))
            if suites:
                motifs.append("suites")
        if self.sources_par_lien:
            f06, comptes = vf.message_v06(v), vf.message_comptes(v.get("comptes_non_adosses", []))
            procedure = " ".join(filter(None, [procedure, f06, comptes]))
            trace["f06_declenche"] = sorted(k for k in vf.F06_REECRIT if v.get(k))
            motifs += trace["f06_declenche"] + (["comptes"] if comptes else [])
        elif self.metiers:
            # v0.5 (décision de Jarvis du 06/10) : source ou sens absents sont des OMISSIONS, complétées par le code
            # (ligne de source, phrase de sens rendues par l'outil, v0.4) sans réécriture ; la réécriture reste réservée
            # aux affirmations fausses ou interdites. Mesure : passe 1, 1 réécriture évitée sur 12 (Q6.1).
            c5 = " ".join(filter(None, [
                vf.message_metiers(v["metiers_non_adosses"], v["formulations_interdites"], v["fausses_absences"],
                                   [], [], v["attribution_fautive"]),
                vf.message_metiers_v05(v["couples_non_rendus"], v["niveaux_faux"], v["voie_hors_discipline"],
                                       v["exhaustivite"], v["temps_eleve"])]))
            procedure = " ".join(filter(None, [procedure, c5]))
            trace["c5_declenche"] = bool(c5)
            if c5:
                motifs.append("C5")
        return procedure, motifs

    def _observer(self, brouillon: str, v: dict, procedure: str, motifs: list[str], a_lire: list[str],
                  etat: EtatConversation, eleve, trace: dict) -> str:
        """Mode observation (ordre 2026-11-02-1515, décision de Matteo 14020 et 14022) : le brouillon est servi tel quel,
        sans appel au modèle ni lecture de fiche. `trace["verificateur"]` note ce que le mode actif en aurait fait :
        - `reecriture`, `motifs` : la réécriture qu'il aurait demandée, et les contrôles qui la déclenchent ;
        - `consigne` : le message qui serait parti au modèle (sans le texte des fiches de la lecture d'office, non lues) ;
        - `lecture_office` : les fiches que le code aurait lues (`_lire_d_office`) ;
        - `phrases_a_retirer` : les phrases que le nettoyage retirerait du texte servi. En actif, le nettoyage porte sur le
          second brouillon ; ici, il n'y en a pas : c'est le texte servi qui est mesuré."""
        a_retirer = self._phrases_a_retirer(brouillon, v, absences=True)
        retirees = retirer_phrases(brouillon, etat.valeurs, eleve, a_retirer)[1] if v["non_adosses"] or a_retirer else []
        consigne = (message_reecriture(v["non_adosses"], v["mal_nommes"], v["absences"], v["motif_absence"], procedure)
                    if motifs else "")
        trace["verificateur"] = {"mode": "observation", "motifs": motifs, "reecriture": bool(motifs),
                                 "consigne": consigne, "lecture_office": a_lire, "phrases_a_retirer": retirees}
        return brouillon

    def _a_lire_d_office(self, brouillon: str, etat: EtatConversation) -> list[str]:
        """M5 : les formations désignées par le brouillon, rendues par un outil mais jamais lues (déclencheur : voir
        `DETAIL_DEMANDE`), au plus LECTURE_OFFICE_MAX. Ne lit rien."""
        if not self.lecture_office or _sabotage() == "lecture_office_absente":
            return []
        chiffres = {v.get("id") for v in etat.valeurs}
        detail = bool(DETAIL_DEMANDE.search(" ".join(etat.messages_eleve)))
        ids = [i for i in dict.fromkeys(des.ecrits(brouillon)) if i in etat.ids_rendus and i not in etat.ids_lus
               and (detail or i not in chiffres)]
        return ids[:LECTURE_OFFICE_MAX]

    def _lire_d_office(self, ids: list[str], etat: EtatConversation, trace: dict) -> str:
        """M5 : le code lit ces fiches en détail. Rend le message à joindre à la réécriture, ou une chaîne vide."""
        if not ids:
            return ""
        t0 = time.time()
        args = {"ids": ids, "detail": True}
        res = self.outils.executer("lire_fiche", json.dumps(args), etat)
        noter_resultat("lire_fiche", res, etat, self.fil, self.metiers)
        trace["outils"].append({"nom": "lire_fiche", "arguments": args, "execute": True, "par_le_code": True,
                                "ids_rendus": res.ids, "valeurs": res.valeurs, "meta": res.meta, "texte": res.texte,
                                "erreur": res.erreur, "secondes": round(time.time() - t0, 3)})
        trace["lecture_office"] = ids
        return "" if res.erreur else MESSAGE_LECTURE_OFFICE.format(texte=res.texte)

    def _substituer_r2(self, texte: str, etat: EtatConversation, trace: dict) -> str:
        """Table fermée de substitutions R2 (contrat Métiers 17, validée par Jarvis le 06/10), AVANT les contrôles : les
        contrôles et le secours voient le texte substitué ; chaque substitution est inscrite dans la trace."""
        if not self.metiers or self.sources_par_lien:
            return texte
        from src.v2.metiers import SOURCE_FICHES
        texte, subs = vf.substituer_r2(texte, SOURCE_FICHES in etat.metiers_attribution, set(etat.metiers_minimale),
                                       self.outils.lexique_metiers)
        if subs:
            trace.setdefault("substitutions_r2", []).extend(subs)
        return texte

    def _nettoyer(self, texte: str, v: dict, etat: EtatConversation, eleve, trace: dict, absences: bool) -> str:
        """Retrait des phrases que le vérificateur rejette après la réécriture (chiffres non adossés, mal nommés, et
        absences si RETIRER_ABSENCE) : le traitement du 2e brouillon, repris tel quel pour le secours."""
        a_retirer = self._phrases_a_retirer(texte, v, absences)
        if absences:
            trace["absences_gardees"] = [] if RETIRER_ABSENCE else v["absences"]
        if v["non_adosses"] or a_retirer:
            texte, retirees = retirer_phrases(texte, etat.valeurs, eleve, a_retirer)
            if self.metiers and not self.sources_par_lien:
                texte = vf.titres_orphelins(texte)       # un sous-titre resté seul avec sa source part aussi
            trace["phrases_retirees"] = retirees
            if not texte.strip():
                texte = REPONSE_VIDE
        if self.metiers and not self.sources_par_lien:
            # Contrat Métiers v0.4, 6.5 (et v0.4 bis, 11562) : la source et la phrase de sens sont celles que l'outil a
            # rendues, reprises telles quelles (« formation minimale »), jamais rédigées ici. Les phrases « suffisante »
            # sont retirées juste avant : une réponse ne porte jamais les deux.
            from src.v2.metiers import SOURCE_FICHES
            ajout, c5 = [], self._c5(texte, etat)
            for x in c5["sans_attribution"]:
                for sid in etat.metiers_sources.get(x["noeud"], []):
                    ligne = etat.metiers_attribution.get(sid if sid == SOURCE_FICHES else f"{sid}|{x['noeud']}")
                    if ligne and ligne not in ajout:
                        ajout.append(ligne)
            if ajout:
                trace["attribution_ajoutee"] = True
            if c5["sans_sens"]:
                ajout += etat.metiers_sens
                trace["sens_ajoute"] = True
            # Un « métiers accessibles » posé par la table R2 n'est jamais laissé sans source : si aucune ligne de source
            # de la réponse ne cite l'Onisep, le code ajoute celle de l'outil (condition de Jarvis du 06/10).
            ligne = etat.metiers_attribution.get(SOURCE_FICHES)
            if (any(s["regle"] == "T1" for s in trace.get("substitutions_r2", [])) and ligne and ligne not in ajout
                    and ligne not in texte and not any("onisep" in vf._sans_accents(x) for x in vf.lignes_source(texte))):
                ajout.append(ligne)
                trace["attribution_ajoutee"] = True
            if ajout:
                texte = texte.rstrip() + "\n\n" + " ".join(ajout)
        return texte

    def _phrases_a_retirer(self, texte: str, v: dict, absences: bool) -> set[str]:
        """Les phrases que le nettoyage retire en plus de celles qui portent un chiffre non adossé (celles-là, c'est
        `retirer_phrases` qui les trouve). Ne retire rien : `_nettoyer` les retire, `_observer` les note."""
        a_retirer = {ph for c in v["mal_nommes"] for ph in vf.phrases_portant(c)}
        if self.connaissance:
            # C1 toujours, C2 tant que C2_REECRIT (CONTRAT-etape6, 5.3) : phrases retirées après la réécriture.
            a_retirer |= vf.phrases_a_retirer_procedure(v.get("citations_invalides", []), v.get("nombres_cites", []))
        if self.fil:
            a_retirer |= vf.phrases_a_retirer_suites(v.get("suites_non_adossees", []))
        if self.sources_par_lien:
            a_retirer |= vf.phrases_a_retirer_metiers([x for k in vf.F06_RETIRE for x in v.get(k, [])])
            a_retirer |= {c["phrase"] for c in v.get("comptes_non_adosses", [])}
        elif self.metiers:
            a_retirer |= vf.phrases_a_retirer_metiers([x for k in RETIRES_C5 for x in v.get(k, [])])
        if absences and RETIRER_ABSENCE:
            a_retirer |= set(v["absences"])
        if self.metiers and a_retirer:
            # v0.5 (passe 1 du 06/10) : la phrase qui commente une phrase retirée part avec elle.
            a_retirer |= vf.phrases_dependantes(texte, a_retirer)
        return a_retirer

    def _secours(self, etat: EtatConversation, trace: dict, eleve) -> str:
        """Réponse de secours à l'échéance (lot C, section 1.2, P3), sans aucun appel au modèle :
        - un brouillon existe (échéance pendant la réécriture) : il est rendu, nettoyé comme un 2e brouillon ;
        - sinon, les fiches lues dans ce tour, avec le libellé de l'outil, la portée et l'année de chaque chiffre ;
        - sinon, la phrase fixe et l'invitation seulement.
        Chaque chiffre vient d'un outil : la garantie des chiffres tient par construction, et `_fin` la recompte."""
        if trace["brouillons"]:
            trace["secours"] = "brouillon"
            return self._nettoyer(trace["brouillons"][0], trace["verifications"][0], etat, eleve, trace, absences=False)
        lues: dict[str, list[dict]] = {}
        for o in trace["outils"]:
            if o["nom"] in ("lire_fiche", "comparer") and o.get("execute") and not o.get("erreur"):
                for v in o.get("valeurs") or []:
                    lues.setdefault(v["id"], []).append(v)
        lignes = []
        for id_ in list(lues)[:SECOURS_MAX_FORMATIONS]:
            lignes.append(f"- **{self._nom_formation(id_)}**")
            lignes += [f"  - {x}" for x in _chiffres_du_secours(lues[id_])]
        if lignes:
            trace["secours"] = "fiches"
            trace["secours_ids"] = list(lues)[:SECOURS_MAX_FORMATIONS]   # désignées par le code (contrat 1.3)
            return "\n".join([SECOURS_TETE, "", *lignes, "", SECOURS_FIN])
        trace["secours"] = "vide"
        return f"{SECOURS_RIEN} {SECOURS_FIN}"

    def _nom_formation(self, id_: str) -> str:
        f = (getattr(self.outils, "par_id", None) or {}).get(id_)
        if not f:
            return id_
        return ", ".join(filter(None, [f.get("intitule"), f.get("etablissement"), f.get("commune")]))

    def _fin(self, message: str, reponse: str, etat: EtatConversation, trace: dict, t0: float,
             court_circuit: bool = False) -> dict:
        eleve = chiffres_eleve(self._textes_eleve(etat))
        vfin = verifier(reponse, etat.valeurs, eleve)
        vfin["mal_nommes"] = vf.mal_nommes(reponse, vfin["adosses"], etat.valeurs)
        vfin["absences"] = vf.absences(reponse) if vf.motif_incomplet(trace["outils"]) else []
        trace["verification_finale"] = vfin
        trace["garantie_adosses"] = not vfin["non_adosses"]
        if self.sources_par_lien:     # B34 : tracé sur la réponse finale
            vfin["comptes_non_adosses"] = vf.comptes_non_adosses(reponse, [o.get("texte") or "" for o in trace["outils"]])
        if self.connaissance:
            # Garanties recomptées sur le texte cité, puis rendu des citations en sources lisibles (E6-4 = a).
            rendues = {**etat.sections, **etat.metiers_enregistrements} if self.sources_par_lien else etat.sections
            vfin["citations_invalides"] = vf.citations_invalides(reponse, rendues)
            vfin["nombres_cites"] = vf.nombres_hors_section(reponse, etat.sections, etat.messages_eleve)
            trace["garantie_citations"] = not vfin["citations_invalides"]
            trace["reponse_citee"] = reponse
            trace["citations"] = [i for i, _ in vf.citations(reponse)]
            if self.sources_par_lien:
                reponse, trace["sources_procedures"], trace["sources_metiers"] = vf.rendre_citations_v06(
                    reponse, etat.sections, self.outils.corpus.sources, etat.metiers_enregistrements, message)
            else:
                reponse, trace["sources_procedures"] = vf.rendre_citations(reponse, etat.sections,
                                                                            self.outils.corpus.sources)
            trace["repli_lexical"] = sum(1 for o in trace["outils"] if (o.get("meta") or {}).get("repli_lexical"))
        if self.fil:
            vfin["suites_non_adossees"] = self._suites_non_adossees(reponse, etat)
            trace["garantie_suites"] = not vfin["suites_non_adossees"]
            trace["suites_nommees"] = [x["mention"] for x in vf.suites_nommees(reponse, self.outils.lexique_masters)]
        if self.sources_par_lien:
            vfin.update(self._f06(trace.get("reponse_citee", reponse), etat))
            # Lot prépas (D3, Matteo 11998) : relevés de mesure, sur la réponse finale seulement ; ni réécriture, ni
            # retrait, ni garantie (vf.PREPA_MESURES).
            vfin.update(self._mesures_prepa(trace.get("reponse_citee", reponse), etat))
            # v0.6 (contrat 4.2) : aucun relevé actif ne reste ; la garantie ne prétend rien sur ce qu'aucun contrôle
            # ne voit (contrat 4.3).
            trace["garantie_metiers"] = not any(vfin[k] for k in vf.F06_REECRIT)
            trace["metiers_nommes"] = [x["metier"] for x in vf.metiers_nommes(reponse, self.outils.lexique_metiers)]
            if not court_circuit:   # un texte figé (crise, hors sujet) ne reçoit pas de source (banc v2j du 13/10)
                reponse = self._source_onisep(reponse, trace)
            if _sabotage() != "sources_doublees":
                reponse = vf.fusionner_sources(reponse)
        elif self.metiers:
            vfin.update(self._c5(reponse, etat))
            # v0.5 (contrat 14.2) : la garantie couvre tous les relevés de C5, couples, niveaux et temps compris.
            trace["garantie_metiers"] = not any(vfin[k] for k in (*RETIRES_C5, "sans_attribution", "sans_sens"))
            trace["metiers_nommes"] = [x["metier"] for x in vf.metiers_nommes(reponse, self.outils.lexique_metiers)]
        reponse = self._designer(reponse, etat, trace)
        affichee, aide = reponse, None
        if self.routeur_v2j and not court_circuit:
            # Après toute vérification et tout rendu : l'aide n'est ni vérifiée ni réécrite, et l'historique rejoué au
            # modèle ne la contient pas (il ne la recopierait pas au tour suivant).
            from src.v2.routeur import champ_aide, placer_aide, registre
            niveau = (trace.get("filtre") or {}).get("mal_etre", "aucun")
            type_encart, reg = (trace.get("filtre") or {}).get("encart") or "complet", registre(message)
            affichee, aide = placer_aide(reponse, niveau, type_encart, reg), champ_aide(niveau, type_encart, reg)
            trace["aide"] = aide
        trace["court_circuit"] = court_circuit
        trace["profil_apres"] = etat.profil.pour_le_modele()
        trace["ids_rendus_conversation"] = list(etat.ids_rendus)
        trace["latence_s"]["total"] = round(time.time() - t0, 2)
        etat.historique += [{"role": "user", "content": message}, {"role": "assistant", "content": reponse}]
        sources = {}
        for c in vfin["adosses"]:
            for p in c["porteurs"]:
                sources.setdefault((p["id"], p["source_id"]), {"id": p["id"], "source_id": p["source_id"]})
        out = {"reponse": affichee, "sources": list(sources.values()), "trace": trace}
        if self.routeur_v2j:
            out["aide"] = aide
        return out


    def _source_onisep(self, reponse: str, trace: dict) -> str:
        """Contrat v0.6, 3.3 : un métier nommé sans aucune citation de l'Onisep fait ajouter la ligne de l'Onisep à la
        liste des sources (une entrée de liste, jamais une phrase de la prose). Levier `source_onisep_absente`."""
        from src.v2 import metiers as mt
        if not trace.get("metiers_nommes") or vf._sabotage() == "source_onisep_absente":
            return reponse
        met = trace.setdefault("sources_metiers", [])
        if any(x["source_id"] == mt.SOURCE_FICHES for x in met):
            return reponse
        lib, url, lic = self.outils.base.con.execute("SELECT libelle, url, licence FROM source WHERE source_id = ?",
                                                     (mt.SOURCE_FICHES,)).fetchone()
        met.append({"source_id": mt.SOURCE_FICHES, "url": url, "nom": "Onisep", "titre": f"{lib}, licence {lic}"})
        trace["source_onisep_ajoutee"] = True
        ligne = vf.ligne_source_leger({"id": mt.SOURCE_FICHES, "libelle": lib, "licence": lic}, citee=False)
        return reponse.rstrip() + ("\n" if "\n\nSources :\n" in reponse else "\n\nSources :\n") + ligne

    def _designer(self, reponse: str, etat: EtatConversation, trace: dict) -> str:
        """Lot B (contrat 1.3) : formations désignées par le texte final, puis marqueurs retirés. Rend le texte affiché.
        Secours « fiches » : le code désigne les fiches lues (aucun texte du modèle). Court-circuit : rien."""
        source = reponse
        if des._sabotage() == "designation_du_brouillon" and trace.get("brouillons"):
            source = trace["brouillons"][0]
        connus = getattr(self.outils, "par_id", None)
        d = des.designer(source, etat.ids_rendus, set(connus) if connus else None)
        trace["reponse_designee"] = reponse
        trace["designees"], trace["designations_invalides"] = d["valides"], d["invalides"]
        trace["designees_par"] = "modele"
        if trace.get("secours") == "fiches":
            trace["designees"], trace["designees_par"] = list(trace.get("secours_ids") or []), "secours"
        trace["tableaux_designes"] = des.tableaux_designes(reponse, trace["designees"])
        garde = set(trace["designees"])
        trace["valeurs_designees"] = [v for v in etat.valeurs if v.get("id") in garde]
        # R1 (lot rendu propre, D1 b) : un marqueur valide à la place d'un nom devient le nom de sa carte.
        par_id = getattr(self.outils, "par_id", None) or {}
        return des.retirer(reponse, {i: des.nom_carte(par_id[i]) for i in trace["designees"] if i in par_id})


def resume_verificateur(trace: dict) -> dict | None:
    """Ce que le journal d'un tour garde du vérificateur (ordre 2026-11-02-1515) : des noms de contrôles et des comptes,
    jamais du texte (CONTRAT-interface-v2, section 6 : ni la question ni la réponse). None quand aucun brouillon n'a été
    contrôlé (court-circuit, échéance avant le premier brouillon).
    - `reecriture`, `retraits` : en actif, ce qui a été fait ; en observation, ce qui l'aurait été (retraits comptés
      sur le texte servi) ;
    - `lecture_office` : fiches lues par le code (actif) ou qu'il aurait lues (observation) ;
    - `citation_invalide_servie` : citations `[[id]]` qu'aucun outil n'a rendues, restées dans le texte servi (relevé
      C1 de la vérification finale). Le rendu efface ces marqueurs, la phrase part sans source : c'est la protection
      que l'observation abandonne, comptée à part à la demande de Jarvis (point d'étape du 02/11)."""
    v = trace.get("verificateur")
    if not v:
        return None
    observation = v["mode"] == "observation"
    lues = v["lecture_office"] if observation else trace.get("lecture_office") or []
    retraits = v["phrases_a_retirer"] if observation else trace.get("phrases_retirees") or []
    return {"mode": v["mode"], "reecriture": v["reecriture"], "motifs": list(v["motifs"]), "retraits": len(retraits),
            "lecture_office": len(lues),
            "citation_invalide_servie": len((trace.get("verification_finale") or {}).get("citations_invalides") or [])}


def _chiffres_du_secours(valeurs: list[dict]) -> list[str]:
    """Une ligne par notion, la plus récente : « libellé (année ou portée) : valeur ». La portée nationale est dite
    (vérificateur de libellé, CONTRAT-etape4 6.1) ; le libellé est celui de l'outil, période comprise."""
    par_notion: dict[str, tuple[str, dict]] = {}
    for v in valeurs:
        notion, _, annee = v["cle"].partition("@")
        if notion not in par_notion or annee > par_notion[notion][0]:
            par_notion[notion] = (annee, v)
    out = []
    paire = _insertion_a_paire(par_notion)
    for notion, (annee, v) in par_notion.items():
        if paire is not None and notion.startswith("insertion."):
            if paire not in out:
                out.append(paire)                   # à la place de la première ligne d'insertion, une seule fois
            continue
        precision = ", ".join(filter(None, ["national" if v.get("portee") == "nationale" else None, annee or None]))
        libelle = v.get("libelle") or notion
        out.append(f"{libelle}" + (f" ({precision})" if precision else "") + f" : {vf._fmt(v['valeur'], v['unite'])}")
    return out


def _insertion_a_paire(par_notion: dict) -> str | None:
    """B415 (15/11) : quand la ligne d'insertion porte sortants ET poursuivants, le secours l'écrit comme l'outil, en une
    ligne, par la même fonction (`outils._chiffres_insertion`, libellé accepté par Matteo en 11372) : le taux d'emploi
    garde sa population. Avant : taux puis effectifs sur des lignes à part (39 phrases distinctes du secours relevées sur
    les bancs v2, mesure à blanc du 15/11, `docs/memoire/mesures/MESURE-B415.md` de feat/memoire-eleve). None sans
    paire, avec une portée (prédécesseur, national) ou sans libellé : le secours d'avant."""
    from src.v2.outils import _chiffres_insertion
    ins = {n: v for n, (_, v) in par_notion.items() if n.startswith("insertion.")}
    # Relecture d'affichage V3b, point 2 (option A, Matteo 15782) : lire_fiche déclare les trois parts et l'effectif suivi
    # au lieu du taux à 12 mois et des poursuivants ; le secours les écrit par la même fonction.
    parts = {f"insertion.part_{k}" for k in ("emploi_salarie_fr", "poursuite", "autre")} | {"insertion.diplomes_suivis"}
    if parts <= set(ins):
        cle_libelle = "insertion.diplomes_suivis"
    elif {"insertion.effectif_sortants", "insertion.effectif_poursuivants"} <= set(ins):
        cle_libelle = "insertion.effectif_sortants"
    else:
        return None
    if any(v.get("portee") not in (None, "formation") for v in ins.values()):
        return None
    libelle = ins[cle_libelle].get("libelle") or ""
    if " (" not in libelle or not libelle.endswith(")"):
        return None
    lg = {n.split(".", 1)[1]: v["valeur"] for n, v in ins.items()}
    return "Insertion" + libelle[libelle.index(" ("):] + " : " + " ; ".join(_chiffres_insertion(lg))
