"""Relecture groupée du lot L4 (ordre 2026-10-27-1555) pour Matteo : une séance, une reco par ligne. Lecture seule.

Écrit `docs/couverture/l4/RELECTURE-l4.md` et `docs/couverture/l4/relecture/*.csv`. Tout vient de la base construite et des
tables : aucun libellé, identifiant ni chiffre tapé. Critères écrits avant la liste :
- types d'un seul domaine (rangés d'un bloc) : le poste et son domaine, reco « valider » ;
- spécialités rapprochées du RNCP : une ligne par spécialité, avec la fiche RNCP et son groupe NSF, reco « valider »
  quand le groupe a une ligne d'affichage validée, « à trancher » sinon ;
- spécialités sans rapprochement (dehors) : leur cause, reco « dehors pour ce lot » ;
- diplôme unique d'une école d'ingénieurs (règle neuve) : la règle, reco « valider » ;
- fiches déjà en base que les types neufs retyperaient : reco « retyper avec la version P1 » ;
- relecture une par une des 121 doubles (13655) : rappel des comptes, pour contrôle.

    python docs/couverture/l4/relecture_l4.py <base.sqlite>
"""
import csv
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE / "docs/couverture"))
sys.path.insert(0, str(RACINE))
from relecture_lots12 import tableau  # noqa: E402
from src.collect.nsf_bts import GroupesBTS  # noqa: E402

ICI = Path(__file__).resolve().parent
DOM = RACINE / "data/reference/domaines"


def lire(p: Path) -> list[dict]:
    with p.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def ecrire(nom: str, lignes: list[dict]) -> None:
    (ICI / "relecture").mkdir(exist_ok=True)
    if not lignes:
        raise ValueError(f"{nom} : liste vide")
    with (ICI / "relecture" / nom).open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(lignes[0]), delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)


