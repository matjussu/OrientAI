"""Revue d'affichage du train 1 (décision de Matteo 15615, relayée par Jarvis le 17/11) : ce que les outils du moteur
rendent RÉELLEMENT sur la base assemblée, famille par famille, pour une relecture indépendante (agent en lecture seule).

Usage :
    PYTHONPATH=. python docs/catalogue/revue/revue_affichage.py <base> <ids.json de session_catalogue> <sortie> [graine]

Pour chaque famille : 5 fiches tirées au hasard (graine écrite dans INDEX.md), la sortie EXACTE de lire_fiche (essentiel
puis détail) ou de metiers, puis 3 recherches voisines construites sur la première fiche tirée, chacune avec ce
qu'elle doit montrer ou ne jamais montrer. Les outils sont ceux de la v2w du code (mêmes activations que src/api/v2.py,
sans la mémoire de l'élève). Un fichier texte par famille. Aucune écriture dans la base (lecture seule).
"""
from __future__ import annotations

import csv
import hashlib
import json
import random
import sqlite3
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
from src.collect.graphe_fiches_sise import REGLE as REGLE_SISE  # noqa: E402
from src.v2.outils import Outils  # noqa: E402

N = 5


def tirer(ids: list[str], rng: random.Random, n: int = N) -> list[str]:
    ids = sorted(set(ids))
    return rng.sample(ids, min(n, len(ids)))


def familles(con: sqlite3.Connection, ids_session: dict, rng: random.Random) -> dict[str, dict]:
    q = lambda sql, *a: [r[0] for r in con.execute(sql, a)]  # noqa: E731
    en_base = set(q("SELECT id FROM formation"))
    pref = {"psup": "psup:", "app": "psup_app:"}
    neuves = {pref[e] + g for e, v in ids_session["ids_neuves"].items() for g in v} & en_base
    non_publiees = {pref[e] + g for e, v in ids_session.get("ids_sans_chiffres_publies", {}).items() for g in v} & en_base
    lp = q("SELECT id FROM formation WHERE type_libelle = 'Licence professionnelle' AND espace = 'univ'")
    lp_2_3 = q("SELECT f.id FROM formation f JOIN fait x ON x.portee = 'an:sise:fiche:' || f.id "
               "WHERE f.type_libelle = 'Licence professionnelle' AND x.population LIKE '%2 ou 3 ans%'")
    m2 = q("SELECT f.id FROM formation f JOIN noeud n ON n.noeud_id = f.id WHERE n.cree_par_regle = ? AND f.type = 'master'",
           REGLE_SISE)
    with (RACINE / "docs/catalogue/b445/doubles_2026.csv").open(encoding="utf-8") as fh:
        doubles = [x["id"] for x in csv.DictReader(fh, delimiter=";") if x["id"] in en_base]
    poursuites = q("SELECT DISTINCT l1.de FROM lien l1 JOIN lien l2 ON l2.de = l1.vers AND l2.nature = 'poursuite_onisep' "
                   "WHERE l1.nature = 'releve_de' AND l1.de NOT LIKE 'dn:%' AND l1.de IN (SELECT id FROM formation)")
    metiers = q("SELECT DISTINCT n.libelle FROM noeud n JOIN fait f ON f.portee = n.noeud_id "
                "WHERE n.type_noeud = 'metier' AND f.indicateur IN ('salaire_debutant_onisep', 'marche_travail_onisep')")
    metiers_nr = q("SELECT DISTINCT n.libelle FROM noeud n JOIN fait f ON f.portee = n.noeud_id "
                   "WHERE n.type_noeud = 'metier' AND f.indicateur = 'formations_min_non_reliees_onisep'")
    return {
        "licences_pro": {"tirees": tirer(lp, rng, N - 1) + tirer(lp_2_3, rng, 1), "population": len(lp), "ids": lp,
                         "note": "dont 1 classée « en 2 ou 3 ans » par SISE"},
        "m2_sans_ancre": {"tirees": tirer(m2, rng), "population": len(m2), "ids": m2},
        "neuves_catalogue_2026": {"tirees": tirer(sorted(neuves - non_publiees), rng), "population": len(neuves - non_publiees),
                                  "ids": sorted(neuves - non_publiees)},
        "chiffres_non_publies": {"tirees": tirer(sorted(non_publiees), rng), "population": len(non_publiees),
                                 "ids": sorted(non_publiees)},
        "doubles_diplomes": {"tirees": tirer(doubles, rng), "population": len(doubles), "ids": doubles},
        "poursuites_onisep": {"tirees": tirer(poursuites, rng), "population": len(poursuites), "ids": poursuites},
        "metiers": {"tirees": tirer(metiers, rng, N - 2) + tirer(metiers_nr, rng, 2), "population": len(set(metiers) | set(metiers_nr)),
                    "ids": sorted(set(metiers) | set(metiers_nr)),
                    "outil": "metiers", "note": "3 avec salaire ou marché du travail, 2 avec formations non reliées"},
    }


def commune(con, fid: str) -> str | None:
    r = con.execute("SELECT commune FROM lieu WHERE id = ? ORDER BY rang LIMIT 1", (fid,)).fetchone()
    return r[0] if r else None


