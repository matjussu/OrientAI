"""Fournisseur du cerveau : Mistral ou Scaleway, Mistral en secours appel par appel (ordre 2026-10-20-1015, go de Matteo
13095, périmètre 13096).

Pourquoi : banc du 20/10 (`_orientai-ref/diagnostic-latence-2026-10-20/RAPPORT-mistral-scaleway.md`), le même GLM 5.3
servi par Scaleway a répondu en 27,2 s de médiane contre 48,7 s chez Mistral, 0 échec sur 12 contre 2. Seul le cerveau
change de fournisseur : le filtre (mistral-small) et l'embedding (mistral-embed) n'existent que chez Mistral et y restent.

Choix par `ORIENTIA_CERVEAU` (`mistral` par défaut, ou `scaleway`), lu une fois au démarrage. En `mistral`, le service
construit exactement le client d'avant (`ClientCompte` autour du SDK Mistral) : fusionner ce code ne change rien.

Inversion (ordre 2026-11-24-0720, avenant de Jarvis, go de Matteo 15952 et 15963) : `ORIENTIA_CERVEAU=mistral` avec
`ORIENTIA_CERVEAU_SECOURS=scaleway` sert le cerveau chez Mistral et rejoue chez Scaleway un appel refusé, appel par
appel, par la même règle de bascule dans l'autre sens. Pourquoi : coût par question 0,042 USD chez Mistral contre
0,106 chez Scaleway, aux mêmes jetons (161 tours de la v2w, 15 au 21/11, cache de Mistral remisé à 75 % de l'entrée ;
BACKLOG B683). Sans `ORIENTIA_CERVEAU_SECOURS`, rien ne change (garantie B4).

B685 (ordre 2026-11-24-1805) : sous Mistral principal avec Scaleway en secours, le cerveau chez Mistral passe lui aussi
en flux (`src/api/flux_mistral.py`) : aucun octet pendant `SILENCE_S` lève `FournisseurMuet`, un débit sous le minimum
sur une fenêtre entière lève `FournisseurLent`, et les deux basculent chez Scaleway. **Bascule collante** : après une
bascule pour silence ou lenteur, les appels suivants du même tour vont directement chez le secours, sans réessayer le
principal (la lenteur du 24/11 a duré de 13h55 à 14h20 au banc de Claudette 1, avec jusqu'à trois appels lents dans la
même question ; `docs/fiabilite/b685/MESURE.md`). Les 429 et 5xx gardent la règle appel par appel.

Bascule (section 5 du rapport) : un appel au cerveau ne garde aucun état chez le fournisseur, on renvoie toute la
conversation à chaque fois ; un appel refusé par Scaleway est donc rejoué tel quel chez Mistral, dans le même appel du
pipeline. On bascule sur une erreur HTTP de `STATUTS_BASCULE` ou une erreur réseau. Jamais sur un dépassement de temps
(règle P1 du lot C, `src/v2/pipeline.py` : même demande, même emballement) ni sur un 400 ou un 422 (la demande est la
nôtre : l'autre fournisseur la refuserait aussi, et la bascule cacherait le défaut).

B172 (ordre 2026-10-27-1515, amendement de P1, `docs/fiabilite/b172/CONTRAT-P1-amendement.md`) : l'appel à Scaleway
passe en flux (`src/api/flux_scaleway.py`), et un fournisseur qui ne rend AUCUN octet pendant `SILENCE_S` lève
`FournisseurMuet`, qui bascule : ce n'est pas un emballement, rien n'est écrit. Un flux qui écrit jusqu'à l'échéance
reste un dépassement de temps, sans bascule. Panne du 27/10, 11h00-11h34 : chaque tour attendait 120 s pour un secours
vide.

Le pipeline contrôle que le modèle rendu est celui demandé (`glm-5.3` en mode Scaleway). Quand Mistral sert le secours,
ce client fait le même contrôle avec le nom de Mistral (`zai-glm-5-3`), puis présente la réponse sous le nom demandé ;
le fournisseur réel de chaque appel est relevé à part (`Releve.fournisseurs`, journal du tour) et le comptage des jetons
se fait sous le nom réel de chaque fournisseur (`cout_usd` au bon tarif).

Leviers de falsification (règle 9), `ORIENTIA_SABOTAGE_CERVEAU`, jamais posés en prod (`/health` les montre et le
canary rougit) :
- `scaleway_en_panne` : chaque appel à Scaleway rend un 503 simulé, avant tout réseau (exerce la vraie bascule) ;
- `mistral_en_panne` : chaque appel au cerveau chez Mistral principal rend un 503 simulé, avant tout réseau (inversion) ;
- `bascule_absente` : l'erreur du fournisseur principal remonte telle quelle au lieu de basculer ;
- `depassement_rejoue` : un dépassement de temps chez le principal bascule aussi (viole P1) ;
- `modele_secours_non_controle` : le nom du modèle rendu par le secours n'est plus contrôlé ;
- `appel_sans_cache` : l'entrée d'un appel abouti perd son cache (journal par appel, ordre 2026-10-26-1100) ;
- `appel_non_journalise` : un appel abouti chez le principal n'écrit pas son entrée ;
- `silence_ignoree` : le silence de Scaleway n'est plus surveillé, l'appel attend l'échéance sans basculer (B172) ;
- `silence_mistral_ignore` : le silence de Mistral principal n'est plus surveillé (B685) ;
- `lenteur_ignoree` : le débit de Mistral principal n'est plus contrôlé, l'appel lent attend l'échéance (B685) ;
- `bascule_non_collante` : après une bascule pour silence ou lenteur, l'appel suivant du tour réessaie le principal ;
- `pause_comptee`, `controle_apres_fin`, `plancher_reel_ignore`, `seuil_d_avant` : voir `src/api/flux_mistral.py` ;
- `collant_garde_apres_echec` : un secours qui échoue garde quand même le reste du tour (relecture du 24/11, point 3).

Journal par appel (ordre 2026-10-26-1100, go de Matteo 13470) : chaque entrée de `Releve.fournisseurs` porte aussi les
jetons de la réponse (`comptage.detail_appel` : entree, cache, sortie, raisonnement, fin, et cache_cree chez Scaleway).
Le journal du tour la reprend dans son champ `appels` (`src/api/v2.py`, `_journal`).

Relance du principal avant la bascule (lot 2, ordre 2026-12-03-0027, décision de Matteo 16379, option 1 de
`docs/fiabilite/lot2-secours/CONCEPTION.md`) : sous `ORIENTIA_CERVEAU_RELANCE=1` et Mistral principal, un appel muet ou
lent (`collante`) repart UNE fois chez Mistral, avec ce qui reste de son délai, avant de basculer. La bascule collante
n'est posée qu'après l'échec de la relance. Un refus HTTP ou une erreur réseau (panne franche) bascule tout de suite,
sans relance ; un dépassement de temps ne relance ni ne bascule (P1). Interrupteur éteint par défaut (absent ou `0`) :
le code d'avant, à l'identique, journal et `/health` compris. Pourquoi : le 01/12, 22 bascules, 175 s de médiane par
tour basculé contre 56 s sans ; gain ESTIMÉ sur papier à 150 s si la relance repart 3 fois sur 4 (rejeu de la
conception, section 1.4). **Non établi** : que la même demande, relancée tout de suite, reparte (conception, section
1.5) ; seul un épisode de pannes interrupteur allumé le mesurera, par l'entrée `relance` du journal.
Leviers : `relance_absente` (l'interrupteur allumé ne relance pas), `relance_sans_borne` (relance tant qu'il reste du
temps, au lieu d'une fois).

Correction (ordre 2026-12-03-1045, décision de Matteo 16445 : éteindre, corriger avant de rallumer). Premier cas réel le
03/12 vers 10h35 (`<CLAIRIERE_REF>/controle-trace-2026-12-03/journal_controle.txt`) : un appel LENT détecté à 75,6 s,
relancé, la relance lente aussi, détectée à 83,7 s ; il restait 5,5 s à Scaleway, coupé, tour à 211,6 s, secours
« fiches ». Sans relance, Scaleway aurait eu 89,1 s. La conception comptait une relance ratée « au moins 15 s » : vrai
pour un muet, faux pour un lent, que le débit ne juge qu'après 20 s actives ou 60 s réelles, et parfois bien plus tard.
Règle corrigée (`ClientCerveau.relance_permise`) :
- relance après un SILENCE seulement (`FournisseurMuet`) ; une lenteur (`FournisseurLent`) bascule tout de suite, comme
  interrupteur éteint ;
- la relance ne reçoit comme délai que ce qui reste APRÈS la réserve du secours (`RESERVE_SECOURS_S`) et la marge du
  transport (`SILENCE_S`) ; sous `SILENCE_S` de budget, pas de relance. Ratée de n'importe quelle façon (muette, lente,
  ou coupée par ce délai, qui alors bascule au lieu de remonter : c'est notre plafond, pas l'échéance du tour), elle
  laisse au secours au moins la réserve.
Rejeu sur les 22 bascules du 01/12 et le cas du 03/12 : `docs/fiabilite/lot2-secours/rejeu_regle_reserve_sortie.txt`.
Leviers : `relance_sur_lenteur` (un lent est relancé), `reserve_ignoree` (la relance reçoit tout le reste du délai, sans
condition ni plafond), `relance_d_avant` (les deux : la règle de #384, celle du 03/12).
"""
from __future__ import annotations

