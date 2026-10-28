"""Liste de relecture d'un lot de couverture pour Matteo, générique : lecture seule, 0 appel (lot L0 de la couverture
totale, ordre 2026-10-27-0900). Tirée de `docs/domaines/eco_gestion/lot1/relecture_lot1.py`.

Un lot écrit une SPÉCIFICATION (JSON) au lieu d'un script :
`{"lot", "domaine", "affichage", "libelle", "regles_par_type_prefixe", "doubles_note", "graine", "taille",
  "correspondance_for": [{"niveau": ..., "filieres": [...] (facultatif)}]}`

    python -m src.eval.couverture.relecture <spec.json> <base_etape_c.sqlite> <dossier_sortie>

Écrit `RELECTURE.md` et `relecture/*.csv` dans le dossier de sortie. Tout vient de la base construite et des fichiers de
référence : aucun libellé, identifiant ni chiffre tapé ; la base est refusée si un fichier de référence a changé depuis sa
construction (`verifier_references`). Critères repris du lot éco, écrits avant la liste :
- métiers des licences et masters : règle R1 de Matteo (11546), un métier dont le niveau d'accès Onisep est inférieur à
  bac + 2 est marqué « reco : retirer » ;
- insertion des masters : échantillon de `taille` sur les rattachements, au moins un par mention, graine `graine`,
  tirage dans l'ordre des identifiants (même procédé que 11360, 11784, 13393) ;
- doubles licences : lignes de `doubles_licences.csv` dont la note porte `doubles_note`, reco « valider » ;
- affichage : toute ligne `propose` de `affiche_comme.csv` vers laquelle une fiche du domaine est rangée en principal
  (généralise les sections 2 et 3 du lot éco, écrites à la main pour la discipline 31 et le NSF 122).
"""
from __future__ import annotations

import csv
import json
import random
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE / "docs/couverture"))
from relecture_lots12 import Base, ligne_metier, tableau  # noqa: E402
from scripts.metiers.generer_revue import URL_FOR, verifier_references  # noqa: E402

REFS = RACINE / "data/reference/domaines"


def lire_csv(p: Path) -> list[dict]:
    with p.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


class Sortie:
    def __init__(self, dossier: Path):
        self.dossier = dossier
        self.csv = dossier / "relecture"

    def ecrire_csv(self, nom: str, lignes: list[dict]) -> None:
        if not lignes:
            return
        self.csv.mkdir(parents=True, exist_ok=True)
        with (self.csv / nom).open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(lignes[0]), delimiter=";", lineterminator="\n")
            w.writeheader()
            w.writerows(lignes)


def rangements_par_type(b: Base, spec: dict) -> list[dict]:
    q = b.q
    regles = [r for r in lire_csv(REFS / "regles_par_type.csv") if r["id"].startswith(spec["regles_par_type_prefixe"])]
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
    return lignes


def affichages_proposes(b: Base, spec: dict) -> list[dict]:
    """Lignes `propose` de affiche_comme.csv qui GOUVERNENT l'affichage d'au moins une fiche du domaine : la plus proche
    en remontant les liens sous_domaine_de depuis le poste de son rangement principal (une ligne validée plus proche
    l'emporte, comme dans la vue rangement_lu)."""
    lignes_aff = {f"dom:{r['nomenclature']}:{r['niveau']}:{r['code']}": r for r in lire_csv(REFS / "affiche_comme.csv")}
    parent = dict(b.q("SELECT de, vers FROM lien WHERE nature = 'sous_domaine_de'"))
    compte: dict[str, set] = defaultdict(set)
    for fid, poste in b.q("""SELECT l.de, l.vers FROM lien l JOIN formation f ON f.id = l.de WHERE l.nature = 'rangee_dans'
            AND l.role = 'principal' AND l.statut <> 'rejete' AND f.domaine = ?""", spec["domaine"]):
        n = 0
        while poste and poste not in lignes_aff and n < 6:
            poste, n = parent.get(poste), n + 1
        if poste in lignes_aff and lignes_aff[poste]["statut"] == "propose":
            compte[poste].add(fid)
    out = []
    for poste, fids in sorted(compte.items()):
        r = lignes_aff[poste]
        out.append({"poste": f"{r['nomenclature'].upper()} {r['niveau']} {r['code']} {b.libelle.get(poste, '')}",
                    "affichage_propose": r["affichage"], "fiches_du_domaine": len(fids), "note": r["note"]})
    return out


def reserve_mention(r: dict) -> str:
    """Réserve tirée de la note de la ligne (jamais tapée) : une mention absente de la liste nationale des mentions."""
    for m in (r["mention_1"], r["mention_2"]):
        if m and f"« Mentions - {m} » absente de la liste nationale" in r["note"]:
            ou = ", présente dans InserSup" if "présente dans InserSup" in r["note"] else ""
            return f" ({m} absente de la liste nationale{ou})"
    return ""