def recherches(con, fam: str, premiere: str) -> list[tuple[str, dict, str]]:
    """Trois recherches voisines par famille (quatre pour les métiers), avec ce qu'elles doivent montrer ou ne jamais montrer."""
    if fam == "metiers":
        return [("metiers", {"metier": premiere}, "le métier, son salaire et son marché du travail cités avec leur source"),
                ("metiers", {"mention": "licence pro mention métiers de l'informatique : applications web"},
                 "les métiers d'une licence pro, liens validés seulement (Matteo 15603)"),
                ("metiers", {"mention": "BTS services informatiques aux organisations"}, "aucun salaire inventé"),
                *[("metiers", {"id": lp}, "les métiers d'une fiche de licence pro reliée (liens validés, Matteo 15603)")
                  for (lp,) in con.execute(
                      "SELECT f.id FROM formation f JOIN lien l ON l.de = f.id AND l.nature = 'releve_de' "
                      "JOIN lien m ON m.de = l.vers AND m.nature = 'accessible_avec' AND m.statut = 'valide' "
                      "WHERE f.type_libelle = 'Licence professionnelle' ORDER BY f.id LIMIT 1")]]
    f = con.execute("SELECT intitule, type, filiere FROM formation WHERE id = ?", (premiere,)).fetchone()
    intitule, type_, filiere = f if f else ("", "", "")
    ville = commune(con, premiere)
    if fam == "licences_pro":
        return [("chercher_formations", {"types": ["licence"], "communes": [ville]}, "AUCUNE licence pro"),
                ("chercher_formations", {"types": ["licence_pro"], "communes": [ville]},
                 "les licences pro de la ville, sous l'en-tête SISE, jamais « site de l'université »"),
                ("chercher_formations", {"types": ["licence_pro"], "communes": [ville], "apprentissage": True},
                 "jamais « pas en alternance » : alternance non renseignée par la source")]
    if fam == "m2_sans_ancre":
        return [("trouver_formation", {"texte": intitule}, "la fiche en tête"),
                ("chercher_masters", {"mention_contient": filiere or intitule}, "masters de la mention ; jamais d'« entrée » en M2 affirmée"),
                ("lire_fiche", {"id": premiere, "detail": True}, "inscrits en M2 dits comme des inscrits, jamais comme des places")]
    if fam in ("neuves_catalogue_2026", "chiffres_non_publies"):
        attendu = ("chiffres absents : « chiffres non publiés par Parcoursup pour cette formation », jamais « nouvelle »"
                   if fam == "chiffres_non_publies" else
                   "chiffres absents : « nouvelle au catalogue 2026, chiffres de sa première session pas encore publiés »")
        return [("trouver_formation", {"texte": intitule, "commune": ville}, "la fiche en tête"),
                ("chercher_formations", {"intitule_contient": (filiere or intitule)[:60], "communes": [ville]},
                 "la fiche listée sans aucun chiffre inventé"),
                ("lire_fiche", {"id": premiere, "detail": True}, attendu)]
    if fam == "doubles_diplomes":
        return [("trouver_formation", {"texte": intitule}, "la fiche en tête"),
                ("chercher_formations", {"types": ["licence"], "intitule_contient": "double", "communes": [ville]},
                 "doubles licences de la ville"),
                ("lire_fiche", {"id": premiere, "detail": True}, "les deux mentions quand c'est une vraie double licence")]
    if fam == "poursuites_onisep":
        return [("lire_fiche", {"id": premiere, "detail": True},
                 "« Poursuites d'études citées par l'Onisep », jamais une garantie d'admission"),
                ("chercher_formations", {"types": ["licence_pro"], "intitule_contient": "informatique"},
                 "licences pro listables après un BTS ou un BUT"),
                ("trouver_formation", {"texte": "que faire après un BTS SIO"}, "à lire : ce que l'outil rend tel quel")]
    return []


def main(base: Path, ids_json: Path, sortie: Path, graine: int) -> int:
    sortie.mkdir(parents=True, exist_ok=True)
    rng = random.Random(graine)
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    fams = familles(con, json.loads(ids_json.read_text(encoding="utf-8")), rng)
    o = Outils(chemin_base=base, conversation=True, fil=True, l4=True)
    o.activer_metiers(v06=True)
    o.activer_lot_v2()
    o.activer_perimetre()
    o.activer_licence_pro()
    index = [f"# Revue d'affichage du train 1\n", f"- base : `{base}` (sha256 du fichier "
             f"{hashlib.sha256(base.read_bytes()).hexdigest()[:12]})", f"- graine : {graine}",
             "- outils : v2w du code de feat/train-1 (src/api/v2.py), sans la mémoire de l'élève", ""]
    for fam, d in fams.items():
        if not d["tirees"]:
            raise SystemExit(f"famille {fam} vide : la revue porterait sur zéro fiche")
        blocs = [f"# Famille : {fam}", f"Population : {d['population']} ; tirées : {', '.join(d['tirees'])}"
                 + (f" ({d['note']})" if d.get("note") else ""), ""]
        for x in d["tirees"]:
            if d.get("outil") == "metiers":
                blocs += [f"## metiers(metier={x!r})", o.executer("metiers", {"metier": x}).texte, ""]
                continue
            for detail in (False, True):
                blocs += [f"## lire_fiche({x}, detail={detail})", o.executer("lire_fiche", {"id": x, "detail": detail}).texte, ""]
        for outil, args, attendu in recherches(con, fam, d["tirees"][0]):
            blocs += [f"## RECHERCHE VOISINE {outil}({json.dumps(args, ensure_ascii=False)})", f"Doit : {attendu}",
                      o.executer(outil, args).texte, ""]
        (sortie / f"{fam}.txt").write_text("\n".join(blocs) + "\n", encoding="utf-8")
        index.append(f"- `{fam}.txt` : population {d['population']}, {len(d['tirees'])} tirées"
                     + (f" ({d['note']})" if d.get("note") else ""))
    (sortie / "INDEX.md").write_text("\n".join(index) + "\n", encoding="utf-8")
    print("\n".join(index))
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 20261117))