import os
import time
from typing import Any, Callable

import httpx

SERVEUR_SCALEWAY = "https://api.scaleway.ai"
# Nom du même GLM 5.3 chez Scaleway, rendu tel quel dans `r.model` (sonde du 20/10, `sondes/sonde_sdk_scaleway.py`).
MODELE_SCALEWAY = "glm-5.3"
FOURNISSEURS = ("mistral", "scaleway")
# 423 : « modèle bloqué », rendu par Scaleway le 20/10 au matin avant le déblocage du compte. 401 et 403 : une clé
# refusée chez Scaleway ne doit pas priver l'élève de réponse quand Mistral peut la donner (ajout à la liste de l'ordre,
# signalé à Jarvis au point d'étape). 402, 404 et 410 : compte Scaleway impayé ou supprimé (ordre
# 2026-11-24-0720, avenant de Jarvis du 24/11 au matin : facture d'octobre en échec de prélèvement, suppression des
# ressources annoncée par Scaleway pour le 24/11). Le code qu'ils rendraient alors n'est pas établi : les trois couvrent
# les réponses plausibles, sans appel réel pour le vérifier. Choix arbitré par Jarvis le 24/11 : un 404 venu de notre
# côté (nom de modèle faux) bascule lui aussi chez Mistral sans erreur pour l'élève ; il reste visible dans le journal
# du tour (`echec` = « HTTP 404 » dans `Releve.fournisseurs`), et l'élève a sa réponse au lieu d'une panne.
STATUTS_BASCULE = frozenset({401, 402, 403, 404, 410, 423, 429})
SABOTAGES = ("scaleway_en_panne", "mistral_en_panne", "bascule_absente", "depassement_rejoue",
             "modele_secours_non_controle", "appel_sans_cache", "appel_non_journalise", "silence_ignoree",
             "silence_mistral_ignore", "lenteur_ignoree", "bascule_non_collante", "pause_comptee",
             "controle_apres_fin", "collant_garde_apres_echec", "plancher_reel_ignore", "relance_absente",
             "relance_sans_borne", "relance_sur_lenteur", "reserve_ignoree", "relance_d_avant", "seuil_d_avant")