def insertion_masters(b: Base, spec: dict) -> tuple[list[dict], int, int]:
    masters = [dict(zip(("fiche", "intitule", "etablissement", "mention", "ligne_insersup", "promotion", "sortants",
                         "taux_emploi_12_mois", "motif"), r)) for r in b.q("""
        SELECT l.de, f.intitule, f.etablissement, f.filiere, n.libelle,
               (SELECT max(millesime) FROM fait WHERE portee = l.vers),
               (SELECT valeur_num FROM fait WHERE portee = l.vers AND indicateur = 'effectif_sortants' AND courant = 1),
               (SELECT CASE WHEN non_diffuse = 1 THEN 'non diffusé' ELSE valeur_num END FROM fait WHERE portee = l.vers
                   AND indicateur = 'taux_emploi_salarie_fr' AND horizon_mois = 12 AND courant = 1),
               l.motif
        FROM lien l JOIN formation f ON f.id = l.de JOIN noeud n ON n.noeud_id = l.vers
        WHERE l.regle_id = 'paysage_mention_master' AND f.domaine = ? AND n.libelle NOT LIKE '%promotion 2022'
        ORDER BY l.de""", spec["domaine"])]
    rng = random.Random(spec["graine"])
    par_mention = defaultdict(list)
    for m in masters:
        par_mention[m["mention"]].append(m)
    tires = [rng.choice(v) for _, v in sorted(par_mention.items())]
    reste = [m for m in masters if m not in tires]
    tires += rng.sample(reste, max(0, spec["taille"] - len(tires)))
    tires.sort(key=lambda x: (x["mention"], x["fiche"]))
    for m in tires:
        m["uai_different"] = "oui" if "UAI différent" in (m["motif"] or "") else ""
    return tires, len(masters), len(par_mention)


