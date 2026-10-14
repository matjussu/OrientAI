"""Juge à l'aveugle d'un run multi-version (protocole section 5 et amendements).

    python -m src.eval.multiversion juger preparer --tag <tag>    # lots anonymisés + label_mapping.json
    python -m src.eval.multiversion juger collecter --tag <tag>   # verdicts -> judge/verdicts.jsonl

Même juge, même rubrique et même `build_prompt` que D et E ; la liste des titres « que l'assistant avait sous les
yeux » n'est pas passée (elle serait fausse pour une version qui n'a pas vu ces fiches). Fiches de référence :
- vertical : les 8 fiches de `results/banc_e/exposition.json` en carte B, identiques pour toutes les versions d'une
  conversation, précédées de la phrase du protocole v0.1 (« l'assistant ne les a pas forcément eues ») ;
- lot0 : aucune fiche ;
- gatef (étape 3) : les fiches attendues de la question (`attendu.fiches`, ou `fiches_tour_2`), en carte B de la base
  concordante, avec la même phrase ; aucune pour la famille clarification.
Aveugle : tous les runs du tag mélangés (graine dans seed.txt), identifiants opaques ; les marqueurs de provenance
des liens (`utm_source=chatgpt.com`) sont retirés de la copie lue par le juge, sinon ils nomment la version.
Un seul passage, sans rejugement (go de Matteo du 25/09).
"""
from __future__ import annotations

import json
import random
import re
from pathlib import Path

from src.eval import juge_d as jd
from src.eval.battery.judge import CRITERIA, CRITERIA_V2M, RUBRIC, RUBRIC_V2M, build_prompt, parse_verdict, valid_scores
from src.eval.juge_e import texte_lot
from src.eval.multiversion.lanceur import BANCS, RESULTATS
from src.eval.multiversion.mesures import EXPOSITION

PHRASE_JUGE = ("Les fiches ci-dessous sont des données officielles de référence pour cette question ; l'assistant ne "
               "les a pas forcément eues. Un chiffre ou un fait qui les contredit est une erreur factuelle. Une "
               "information absente des fiches n'est pas une erreur en soi : juge-la sur tes connaissances.")
# Rejugement du 25/09 (contrat de concordance §8) : consigne ajoutée mot pour mot, fiches de la base concordante.
CONSIGNE_NOMMAGE = ("Un chiffre officiel correctement nommé n'est pas une erreur ; un chiffre d'un autre indicateur "
                    "présenté sous un nom qui ne lui correspond pas en est une.")
TAILLE_LOT = {"vertical": 6, "lot0": 12, "gatef": 6}
_PROVENANCE = re.compile(r"[?&]utm_source=[^)\s\]]+")


def neutraliser(texte: str) -> str:
    return _PROVENANCE.sub("", texte or "")


# Banc v2m (ordre 2026-10-14-1125, retouche 1 de Jarvis) : la v8 dit « ne recopie pas les chiffres des cartes » ; un
# juge qui ne voit pas les cartes pénaliserait leur absence du texte. Les cartes sont rendues depuis la trace du tour
# par `src.api.forme.formations`, la fonction qui construit la trame `formations` du front : mêmes formations, mêmes
# chiffres (3 au plus en liste, tous en fiche seule). Pour toute version qui a une trace (v2m ET v2l, même passe, même
# traitement) ; ChatGPT n'en a pas.
TITRE_CARTES = "CE QUE L'ÉLÈVE VOIT SOUS LA RÉPONSE (cartes de formation affichées par l'application)"
UNITES_CARTE = {"pct": " %", "eur": " €", "places": " places", "effectif": ""}
RUBRIQUES = {"standard": (RUBRIC, CRITERIA), "v2m": (RUBRIC_V2M, CRITERIA_V2M)}


def _nombre(v) -> str:
    n = f"{v:,.0f}" if float(v).is_integer() else f"{v:,.1f}"
    return n.replace(",", " ").replace(".", ",")


def cartes_eleve(trace: dict | None, con) -> str | None:
    """Texte des cartes que l'élève voit sous la réponse, ou None (pas de trace, aucune désignation, court-circuit)."""
    from src.api import forme
    if not trace or con is None:
        return None
    trame = forme.formations(trace, con)
    if not trame:
        return None
    lignes = []
    for b in trame["blocs"]:
        lignes.append(f"[{b['plateforme']}, {b['forme']}]")
        for f in b["formations"]:
            lieu = ", ".join(x for x in (f.get("etablissement"), f.get("commune")) if x)
            tete = f"- {f['nom']}" + (f" | {lieu}" if lieu else "") + (" | en apprentissage" if f.get("apprentissage")
                                                                           else "")
            chiffres = "; ".join(f"{c['libelle']}" + (f" ({c['session']})" if c.get("session") else "")
                                 + f" : {_nombre(c['valeur'])}{UNITES_CARTE.get(c['unite'], '')}"
                                 for c in f.get("chiffres") or [])
            lignes.append(tete + (f" : {chiffres}" if chiffres else ""))
    return "\n".join(lignes)


