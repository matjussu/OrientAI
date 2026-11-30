"""Sonde du contrôle `test_image_outils_servis.py` : jouée dans un processus neuf, depuis une racine donnée (le dépôt, ou
une copie qui n'a que ce que le Dockerfile copie). Ordre 2026-11-30-1855 (correctif métiers, image de prod).

Elle fait ce que fait la prod au démarrage (import de `src.api.server`, puis `service_v2.demarrer()`), appelle chaque outil
du catalogue servi, et deux routes sans modèle (`/v2/recherche`, `/v2/fiches`). Tout fichier ouvert pendant ce temps
(`open`, `sqlite3.connect`, relevés par un audit hook, donc aussi `Path.read_*`, `np.load` et `csv`) est noté, avec son
existence au moment de l'ouverture. Un processus neuf est nécessaire : dans le processus de pytest, un module déjà importé
par un autre test ne relit pas ses fichiers, et une lecture faite à l'import ne se verrait pas.

Usage : `python - <racine> <sortie.json> [import]` avec la sonde sur l'entrée standard et `cwd=<racine>`, pour que `src`
soit celui de la racine (comme `PYTHONPATH=/app` dans l'image). `import` : import de `src.api.server` seulement (témoin).
"""
from __future__ import annotations

import ast
import json
import os
import re
import sys
from pathlib import Path

RACINE = Path(sys.argv[1]).resolve()
SORTIE = Path(sys.argv[2])
IMPORT_SEULEMENT = len(sys.argv) > 3 and sys.argv[3] == "import"
ouverts: dict[str, bool] = {}


def _noter(brut) -> None:
    if isinstance(brut, int):
        return
    if isinstance(brut, bytes):
        brut = os.fsdecode(brut)
    brut = str(brut)
    if brut.startswith("file:"):
        brut = brut[5:].split("?", 1)[0]
    if not brut or brut == ":memory:":
        return
    p = Path(os.path.abspath(brut))
    if p.is_relative_to(RACINE) and ".venv" not in p.parts and "__pycache__" not in p.parts:
        ouverts.setdefault(str(p.relative_to(RACINE)), p.exists())


def _hook(evenement, args):
    if evenement in ("open", "sqlite3.connect") and args:
        _noter(args[0])


sys.addaudithook(_hook)


def _ids(texte: str, prefixe: str) -> list[str]:
    return re.findall(r"\[\[?(" + re.escape(prefixe) + r"[^\]\s]*)\]", texte)


def principal() -> dict:
    import src.api.server as server
    sortie: dict = {"module": server.__file__, "appels": [], "catalogue": [], "routes": []}
    if IMPORT_SEULEMENT:
        return sortie
    from src.api import v2 as service_v2
    from src.v2.pipeline import EtatConversation
    service = service_v2.demarrer()
    _client, pipe = service.fabriquer()
    sortie["catalogue"] = [t["function"]["name"] for t in (getattr(pipe, "catalogue_liste", None) or pipe.catalogue)]
    o, etat = service.outils, EtatConversation()

    def appel(nom: str, args: dict) -> str:
        try:
            r = o.executer(nom, json.dumps(args, ensure_ascii=False), etat)
            texte, erreur = r.texte or "", (r.erreur if getattr(r, "erreur", None) else None)
        except Exception as e:  # noqa: BLE001 - une exception est une sortie de la sonde, pas une panne
            texte, erreur = "", f"{type(e).__name__}: {e}"
        sortie["appels"].append({"outil": nom, "arguments": args, "erreur": erreur, "texte": texte})
        return texte

    # Identifiants tirés de la base servie (pas écrits en dur : une autre base garde la sonde jouable).
    bts = _ids(appel("chercher_formations", {"types": ["bts"], "intitule_contient": "cybers", "limite": 3}), "psup")
    lic = _ids(appel("chercher_formations", {"types": ["licence"], "intitule_contient": "mathématiques", "limite": 3}),
               "psup")
    but = _ids(appel("chercher_formations", {"types": ["but"], "intitule_contient": "informatique", "limite": 3}), "psup")
    mas = _ids(appel("chercher_masters", {"mention_contient": "informatique", "limite": 3}), "mm")
    sortie["ids"] = {"bts": bts[:1], "licence": lic[:1], "but": but[:1], "master": mas[:1]}
    appel("trouver_formation", {"texte": "BTS cybersécurité"})
    appel("trouver_commune", {"nom": "Lyon"})
    appel("lister_valeurs", {"champ": "filiere", "types": ["bts"]})
    appel("mettre_a_jour_profil", {"commune": "Lyon", "interets": ["informatique"]})
    appel("chercher_connaissance", {"question": "Comment fonctionne la phase complémentaire de Parcoursup ?"})
    appel("suites", {"mention": "Mathématiques"})
    appel("metiers", {"mention": "master Actuariat"})
    appel("metiers", {"metier": "actuaire"})
    for fid in (bts[:1] + lic[:1] + but[:1] + mas[:1]):
        appel("lire_fiche", {"id": fid})
        appel("metiers", {"id": fid})
        appel("suites", {"id": fid})
    if bts and but:
        appel("comparer", {"ids": [bts[0], but[0]]})
    if bts:
        appel("ma_liste", {"action": "ajouter", "ids": [bts[0]]})

    from fastapi.testclient import TestClient
    server._v2, server._v2_raison = service, None     # sans le lifespan : pas de garde de version (réseau)
    client = TestClient(server.app)
    for chemin, params in (("/v2/recherche", {"texte": "BTS cybersécurité"}), ("/v2/fiches", {"ids": ",".join(bts[:1])})):
        r = client.get(chemin, params=params)
        sortie["routes"].append({"route": chemin, "params": params, "statut": r.status_code, "corps": r.text})
    sortie["imports_statiques"] = imports_statiques()
    return sortie


