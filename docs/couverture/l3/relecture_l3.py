"""Relecture groupée du lot L3 (ordre 2026-10-27-1345) pour Matteo : une séance, une reco par ligne. Lecture seule.

Écrit `docs/couverture/l3/RELECTURE-l3.md` et `docs/couverture/l3/relecture/*.csv`. Tout vient de la base construite et des
tables : aucun libellé, identifiant ni chiffre tapé. Critères écrits avant la liste :
- CPGE littéraires : le domaine de chaque voie (ligne d'inclusion et règle par type), reco « valider » ;
- licences et BUT laissés dehors : une ligne par filière, avec sa cause (secteur SISE absent ou multiple) ;
- doubles diplômes (B182) : « double_licence » écrit par le script quand les deux mentions sont nationales, reco
  « valider » ; « a_relire » : reco « licence_plus_autre » (principal = la mention de la fiche, décision Q6 de 11295) ;
- suites : graphies de l'annexe 2026 qui ne joignent pas une mention Parcoursup (LLCER, STAPS), reco par cas ;
- métiers : règle R1 de Matteo (11546), un métier d'accès Onisep inférieur à bac + 2 est « reco : retirer ».

    python docs/couverture/l3/relecture_l3.py <base.sqlite>
"""
import csv
import json
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE / "docs/couverture"))
sys.path.insert(0, str(RACINE))
from relecture_lots12 import Base, sous_bac2, tableau  # noqa: E402

