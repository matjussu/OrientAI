"""Liste de relecture du lot 1 éco-gestion pour Matteo (ordre 2026-10-22-1450) : lecture seule, 0 appel.

    PYTHONPATH=. .venv/bin/python docs/domaines/eco_gestion/lot1/relecture_lot1.py --base <base_etape_c.sqlite>

Écrit `RELECTURE-lot1.md` et `relecture/*.csv` à côté de ce script. Tout vient de la base construite et des fichiers de
référence : aucun libellé, identifiant ni chiffre tapé. La base est refusée si un fichier de référence a changé depuis sa
construction (`verifier_references`, comme scripts/metiers/generer_revue.py).

Critères écrits avant la liste, repris de docs/couverture/relecture_lots12.py :
- métiers des licences et masters : règle R1 de Matteo (11546, 05/10), un métier dont le niveau d'accès Onisep est
  inférieur à bac + 2 est marqué « reco : retirer » ;
- insertion des masters : échantillon de 30 sur les rattachements `propose`, au moins un par mention, graine 20261022,
  tirage dans l'ordre des identifiants (même procédé que 11360 et 11784) ;
- doubles licences : « Double licence - A / B » dont les deux mentions sont lues dans l'intitulé, reco « valider » ;
  « Licence - Double diplôme - Licence X - Y » dont Y n'est pas une mention nationale, reco « licence plus autre
  diplôme, principal = la mention de la fiche » (règle Q6 de Matteo, 11295).
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE / "docs/couverture"))
from relecture_lots12 import Base, ligne_metier, tableau  # noqa: E402
from scripts.metiers.generer_revue import URL_FOR, verifier_references  # noqa: E402

ICI = Path(__file__).parent
SORTIE = ICI / "RELECTURE-lot1.md"
CSV = ICI / "relecture"
REFS = RACINE / "data/reference/domaines"
GRAINE = 20261022
TAILLE = 30


def lire_csv(p: Path) -> list[dict]:
    with p.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def ecrire_csv(nom: str, lignes: list[dict]) -> None:
    CSV.mkdir(exist_ok=True)
    with (CSV / nom).open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(lignes[0]), delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", type=Path, required=True)
    ap.add_argument("--simulation", action="store_true",
                    help="la base est celle où les lignes `propose` du lot (sections 1, 2, 4, et la règle du fil pour "
                         "l'éco-gestion) sont simulées `valide` : la liste montre alors tout ce qui deviendrait visible")
    a = ap.parse_args(argv)
    con = sqlite3.connect(f"file:{a.base}?mode=ro", uri=True)
    empreinte_refs = verifier_references(con)
    manifeste = a.base.with_name(a.base.name.replace(".sqlite", ".manifest.json"))
    canonique = json.loads(manifeste.read_text(encoding="utf-8"))["sortie"]["empreinte_canonique"][:12]
    b = Base(con)
    q = b.q
    a_trancher: list[str] = []
    md = ["# Relecture du lot 1 éco-gestion, pour Matteo", "",
          f"Liste générée par `docs/domaines/eco_gestion/lot1/relecture_lot1.py` depuis la base du lot (canonique "
          f"{canonique}, références {empreinte_refs}). Rien de ce qui suit n'est montré à un élève avant ta réponse : "
          "tout est « proposé ». Tant qu'une ligne n'est pas validée, la formation existe dans la base et se trouve par son "
          "nom, mais n'est pas rangée dans « Économie et gestion » (filtre par domaine) et ne montre pas de métiers.", "",
          *(["**Base de simulation.** Pour que tu voies en une seule passe tout ce qui sera montré, cette liste est "
             "tirée d'une base où tes validations des sections 1, 2 et 4 et la règle du fil (sections 5 et 6) sont "
             "simulées : sans elles, les doubles licences n'atteindraient pas leur seconde mention, et leurs métiers ne "
             "paraîtraient pas. La simulation n'est jamais livrée : seule ta réponse valide une ligne.", ""]
           if a.simulation else []),
          "**Comment répondre.** Section par section : « ok » (toutes les recos), ou les lignes à changer. Ta réponse est "
          "recopiée dans les fichiers de référence avec ton message ; un agent ne valide jamais une ligne.", ""]

    # 1. Rangements par type.
    regles = [r for r in lire_csv(REFS / "regles_par_type.csv") if r["id"].startswith("EG-")]
    nsf = {(r["niveau"], r["code"]): r["libelle"] for r in lire_csv(REFS / "nsf.csv")}
    lignes = []
    for r in regles:
        poste = f"dom:{r['nomenclature']}:{r['niveau']}:{r['code']}"
        fiches = [x[0] for x in q("SELECT de FROM lien WHERE nature = 'rangee_dans' AND role = 'principal' AND preuve = ? "
                                  "ORDER BY de", f"regles_par_type.csv:{r['id']}")]
        exemples = [f"{i} {q('SELECT intitule FROM formation WHERE id = ?', i)[0][0][:70]}" for i in fiches[:2]]
        libelle = b.libelle.get(poste) or nsf.get(({"grp": "groupe"}.get(r["niveau"], r["niveau"]), r["code"]), "")
        lignes.append({"regle": r["id"], "type": r["type"], "entree": r["domaine_regle"],
                       "poste": f"{r['nomenclature'].upper()} {r['code']} {libelle}", "fiches": len(fiches),
                       "exemples": " ; ".join(exemples)})
    ecrire_csv("1_rangements_par_type.csv", lignes)
    md += [f"## 1. Rangement des formations sans mention nationale : {len(lignes)} règles, "
           f"{sum(x['fiches'] for x in lignes)} formations", "",
           "Prépas, écoles de commerce, DCG, Dauphine : pas de mention de licence ni de secteur MonMaster, donc un poste de "
           "nomenclature choisi par type (comme MPSI en NSF 114, validé en 11302). Tous ces postes s'affichent « Économie et "
           "gestion » par une ligne déjà validée (sous-domaine NSF 31, 11302 ; secteur 62 par la discipline 02). Reco : "
           "valider les six.", "",
           tableau(lignes, ["regle", "type", "entree", "poste", "fiches", "exemples"]), "",
           "Réponse : ok / lignes à changer.", ""]

    # 2. Discipline 31 (MBFA).
    mbfa = q("SELECT count(*) FROM lien WHERE nature = 'rangee_dans' AND role = 'principal' AND vers = 'dom:sise:sect:63'")[0][0]
    aff = [r for r in lire_csv(REFS / "affiche_comme.csv") if r["nomenclature"] == "sise" and r["code"] == "31"][0]
    md += ["## 2. Affichage de la discipline 31 (masters Monnaie, banque, finance, assurance)", "",
           f"Discipline SISE 31 « Pluridisciplinaire droit, sciences économiques, AES », secteur 63 : {mbfa} masters MBFA "
           f"dans la base (la mention AEI du même secteur est exclue, ta décision Q2). Ligne actuelle : affichage "
           f"« {aff['affichage']} », statut `{aff['statut']}` ({aff['note']}). Reco : valider « Économie et gestion ». "
           "Sans elle, ces 90 masters existent mais ne sortent pas d'une recherche filtrée « Économie et gestion », et leur "
           "insertion reste à relire.", "", "Réponse : ok / autre libellé.", ""]

    # 3. NSF 122.
    n122 = q("SELECT count(*) FROM lien WHERE nature = 'rangee_dans' AND vers = 'dom:nsf:grp:122'")[0][0]
    md += ["## 3. NSF 122 (économie)", "",
           f"Rangements vers le groupe NSF 122 dans la base du lot : {n122}. Aucune formation du lot 1 n'en dépend (les prépas "
           "et écoles sont en 310, le DCG en 314) : rien à relire dans ce lot. La ligne reste `propose` pour le lot 2.", ""]

    # 4. Doubles licences.
    doubles = [r for r in lire_csv(REFS / "doubles_licences.csv") if "lot 1 éco-gestion" in r["note"]]
    lignes = [{"fiche": r["id"], "intitule": r["intitule"][:90], "classe": r["classe"],
               "mentions": " / ".join(x for x in (r["mention_1"], r["mention_2"]) if x) or "(la mention de la fiche)",
               "reco": "valider" + (" (Cinéma absente de la liste nationale, présente dans InserSup)" if "Cinéma" in r["note"]
                                    else "")} for r in doubles]
    ecrire_csv("4_doubles_licences.csv", lignes)
    md += [f"## 4. Doubles licences et doubles diplômes : {len(lignes)} formations", "",
           "Une double licence a deux domaines principaux, un par mention (ordre de l'intitulé, 11313). Un « double diplôme » "
           "licence plus autre chose (DU, BTS, diplôme étranger) garde le seul domaine de sa mention (Q6, 11295). Reco : "
           "valider toutes les lignes.", "",
           tableau(lignes, ["fiche", "intitule", "classe", "mentions", "reco"]), "", "Réponse : ok / lignes à changer.", ""]

    # 5. Secondes mentions des doubles éco.
    sec = [{"fiche": de, "seconde_mention": b.libelle[vers], "statut": st} for de, vers, st in q(
        "SELECT l.de, l.vers, l.statut FROM lien l JOIN formation f ON f.id = l.de WHERE l.regle_id = "
        "'seconde_mention_double_licence' AND f.domaine = 'eco_gestion' ORDER BY l.de, l.vers")]
    if sec:
        ecrire_csv("5_secondes_mentions.csv", sec)
    md += [f"## 5. Doubles licences, seconde mention vers la liste officielle des masters : {len(sec)} liens (tous)", "",
           "Règle validée sur les doubles des maths (11360), pas encore étendue à l'éco-gestion. Sans elle, une double "
           "licence n'est reliée qu'aux masters compatibles avec la mention de sa filière Parcoursup. Reco : valider.", "",
           tableau(sec, ["fiche", "seconde_mention"]) if sec else "(aucun)", "", "Réponse : ok / lignes à changer.", ""]

    # 6. Insertion des masters éco.
    masters = [dict(zip(("fiche", "intitule", "etablissement", "mention", "ligne_insersup", "promotion", "sortants",
                         "taux_emploi_12_mois", "motif"), r)) for r in q("""
        SELECT l.de, f.intitule, f.etablissement, f.filiere, n.libelle,
               (SELECT max(millesime) FROM fait WHERE portee = l.vers),
               (SELECT valeur_num FROM fait WHERE portee = l.vers AND indicateur = 'effectif_sortants' AND courant = 1),
               (SELECT CASE WHEN non_diffuse = 1 THEN 'non diffusé' ELSE valeur_num END FROM fait WHERE portee = l.vers
                   AND indicateur = 'taux_emploi_salarie_fr' AND horizon_mois = 12 AND courant = 1),
               l.motif
        FROM lien l JOIN formation f ON f.id = l.de JOIN noeud n ON n.noeud_id = l.vers
        WHERE l.regle_id = 'paysage_mention_master' AND f.domaine = 'eco_gestion' AND n.libelle NOT LIKE '%promotion 2022'
        ORDER BY l.de""")]
    rng = random.Random(GRAINE)
    par_mention = defaultdict(list)
    for m in masters:
        par_mention[m["mention"]].append(m)
    tires = [rng.choice(v) for _, v in sorted(par_mention.items())]
    reste = [m for m in masters if m not in tires]
    tires += rng.sample(reste, max(0, TAILLE - len(tires)))
    tires.sort(key=lambda x: (x["mention"], x["fiche"]))
    for m in tires:
        m["uai_different"] = "oui" if "UAI différent" in (m["motif"] or "") else ""
    ecrire_csv("6_insertion_masters_eco.csv", tires)
    md += [f"## 6. Insertion des masters éco-gestion : {len(tires)} sur {len(masters)} rattachements ({len(par_mention)} "
           f"mentions, au moins une par mention, graine {GRAINE})", "",
           "Même règle que les masters des maths (11360) et de l'info (11784) : ligne InserSup du même établissement et de "
           "la même mention. À vérifier : la ligne InserSup est bien celle du master ; le chiffre concerne toute la mention "
           "dans l'établissement.", "",
           tableau(tires, ["fiche", "etablissement", "mention", "ligne_insersup", "promotion", "sortants",
                           "taux_emploi_12_mois", "uai_different"]), "",
           "Réponse : ok (la règle passe aussi pour l'éco-gestion) ou les lignes fausses.", ""]

    # 7. Métiers par mention.
    mentions = [r[0] for r in q("""SELECT DISTINCT l.de FROM lien l WHERE l.nature = 'accessible_avec' AND l.statut = 'propose'
        AND (l.de LIKE 'dn:master:%' OR l.de LIKE 'dn:licence:%') AND EXISTS (SELECT 1 FROM lien r JOIN formation f
        ON f.id = r.de WHERE r.vers = l.de AND r.nature = 'releve_de' AND f.domaine = 'eco_gestion') ORDER BY l.de""")]
    md += [f"## 7. Métiers par mention : {len(mentions)} mentions dont les métiers sont à relire", "",
           "Source : Onisep, Idéo-Fiches métiers du 15/09/2026 (ODbL) ; le sens est « l'Onisep cite ce diplôme comme "
           "formation minimale pour exercer le métier ». Les licences Économie, Gestion et Économie et gestion sont déjà "
           "relues (11546).", ""]
    for n in mentions:
        ms = b.metiers(n)
        fos = ", ".join(f"[{f}]({URL_FOR.format(f)})" for f in sorted(set(b.fors[n]))) or "aucune"
        fiches = b.fiches(n)
        md += [f"### {n.split(':')[1]} {b.libelle[n]}", "",
               f"{len(fiches)} formation{'s' if len(fiches) > 1 else ''} de la base ; formation Onisep {fos}.", ""]
        for m in ms:
            texte, t = ligne_metier(m, b.libelle[n], False)
            md.append(texte)
            if t:
                a_trancher.append(f"- {m['metier']} ({m['id']}) par {n.split(':')[1]} {b.libelle[n]}, accès Onisep "
                                  f"{m['acces']} : reco retirer (R1)")
        md += ["", "Réponse : ok / non / métiers à retirer.", ""]
    # 8. BUT et DCG : correspondance filière vers formation Onisep (règle du lot 4, 11824), puis métiers.
    lot4 = [r for r in lire_csv(RACINE / "data/reference/metiers/correspondance_for_lot4.csv")
            if r["niveau"] == "dcg" or (r["niveau"] == "but" and r["filiere"] in (
                "Gestion des entreprises et des administrations", "Techniques de commercialisation",
                "Gestion administrative et commerciale des organisations"))]
    md += [f"## 8. BUT et DCG : {len(lot4)} parcours ou diplômes reliés à leur formation Onisep, et leurs métiers", "",
           "Même règle que les BUT d'informatique (table relue en 11824) : une fiche de BUT est reliée aux parcours que la "
           "cartographie Parcoursup lui donne (sinon à tous ceux du diplôme), le DCG à sa formation Onisep par son nom "
           "exact. Réponds pour la ligne (le parcours est-il le bon ?) et pour ses métiers. La marque R1 y est appliquée par "
           "analogie : ta règle du 05/10 visait les licences et les masters ; dis si elle vaut aussi pour un BUT et le DCG.", ""]
    for r in lot4:
        ms = b.metiers(r["noeud"])
        md += [f"### {r['libelle_for']}", "",
               f"Filière Parcoursup « {r['filiere']} » ({r['fiches']} formations) ; [{r['FOR']}]({URL_FOR.format(r['FOR'])}).",
               ""]
        for m in ms:
            texte, t = ligne_metier(m, r["libelle_for"], False)
            md.append(texte)
            if t:
                a_trancher.append(f"- {m['metier']} ({m['id']}) par {r['libelle_for']}, accès Onisep {m['acces']} : "
                                  "reco retirer (R1)")
        md += ["", "Réponse : ok / non / métiers à retirer.", ""]
    md += ["## 9. À trancher (repris des sections 7 et 8)", "",
           "Métiers sous bac + 2, retirés par ta règle R1 du 05/10. Critère mécanique, écrit avant la liste.", "",
           *(a_trancher or ["(aucun)"]), ""]
    SORTIE.write_text("\n".join(md), encoding="utf-8")
    print(json.dumps({"canonique": canonique, "rangements_par_type": len(regles), "mbfa": mbfa, "nsf_122": n122,
                      "doubles": len(doubles), "secondes": len(sec), "insertion": [len(tires), len(masters),
                      len(par_mention)], "mentions_metiers": len(mentions), "but_dcg": len(lot4), "a_trancher": len(a_trancher)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