CONSTRUCTION = "src.collect"


def _imports(arbre, dans_les_fonctions: bool):
    """Imports `src.*` d'un module : ceux du niveau module (et des corps de classe, exécutés à l'import) toujours ; ceux
    des fonctions seulement si `dans_les_fonctions`."""
    pile = list(arbre.body)
    while pile:
        n = pile.pop()
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)) and not dans_les_fonctions:
            continue
        if isinstance(n, ast.ImportFrom) and n.level == 0 and (n.module or "").startswith("src."):
            yield n.module
            yield from (f"{n.module}.{x.name}" for x in n.names)
        elif isinstance(n, ast.Import):
            yield from (x.name for x in n.names if x.name.startswith("src."))
        pile.extend(ast.iter_child_nodes(n))


def imports_statiques() -> dict:
    """Importe chaque module `src.*` nommé par un import d'un module `src` déjà chargé, jusqu'au point fixe. Couvre les
    lectures faites à l'import d'un module que le code servi charge dans une branche que les appels n'ont pas prise.

    Les imports écrits dans une fonction sont suivis partout sauf dans la construction (`src.collect`) : le code servi
    en importe des constantes et quelques fonctions (`norme_libelle`, `norme`, `cle_nom`), jamais les fonctions qui
    construisent la base, dont les imports internes (`graphe_debouches.ecrire_vues`, `saboter`, `controler`, relevés
    le 30/11) chargeraient la chaîne de construction sans que la prod puisse y passer. Limite : une fonction de
    `src.collect` appelée par le code servi et qui importe dans son corps n'est couverte que si un appel la traverse."""
    import importlib
    vus: set[str] = set()
    echecs: dict[str, str] = {}
    via: dict[str, str] = {}
    while True:
        a_faire = set()
        for nom, mod in list(sys.modules.items()):
            f = getattr(mod, "__file__", None)
            if not (nom == "src" or nom.startswith("src.")) or nom in vus or not f or not f.endswith(".py"):
                continue
            vus.add(nom)
            arbre = ast.parse(Path(f).read_text(encoding="utf-8"))
            for m in _imports(arbre, dans_les_fonctions=not nom.startswith(CONSTRUCTION + ".")):
                if m not in sys.modules:
                    via.setdefault(m, nom)
                    a_faire.add(m)
        a_faire = {m for m in a_faire if m not in sys.modules and m not in echecs}
        neufs = 0
        for m in sorted(a_faire):
            try:
                importlib.import_module(m)
                neufs += 1
            except ModuleNotFoundError as e:
                if e.name != m:          # « from paquet import nom » : nom n'est pas un module, ce n'est pas un échec
                    echecs[m] = f"{type(e).__name__}: {e}"
            except Exception as e:  # noqa: BLE001 - noté, comparé entre le dépôt et l'image
                echecs[m] = f"{type(e).__name__}: {e}"
        if not neufs:
            break
    modules = sorted(m for m in sys.modules if m == "src" or m.startswith("src."))
    return {"modules": modules, "echecs": echecs, "via": {m: v for m, v in sorted(via.items()) if m in modules}}


try:
    resultat = principal()
except Exception as e:  # noqa: BLE001 - le relevé doit survivre au défaut qu'il cherche
    resultat = {"module": None, "panne": f"{type(e).__name__}: {e}"}
resultat["ouverts"] = ouverts
SORTIE.write_text(json.dumps(resultat, ensure_ascii=False, indent=1), encoding="utf-8")