ICI = Path(__file__).resolve().parent
DOM = RACINE / "data/reference/domaines"
MET = RACINE / "data/reference/metiers"
L3 = "(SELECT id FROM formation WHERE domaine_regle LIKE 'MENTION:%' OR domaine_regle IN ('L01', 'L02', 'L03'))"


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
    b = Base(con)
    q = b.q
    aff = {r["cle"]: r["libelle"] for r in lire(DOM / "affichage.csv")}
    md = ["# Relecture groupée du lot L3 (licences, BUT, CPGE littéraires), pour Matteo", "",
          "Une séance, six sections. Réponds section par section : « ok » (toutes les recos) ou les lignes à changer. Rien de "
          "ce qui suit n'est montré à un élève avant ta réponse ; elle est recopiée dans les tables avec son numéro. Détail : "
          "`relecture/*.csv`.", ""]
    n_l3 = q(f"SELECT type, count(*) FROM formation WHERE id IN {L3} GROUP BY type ORDER BY type")
    md += ["Fiches neuves du lot : " + ", ".join(f"{t} {n}" for t, n in n_l3) + ".", ""]

    # 1. CPGE littéraires.
    inc = {x["valeur"]: x for x in lire(DOM / "inclusion.csv") if x["critere"] == "regle" and x["valeur"] in ("L01", "L02", "L03")}
    par_type = [x for x in lire(DOM / "regles_par_type.csv") if x["id"].startswith("CL-")]
    l1 = []
    for regle, x in sorted(inc.items()):
        n = q("SELECT count(*) FROM formation WHERE domaine_regle = ?", regle)[0][0]
        exemples = [r[0] for r in q("SELECT DISTINCT filiere FROM formation WHERE domaine_regle = ? ORDER BY filiere", regle)]
        regles = ", ".join(r["id"] for r in par_type if r["domaine_regle"] == regle)
        l1.append({"voie": x["note"], "formations": n, "filieres": " / ".join(exemples), "domaine": aff[x["affichage"]],
                   "regles_rangement": regles, "reco": "valider"})
    ecrire("1_cpge_litteraires.csv", l1)
    md += [f"## 1. CPGE littéraires : {len(l1)} voies, {sum(x['formations'] for x in l1)} formations", "",
           "Domaine affiché de chaque voie (ligne d'inclusion et règles de rangement par groupe NSF). Sans validation, ces "
           "prépas existent et se trouvent par leur nom, sans bloc de domaine. Aucune suite en base pour elles (section 6).",
           "", tableau(l1, ["voie", "formations", "domaine", "regles_rangement", "reco"]), "",
           "Réponse : ok / autre domaine.", ""]

    # 2. Licences et BUT laissés dehors (secteur SISE absent ou multiple) : relus dans le corpus d'entrée de la base.
    # Comptes de la construction (manifeste) et détail par filière écrit par ecrire_listes_l3.py (même règle) : les deux
    # doivent concorder, sinon la liste ne décrit pas la base.
    manifeste = json.loads(Path(base).with_name("base_etape_c.manifest.json").read_text(encoding="utf-8"))
    comptes = {k.removeprefix("exclues:"): v for k, v in manifeste["comptes_construction"].items()
               if k.startswith(("exclues:Licence", "exclues:BUT"))}
    from src.collect.graphe_domaines import AFFICHE
    cle_poste = {p: a.removeprefix("dom:aff:") for p, a in q(f"{AFFICHE} SELECT poste, aff FROM affiche")}

    def reco_dehors(secteurs: str) -> str:
        cles = {cle_poste.get(f"dom:sise:sect:{s}") for s in secteurs.split(",") if s}
        if len(cles) == 1 and None not in cles:
            return f"ranger en {aff[cles.pop()]}, à confirmer (ses secteurs s'affichent tous ainsi)"
        return "dehors pour ce lot" if not cles else "à trancher : " + ", ".join(sorted(aff.get(c, str(c)) for c in cles))
    l2 = [{"filiere": x["fili"], "mention": x["mention"], "cause": x["cause"], "secteurs_sise": x["secteurs"],
           "formations": int(x["formations"]), "reco": reco_dehors(x["secteurs"])} for x in lire(ICI / "mesures/l3_exclues.csv")]
    detail = Counter()
    for x in l2:
        detail[f"{x['filiere']}:{x['cause']}"] += x["formations"]
    if dict(detail) != comptes:
        raise ValueError(f"exclues : détail {dict(detail)} contre manifeste {comptes}")
    ecrire("2_dehors.csv", l2)
    md += [f"## 2. Licences et BUT laissés dehors : {sum(x['formations'] for x in l2)} formations", "",
           "Leur mention ne donne pas un secteur SISE unique dans InserSup (0 : mention absente ; 2 ou 4 : plusieurs). Ils "
           "restent dehors, comptés. Reco par ligne : quand tous leurs secteurs s'affichent sous le même domaine, les y ranger ; "
           "sinon trancher ou les laisser dehors (B210).", "", tableau(l2, ["filiere", "mention", "cause", "secteurs_sise", "formations", "reco"]), "",
           "Réponse : ok / à rapprocher maintenant.", ""]

    # 3. Doubles diplômes (B182).
    doubles = [x for x in lire(DOM / "doubles_licences.csv") if x["statut"] == "propose"]
    paires = Counter((x["classe"], x["mention_1"], x["mention_2"]) for x in doubles)
    l3 = [{"classe": c, "mention_1": m1, "mention_2": m2, "formations": n,
           "reco": "valider" if c == "double_licence" else "licence_plus_autre (principal : la mention de la fiche)"}
          for (c, m1, m2), n in sorted(paires.items(), key=lambda x: (x[0][0], -x[1]))]
    ecrire("3_doubles.csv", l3)
    n_dl = sum(x["formations"] for x in l3 if x["classe"] == "double_licence")
    n_ar = sum(x["formations"] for x in l3 if x["classe"] == "a_relire")
    md += [f"## 3. Doubles diplômes (B182) : {len(doubles)} licences, dont {n_dl} doubles licences lues et {n_ar} à classer", "",
           "Avant le lot, un intitulé de double diplôme hors de la table arrêtait la construction ; ils sont rangés en "
           "« proposé » et n'ont ni bloc de domaine, ni mention reliée, ni insertion montrée avant ta réponse. Doubles "
           "licences : les deux mentions nationales lues dans l'intitulé par le script de la table. À classer : reco "
           "« licence plus autre chose », rangée par la mention de sa fiche (ta décision Q6 de 11295).", "",
           tableau([x for x in l3 if x["classe"] == "double_licence"][:25], ["mention_1", "mention_2", "formations", "reco"]),
           "", f"(liste complète des {len([x for x in l3 if x['classe'] == 'double_licence'])} paires dans le CSV)", "",
           f"À classer : {n_ar} formations, une décision pour toutes (reco ci-dessus) ; liste dans le CSV.", "",
           "Réponse : ok / paires à changer.", ""]

    # 4. Suites : graphies de l'annexe qui ne joignent pas la mention Parcoursup.
    alarmes = Counter(r[0] for r in q(f"""SELECT filiere FROM formation WHERE type = 'licence' AND id IN {L3}
        AND id NOT IN (SELECT de FROM lien WHERE nature = 'releve_de' AND vers LIKE 'dn:licence:%')
        AND id NOT IN (SELECT id FROM formation WHERE intitule LIKE '%ouble%')"""))
    from src.collect.graphe_fil_maths import PAIRES
    annexe = sorted({p["licence"] for p in lire(PAIRES)})
    l4 = []
    from src.collect.insertion import norme_libelle

    def sans_pluriel(t: str) -> tuple:
        # Pluriel et mots outils retirés : « Information- communication » (PDF) et « Information et communication ».
        return tuple(w.rstrip("S") for w in norme_libelle(t).split() if w not in ("ET", "DE", "DES", "DU", "LA", "LE", "LES"))
    for fil, n in alarmes.most_common():
        mots = {w for w in fil.lower().replace(",", " ").split() if len(w) > 4}
        # Même graphie au pluriel et aux mots outils près (« civilisations » / « civilisation ») : une seule graphie, alias direct.
        egales = [a for a in annexe if sans_pluriel(a) == sans_pluriel(fil)]
        staps = fil.startswith("Sciences et Techniques des Activités Physiques")
        proches = egales or [a for a in annexe if len(mots & set(a.lower().replace(",", " ").split())) >= 2
                             or (staps and a.startswith("STAPS"))]
        l4.append({"mention_parcoursup": fil, "formations": n, "graphies_annexe_proches": " | ".join(proches[:6]),
                   "reco": (f"alias vers « {egales[0]} » (même graphie au pluriel et aux mots outils près)" if len(egales) == 1 else
                            "alias par parcours (le parcours de la fiche nomme la graphie STAPS)" if staps
                            else "à trancher" if proches else "aucune graphie : pas de suite par l'annexe")})
    ecrire("4_suites_graphies.csv", l4)
    md += [f"## 4. Suites : {sum(x['formations'] for x in l4)} licences simples sans mention reliée à l'annexe 2026", "",
           "La suite d'une licence vient de l'annexe des compatibilités licence-master 2026. Ces mentions Parcoursup n'y sont "
           "pas sous la même graphie (LLCER : « civilisation » au singulier dans l'annexe ; STAPS : une graphie par "
           "parcours). Les graphies proches sont listées pour juger, pas rapprochées : un alias relu ferait le lien, comme "
           "les alias de master validés en 11360.", "",
           tableau(l4, ["mention_parcoursup", "formations", "graphies_annexe_proches", "reco"]), "",
           "Réponse : ok (aliases à écrire) / non.", ""]

    # 5. Métiers : mentions de licence atteintes par le lot, spécialités de BUT et BTS neufs (table du lot 4).
    l5 = []
    mentions = sorted({r[0] for r in q(f"SELECT DISTINCT vers FROM lien WHERE nature = 'releve_de' AND vers LIKE 'dn:licence:%' AND de IN {L3}")})
    lignes_lot4 = [x for x in lire(MET / "correspondance_for_lot4.csv") if x["statut"] == "propose"]
    cibles = [(n, f"Licence {b.libelle.get(n, n)}", "licence") for n in mentions] + \
             [(x["noeud"], f"{x['libelle_for']}", x["niveau"]) for x in lignes_lot4]
    vus = set()
    for n, lib, niv in cibles:
        if n in vus:
            continue
        vus.add(n)
        ms = [m for m in b.metiers(n) if m["statut"] == "propose"]
        if not ms:
            continue
        r1 = [m for m in ms if sous_bac2(m["acces"])]
        l5.append({"niveau": niv, "diplome": lib, "metiers": len(ms), "sous_bac2": len(r1),
                   "liste": ", ".join(m["metier"] for m in ms),
                   "reco": f"valider, retirer {len(r1)} (R1)" if r1 else "valider"})
    ecrire("5_metiers.csv", l5)
    par_niv = Counter(x["niveau"] for x in l5)
    md += [f"## 5. Métiers : {len(l5)} diplômes ({', '.join(f'{k} {v}' for k, v in sorted(par_niv.items()))}), "
           f"{sum(x['metiers'] for x in l5)} métiers proposés, {sum(x['sous_bac2'] for x in l5)} sous bac + 2 (R1)", "",
           "Source : Onisep, Idéo-Fiches métiers du 15/09/2026 (la fiche métier cite la formation comme formation minimale "
           "requise). R1 appliquée telle quelle (licences, BUT ; et BTS depuis 13645). Liste complète dans le CSV.", "",
           tableau(l5, ["niveau", "diplome", "metiers", "sous_bac2", "reco"]), "",
           "Réponse : ok (recos, R1 compris) / lignes à changer.", ""]

    # 6. Ce que la base ne sait pas encore : constat, aucune décision demandée.
    md += ["## 6. Constats sans décision (BACKLOG)", "",
           "- CPGE littéraires : aucune suite en base (écoles, ENS, licences) ; le lot prépas du 09/10 couvrait les voies "
           "scientifiques (SCEI). B211.",
           "- Doubles diplômes : leur insertion par établissement reste proposée tant que la section 3 n'est pas recopiée.", ""]
    (ICI / "RELECTURE-l3.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps({"cpge": len(l1), "dehors": sum(x["formations"] for x in l2), "doubles": len(doubles),
                      "paires": len(l3), "suites": sum(x["formations"] for x in l4), "metiers_diplomes": len(l5),
                      "metiers": sum(x["metiers"] for x in l5), "r1": sum(x["sous_bac2"] for x in l5)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