# Secours permis sous un cerveau Mistral (ordre 2026-11-24-0720). Sous Scaleway, le secours est toujours Mistral.
SECOURS_PERMIS = ("scaleway",)


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_CERVEAU") or None
    return s if s in SABOTAGES else None


def choix() -> dict:
    """Le fournisseur demandé par `ORIENTIA_CERVEAU` et celui qui sert vraiment, puis le secours. Une valeur inconnue ou une
    clé Scaleway absente ne coupe pas le service : Mistral sert, et `anomalie` le dit (`/health`, le canary rougit).

    `secours` : sous Scaleway, toujours Mistral ; sous Mistral, `ORIENTIA_CERVEAU_SECOURS` (absente : aucun secours, le
    client d'avant, B4). Un secours demandé mais impossible (valeur inconnue, clé absente, même fournisseur que l'actif)
    laisse Mistral servir seul et le dit dans `anomalie`."""
    demande = (os.environ.get("ORIENTIA_CERVEAU") or "mistral").strip()
    demande_secours = (os.environ.get("ORIENTIA_CERVEAU_SECOURS") or "").strip() or None
    anomalie = None
    if demande not in FOURNISSEURS:
        anomalie = f"ORIENTIA_CERVEAU={demande!r} inconnue ; connues : {', '.join(FOURNISSEURS)}"
    elif demande == "scaleway" and not os.environ.get("SCALEWAY_API_KEY"):
        anomalie = "SCALEWAY_API_KEY absente"
    actif = demande if anomalie is None else "mistral"
    if actif == "scaleway":
        secours = "mistral"
        if demande_secours not in (None, "mistral"):
            anomalie = f"ORIENTIA_CERVEAU_SECOURS={demande_secours!r} sous Scaleway : le secours y est toujours Mistral"
    elif demande_secours is None:
        secours = None
    elif demande_secours not in SECOURS_PERMIS:
        secours = None
        anomalie = anomalie or (f"ORIENTIA_CERVEAU_SECOURS={demande_secours!r} inconnue sous Mistral ; "
                                f"connus : {', '.join(SECOURS_PERMIS)} ; Mistral sert sans secours")
    elif not os.environ.get("SCALEWAY_API_KEY"):
        secours = None
        anomalie = anomalie or "SCALEWAY_API_KEY absente : Mistral sert sans secours"
    else:
        secours = demande_secours
    return {"demande": demande, "actif": actif, "secours": secours, "anomalie": anomalie}


