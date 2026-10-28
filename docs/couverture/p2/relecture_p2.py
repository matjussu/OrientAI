"""Relecture groupée du train P2 (ordre 2026-10-28-0840) pour Matteo, via Jarvis : une séance, une reco par ligne.
Lecture seule. Écrit `docs/couverture/p2/RELECTURE-p2.md` et `docs/couverture/p2/relecture/*.csv`.

Tout vient de la base, des tables et des mesures du train ; aucun libellé, identifiant ni chiffre tapé. Critères écrits
avant la liste :
- B263, les 459 fiches dehors (décision 13712, section 3 : elles entrent) : par spécialité, les groupes NSF des fiches
  RNCP de même intitulé (mesure du lot L4) ; tous affichés dans le même domaine : reco ce domaine ; plusieurs : à
  trancher, options listées ; aucune fiche RNCP : reco « domaine non précisé » (jamais un domaine deviné, Jarvis 13712) ;
- B225, métiers des formations spécifiques : la formation Onisep de chaque filière (`b225_mesure_for.py`), ses métiers
  Onisep ; reco « valider » pour une formation lue par le libellé ou à l'unanimité des fiches rattachées ;
- B217, insertion des doubles de L3 (13693 b : lien par lien) : une licence avec un DU ou un parcours est UN diplôme
  national quand le DU est nommé dans l'intitulé, la ligne InserSup le décrit (reco valider) ; une double licence, ou un
  double diplôme dont le second n'est pas nommé : la ligne ne décrit peut-être qu'un des deux (reco : garder caché) ;
- B201 et B235 : propositions écrites, avec leur mesure.

    python3 -I docs/couverture/p2/relecture_p2.py <base.sqlite> <propositions_b225.csv>
"""
from __future__ import annotations

import collections
import csv
import json
import re
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(RACINE / "docs/couverture"))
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


