"""V3b couche 1, recette étape 5 : dossier FERMÉ de la relecture indépendante de l'AFFICHAGE (CONCEPTION-couche-1.md,
section 10, point 5). Un relecteur qui n'a pas construit lit 38 sorties d'outils, contre la fiche type, les mots
interdits et les règles décidées par Matteo (`CONSIGNE.md`, recopiée dans le dossier).

PRÉPARÉ le 18/11, NON LANCÉ : il se lance sur une base de travail (ou la base construite après branchement), réseau coupé :
    unshare -rn .venv/bin/python docs/catalogue/v3b/relecture_affichage/generer.py <base.sqlite>

Tirage, graine 20261124 (écrite avant tout tirage), dans les fiches de la BASE (jamais une liste tapée) :
- 18 `lire_fiche` : 8 fiches Parcoursup enrichies, 6 fiches neuves `univ:e…`, 2 fiches de concours, et 2 fiches dont
  les places portent un rôle (total, égalité) ou un campus ;
- 12 recherches, construites depuis une fiche tirée : 4 `chercher_formations` sans types sur la commune d'une école
  neuve ; 3 `chercher_formations` types licence sur la commune d'une fiche à grade de licence ; 3 `chercher_masters`
  sur le département d'une école à grade de master (porte M1 ou M2) ; 2 `trouver_formation` sur le nom d'une école.
Plus 8 fiches corrigées par la PR B de Claudette 1 (demande de Jarvis du 18/11 : les relecteurs voient aussi ses
corrections sur la vraie base), une par correction, tirées dans la base avec la même graine (`tirer_pr_b`) : alternance par
commune (M3), sélectivité non dite (M4), coût sous condition (M5), certificats de spécialisation par leur intitulé (M6c),
places de santé par voie (M17), lieu à vérifier (M16), donnée ouverte reprise (M2), insertion sans cause (M15). Le
générateur échoue si la correction ne se voit pas dans la sortie tirée (marque attendue), sans rien juger d'autre.
38 sorties en tout. Chaque sortie est écrite EN ENTIER (aucune coupe ; le générateur échoue sur une sortie vide ou en erreur). Ordre mélangé.
Les identifiants tirés et les appels sont écrits hors du dossier (`<dossier>-tirage/TIRAGE.json`).
"""
from __future__ import annotations

import json
import random
import re
import shutil
import sqlite3
import sys
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(DEPOT))
SORTIE = Path.home() / "projets/_orientai-ref/v3b-relecture-affichage"
GRAINE = 20261124


def tirer(con: sqlite3.Connection, rng: random.Random) -> list[tuple[str, dict]]:
    val = {}
    for i, c, t in con.execute("SELECT id, champ, valeur_texte FROM valeur WHERE champ IN ('ecole_cle', 'ecole_rncp_type', "
                               "'ecole_porte', 'ecole_places_2026')"):
        val.setdefault(i, {})[c] = t
    lieu = {i: (c, d) for i, c, d in con.execute("SELECT id, commune, code_departement FROM lieu WHERE rang = 1")}
    etab = dict(con.execute("SELECT id, etablissement FROM formation"))
    enrichies = sorted(i for i in val if not i.startswith("univ:"))
    neuves = sorted(i for i in val if i.startswith("univ:e"))
    roles = sorted(i for i, v in val.items() if v.get("ecole_places_2026") and any(
        e.get("role") or e.get("campus") for e in json.loads(v["ecole_places_2026"])))
    concours = sorted(r[0] for r in con.execute("SELECT noeud_id FROM noeud WHERE noeud_id LIKE 'concours:%'"))
    lic = sorted(i for i, v in val.items() if "licence" in (v.get("ecole_rncp_type") or "").lower() and i in lieu)
    mas = sorted(i for i, v in val.items() if "master" in (v.get("ecole_rncp_type") or "").lower()
                 and v.get("ecole_porte") in ("M1", "M2") and i in lieu)
    if min(len(enrichies), len(neuves), len(roles), len(concours), len(lic), len(mas)) == 0:
        raise SystemExit("une population de tirage est vide : la base ne porte pas la couche 1")
    pris = rng.sample(enrichies, 8) + rng.sample(neuves, 6)
    pris += rng.sample(concours, 2) + rng.sample(sorted(set(roles) - set(pris)), 2)      # sans doublon
    appels = [("lire_fiche", {"id": i}) for i in pris]
    appels += [("chercher_formations", {"communes": [lieu[i][0]]}) for i in rng.sample([n for n in neuves if n in lieu], 4)]
    appels += [("chercher_formations", {"types": ["licence"], "communes": [lieu[i][0]]}) for i in rng.sample(lic, 3)]
    appels += [("chercher_masters", {"departements": [lieu[i][1]]}) for i in rng.sample(mas, 3)]
    appels += [("trouver_formation", {"texte": etab[i]}) for i in rng.sample(neuves, 2)]
    rng.shuffle(appels)
    return appels