# Valeurs de `ORIENTIA_CERVEAU_RELANCE` : nombre de relances du principal par appel, avant la bascule (lot 2).
RELANCES_PERMISES = ("0", "1")
# Levier `relance_sans_borne` seulement (jamais en prod) : garde contre une boucle sans fin sur un faux client sans délai.
BORNE_LEVIER = 20
# Réserve du secours (ordre 2026-12-03-1045) : p90 de la durée d'une rédaction aboutie chez Scaleway (raison de fin
# `stop`), 88,7 s sur 15 appels du journal du 01/12, arrondi à la seconde supérieure ; 2 des 15 la dépassent (90,9 et
# 92,3 s), médiane 26,0 s (`docs/fiabilite/lot2-secours/rejeu_regle_reserve_sortie.txt`, section 1). Quinze appels,
# un seul jour : la mesure est mince, à refaire quand le journal en aura davantage.
RESERVE_SECOURS_S = 89.0


def relance() -> dict:
    """`ORIENTIA_CERVEAU_RELANCE`, lue au démarrage : `relances` (0 ou 1) et `anomalie`. Absente : 0, le code d'avant.
    Une valeur inconnue n'allume rien et le dit (`/health`, le canary rougit sur une anomalie du cerveau)."""
    brut = (os.environ.get("ORIENTIA_CERVEAU_RELANCE") or "0").strip()
    if brut in RELANCES_PERMISES:
        return {"relances": int(brut), "anomalie": None}
    return {"relances": 0, "anomalie": f"ORIENTIA_CERVEAU_RELANCE={brut!r} inconnue ; connues : "
                                      f"{', '.join(RELANCES_PERMISES)} ; aucune relance"}