def prompt_juge(rec: dict, item: dict, cartes: list[str] | None, consigne: bool = False,
                cartes_vues: str | None = None) -> str:
    p = build_prompt({"persona": item["persona"], "tags": item.get("tags", []), "question": rec["question"],
                      "history": [{**m, "content": neutraliser(m["content"])} for m in rec["history"]],
                      "answer": neutraliser(rec["answer"]), "sources": []})
    if cartes_vues:
        p += f"\n\n{TITRE_CARTES} :\n{cartes_vues}"
    if cartes is None:
        return p
    phrase = PHRASE_JUGE + (f" {CONSIGNE_NOMMAGE}" if consigne else "")
    return p + f"\n\n{phrase}\n\nCONTENU DES FICHES :\n" + "\n\n".join(cartes)


def _cartes_vertical() -> dict[str, list[str]]:
    from src.base_c.outils import Base
    from src.eval.format_d import Formats
    from src.eval.grille_d import BASE, CORPUS
    expo = json.loads(EXPOSITION.read_text(encoding="utf-8"))["conversations"]
    f = Formats(Base.ouvrir(BASE), json.loads(CORPUS.read_bytes()))
    return {cid: [f.carte_b(i) for i in c["exposees"]] for cid, c in expo.items()}


def _cartes_gatef() -> dict[str, list[str]]:
    from src.base_c.outils import Base
    from src.eval.format_d import Formats
    from src.eval.grille_d import BASE
    f = Formats(Base.ouvrir(BASE), [])
    out = {}
    for q in json.loads(BANCS["gatef"].read_text(encoding="utf-8"))["questions"]:
        ids = q["attendu"].get("fiches") or q["attendu"].get("fiches_tour_2") or []
        out[q["id"]] = [f.carte_b(i) for i in ids]
    return out


def charger_cartes_figees(chemin: Path) -> dict[str, list[str]]:
    """Cartes du vertical figées (banc de recette du 12/10, lecture S, décision de Jarvis) : {conversation: bloc des
    cartes tel que le juge l'a lu}, extrait des lots d'un passage archivé. Une conversation dont `exposition.json`
    expose des fiches et qui manque au fichier est refusée : jamais de tâche jugée sans ses cartes en silence."""
    figees = json.loads(Path(chemin).read_text(encoding="utf-8"))["cartes"]
    expo = json.loads(EXPOSITION.read_text(encoding="utf-8"))["conversations"]
    manquent = sorted(cid for cid, c in expo.items() if c["exposees"] and cid not in figees)
    if manquent:
        raise SystemExit(f"cartes figées absentes pour {len(manquent)} conversation(s) à fiches : {manquent[:5]}")
    return {cid: [bloc] for cid, bloc in figees.items()}


def _connexion_base_du_banc():
    """Connexion en lecture à la base locale, refusée si ce n'est pas la base servie par la version jugée (v2m)."""
    import sqlite3

    from src.api import v2 as sv2
    from src.eval.grille_d import BASE
    if not Path(BASE).exists() or sv2._sha256_fichier(Path(BASE)) != sv2.ATTENDU_V2M["base_sha256"]:
        raise SystemExit("base locale différente de celle de la v2m : les cartes du juge seraient fausses")
    return sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)


def controler_lot_texte(nom: str, txt: str, texte_rubrique: str, criteres) -> None:
    """Refuse un lot dont le texte, celui que le juge lit (juge_stdin.sh), ne porte pas la grille demandée : la rubrique
    entière et la clé JSON de chaque critère. Banc v2m2 du 14/10 : le .json portait RUBRIC_V2M, le .txt l'ancienne
    grille, et le témoin d'avant le run regardait les cartes, pas la grille ; 192 tâches jugées sur la mauvaise."""
    manque = [c for c in criteres if f'"{c}":' not in txt]
    if texte_rubrique not in txt or manque:
        raise SystemExit(f"lot {nom} : le texte lu par le juge ne porte pas la grille demandée "
                         f"(rubrique entière : {texte_rubrique in txt}, clés absentes : {manque}) ; rien n'est écrit")