def main(spec_chemin: str, base: str, dossier: str) -> int:
    spec = json.loads(Path(spec_chemin).read_text(encoding="utf-8"))
    sortie = Sortie(Path(dossier))
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    empreinte_refs = verifier_references(con)
    manifeste = Path(base).with_name(Path(base).name.replace(".sqlite", ".manifest.json"))
    canonique = json.loads(manifeste.read_text(encoding="utf-8"))["sortie"]["empreinte_canonique"][:12]
    b = Base(con)
    q, dom, lib = b.q, spec["domaine"], spec["libelle"]
    a_trancher: list[str] = []
    md = [f"# Relecture du lot {spec['lot']}, pour Matteo", "",
          f"Liste générée par `src/eval/couverture/relecture.py` depuis la base du lot (canonique {canonique}, références "
          f"{empreinte_refs}). Rien de ce qui suit n'est montré à un élève avant ta réponse : tout est « proposé ».", "",
          "**Comment répondre.** Section par section : « ok » (toutes les recos), ou les lignes à changer. Ta réponse est "
          "recopiée dans les fichiers de référence avec ton message ; un agent ne valide jamais une ligne.", ""]

    rang = rangements_par_type(b, spec)
    sortie.ecrire_csv("1_rangements_par_type.csv", rang)
    md += [f"## 1. Rangement des formations sans mention nationale : {len(rang)} règles, "
           f"{sum(x['fiches'] for x in rang)} formations", "",
           tableau(rang, ["regle", "type", "entree", "poste", "fiches", "exemples"]) if rang else "(aucune)", "",
           "Réponse : ok / lignes à changer.", ""]

    aff = affichages_proposes(b, spec)
    sortie.ecrire_csv("2_affichages_proposes.csv", aff)
    md += [f"## 2. Affichages encore proposés atteints par le domaine : {len(aff)}", "",
           f"Sans validation, ces formations existent mais ne sortent pas d'une recherche filtrée « {lib} ».", "",
           tableau(aff, ["poste", "affichage_propose", "fiches_du_domaine", "note"]) if aff else "(aucun)", "",
           "Réponse : ok / autre libellé.", ""]

    doubles = [r for r in lire_csv(REFS / "doubles_licences.csv") if spec["doubles_note"] in r["note"]]
    lignes = [{"fiche": r["id"], "intitule": r["intitule"][:90], "classe": r["classe"],
               "mentions": " / ".join(x for x in (r["mention_1"], r["mention_2"]) if x) or "(la mention de la fiche)",
               "reco": "valider" + reserve_mention(r)} for r in doubles]
    sortie.ecrire_csv("4_doubles_licences.csv", lignes)
    md += [f"## 3. Doubles licences et doubles diplômes : {len(lignes)} formations", "",
           tableau(lignes, ["fiche", "intitule", "classe", "mentions", "reco"]) if lignes else "(aucune)", "",
           "Réponse : ok / lignes à changer.", ""]

    sec = [{"fiche": de, "seconde_mention": b.libelle[vers], "statut": st} for de, vers, st in q(
        "SELECT l.de, l.vers, l.statut FROM lien l JOIN formation f ON f.id = l.de WHERE l.regle_id = "
        "'seconde_mention_double_licence' AND f.domaine = ? ORDER BY l.de, l.vers", dom)]
    sortie.ecrire_csv("5_secondes_mentions.csv", sec)
    md += [f"## 4. Doubles licences, seconde mention vers la liste officielle des masters : {len(sec)} liens", "",
           tableau(sec, ["fiche", "seconde_mention"]) if sec else "(aucun)", "", "Réponse : ok / lignes à changer.", ""]

    tires, n_masters, n_mentions = insertion_masters(b, spec)
    sortie.ecrire_csv(f"6_insertion_masters_{dom}.csv", tires)
    md += [f"## 5. Insertion des masters : {len(tires)} sur {n_masters} rattachements ({n_mentions} mentions, au moins "
           f"une par mention, graine {spec['graine']})", "",
           tableau(tires, ["fiche", "etablissement", "mention", "ligne_insersup", "promotion", "sortants",
                           "taux_emploi_12_mois", "uai_different"]) if tires else "(aucun)", "",
           "Réponse : ok (la règle passe pour ce domaine) ou les lignes fausses.", ""]

    mentions = [r[0] for r in q("""SELECT DISTINCT l.de FROM lien l WHERE l.nature = 'accessible_avec' AND l.statut = 'propose'
        AND (l.de LIKE 'dn:master:%' OR l.de LIKE 'dn:licence:%') AND EXISTS (SELECT 1 FROM lien r JOIN formation f
        ON f.id = r.de WHERE r.vers = l.de AND r.nature = 'releve_de' AND f.domaine = ?) ORDER BY l.de""", dom)]
    md += [f"## 6. Métiers par mention : {len(mentions)} mentions dont les métiers sont à relire", ""]
    for n in mentions:
        fos = ", ".join(f"[{f}]({URL_FOR.format(f)})" for f in sorted(set(b.fors[n]))) or "aucune"
        fiches = b.fiches(n)
        md += [f"### {n.split(':')[1]} {b.libelle[n]}", "",
               f"{len(fiches)} formation{'s' if len(fiches) > 1 else ''} de la base ; formation Onisep {fos}.", ""]
        for m in b.metiers(n):
            texte, t = ligne_metier(m, b.libelle[n], False)
            md.append(texte)
            if t:
                a_trancher.append(f"- {m['metier']} ({m['id']}) par {n.split(':')[1]} {b.libelle[n]}, accès Onisep "
                                  f"{m['acces']} : reco retirer (R1)")
        md += ["", "Réponse : ok / non / métiers à retirer.", ""]

    def retenue(r: dict) -> bool:
        return any(r["niveau"] == c["niveau"] and (not c.get("filieres") or r["filiere"] in c["filieres"])
                   for c in spec.get("correspondance_for", []))
    corr = [r for r in lire_csv(RACINE / "data/reference/metiers/correspondance_for_lot4.csv") if retenue(r)]
    md += [f"## 7. Formations reliées à leur formation Onisep : {len(corr)}, et leurs métiers", ""]
    for r in corr:
        md += [f"### {r['libelle_for']}", "",
               f"Filière Parcoursup « {r['filiere']} » ({r['fiches']} formations) ; [{r['FOR']}]({URL_FOR.format(r['FOR'])}).",
               ""]
        for m in b.metiers(r["noeud"]):
            texte, t = ligne_metier(m, r["libelle_for"], False)
            md.append(texte)
            if t:
                a_trancher.append(f"- {m['metier']} ({m['id']}) par {r['libelle_for']}, accès Onisep {m['acces']} : "
                                  "reco retirer (R1)")
        md += ["", "Réponse : ok / non / métiers à retirer.", ""]
    md += ["## 8. À trancher (repris des sections 6 et 7)", "",
           "Métiers sous bac + 2, retirés par ta règle R1 du 05/10. Critère mécanique, écrit avant la liste.", "",
           *(a_trancher or ["(aucun)"]), ""]
    sortie.dossier.mkdir(parents=True, exist_ok=True)
    (sortie.dossier / "RELECTURE.md").write_text("\n".join(md), encoding="utf-8")
    resume = {"canonique": canonique, "rangements_par_type": len(rang), "affichages_proposes": len(aff),
              "doubles": len(doubles), "secondes": len(sec), "insertion": [len(tires), n_masters, n_mentions],
              "mentions_metiers": len(mentions), "correspondance_for": len(corr), "a_trancher": len(a_trancher)}
    print(json.dumps(resume, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print(__doc__, file=sys.stderr)
        raise SystemExit(2)
    raise SystemExit(main(*sys.argv[1:4]))