def sante(c: dict) -> dict:
    """Bloc `cerveau` de `/health` : le fournisseur actif, son modèle et son serveur, le secours. `silence_s` : le seuil
    du fournisseur muet (B172) ; sous un Mistral principal avec secours, l'actif le porte aussi, avec son débit minimal
    (`debit`, B685). Sans secours, le bloc garde sa forme d'avant."""
    from src.api.flux_mistral import (CARACTERES_MIN, CARACTERES_MIN_REEL, DEBIT_MIN_JETONS_S, DEBIT_MIN_REEL_JETONS_S,
                                      FENETRE_REELLE_S, FENETRE_S)
    from src.api.flux_scaleway import SILENCE_S
    from src.v2.pipeline import MODELE, SERVEUR
    if c["actif"] == "scaleway":
        actif = {"actif": "scaleway", "modele": MODELE_SCALEWAY, "serveur": SERVEUR_SCALEWAY,
                 "secours": {"fournisseur": "mistral", "modele": MODELE, "serveur": SERVEUR}, "silence_s": SILENCE_S}
    elif c.get("secours") == "scaleway":
        actif = {"actif": "mistral", "modele": MODELE, "serveur": SERVEUR,
                 "secours": {"fournisseur": "scaleway", "modele": MODELE_SCALEWAY, "serveur": SERVEUR_SCALEWAY,
                             "silence_s": SILENCE_S},
                 "silence_s": SILENCE_S,
                 "debit": {"jetons_s": DEBIT_MIN_JETONS_S, "fenetre_s": FENETRE_S, "caracteres_min": CARACTERES_MIN,
                           "reel": {"jetons_s": DEBIT_MIN_REEL_JETONS_S, "fenetre_s": FENETRE_REELLE_S,
                                    "caracteres_min": CARACTERES_MIN_REEL}}}
    else:
        actif = {"actif": "mistral", "modele": MODELE, "serveur": SERVEUR, "secours": None}
    rl = relance()
    # Lot 2 : la clé `relance` n'apparaît qu'interrupteur allumé, sous Mistral principal avec secours (seul cas où elle
    # agit) ; éteint, le bloc garde sa forme d'avant.
    if rl["relances"] and actif["actif"] == "mistral" and actif["secours"]:
        actif["relance"] = rl["relances"]
        actif["relance_reserve_s"] = RESERVE_SECOURS_S
    return {**actif, "demande": c["demande"], "anomalie": c["anomalie"] or rl["anomalie"], "sabotage": _sabotage()}


def doit_basculer(e: Exception) -> bool:
    """Erreur du fournisseur principal qui justifie de rejouer l'appel chez le secours, dans les deux sens. Un dépassement
    de temps remonte du SDK Mistral en `httpx.TimeoutException` (lu dans `mistralai/client/basesdk.py`, lignes 266 à 278,
    le 24/11) : la même règle P1 vaut donc chez l'un et chez l'autre."""
    if collante(e):
        return True                                     # B172, B685 : muet ou lent, pas un emballement
    if isinstance(e, httpx.TimeoutException):
        return _sabotage() == "depassement_rejoue"
    if isinstance(e, httpx.TransportError):
        return True
    from mistralai.client import errors
    if isinstance(e, errors.NoResponseError):
        return True
    statut = getattr(e, "status_code", None)
    return isinstance(statut, int) and (statut >= 500 or statut in STATUTS_BASCULE)


def collante(e: Exception) -> bool:
    """Panne du fournisseur vue dans le flux (B172 : muet ; B685 : lent) : elle bascule, et le reste du tour va chez le
    secours (bascule collante)."""
    from src.api.flux_mistral import FournisseurLent
    from src.api.flux_scaleway import FournisseurMuet
    return isinstance(e, (FournisseurMuet, FournisseurLent))