def preparer(tag: str, graine: str, bancs: tuple[str, ...] = ("vertical",), dossier_juge: str = "judge",
             consigne: bool = False, cartes_figees: Path | None = None,
             versions_cartes_du_jour: tuple[str, ...] = (), rubrique: str = "standard") -> dict:
    """`bancs` : bancs jugés (décision du 25/09 : vertical seulement ; lot0 plus tard, sur les réponses stockées).
    `cartes_figees` : cartes du vertical lues dans ce fichier (`charger_cartes_figees`) au lieu d'être rendues depuis la
    base locale ; `versions_cartes_du_jour` : versions jugées malgré tout sur les cartes rendues aujourd'hui (lecture A
    du banc de recette du 12/10, dans la même passe)."""
    dossier = RESULTATS / tag
    juge = dossier / dossier_juge
    if (juge / "label_mapping.json").exists():
        raise SystemExit(f"{juge}/label_mapping.json existe déjà : un seul passage, pas de nouvelle préparation")
    from src.eval.multiversion.lanceur import charger_banc
    texte_rubrique, criteres = RUBRIQUES[rubrique]
    con = _connexion_base_du_banc() if rubrique == "v2m" else None
    du_jour = _cartes_vertical() if (cartes_figees is None or versions_cartes_du_jour) else {}
    cartes = {"vertical": charger_cartes_figees(cartes_figees) if cartes_figees is not None else du_jour,
              "gatef": _cartes_gatef() if "gatef" in bancs else {}}
    items = {b: {i["id"]: i for i in charger_banc(b)[0]} for b in BANCS}
    taches = {b: [] for b in BANCS}
    mapping, erreurs = {}, 0
    for f in sorted(dossier.glob("*__*.jsonl")):
        version, banc = f.stem.split("__")
        if banc not in bancs:
            continue
        for rec in (json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()):
            if rec.get("error"):
                erreurs += 1
                continue
            oid = jd.opaque(graine, f"{version}|{banc}", rec["id"], rec["turn"])
            mapping[oid] = {"version": version, "banc": banc, "id": rec["id"], "turn": rec["turn"]}
            item = items[banc][rec["id"]]
            source = du_jour if (banc == "vertical" and version in versions_cartes_du_jour) else cartes.get(banc)
            fiches = source.get(rec["id"]) if source is not None else None
            vues = cartes_eleve(rec.get("trace"), con) if rubrique == "v2m" else None
            taches[banc].append({"oid": oid, "prompt": prompt_juge(rec, item, fiches or None, consigne, vues)})
    lots = []
    for banc, ts in taches.items():
        if not ts:
            # Étape 6 (27/09) : le banc g6 ajouté au lanceur n'a pas de taille de lot et n'est jamais jugé ; un banc
            # sans tâche est sauté (KeyError relevé à la première préparation du juge de l'étape 6, rien n'était écrit
            # dans label_mapping.json).
            continue
        random.Random(f"{graine}|{banc}").shuffle(ts)
        for k in range(0, len(ts), TAILLE_LOT[banc]):
            lot = ts[k:k + TAILLE_LOT[banc]]
            lots.append((juge / "lots" / f"{banc}_{k // TAILLE_LOT[banc] + 1:03d}", lot, texte_lot(lot, texte_rubrique)))
    for base, _, txt in lots:
        controler_lot_texte(base.name, txt, texte_rubrique, criteres)
    (juge / "lots").mkdir(parents=True, exist_ok=True)
    for base, lot, txt in lots:
        base.with_suffix(".json").write_text(json.dumps({"rubrique": texte_rubrique, "taches": lot}, ensure_ascii=False,
                                                        indent=1) + "\n", encoding="utf-8")
        base.with_suffix(".txt").write_text(txt, encoding="utf-8")
    n_lots = len(lots)
    (juge / "label_mapping.json").write_text(json.dumps(mapping, ensure_ascii=False, indent=1, sort_keys=True) + "\n",
                                             encoding="utf-8")
    (juge / "seed.txt").write_text(graine + "\n", encoding="utf-8")
    (juge / "rubrique.txt").write_text(rubrique + "\n", encoding="utf-8")
    return {"taches": len(mapping), "lots": n_lots, "tours_en_erreur_non_juges": erreurs,
            "par_banc": {b: len(t) for b, t in taches.items()}}


def collecter(tag: str, dossier_juge: str = "judge") -> dict:
    juge = RESULTATS / tag / dossier_juge
    mapping = json.loads((juge / "label_mapping.json").read_text(encoding="utf-8"))
    nom = (juge / "rubrique.txt").read_text(encoding="utf-8").strip() if (juge / "rubrique.txt").exists() else "standard"
    criteres = RUBRIQUES[nom][1]
    lignes, illisibles = [], []
    for p in sorted((juge / "verdicts").glob("*.json")) if (juge / "verdicts").exists() else []:
        v = parse_verdict(p.read_text(encoding="utf-8"), criteres)
        if p.stem not in mapping or not valid_scores(v, criteres):
            illisibles.append(p.name)
            continue
        lignes.append({**mapping[p.stem], "oid": p.stem, **v})
    (juge / "verdicts.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in lignes),
                                        encoding="utf-8")
    return {"verdicts": len(lignes), "attendus": len(mapping), "manquants": len(mapping) - len(lignes),
            "illisibles": illisibles}


def lanceur_shell(tag: str, dossier_juge: str = "judge") -> Path:
    """Écrit le lanceur d'un lot (repris de results/banc_e/judge/traces_lanceur/juge_stdin_v2.sh, chemins du tag)."""
    juge = (RESULTATS / tag / dossier_juge).resolve()
    script = juge / "juge_stdin.sh"
    modele = Path(__file__).resolve().parents[3] / "results/banc_e/judge/traces_lanceur/juge_stdin_v2.sh"
    texte = modele.read_text(encoding="utf-8")
    texte = re.sub(r"^J=.*$", f"J={juge}", texte, flags=re.M)
    texte = re.sub(r"^S=.*$", f"S={juge}/sorties_juges", texte, flags=re.M)
    texte = texte.replace("(banc E, protocole v0.3.1", "(instrument multi-version, protocole v0.1")
    script.write_text(texte, encoding="utf-8")
    script.chmod(0o755)
    return script
