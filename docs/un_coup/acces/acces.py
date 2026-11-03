"""Test d'accès du prototype A (ordre 2026-11-02-1500), gratuit : aucun modèle, aucun réseau.

Question : sur les 12 questions de l'éclaireur, le plan d'un seul appel, exécuté par le code puis complété par la
lecture d'office (`src/un_coup/pipeline.py`), trouve-t-il et lit-il les fiches que la prod a fini par lire ?

Plans rejoués : ceux que GLM a réellement demandés dans les traces des bancs (v2s, v2t, v2u, banc vertical, 29 et
30/10), tour d'ouverture (`.0`) seulement. Rattachement des outils à leur appel : `rattacher` du lot vitesse 2
(`COMMUN`, lu sans modification ; tours au rattachement non sûr exclus, comme dans l'étude du 02/11).
- **P1** : les outils du premier appel qui cherche, tels quels. Plan réaliste SANS la note du plan (la note demande
  tout en une fois : P1 est la borne basse).
- **P*** : toutes les recherches du tour enregistré (tout sauf lire_fiche et comparer), comme si le plan les avait
  toutes demandées d'un coup : la borne haute.
Les deux sont exécutés par `PipelineUnCoup._executer`, puis `_lire_d_office`, sur la base de prod v2t (empreintes
vérifiées par `demarrer()`). `chercher_connaissance` n'est pas rejoué (il demande un embedding, donc le réseau) : il ne
rend aucune fiche de formation.

Fiches attendues, extraites des traces par le script (règle 13, iii) : les fiches lues sans erreur par lire_fiche ou
comparer dans tout le tour enregistré (réécriture et lecture d'office M5 comprises), réparties en :
- **nommées** : rendues par un trouver_formation du même tour (la formation que l'élève nomme) ;
- **de liste** : les autres (rendues par chercher_formations, chercher_masters...). La lecture d'office ne les vise pas,
  par construction : une liste porte déjà ses chiffres (étude, section 3).

Lancement : `.venv/bin/python docs/un_coup/acces/acces.py` (sortie : `acces.txt`, `acces.json` à côté).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[2]
sys.path.insert(0, str(DEPOT))

QUESTIONS = ["V-INF-01.0", "V-SAN-03.0", "V-INF-17.0", "V-INF-08.0", "V-MAT-15.0", "V-SAN-07.0", "V-INF-20.0",
             "V-INF-06.0", "V-SAN-20.0", "V-MAT-14.0", "V-INF-05.0", "V-MAT-09.0"]
HOME = Path.home() / "projets"
TRACES = [HOME / "OrientIA-wt-dauphine/results/multiversion/2026-10-29_recette_v2s/v2s__vertical.jsonl",
          HOME / "OrientIA-wt-dauphine/results/multiversion/2026-10-30_recette_v2t/v2t__vertical.jsonl",
          HOME / "OrientIA-wt-dauphine/results/multiversion/2026-10-30_r3_v2t/v2t__vertical.jsonl",
          HOME / "OrientIA-wt-dauphine/results/multiversion/2026-10-30_r3_v2t/v2s__vertical.jsonl",
          HOME / "OrientIA-wt-vitesse3/results/multiversion/2026-10-30_eclaireur_l2/v2t__vertical.jsonl",
          HOME / "OrientIA-wt-vitesse3/results/multiversion/2026-10-30_eclaireur_l2/v2u__vertical.jsonl",
          HOME / "OrientIA-wt-vitesse3/results/multiversion/2026-10-30_eclaireur_l3/v2t__vertical.jsonl",
          HOME / "OrientIA-wt-vitesse3/results/multiversion/2026-10-30_eclaireur_l3/v2t__vertical_passage1.jsonl",
          HOME / "OrientIA-wt-vitesse3/results/multiversion/2026-10-30_eclaireur_l3/v2u__vertical.jsonl",
          HOME / "OrientIA-wt-vitesse3/results/multiversion/2026-10-30_eclaireur_l3/v2u__vertical_passage1.jsonl"]
COMMUN = HOME / "OrientIA-wt-vitesse3/docs/vitesse/lot2/mesures/commun.py"
BASE = DEPOT / "data/embeddings/base_c_20261030_v2t/base_etape_c.sqlite"
LECTURES = ("lire_fiche", "comparer")


def _commun():
    spec = importlib.util.spec_from_file_location("commun_lot2", COMMUN)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _service():
    os.environ.update(ORIENTIA_V2_VERSION="v2t", ORIENTIA_BASE_C_PATH=str(BASE))
    os.environ.setdefault("MISTRAL_API_KEY", "hors-ligne")     # aucun appel : le client n'est jamais sollicité
    from src.api import v2 as sv
    from src.un_coup.pipeline import PipelineUnCoup
    service = sv.demarrer()
    _, base = service.fabriquer()
    return service, PipelineUnCoup.depuis(base)


def _args(o):
    a = o.get("arguments")
    return a if isinstance(a, str) else json.dumps(a or {}, ensure_ascii=False)


def _ids_lus(outils):
    return [i for o in outils if o["nom"] in LECTURES and o.get("execute", True) and not o.get("erreur")
            for i in o.get("ids_rendus") or []]


def rejouer(A, question: str, plan: list[dict]) -> dict:
    from src.v2.pipeline import EtatConversation
    etat = EtatConversation(messages_eleve=[question])
    trace = {"outils": [], "etapes": [], "plafond_atteint": False, "un_coup": {"lectures_office": []}}
    appels = [SimpleNamespace(id=f"t{k}", function=SimpleNamespace(name=o["nom"], arguments=_args(o)))
              for k, o in enumerate(plan) if o["nom"] != "chercher_connaissance"]
    rendus = A._executer(appels, [], etat, trace, {"outils": 0}, None)
    office = A._lire_d_office(rendus, [], etat, trace)
    recherches = [{"nom": o["nom"], "arguments": o["arguments"], "nb": len(o.get("ids_rendus") or []),
                   "groupe": (o.get("meta") or {}).get("groupe_meilleur_score"), "erreur": (o.get("erreur") or "")[:120]}
                  for o in trace["outils"] if o["nom"] in ("trouver_formation", "chercher_formations", "chercher_masters")
                  and not o.get("par_le_code")]
    return {"rendus": list(etat.ids_rendus), "lus": list(etat.ids_lus), "office": office, "recherches": recherches,
            "erreurs": [o["nom"] for o in trace["outils"] if o.get("erreur")],
            "non_rejoues": [o["nom"] for o in plan if o["nom"] == "chercher_connaissance"]}


def mesurer(r: dict, nommees: list[str], listes: list[str]) -> dict:
    return {"nommees_trouvees": sum(i in r["rendus"] for i in nommees),
            "nommees_lues": sum(i in r["lus"] for i in nommees),
            "listes_trouvees": sum(i in r["rendus"] for i in listes), "listes_lues": sum(i in r["lus"] for i in listes),
            "lues_en_plus": [i for i in r["office"] if i not in nommees + listes]}


def resume(tours: list[dict]) -> list[str]:
    """Tableau par question : fiches attendues lues (nommées, de liste) et fiches lues en plus, pour P1 et P*."""
    import collections
    par = collections.defaultdict(list)
    for t in tours:
        par[t["id"]].append(t)
    out = ["Résumé (somme sur les tours rejoués de chaque question) :", "",
           "| question | tours | P1 nommées lues | P1 de liste lues | P1 lues en plus | P* nommées lues | P* de liste lues "
           "| P* lues en plus |", "|---|---|---|---|---|---|---|---|"]
    tot = collections.Counter()
    for q in QUESTIONS:
        c = collections.Counter()
        for t in par.get(q, []):
            for k in ("p1", "tout"):
                c[k + "nl"] += t[k]["nommees_lues"]
                c[k + "ll"] += t[k]["listes_lues"]
                c[k + "plus"] += len(t[k]["lues_en_plus"])
            c["na"] += len(t["attendues_nommees"])
            c["la"] += len(t["attendues_listes"])
        tot.update(c)
        out.append(f"| {q} | {len(par.get(q, []))} | {c['p1nl']}/{c['na']} | {c['p1ll']}/{c['la']} | {c['p1plus']} | "
                   f"{c['toutnl']}/{c['na']} | {c['toutll']}/{c['la']} | {c['toutplus']} |")
    out.append(f"| total | {len(tours)} | {tot['p1nl']}/{tot['na']} | {tot['p1ll']}/{tot['la']} | {tot['p1plus']} | "
               f"{tot['toutnl']}/{tot['na']} | {tot['toutll']}/{tot['la']} | {tot['toutplus']} |")
    return out


def main():
    commun = _commun()
    service, A = _service()
    nom = lambda i: A._nom_formation(i)   # noqa: E731
    out, lignes = [], []
    entete = {"empreinte": service.empreinte, "commun_sha": hashlib.sha256(COMMUN.read_bytes()).hexdigest()[:12],
              "lecture_groupe_max": __import__("src.un_coup.pipeline", fromlist=["x"]).LECTURE_GROUPE_MAX}
    lignes.append(f"Service : src_v2_sha {service.empreinte['src_v2_sha']}, base {service.empreinte['base_sha_fichier']}"
                  f" ; commun.py {entete['commun_sha']}")
    for chemin in TRACES:
        for tour in commun.tours_banc(str(chemin)):
            if tour["id"] not in QUESTIONS or tour.get("appels") is None or not tour.get("sur"):
                continue
            rs = commun.roles(tour)
            outils = tour["outils"]
            premier = next((a for a, r in zip(tour["appels"], rs) if r.startswith("RECHERCHE")), None)
            p1 = [outils[i] for i in premier["indices"]] if premier else []
            p_tout = [o for o in outils if o["nom"] not in LECTURES and o.get("execute", True)]
            trouves = {i for o in outils if o["nom"] == "trouver_formation" and not o.get("erreur")
                       for i in o.get("ids_rendus") or []}
            lus = list(dict.fromkeys(_ids_lus(outils)))
            nommees, listes = [i for i in lus if i in trouves], [i for i in lus if i not in trouves]
            r1, rt = rejouer(A, tour["question"], p1), rejouer(A, tour["question"], p_tout)
            e = {"id": tour["id"], "trace": f"{chemin.parent.name}/{chemin.name}", "roles": rs,
                 "plan_p1": [o["nom"] for o in p1], "plan_tout": [o["nom"] for o in p_tout],
                 "attendues_nommees": nommees, "attendues_listes": listes,
                 "p1": {**mesurer(r1, nommees, listes), "office": r1["office"], "erreurs": r1["erreurs"],
                        "recherches": r1["recherches"]},
                 "tout": {**mesurer(rt, nommees, listes), "office": rt["office"], "erreurs": rt["erreurs"],
                          "recherches": rt["recherches"]}}
            out.append(e)
            lignes += ["", f"{e['id']}  ({e['trace']}) appels : {' '.join(rs)}",
                       f"  question : {tour['question'][:160]}",
                       f"  P1 : {', '.join(e['plan_p1']) or '(aucun appel de recherche)'}",
                       f"  attendues nommées ({len(nommees)}) : " + "; ".join(f"{i} {nom(i)}" for i in nommees),
                       f"  attendues de liste : {len(listes)}"]
            for cle, lib in (("p1", "P1"), ("tout", "P*")):
                m = e[cle]
                lignes.append(f"  {lib} : nommées trouvées {m['nommees_trouvees']}/{len(nommees)}, lues "
                              f"{m['nommees_lues']}/{len(nommees)} ; de liste trouvées {m['listes_trouvees']}/"
                              f"{len(listes)}, lues {m['listes_lues']}/{len(listes)} ; lues d'office "
                              f"{len(m['office'])} dont {len(m['lues_en_plus'])} en plus"
                              + (f" ; erreurs {m['erreurs']}" if m["erreurs"] else ""))
                for x in m["recherches"]:
                    lignes.append(f"      {x['nom']} {json.dumps(x['arguments'], ensure_ascii=False)[:110]} : {x['nb']} "
                                  f"rendues" + (f", {x['groupe']} au meilleur score" if x["groupe"] else "")
                                  + (f", ERREUR {x['erreur']}" if x["erreur"] else ""))
                for i in m["office"]:
                    lignes.append(f"      lue d'office : {i} {nom(i)}")
    lignes[1:1] = [""] + resume(out)
    (ICI / "acces.json").write_text(json.dumps({**entete, "tours": out}, ensure_ascii=False, indent=1) + "\n")
    (ICI / "acces.txt").write_text("\n".join(lignes) + "\n")
    print("\n".join(lignes))


if __name__ == "__main__":
    main()