def main(base: str) -> int:
    con = sqlite3.connect(f"file:{base}?mode=ro&immutable=1", uri=True)
    q = lambda s, *a: con.execute(s, a).fetchall()  # noqa: E731
    aff = {r["cle"]: r["libelle"] for r in lire(DOM / "affichage.csv")}
    nsf = GroupesBTS.charger([], [])
    sise = {(r["niveau"], r["code"]): (r["affichage"], r["statut"]) for r in lire(DOM / "affiche_comme.csv")
            if r["nomenclature"] == "sise"}
    lib_nsf = {r["code"]: r["libelle"] for r in lire(DOM / "nsf.csv")}
    spec = lire(DOM / "specifiques_nsf.csv")
    en_base = Counter()
    for (regle,) in q("SELECT domaine_regle FROM formation WHERE domaine_regle LIKE 'SPEC:%'"):
        en_base[regle.split(":")[1]] += 1
    md = ["# Relecture groupée du lot L4 (formations spécifiques), pour Matteo", "",
          "Une séance, sept sections. Réponds section par section : « ok » (toutes les recos) ou les lignes à changer. Rien "
          "de ce qui suit n'est montré à un élève avant ta réponse (rangements et rattachements proposés) ; elle est recopiée "
          "dans les tables avec son numéro. Détail : `relecture/*.csv`.", "",
          "Fiches neuves du lot : " + ", ".join(f"{t} {n}" for t, n in sorted(en_base.items())) + f" ({sum(en_base.values())}).", ""]

    def poste(x: dict) -> tuple[str, str]:
        if x["nomenclature"] == "nsf":
            a = nsf.cle_affichage(x["code"])
            return (aff.get(a[0], a[0]), a[1]) if a else ("aucun", "")
        a = sise.get((x["niveau"], x["code"]))
        return (aff.get(a[0], a[0]), a[1]) if a else ("aucun", "")

    # 1. Types rangés d'un bloc.
    l1 = []
    for x in spec:
        if x["specialite"] != "*":
            continue
        d, st = poste(x)
        l1.append({"type": x["type"], "fiches": x["fiches"], "poste": f"{x['nomenclature']} {x['niveau']} {x['code']}",
                   "domaine": d, "affichage_du_poste": st, "raison": x["note"].removeprefix("par type : "), "reco": "valider"})
    ecrire("1_types_par_bloc.csv", l1)
    md += [f"## 1. Types rangés d'un bloc : {len(l1)} types, {sum(int(x['fiches']) for x in l1)} formations", "",
           "Un poste par type, pour les types d'un seul domaine. Une école d'ingénieurs reste en ingénieur quelle que soit sa "
           "spécialité (section 5).", "", tableau(l1, ["type", "fiches", "domaine", "raison", "reco"]), "",
           "Réponse : ok / autre domaine.", ""]

    # 2. Spécialités rapprochées du RNCP.
    l2 = []
    for x in spec:
        if x["specialite"] == "*":
            continue
        d, st = poste(x)
        l2.append({"type": x["type"], "specialite": x["specialite"], "fiches": x["fiches"], "groupe_nsf": x["code"],
                   "libelle_nsf": lib_nsf.get(x["code"], ""), "domaine": d, "affichage_du_poste": st,
                   "rncp": x["preuve"].removeprefix("rncp_export_2026_10:"),
                   "reco": "valider" if st == "valide" else f"à trancher (affichage {d} encore proposé)"})
    l2.sort(key=lambda x: (x["type"], -int(x["fiches"])))
    ecrire("2_specialites_rncp.csv", l2)
    par_dom = Counter()
    for x in l2:
        par_dom[(x["type"], x["domaine"])] += int(x["fiches"])
    resume = [{"type": t, "domaine": d, "fiches": n} for (t, d), n in sorted(par_dom.items(), key=lambda kv: (kv[0][0], -kv[1]))]
    md += [f"## 2. Spécialités rapprochées du RNCP : {len(l2)} spécialités, {sum(int(x['fiches']) for x in l2)} formations", "",
           "Chaque spécialité Parcoursup est rapprochée d'une fiche du RNCP de France compétences (export du 05/10/2026) par "
           "l'intitulé égal, normé (marques de type, de niveau, de genre et option retirées des deux côtés) ; son code NSF "
           "donne le groupe, le groupe donne le domaine. Échantillon de 20 rapprochements et toutes les options relus à l'œil "
           "le 27/10, tous justes. Résumé par type et domaine (liste complète dans le CSV) :", "",
           tableau(resume, ["type", "domaine", "fiches"]), "",
           f"Recos : « valider » pour {sum(x['reco'] == 'valider' for x in l2)} spécialités ; « à trancher » pour "
           f"{sum(x['reco'] != 'valider' for x in l2)} (domaine d'affichage du groupe encore proposé, CSV).", "",
           "Réponse : ok / lignes à changer.", ""]

    # 3. Spécialités dehors.
    l3 = lire(ICI / "mesures/specifiques_dehors.csv")
    causes = Counter()
    for x in l3:
        causes[(x["type"], x["cause"].split(" [")[0].split(" ['")[0])] += int(x["fiches"])
    l3r = [{"type": t, "cause": c, "fiches": n, "reco": "dehors pour ce lot"} for (t, c), n in sorted(causes.items(), key=lambda kv: -kv[1])]
    ecrire("3_dehors.csv", [{**x, "reco": "dehors pour ce lot"} for x in l3])
    md += [f"## 3. Formations laissées dehors : {sum(int(x['fiches']) for x in l3)} fiches des types du lot", "",
           "Aucune fiche RNCP de même intitulé, ou des fiches de groupes NSF différents : rien n'est deviné. Les FCIL sont des "
           "certifications locales, sans fiche nationale. Le CSV donne chaque spécialité, avec les groupes en présence.", "",
           tableau(l3r, ["type", "cause", "fiches", "reco"]), "",
           "Réponse : ok / spécialités à ranger (dire le domaine).", ""]

    # 4. Écoles d'ingénieurs : spécialité.
    sp = json.loads((ICI / "mesures/specialites_ingenieur.json").read_text(encoding="utf-8"))
    l4 = [{"verdict": k, "fiches": v} for k, v in sp["verdicts"].items()]
    md += [f"## 4. Spécialité des écoles d'ingénieurs : {sp['fiches']} fiches", "",
           "Source : les diplômes d'ingénieur qu'Onisep publie à la même UAI (`mesures/specialites_ingenieur.csv`). Un seul : sa "
           "spécialité ; plusieurs : tous listés, aucun choisi ; aucun : dit. Rien n'est lu dans l'intitulé de la fiche.", "",
           tableau(l4, ["verdict", "fiches"]), "", "Réponse : ok / non.", ""]

    # 5. Règle neuve : diplôme unique de l'école.
    n_ing = q("SELECT count(*) FROM lien WHERE regle_id = 'diplome_unique_ecole_ingenieur'")[0][0]
    md += [f"## 5. Insertion d'une école d'ingénieurs : règle du diplôme unique ({n_ing} fiches)", "",
           "Une formation post-bac d'école d'ingénieurs est reliée au taux InserSup du seul diplôme d'ingénieur que son "
           "établissement publie (même établissement, contrôle T-INGENIEUR-UNIQUE). Les intitulés diffèrent par construction : "
           "la règle est proposée, aucun taux n'est montré avant ta réponse. Reco : valider (le diplôme est le seul de l'école ; "
           "plusieurs diplômes ou aucun : non disponible, avec sa raison).", "", "Réponse : ok / non.", ""]

    # 6. Fiches déjà en base que les types neufs retyperaient.
    l6 = [{"id": i, "type_actuel": t, "intitule": n[:80], "reco": "retyper avec la version P1 de src/v2"}
          for i, t, n in q("SELECT id, type, intitule FROM formation WHERE type = 'autre' AND domaine_regle NOT LIKE 'SPEC:%' AND "
                           "(intitule LIKE 'FCIL%' OR intitule LIKE 'DEUST%' OR intitule LIKE 'DN MADE%' OR intitule LIKE "
                           "'BPJEPS%' OR intitule LIKE 'DEJEPS%' OR intitule LIKE 'Diplôme National d''Art%' OR intitule LIKE "
                           "'Sciences Po%' OR intitule LIKE 'DSP%') ORDER BY id")]
    ecrire("6_retypage.csv", l6)
    md += [f"## 6. Fiches déjà en base de type « autre » que les types neufs désignent : {len(l6)}", "",
           "Elles gardent leur type et leur rangement validé (règles « autre » de regles_par_type.csv) ; les retyper change le "
           "type d'une fiche servie : avec la version P1 de src/v2, qui apprend les types neufs.", "",
           tableau(l6, ["id", "type_actuel", "intitule", "reco"]), "", "Réponse : ok / non.", ""]

    # 6 bis. Doubles neufs (licences entrées par les mentions tranchées en 13655).
    l6b = [{"id": x["id"], "intitule": x["intitule"][:90], "note": x["note"][:160],
            "reco": "double Sciences et technologies + Musicologie : deux principaux, sans le principal supplémentaire "
                    "(maths) de la licence Sciences et technologies" if "Musicologie" in x["intitule"] else "à trancher"}
           for x in lire(DOM / "doubles_licences.csv") if x["classe"] == "a_relire" and x["statut"] == "propose"]
    if l6b:
        ecrire("6b_doubles_neufs.csv", l6b)
        md += [f"## 6 bis. Doubles neufs : {len(l6b)}", "",
               "Entrés avec les licences Sciences et technologies tranchées en 13655. Le rangement refuse un principal "
               "supplémentaire sur une double : ils restent rangés par la mention de leur fiche, proposés, jusqu'à ta "
               "réponse.", "", tableau(l6b, ["id", "intitule", "reco"]), "", "Réponse : ok / autre.", ""]

    n_doubles_ins = q("SELECT count(DISTINCT de) FROM lien WHERE regle_id = 'paysage_etablissement' AND statut = 'propose' "
                      "AND motif LIKE '%intitule_double_diplome%' AND de IN (SELECT id FROM formation WHERE domaine_regle "
                      "LIKE 'MENTION:%')")[0][0]
    # 7. Constats sans décision.
    md += ["## 7. Constats sans décision (BACKLOG)", "",
           "- Suite et métiers : aucun lien pour les types du lot (complétude, `mesures/completude_l4.json`) ; métiers par la "
           "table de correspondance Onisep des spécialités, chaînes de procédure (droit, travail social, écoles d'art, IEP).",
           "- Insertion : aucune source ouverte par formation pour l'EFTS, le DN MADE, le DNA, les écoles d'art, les IEP, le "
           "BPJEPS ; apprentissage absent des jeux utilisés (CS, titres pro, DEUST, EFTS).",
           "- « Droit et maths » (13655) : aucune double licence Droit-Mathématiques dans Parcoursup 2025 (0 intitulé, mesure "
           "du 27/10) ; ce que les outils rendent est au test d'accès.",
           f"- Insertion des doubles de L3 : {n_doubles_ins} fiches gardent leur rattachement d'établissement proposé après la "
           "recopie de 13655, qui portait sur leur rangement. La règle de prudence (« la ligne de la source ne décrit "
           "peut-être qu'une des deux mentions ») ne se lève que lien par lien (`liens_releves.csv`). La relecture L3 "
           "(section 6) l'annonçait levée par la recopie : c'était imprécis. Question pour toi : valider ces rattachements, "
           "ou les garder cachés (B217).", ""]
    (ICI / "RELECTURE-l4.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps({"bloc": len(l1), "specialites": len(l2), "dehors": len(l3), "retypage": len(l6), "ingenieur_unique": n_ing},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