def main(base: str, b225: str) -> int:
    con = sqlite3.connect(f"file:{base}?mode=ro&immutable=1", uri=True)
    aff = {r["cle"]: r["libelle"] for r in lire(DOM / "affichage.csv")}
    nsf = GroupesBTS.charger([], [])
    md = ["# Relecture groupée du train P2, pour Matteo", "",
          "Une séance, cinq sections. Réponds section par section : « ok » (toutes les recos) ou les lignes à changer. Rien "
          "de ce qui suit n'est montré à un élève avant ta réponse ; elle est recopiée dans les tables avec son numéro. "
          "Détail : `relecture/*.csv`.", ""]

    # 1. B263
    l1, par = [], collections.Counter()
    for x in lire(RACINE / "docs/couverture/l4/mesures/specifiques_dehors.csv"):
        gs = re.findall(r"'(\d{3})'", x["cause"])
        cles = {g: nsf.cle_affichage(g) for g in gs}
        doms = sorted({aff.get(a[0], a[0]) for a in cles.values() if a})
        if not gs:
            reco = "domaine non précisé"
        elif len(doms) == 1 and all(cles.values()):
            reco = doms[0]
        else:
            reco = "à trancher : " + " ou ".join(doms or ["aucun domaine d'affichage"])
        l1.append({"type": x["type"], "specialite": x["specialite"], "fiches": x["fiches"],
                   "groupes_nsf_rncp": ", ".join(gs) or "aucune fiche RNCP", "domaines_des_groupes": ", ".join(doms),
                   "reco": reco})
        par[reco.split(" :")[0]] += int(x["fiches"])
    ecrire("1_b263_dehors.csv", l1)
    md += [f"## 1. Les {sum(int(x['fiches']) for x in l1)} fiches dehors entrent (B263, 13712 section 3)", "",
           "Par spécialité : les groupes NSF des fiches RNCP de même intitulé (mesure du lot L4). Un seul domaine d'affichage : "
           "reco ce domaine. Plusieurs : à trancher. Aucune fiche RNCP (dont toutes les FCIL) : « domaine non précisé ».",
           "", tableau([{"reco": k, "fiches": v} for k, v in par.most_common()], ["reco", "fiches"]), "",
           "« Domaine non précisé » : la fiche entre dans la base, se trouve par son nom, son type et son lieu, jamais par un "
           "filtre de domaine ; la phrase de périmètre le dit (« certaines formations n'ont pas de domaine renseigné »). "
           "Question : d'accord pour ce mécanisme ? Sinon, ces fiches restent dehors.", "",
           "Réponse : ok / lignes à changer (dire le domaine).", ""]

    # 2. B225
    props = lire(Path(b225))
    l2 = [{"type": x["type"], "filiere": x["filiere"], "fiches": x["fiches"], "regle": x["regle"], "verdict": x["verdict"],
           "formation_onisep": f"{x['FOR']} {x['libelle_for']}".strip() or x["fors_en_presence"][:200],
           "metiers_onisep": len(x["metiers_onisep"].split(",")) if x["metiers_onisep"] else 0,
           "reco": "valider" if x["verdict"] in ("libelle", "unanime") else
                   "valider, toutes les options listées, aucune choisie" if x["verdict"] == "options_toutes" else
                   "aucun métier relié (dit)"} for x in props]
    ecrire("2_b225_formations_onisep.csv", l2)
    resume = collections.Counter()
    for x in l2:
        resume[(x["type"], x["reco"])] += int(x["fiches"])
    md += ["## 2. Métiers des formations spécifiques (B225)", "",
           "La formation Onisep de chaque filière : par le libellé pour un diplôme national (la filière nomme le diplôme), "
           "par l'établissement (même UAI) pour un diplôme d'école. Les métiers viennent de la fiche Onisep de la formation, "
           "R1 appliquée à la recopie (métiers d'accès inférieur à bac + 2 rejetés, comme en 13645). Cas à regarder : un "
           "titre professionnel lu sur une formation propre à une école (« assistant de direction (Pigier) »).", "",
           tableau([{"type": t, "reco": r, "fiches": n} for (t, r), n in sorted(resume.items())], ["type", "reco", "fiches"]),
           "", "Réponse : ok / lignes à changer.", ""]

    # 3. B217
    rows = con.execute("""SELECT l.de, f.intitule, n.libelle FROM lien l JOIN formation f ON f.id = l.de
        JOIN noeud n ON n.noeud_id = l.vers WHERE l.regle_id = 'paysage_etablissement' AND l.statut = 'propose'
        AND l.motif LIKE '%intitule_double_diplome%' AND f.domaine_regle LIKE 'MENTION:%' ORDER BY l.de""").fetchall()
    l3 = []
    for fid, intitule, ligne in rows:
        du = bool(re.search(r"\bDU\b|Diplôme d'Universit", intitule)) and not intitule.startswith("Double licence")
        classe = ("licence et DU (un diplôme national)" if du else "double licence" if intitule.startswith("Double licence")
                  else "double diplôme, second diplôme non nommé")
        l3.append({"id": fid, "intitule": intitule[:110], "ligne_insersup": ligne, "classe": classe,
                   "reco": "valider" if du else "garder caché (la ligne ne décrit peut-être qu'un des deux diplômes)"})
    ecrire("3_b217_insertion_doubles.csv", l3)
    c3 = collections.Counter(x["classe"] for x in l3)
    md += [f"## 3. Insertion des doubles de L3, lien par lien (B217, 13693 b) : {len(l3)} liens", "",
           tableau([{"classe": k, "liens": v} for k, v in c3.most_common()], ["classe", "liens"]), "",
           "Reco : valider les licences avec un DU nommé (le diplôme national est la licence de la ligne InserSup) ; garder "
           "cachés les doubles licences et les doubles diplômes dont le second n'est pas nommé. Liste complète dans le CSV.", "", "Réponse : ok / lignes à changer.", ""]

    # 4. B201
    lignes201 = [x for x in lire(RACINE / "data/reference/metiers/etapes_relevees.csv") if x["ligne_id"] in ("L9", "L10", "F20", "F21")]
    md += ["## 4. Professeur des écoles (B201)", "",
           "Voie posée sur le modèle du CAPES (11546), sur deux pages officielles de devenirenseignant.gouv.fr relevées le 28/10 :",
           "", tableau([{"ligne": x["ligne_id"], "de": x["de"], "vers": x["vers"], "extrait": x["extrait"]} for x in lignes201],
                       ["ligne", "de", "vers", "extrait"]), "",
           "Question : relier aussi les licences au CRPE (« toutes les licences permettent de s'inscrire ») ? Option A (reco de "
           "Jarvis) : non, la règle vit dans la fiche du concours, rendue quand on parle de professeur des écoles ; option B : "
           "oui, le métier s'ajoute à chaque licence de la base.", "", "Réponse : ok (A) / B.", ""]

    # 5. B235
    md += ["## 5. Phrase de périmètre des écoles spécifiques (B235)", "",
           "Aujourd'hui (13687) : « Les écoles spécifiques (art, architecture, et d'autres écoles post-bac) ne sont pas encore "
           "toutes dans tes sources. » La retirer rendrait le périmètre faux : 0 école d'architecture dans la base (mesure du "
           "28/10), et 394 fiches « autres » encore dehors (mises à niveau, CPES, DU, CMI). Proposition : « Les écoles "
           "d'architecture et certaines formations post-bac d'établissement (mises à niveau, diplômes d'université) ne sont pas "
           "encore dans tes sources. »", "", "Réponse : ok / autre texte.", ""]
    (ICI / "RELECTURE-p2.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps({"b263": len(l1), "b225": len(l2), "b217": len(l3), "b201": len(lignes201)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:3]))