def panne_simulee(fournisseur: str = "scaleway") -> Exception:
    from mistralai.client import errors
    serveur = SERVEUR_SCALEWAY
    if fournisseur == "mistral":
        from src.v2.pipeline import SERVEUR as serveur
    requete = httpx.Request("POST", f"{serveur}/v1/chat/completions")
    return errors.SDKError("API error occurred", httpx.Response(503, request=requete, text="panne simulée"),
                           f"panne simulée (ORIENTIA_SABOTAGE_CERVEAU={fournisseur}_en_panne)")


def _motif(e: Exception) -> str:
    statut = getattr(e, "status_code", None)
    return (f"HTTP {statut}" if isinstance(statut, int) else type(e).__name__)[:80]


def entree_appel(fournisseur: str, secondes: float, r=None, **reste) -> dict:
    """Une entrée de `Releve.fournisseurs` : le fournisseur et la durée de l'appel, les jetons de la réponse quand il y
    en a une, puis `echec`, `secours`, `motif`."""
    from src.eval.multiversion.comptage import detail_appel
    e = {"fournisseur": fournisseur, "secondes": round(secondes, 2)}
    if r is not None:
        e.update(detail_appel(r))
        if _sabotage() == "appel_sans_cache":
            e["cache"] = None
    return {**e, **reste}


class _ChatCerveau:
    def __init__(self, client: "ClientCerveau"):
        self._c = client

    def complete(self, **kw):
        c = self._c
        if kw.get("model") != c.modele_demande:
            return c.mistral.chat.complete(**kw)       # le filtre (et tout autre modèle) reste chez Mistral
        from src.v2.pipeline import PanneModele
        principal, secours = c.principal, c.secours
        sdk_p, sdk_s = c.compteur(principal), c.compteur(secours)
        erreur, ecoule = None, 0.0
        if c.collant is not None and _sabotage() != "bascule_non_collante":
            motif = f"collant : {c.collant}"            # B685 : le principal a été muet ou lent plus tôt dans ce tour
        else:
            motif = None
        essai, plafond_ms, plafonnee = 0, None, False
        while motif is None:
            # Lot 2 : essai 0, l'appel d'avant, demande inchangée ; essai 1 et plus, une relance du principal avec le
            # délai que `relance_permise` lui accorde (ce qui reste moins la réserve du secours et la marge du transport).
            kw_p = {**kw, "model": c.modele_de(principal)}
            if essai and plafond_ms is not None:
                kw_p["timeout_ms"] = plafond_ms
            t0 = c.horloge()
            try:
                if _sabotage() == f"{principal}_en_panne":
                    raise panne_simulee(principal)
                r = sdk_p.chat.complete(**kw_p)
                if _sabotage() != "appel_non_journalise":
                    c.releve.fournisseurs.append(entree_appel(principal, c.horloge() - t0, r,
                                                              **c.mesure_flux(principal),
                                                              **({"relance": True} if essai else {})))
                return r
            except Exception as e:  # noqa: BLE001 - trié par doit_basculer, sinon remonté tel quel au pipeline
                duree = c.horloge() - t0
                ecoule += duree
                c.releve.fournisseurs.append(entree_appel(principal, duree, echec=_motif(e),
                                                          **c.mesure_flux(principal),
                                                          **({"relance": True} if essai else {})))
                # Correction du 03/12 : une relance coupée par SON délai (plafonné pour garder la réserve du secours)
                # n'est pas l'échéance du tour ; elle bascule, avec au moins la réserve.
                coupee = plafonnee and isinstance(e, httpx.TimeoutException)
                if _sabotage() == "bascule_absente" or not (doit_basculer(e) or coupee):
                    raise
                erreur = e
                if collante(e):
                    permise, plafond_ms = c.relance_permise(essai, e, kw, ecoule)
                    if permise:
                        plafonnee = plafond_ms is not None and plafond_ms < kw["timeout_ms"] - ecoule * 1000
                        essai += 1
                        continue
                motif = _motif(e)
                if collante(e) or coupee:
                    c.collant = motif
        # Secours : même demande, nom du modèle chez le secours, et ce qui reste du délai que le pipeline a donné.
        attendu = c.modele_de(secours)
        kw2 = {**kw, "model": attendu}
        if "timeout_ms" in kw:
            reste = int(kw["timeout_ms"] - ecoule * 1000)
            if reste <= 0:
                raise erreur if erreur is not None else httpx.ReadTimeout("délai épuisé avant le secours")
            kw2["timeout_ms"] = reste
        t1 = c.horloge()
        try:
            r = sdk_s.chat.complete(**kw2)
        except Exception as e2:  # noqa: BLE001 - les deux ont échoué : le pipeline décide (nouvel essai, échéance)
            c.releve.fournisseurs.append(entree_appel(secours, c.horloge() - t1, echec=_motif(e2), secours=True,
                                                      **c.mesure_flux(secours)))
            # Relecture du 24/11, point 3 : un secours qui échoue ne garde pas le tour. Le nouvel essai du pipeline
            # retente le principal (lent peut-être, mais vivant), au lieu de rester chez un secours en panne.
            if _sabotage() != "collant_garde_apres_echec":
                c.collant = None
            raise e2 from erreur
        c.releve.fournisseurs.append(entree_appel(secours, c.horloge() - t1, r, secours=True, motif=motif,
                                                  **c.mesure_flux(secours)))
        if r.model and r.model != attendu and _sabotage() != "modele_secours_non_controle":
            raise PanneModele(f"secours : modèle rendu {r.model!r} différent du modèle demandé {attendu!r}")
        r.model = c.modele_demande     # contrôlé ci-dessus ; le fournisseur réel est dans le relevé
        return r

    async def stream_async(self, **kw):
        return await self._c.mistral.chat.stream_async(**kw)