def tirer_pr_b(con: sqlite3.Connection, rng: random.Random) -> list[tuple[str, dict, str | None]]:
    """(outil, arguments, marque attendue dans la sortie ou None) : une fiche par correction de la PR B."""
    un = lambda sql: rng.choice([r[0] for r in con.execute(sql)])  # noqa: E731
    lieu = {i: (c, d) for i, c, d in con.execute("SELECT id, commune, code_departement FROM lieu WHERE rang = 1")}
    alt = un("SELECT DISTINCT id FROM alternance_lien WHERE rattachee_par = 'commune' ORDER BY id")
    sel = un("SELECT id FROM formation WHERE espace = 'psup' AND selectivite IS NULL ORDER BY id")
    cond = un("SELECT DISTINCT id FROM valeur WHERE champ = 'cout.montant_sous_condition' AND valeur_num = 1 ORDER BY id")
    cs = un("SELECT id FROM formation WHERE intitule LIKE 'Certificat de Spécialisation - %' ORDER BY id")
    # Places par voie (M17a) : lues par src/v2/sante.py dans la vue `fait_expose` (indicateurs capacites_mmopk_*_las1).
    las = un("SELECT DISTINCT e.id FROM fait_expose e JOIN formation f ON f.id = e.id WHERE f.type = 'las' "
             "AND e.indicateur LIKE 'capacites_mmopk_%_las1' ORDER BY e.id")
    # Types que le filtre `types` admet (mesure du 18/11 : les 24 lieux à vérifier portent aussi « autre », refusé).
    av = un("SELECT f.id FROM formation f JOIN lieu l ON l.id = f.id AND l.rang = 1 WHERE l.precision_geo = 'a_verifier' "
            "AND f.type IN ('licence', 'pass', 'las', 'but', 'bts', 'cpge') ORDER BY f.id")
    od = un("SELECT id FROM valeur WHERE champ = 'candidats_classes' AND session = '2025' AND source_id = 'parcoursup_2025' "
            "AND id IN (SELECT id FROM valeur WHERE champ = 'fiche_publique_annee_en_cours' AND statut = 'non_disponible') "
            "ORDER BY id")
    ins = un("SELECT DISTINCT id FROM valeur WHERE champ = 'insertion' AND raison LIKE 'aucune ligne InserSup trouvée%' "
             "ORDER BY id")
    typ, fil = con.execute("SELECT type, coalesce(specialite, filiere) FROM formation WHERE id = ?", (av,)).fetchone()
    fil = re.sub(r"^(mention|spécialité)\s+", "", fil or "", flags=re.I)
    return [("lire_fiche", {"id": alt, "detail": True}, "(autre établissement de la commune)"),
            ("lire_fiche", {"id": sel}, None),
            ("lire_fiche", {"id": cond, "detail": True}, None),
            ("chercher_formations", {"types": ["cs"], "communes": [lieu[cs][0]]}, cs),
            ("suites", {"id": las}, "en LAS 1"),            # la chaîne d'une voie santé sort par suites (lot PASS/LAS)
            ("chercher_formations", {"types": [typ], "communes": [lieu[av][0]], "intitule_contient": fil},
             "lieu des cours à vérifier"),
            ("lire_fiche", {"id": od, "detail": True}, None),
            ("lire_fiche", {"id": ins, "detail": True}, "aucune ligne InserSup")]


def main() -> None:
    base = sys.argv[1]
    if SORTIE.exists() and any(SORTIE.iterdir()):
        raise SystemExit(f"{SORTIE} existe déjà et n'est pas vide : rien n'est écrasé")
    from src.eval.couverture.acces import outils_servis
    from src.v2.pipeline import EtatConversation
    con = sqlite3.connect(f"file:{base}?immutable=1", uri=True)
    rng = random.Random(GRAINE)
    appels = [(n, a, None) for n, a in tirer(con, rng)] + tirer_pr_b(con, rng)
    rng.shuffle(appels)
    if len(appels) != 38:
        raise SystemExit(f"{len(appels)} appels, 38 attendus")
    o = outils_servis(base)
    SORTIE.mkdir(parents=True, exist_ok=True)
    tirage = Path(str(SORTIE) + "-tirage")
    tirage.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(Path(__file__).with_name("CONSIGNE.md"), SORTIE / "CONSIGNE.md")
    index = ["# Relecture indépendante de l'affichage, V3b couche 1", "", "Lire `CONSIGNE.md` d'abord. Fichiers :", ""]
    for k, (nom, args, marque) in enumerate(appels, 1):
        r = o.executer(nom, json.dumps(args, ensure_ascii=False), EtatConversation())
        if r.erreur or not r.texte.strip():
            raise SystemExit(f"S-{k:02d} : sortie vide ou en erreur ({nom} {args}) : {r.texte[:120]}")
        if marque and marque not in r.texte:
            raise SystemExit(f"S-{k:02d} : la correction tirée ne se voit pas ({nom} {args}, marque {marque!r})")
        (SORTIE / f"S-{k:02d}.md").write_text(f"# S-{k:02d}\n\nOutil : `{nom}`\n\nArguments : `{json.dumps(args, ensure_ascii=False)}`"
                                             f"\n\n## Sortie (texte que lit le modèle, en entier)\n\n```\n{r.texte}\n```\n",
                                             encoding="utf-8")
        index.append(f"- `S-{k:02d}.md`")
    (SORTIE / "INDEX.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    (tirage / "TIRAGE.json").write_text(json.dumps({"graine": GRAINE, "base": base, "appels": [
        {"outil": n, "arguments": a, "marque_pr_b": m} for n, a, m in appels]},
                                                   ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    ecrits = sorted(SORTIE.glob("S-*.md"))
    if len(ecrits) != 38:
        raise SystemExit(f"dossier incomplet : {len(ecrits)} sorties sur 38")
    print(json.dumps({"sorties": len(ecrits), "dossier": str(SORTIE), "tirage": str(tirage)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
