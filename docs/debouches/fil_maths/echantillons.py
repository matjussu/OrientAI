"""Échantillons du fil des maths (F1) pour la relecture de Matteo : tirés par graine écrite, lecture seule, 0 appel.

    .venv/bin/python docs/debouches/fil_maths/echantillons.py [--base data/processed/base_etape_c.sqlite]

Écrit dans `docs/debouches/fil_maths/echantillons/` :
- `1_licence_vers_master.csv` : 30 chemins complets fiche de licence -> sa mention -> une mention de master compatible,
  tirés parmi les liens rendus par `lien_lu` (exact_code) ; à vérifier : la mention sur la fiche Parcoursup, la paire
  à la page indiquée du PDF de l'annexe ;
- `2_doubles_seconde_mention.csv` : 30 liens de seconde mention de double licence sur 42 (règle à relire) ;
- `3_insertion_masters.csv` : 30 rattachements InserSup de masters sur 172, tirage stratifié par mention (au moins un
  par mention, contrat 7.1) ;
- `4_alias.csv` : la table d'alias en entier, avec les pages où chaque graphie apparaît ;
- `ECHANTILLONS.md` : les quatre tableaux en clair, et la façon de vérifier chaque ligne.
Personne ne choisit les cas relus (contrat 7.1) : graine 20261004, tirage dans l'ordre des identifiants.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sqlite3
from collections import defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
ICI = Path(__file__).parent / "echantillons"
GRAINE = 20261004
TAILLE = 30
PDF = "data/reference/debouches/sources/bo_esr_2026_29_annexe_compat_licence_master.pdf"


def ecrire(nom: str, lignes: list[dict]) -> None:
    with (ICI / nom).open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(lignes[0]), delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)


def pages(preuve: str | None) -> str:
    return (preuve or "").split(" p. ", 1)[-1].split(" ;")[0]


def tableau(lignes: list[dict], colonnes: list[str]) -> str:
    t = ["| " + " | ".join(colonnes) + " |", "|" + "---|" * len(colonnes)]
    t += ["| " + " | ".join(str(x.get(c) if x.get(c) is not None else "") .replace("|", "/") for c in colonnes) + " |"
          for x in lignes]
    return "\n".join(t)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", type=Path, default=RACINE / "data/processed/base_etape_c.sqlite")
    a = ap.parse_args(argv)
    con = sqlite3.connect(f"file:{a.base}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    ICI.mkdir(exist_ok=True)
    rng = random.Random(GRAINE)

    # 1. Chemins fiche -> mention -> master compatible (rendus par la vue).
    chemins = [dict(r) for r in con.execute("""
        SELECT f.id AS fiche, f.intitule, f.etablissement, f.lien_officiel, m.libelle_vers AS mention_licence,
               c.libelle_vers AS mention_master, c.preuve
        FROM lien_lu m JOIN formation f ON f.id = m.de JOIN lien_lu c ON c.de = m.vers
        WHERE m.regle_id = 'mention_licence_annexe_2026' AND c.nature = 'compatible_reglementaire'
        ORDER BY f.id, c.vers""")]
    par_fiche = defaultdict(list)
    for c in chemins:
        par_fiche[c["fiche"]].append(c)
    fiches = rng.sample(sorted(par_fiche), TAILLE)
    e1 = []
    for fid in sorted(fiches):
        c = rng.choice(par_fiche[fid])
        e1.append({"fiche": fid, "intitule": c["intitule"], "etablissement": c["etablissement"],
                   "lien_parcoursup": c["lien_officiel"], "mention_licence": c["mention_licence"],
                   "masters_compatibles_rendus": len(par_fiche[fid]), "un_master_tire": c["mention_master"],
                   "page_annexe": pages(c["preuve"])})
    ecrire("1_licence_vers_master.csv", e1)

    # 2. Secondes mentions des doubles licences.
    doubles = [dict(r) for r in con.execute("""
        SELECT l.de AS fiche, f.intitule, f.etablissement, f.filiere AS mention_de_la_fiche, n.libelle AS seconde_mention,
               l.statut FROM lien l JOIN formation f ON f.id = l.de JOIN noeud n ON n.noeud_id = l.vers
        WHERE l.regle_id = 'seconde_mention_double_licence' ORDER BY l.de, l.vers""")]
    e2 = sorted(rng.sample(doubles, min(TAILLE, len(doubles))), key=lambda x: (x["fiche"], x["seconde_mention"]))
    ecrire("2_doubles_seconde_mention.csv", e2)
    ecrire("2_doubles_seconde_mention_tous.csv", doubles)

    # 3. Insertion des masters, stratifiée par mention.
    masters = [dict(r) for r in con.execute("""
        SELECT l.de AS fiche, f.intitule, f.etablissement, f.uai AS uai_monmaster, f.filiere AS mention, n.libelle AS
               ligne_insersup, json_extract(n.attributs_json, '$.etablissement') AS etablissement_insersup,
               (SELECT max(millesime) FROM fait WHERE portee = l.vers) AS promotion,
               (SELECT valeur_num FROM fait WHERE portee = l.vers AND indicateur = 'effectif_sortants' AND courant = 1)
                   AS sortants,
               (SELECT CASE WHEN non_diffuse = 1 THEN 'non diffusé' ELSE valeur_num END FROM fait WHERE portee = l.vers
                   AND indicateur = 'taux_emploi_salarie_fr' AND horizon_mois = 12 AND courant = 1) AS taux_emploi_12_mois,
               l.preuve AS origine, l.motif, l.statut
        FROM lien l JOIN formation f ON f.id = l.de JOIN noeud n ON n.noeud_id = l.vers
        WHERE l.regle_id = 'paysage_mention_master' ORDER BY l.de""")]
    par_mention = defaultdict(list)
    for m in masters:
        par_mention[m["mention"]].append(m)
    e3 = [rng.choice(v) for k, v in sorted(par_mention.items())]
    reste = [m for m in masters if m not in e3]
    e3 += rng.sample(reste, TAILLE - len(e3))
    e3.sort(key=lambda x: (x["mention"], x["fiche"]))
    for m in e3:
        m["uai_different"] = "oui" if "UAI différent" in (m["motif"] or "") else ""
    ecrire("3_insertion_masters.csv", e3)

    # 4. Table d'alias en entier, avec les pages des graphies.
    alias = [dict(r) for r in csv.DictReader((RACINE / "data/reference/debouches/alias_mention_master.csv")
                                              .open(encoding="utf-8"), delimiter=";")]
    paires = list(csv.DictReader((RACINE / "data/reference/debouches/sources/compat_licence_master_2026.csv")
                                 .open(encoding="utf-8"), delimiter=";"))
    e4 = []
    for x in alias:
        ou = sorted({(p["licence"], int(p["page"])) for p in paires if p["master"] == x["graphie_annexe"]})
        e4.append({"graphie_annexe": x["graphie_annexe"], "devient": x["mention"], "statut": x["statut"],
                   "ecrite_sous_les_licences": "; ".join(f"{l} (p. {pg})" for l, pg in ou),
                   "liens_concernes": con.execute("SELECT count(*) FROM lien WHERE regle_id = 'compat_annexe_2026_alias' "
                                                  "AND preuve LIKE ?", (f"%:{x['graphie_annexe']}",)).fetchone()[0]})
    ecrire("4_alias.csv", e4)

    # Doubles licences dont la mention de la fiche est déjà une mention composée de l'annexe (« Economie,
    # mathématiques ») : la règle leur ajoute en plus les mentions simples, cas à trancher à part.
    composees = [tuple(r) for r in con.execute("""
        SELECT d.de, n.libelle, count(*) FROM lien d
        JOIN lien p ON p.de = d.de AND p.regle_id = 'mention_licence_annexe_2026' JOIN noeud n ON n.noeud_id = p.vers
        WHERE d.regle_id = 'seconde_mention_double_licence' AND n.libelle LIKE '%,%' GROUP BY 1, 2 ORDER BY 1""")]

    md = [f"# Fil des maths, F1 : échantillons pour Matteo (graine {GRAINE})", "",
          "Lecture seule de la base locale F1. Rien de ceci n'est montré à un élève : les liens à relire sont « propose ».",
          f"PDF de l'annexe (arrêté du 29/06/2026) : `{PDF}`.", "",
          "Comment lire : chaque section est tirée au hasard par l'ordinateur (graine écrite ci-dessus, personne ne "
          "choisit les lignes). Une « mention » est le nom national d'un diplôme (licence Mathématiques, master "
          "Actuariat...). Pour chaque section, la réponse attendue est « ok » ou la liste des lignes fausses ; les "
          "sections 2, 3 et 4 décident si une règle entière passe de « à relire » à « validée ».", "",
          f"## 1. Licence vers master : {len(e1)} fiches sur {len(par_fiche)}, un master tiré par fiche", "",
          "À vérifier : la mention de licence sur la fiche Parcoursup (lien), puis la paire à la page indiquée du PDF.", "",
          tableau(e1, ["fiche", "intitule", "etablissement", "mention_licence", "un_master_tire", "page_annexe",
                       "masters_compatibles_rendus"]), "",
          f"## 2. Doubles licences, seconde mention : {len(e2)} sur {len(doubles)} (règle à valider)", "",
          "À vérifier : la fiche délivre-t-elle bien aussi la licence de la seconde mention ? Si oui, cette licence "
          "ouvre aussi ses propres masters compatibles.", "",
          f"Cas à part, tous listés (pas un tirage) : {len(composees)} fiches dont la mention est déjà une mention "
          "composée écrite dans l'annexe, qui a ses propres masters compatibles ; la règle leur ajoute en plus les "
          f"mentions simples ({sum(n for _, _, n in composees)} liens sur {len(doubles)}) : "
          + "; ".join(f"{f} « {lib} »" for f, lib, _ in composees)
          + ". Question : ces fiches délivrent-elles les deux licences simples, ou seulement la mention composée ?", "",
          tableau(e2, ["fiche", "intitule", "etablissement", "mention_de_la_fiche", "seconde_mention"]), "",
          f"## 3. Insertion des masters : {len(e3)} sur {len(masters)}, au moins un par mention (règle à valider)", "",
          "À vérifier : la ligne InserSup (même établissement, même mention) est bien celle du master ; le chiffre "
          "concerne toute la mention dans l'établissement, toutes spécialités confondues.", "",
          tableau(e3, ["fiche", "etablissement", "mention", "ligne_insersup", "promotion", "sortants",
                       "taux_emploi_12_mois", "uai_different"]), "",
          "## 4. Table d'alias (en entier)", "",
          "À vérifier : chaque graphie de l'annexe désigne bien la mention de master indiquée.", "",
          tableau(e4, ["graphie_annexe", "devient", "ecrite_sous_les_licences", "liens_concernes", "statut"]), ""]
    (ICI / "ECHANTILLONS.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps({"1": len(e1), "2": [len(e2), len(doubles)], "3": [len(e3), len(masters), len(par_mention)],
                      "4": len(e4)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