class ClientCerveau:
    """Client du fil quand le cerveau a un secours : même interface que `ClientCompte` (chat, embeddings,
    `nouveau_releve`). Deux `ClientCompte` partagent un seul relevé, chacun compte sous le nom de son fournisseur.

    `principal` : `scaleway` (Mistral en secours, ordre 2026-10-20-1015) ou `mistral` (Scaleway en secours, ordre
    2026-11-24-0720). Le pipeline demande le nom du modèle chez le principal (`modele_demande`) ; le filtre et
    l'embedding restent toujours chez Mistral, quel que soit le principal."""

    def __init__(self, sdk_mistral, sdk_scaleway, horloge: Callable[[], float] = time.monotonic, flux=None,
                 principal: str = "scaleway", flux_mistral=None, relances: int = 0):
        from src.eval.multiversion.comptage import ClientCompte
        if principal not in FOURNISSEURS:
            raise ValueError(f"principal {principal!r} inconnu ; connus : {', '.join(FOURNISSEURS)}")
        self.mistral = ClientCompte(sdk_mistral)
        self.scaleway = ClientCompte(sdk_scaleway, fournisseur="scaleway")   # ses refus ne disent rien de la clé Mistral
        self.principal = principal
        self.secours = "mistral" if principal == "scaleway" else "scaleway"
        self.modele_demande = self.modele_de(principal)
        self.horloge = horloge
        # Lot 2 : relances du principal par appel avant la bascule, sous Mistral principal seulement (0 : code d'avant).
        self.relances = relances if principal == "mistral" else 0
        self.flux = flux          # `flux_scaleway.TransportFlux` sous le SDK de Scaleway (B172), ou None
        self.flux_mistral = flux_mistral   # `flux_mistral.TransportFluxMistral` sous le SDK de Mistral (B685), ou None
        for f in (flux, flux_mistral):
            if f is not None:
                f.mesure = None
        self.chat = _ChatCerveau(self)
        self.embeddings = self.mistral.embeddings
        self.nouveau_releve()

    @staticmethod
    def modele_de(fournisseur: str) -> str:
        from src.v2.pipeline import MODELE
        return MODELE_SCALEWAY if fournisseur == "scaleway" else MODELE

    def relance_permise(self, essai: int, e: Exception, kw: dict, ecoule: float) -> tuple[bool, int | None]:
        """Après un muet ou un lent du principal (`collante`) : `(relancer ?, délai de la relance en ms)`. Une relance par
        appel, pas par tour (levier `relance_sans_borne` : sans compte).

        Correction du 03/12 (module, en-tête) : seulement après un silence, jamais après une lenteur ; et seulement si,
        la réserve du secours (`RESERVE_SECOURS_S`) et la marge du transport (`SILENCE_S`) mises de côté, il reste au
        moins `SILENCE_S` à la relance. Marge du transport, lue dans `flux_scaleway.TransportFlux.handle_request` (même
        transport sous Mistral) : le délai total n'y est contrôlé qu'à l'arrivée d'un paquet, et chaque lecture attend
        jusqu'à `SILENCE_S` ; un appel peut donc finir jusqu'à `SILENCE_S` après son délai (vérifié par
        `test_plafond_flux_reel_depasse_de_moins_d_un_silence`). Sans `timeout_ms` (aucune échéance), ni réserve ni
        plafond : la relance garde la demande telle quelle."""
        from src.api.flux_scaleway import SILENCE_S, FournisseurMuet
        s = _sabotage()
        if not self.relances or s == "relance_absente":
            return False, None
        if essai >= (BORNE_LEVIER if s == "relance_sans_borne" else self.relances):
            return False, None
        if not isinstance(e, FournisseurMuet) and s not in ("relance_sur_lenteur", "relance_d_avant"):
            return False, None
        if "timeout_ms" not in kw:
            return True, None
        reste_ms = kw["timeout_ms"] - ecoule * 1000
        if s in ("reserve_ignoree", "relance_d_avant"):
            return reste_ms >= 1, int(reste_ms)
        plafond_ms = reste_ms - (RESERVE_SECOURS_S + SILENCE_S) * 1000
        if plafond_ms < SILENCE_S * 1000:
            return False, None
        return True, int(plafond_ms)

    def compteur(self, fournisseur: str):
        return self.scaleway if fournisseur == "scaleway" else self.mistral

    def mesure_flux(self, fournisseur: str = "scaleway") -> dict:
        """Premier octet et plus long silence du dernier appel au fournisseur passé par son transport en flux (B172 chez
        Scaleway, B685 chez Mistral, plus `fenetre_min_car`), puis remis à zéro : un appel qui n'est pas passé par le
        transport n'hérite pas de la mesure du précédent. Rien sans transport (Mistral en secours de Scaleway)."""
        flux = self.flux if fournisseur == "scaleway" else self.flux_mistral
        m = getattr(flux, "mesure", None) or {}
        if flux is not None:
            flux.mesure = None
        return {k: m[k] for k in ("premier_octet_s", "silence_max_s", "fenetre_min_car", "fenetre_reelle_min_car")
                if k in m}

    def nouveau_releve(self):
        from src.eval.multiversion.comptage import Releve
        r = Releve()
        r.fournisseurs = []       # un élément par appel au cerveau, journalisé par le tour (src/api/v2.py, _journal)
        self.collant = None       # motif de la bascule collante du tour en cours (B685), remis à zéro à chaque tour
        self.releve = self.mistral.releve = self.scaleway.releve = r
        return r

    def __getattr__(self, nom) -> Any:
        raise AttributeError(f"client.{nom} n'est pas compté : l'ajouter à l'enveloppe avant de jouer la prod")
