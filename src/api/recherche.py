"""Route de recherche `GET /v2/recherche` de la console d'administration (Matteo seul, par le site Clairière qui détient
le bearer) : chercher dans la base des formations comme Claire le fait avec ses outils, sans aucun modèle.

Deux outils du service v2 servi, appelés par le même chemin que le pipeline (`Outils.executer`, src/v2/outils.py) : mêmes
schémas de la version servie (`ORIENTIA_V2_VERSION`), même validation, même texte rendu au modèle.
- `texte` présent : `trouver_formation` (paramètres de son schéma : `texte`, `commune`, `types`) ;
- sinon, au moins un filtre : `chercher_formations` (paramètres de son schéma, sous leur nom exact).
Un paramètre que le schéma servi n'admet pas, ou une valeur hors de ses bornes, est refusé par `executer` avec le
message que Claire recevrait : la route le rend en 400.

Ce module ne touche pas `src/v2` : il est hors de `src_v2_sha`, l'empreinte que /health et le canary lisent.

Levier de falsification (`ORIENTIA_SABOTAGE_PROD`, jamais posé en prod) : `recherche_appel_modele`, la route fabrique
le client du modèle (garantie : SQL seul, aucun modèle appelé).
"""
from __future__ import annotations

import dataclasses
import os
from typing import get_args, get_origin

from fastapi.encoders import jsonable_encoder

SABOTAGES = ("recherche_appel_modele",)
OUTIL_TEXTE = "trouver_formation"
OUTIL_FILTRES = "chercher_formations"
# Paramètres de `chercher_formations` qui règlent la liste sans la filtrer : seuls, ils ne suffisent pas à une recherche.
REGLAGES = frozenset({"limite", "session", "tri"})


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_PROD") or None
    return s if s in SABOTAGES else None


class RequeteInvalide(ValueError):
    pass


def schema_servi(outils, nom: str):
    """Le schéma que `Outils.executer` valide pour `nom` sur ces outils. Recopie de la sélection du début d'`executer`
    (src/v2/outils.py), qui ne l'expose pas : src/v2 est sous `src_v2_sha`, on ne l'y extrait pas. Il ne sert qu'à
    savoir quels paramètres sont des listes ; la validation reste celle d'`executer`. L'égalité avec le catalogue que
    voit le modèle est testée (tests/api/test_recherche_route.py, sur la base servie)."""
    from src.v2 import outils as ov
    connus = {**ov.TOUS_SCHEMAS, **ov.SCHEMAS_FIL} if outils.fil else dict(ov.TOUS_SCHEMAS)
    if outils.metiers_actif:
        connus.update(ov.SCHEMAS_METIERS)
    if outils.metiers_v06 and ov.sabotage() != "cs_non_filtrable":
        connus.update(ov.SCHEMAS_CS)
    if getattr(outils, "lot_v2", False):
        connus.update(ov.SCHEMAS_LOT_V2)
    if outils.perimetre is not None and outils.metiers_v06:
        connus.update({**ov.SCHEMAS_ECO, **(ov.SCHEMAS_L4 if outils.l4 else {}),
                       **(ov.SCHEMAS_METIERS_L4 if outils.l4 and outils.metiers_actif else {})})
        # v2w, licence pro à part (Matteo 15610) : la recopie avait manqué ce bloc ; trouvé le 17/11 par le test
        # d'égalité avec le catalogue du modèle (tests/api/test_recherche_route.py), rouge sur la base du train.
        if outils.l4 and getattr(outils, "licence_pro", False):
            connus.update(ov.SCHEMAS_LP)
    return connus[nom]


def _est_liste(champ) -> bool:
    return any(get_origin(t) is list for t in (champ.annotation, *get_args(champ.annotation)))


def requete(outils, params) -> tuple[str, dict]:
    """(outil, arguments) d'une requête. `params` : les paramètres de requête (`QueryParams` ou liste de paires).

    Une liste s'écrit séparée par des virgules (`types=but,bts`) ou en paramètre répété ; un objet (`pres_de`, `tri`)
    en JSON, décodé par `executer` comme un appel du modèle. Les autres valeurs passent en chaîne : pydantic les
    convertit (`apprentissage=true`, `limite=5`) ou les refuse."""
    paires = list(params.multi_items()) if hasattr(params, "multi_items") else list(params)
    noms = list(dict.fromkeys(k for k, _ in paires))
    if "texte" in noms:
        nom = OUTIL_TEXTE
    elif [k for k in noms if k not in REGLAGES]:
        nom = OUTIL_FILTRES
    else:
        raise RequeteInvalide("donner `texte` (trouver_formation) ou au moins un filtre de chercher_formations")
    champs = schema_servi(outils, nom).model_fields
    args: dict = {}
    for k in noms:
        valeurs = [v for c, v in paires if c == k]
        champ = champs.get(k)
        if champ is not None and _est_liste(champ):
            if len(valeurs) == 1 and valeurs[0].strip().startswith("["):
                args[k] = valeurs[0]
            else:
                args[k] = [x.strip() for v in valeurs for x in v.split(",") if x.strip()]
        elif len(valeurs) > 1:
            raise RequeteInvalide(f"paramètre `{k}` répété : une seule valeur admise")
        else:
            args[k] = valeurs[0]
    return nom, args


def executer(outils, nom: str, args: dict, appeler_modele=None):
    """Le `Resultat` de l'outil, par `Outils.executer`. `appeler_modele` n'est utilisé que par le levier."""
    if _sabotage() == "recherche_appel_modele" and appeler_modele is not None:
        appeler_modele()
    return outils.executer(nom, args)


def corps(nom: str, args: dict, resultat) -> dict:
    """Réponse : l'outil appelé, ses arguments, et le `Resultat` sérialisé. Le modèle ne lit que `texte` ; `ids`,
    `valeurs` et `meta` sont ce que le pipeline garde de l'appel (ids cités, chiffres vérifiés, trace)."""
    return {"outil": nom, "arguments": args, **jsonable_encoder(dataclasses.asdict(resultat))}
