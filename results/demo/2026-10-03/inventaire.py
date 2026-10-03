"""Inventaire de la base, question par question, pour le banc démo (ordre 2026-10-03-2132).

Écrit et lancé AVANT le passage sur la prod : les cadrages ci-dessous ne s'ajustent pas aux réponses. Lecture seule
(mode=ro&immutable=1), aucun appel réseau.

    .venv/bin/python results/demo/2026-10-03/inventaire.py --base data/processed/base_etape_c.sqlite

Pour chaque question : les formations concernées (nombre, par type), ce que la base a sur elles, et la colonne demandée
par Jarvis, « les liens "après cette formation" existent-ils ? ». La base a deux sortes d'« après » :
- des CHIFFRES d'après (taux d'emploi, de poursuite d'études, salaire, réussite en santé), rattachés à la formation par un
  lien releve_de et exposés par la vue fait_expose ;
- des liens VERS la suite (formation vers formation suivante, ou vers un métier) : la base n'a aucune nature de lien de
  ce genre (natures relevées dans la table lien, et noeuds relevés dans la table noeud). Le script le remesure.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
from pathlib import Path

ICI = Path(__file__).resolve().parent

# Cadrage de chaque question : un ou plusieurs ensembles de formations, chacun par une clause SQL sur formation f
# (et lieu l, au rang 1). Écrits avant le passage, relisibles par Jarvis.
CADRAGES = {
    "Q1": {"question": "J'aime les maths, je ne sais pas quoi faire après le bac. Quelles options ?",
           "ensembles": {"domaine principal Maths (tous types)":
                         "EXISTS (SELECT 1 FROM rangement_lu r WHERE r.id = f.id AND r.role = 'principal' AND r.cle = 'maths')"}},
    "Q2": {"question": "Prépa MP ou licence de maths, qu'est-ce qui change pour la suite ?",
           "ensembles": {"CPGE MPSI et MP2I (première année qui mène à MP)": "f.type = 'cpge' AND f.filiere IN ('MPSI', 'MP2I')",
                         "licence, mention Mathématiques": "f.type = 'licence' AND f.filiere = 'Mathématiques'"}},
    "Q3": {"question": "Après une licence de maths, je peux faire quoi ?",
           "ensembles": {"licence, mention Mathématiques": "f.type = 'licence' AND f.filiere = 'Mathématiques'",
                         "masters de domaine principal Maths (suites possibles présentes dans la base)":
                         "f.type = 'master' AND EXISTS (SELECT 1 FROM rangement_lu r WHERE r.id = f.id AND r.role = 'principal' AND r.cle = 'maths')"}},
    "Q4": {"question": "BUT info ou licence info, et derrière ça mène à quoi ?",
           "ensembles": {"BUT Informatique": "f.type = 'but' AND f.intitule LIKE '%Informatique%'",
                         "licence, mention Informatique": "f.type = 'licence' AND f.filiere = 'Informatique'"}},
    "Q5": {"question": "Je suis à Lyon, je veux faire médecine : PASS ou LAS ?",
           "ensembles": {"PASS de l'académie de Lyon": "f.type = 'pass' AND l.academie = 'Lyon'",
                         "LAS de l'académie de Lyon": "f.type = 'las' AND l.academie = 'Lyon'",
                         "PASS et LAS à Lyon même (commune)": "f.type IN ('pass', 'las') AND l.commune LIKE 'Lyon%'"}},
    "Q6": {"question": "Si je rate PASS, qu'est-ce que je peux faire ?",
           "ensembles": {"PASS (toute la France)": "f.type = 'pass'",
                         "LAS (seconde voie vers la santé, toute la France)": "f.type = 'las'"}},
    "Q7": {"question": "Infirmier : comment on y entre, et après ?",
           "ensembles": {"IFSI": "f.type = 'ifsi'"}},
    "Q8": {"question": "Quel master info a la meilleure insertion près de Bordeaux ?",
           "ensembles": {"masters de domaine principal Informatique, académie de Bordeaux":
                         "f.type = 'master' AND l.academie = 'Bordeaux' AND EXISTS (SELECT 1 FROM rangement_lu r WHERE r.id = f.id AND r.role = 'principal' AND r.cle = 'info')"}},
    "Q9": {"question": "Je suis en bac pro, je peux faire un BTS informatique puis continuer ?",
           "ensembles": {"BTS de domaine principal Informatique": "f.type = 'bts' AND EXISTS (SELECT 1 FROM rangement_lu r WHERE r.id = f.id AND r.role = 'principal' AND r.cle = 'info')"}},
    "Q10": {"question": "Terminale spé maths et physique, aime coder, études pas trop longues ; et ensuite ; quels métiers",
            "ensembles": {"BUT Informatique": "f.type = 'but' AND f.intitule LIKE '%Informatique%'",
                          "BTS de domaine principal Informatique": "f.type = 'bts' AND EXISTS (SELECT 1 FROM rangement_lu r WHERE r.id = f.id AND r.role = 'principal' AND r.cle = 'info')",
                          "titres professionnels (bac+2, bac+3)": "f.type = 'titre_pro'"}},
}

# Chiffres d'admission que la question peut appeler, par question (champs de la table valeur).
CHAMPS_UTILES = {
    "Q2": ["taux_acces", "places"], "Q5": ["places", "taux_acces"], "Q6": ["places"],
    "Q7": ["places", "taux_acces", "candidats_ont_postule"], "Q8": ["taux_acces", "capacite_accueil"],
    "Q9": ["repartition_admis_bac_pro", "taux_acces"], "Q1": ["taux_acces"], "Q3": ["taux_acces"],
    "Q4": ["taux_acces", "repartition_admis_bac_general"], "Q10": ["taux_acces", "alternance"],
}
INDICATEURS_APRES = ("taux_emploi", "taux_emploi_salarie_fr", "taux_emploi_stable", "taux_poursuite_etudes",
                     "salaire_median_net", "passage_mmopk_1_an_national", "passage_mmopk_1_ou_2_ans_national")


def sha256(chemin: Path) -> str:
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def ensemble(con, clause: str, champs: list[str]) -> dict:
    ids = [r[0] for r in con.execute(f"""SELECT f.id FROM formation f LEFT JOIN lieu l ON l.id = f.id AND l.rang = 1
                                         WHERE {clause} ORDER BY f.id""")]
    if not ids:
        return {"formations": 0}
    con.execute("DROP TABLE IF EXISTS temp.sel")
    con.execute("CREATE TEMP TABLE sel (id TEXT PRIMARY KEY)")
    con.executemany("INSERT INTO sel VALUES (?)", [(i,) for i in ids])
    q = lambda s: con.execute(s).fetchall()
    par_type = dict(q("SELECT f.type, COUNT(*) FROM formation f JOIN sel USING (id) GROUP BY 1 ORDER BY 2 DESC"))
    liens = q("""SELECT l.statut, COUNT(*), COUNT(DISTINCT fo.formation_id) FROM lien l
                 JOIN noeud fo ON fo.noeud_id = l.de AND fo.type_noeud = 'formation' JOIN sel ON sel.id = fo.formation_id
                 WHERE l.nature = 'releve_de' GROUP BY 1""")
    faits = q(f"""SELECT e.indicateur, e.horizon_mois, e.type_noeud_portee, COUNT(DISTINCT e.id), COUNT(*)
                  FROM fait_expose e JOIN sel USING (id)
                  WHERE e.indicateur IN {INDICATEURS_APRES} AND e.valeur_num IS NOT NULL
                  GROUP BY 1, 2, 3 ORDER BY 4 DESC""")
    avec_apres = q(f"""SELECT COUNT(DISTINCT e.id) FROM fait_expose e JOIN sel USING (id)
                       WHERE e.indicateur IN {INDICATEURS_APRES} AND e.valeur_num IS NOT NULL""")[0][0]
    valeurs = {}
    for ch in champs:
        dispo, non = q(f"""SELECT SUM(v.statut = 'disponible'), SUM(v.statut = 'non_disponible') FROM valeur v
                           JOIN sel USING (id) WHERE v.champ = '{ch}'""")[0]
        valeurs[ch] = {"disponible": dispo or 0, "non_disponible": non or 0}
    raisons_insertion = q("""SELECT v.raison, COUNT(*) FROM valeur v JOIN sel USING (id)
                             WHERE v.champ = 'insertion' AND v.statut = 'non_disponible' GROUP BY 1 ORDER BY 2 DESC LIMIT 3""")
    n = len(ids)
    return {
        "formations": n, "par_type": par_type,
        "exemples": [r[0] for r in q("SELECT f.intitule || ' ; ' || f.etablissement FROM formation f JOIN sel USING (id) LIMIT 3")],
        "liens_releve_de": [{"statut": s, "liens": a, "formations": b} for s, a, b in liens],
        "faits_apres": [{"indicateur": i, "horizon_mois": h, "portee": p, "formations": a, "faits": b} for i, h, p, a, b in faits],
        "apres_chiffres": {"formations_avec": avec_apres, "sur": n,
                           "verdict": "oui" if avec_apres == n else ("non" if avec_apres == 0 else "partiel")},
        "valeurs": valeurs,
        "insertion_non_disponible": [{"raison": r, "n": k} for r, k in raisons_insertion],
    }


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--base", type=Path, required=True)
    p.add_argument("--sortie", type=Path, default=ICI / "inventaire.json")
    a = p.parse_args(argv)
    sha_avant = sha256(a.base)
    con = sqlite3.connect(f"file:{a.base}?mode=ro&immutable=1", uri=True)
    natures = [r[0] for r in con.execute("SELECT DISTINCT nature FROM lien ORDER BY 1")]
    types_noeud = [r[0] for r in con.execute("SELECT DISTINCT type_noeud FROM noeud ORDER BY 1")]
    champs_metier = [r[0] for r in con.execute("SELECT champ FROM champ WHERE champ LIKE '%metier%' OR libelle LIKE '%métier%'")]
    # Un lien « vers la suite » relierait une formation à une autre formation, ou à un métier.
    vers_la_suite = con.execute("""SELECT COUNT(*) FROM lien l JOIN noeud a ON a.noeud_id = l.de JOIN noeud b ON b.noeud_id = l.vers
                                   WHERE a.type_noeud = 'formation' AND (b.type_noeud = 'formation' OR b.type_noeud LIKE '%metier%')""").fetchone()[0]
    sortie = {"base_sha": sha_avant, "commun": {
        "natures_de_lien": natures, "types_de_noeud": types_noeud, "champs_metier": champs_metier,
        "liens_vers_la_suite": vers_la_suite,
        "lecture": ("aucun lien d'une formation vers une formation suivante ni vers un métier" if vers_la_suite == 0
                    else f"{vers_la_suite} liens vers la suite")}, "questions": {}}
    for qid, cad in CADRAGES.items():
        sortie["questions"][qid] = {"question": cad["question"], "ensembles": {
            nom: {"cadrage_sql": clause, **ensemble(con, clause, CHAMPS_UTILES.get(qid, []))}
            for nom, clause in cad["ensembles"].items()}}
    con.close()
    assert sha256(a.base) == sha_avant, "la base a changé pendant l'inventaire"
    a.sortie.write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"base {sha_avant[:12]} ; {a.sortie}")
    for qid, d in sortie["questions"].items():
        for nom, e in d["ensembles"].items():
            ap = e.get("apres_chiffres", {})
            print(f"{qid} {nom[:55]:55} {e['formations']:5} après: {ap.get('verdict', '-')} {ap.get('formations_avec', 0)}/{ap.get('sur', 0)}")
    print("liens vers la suite :", vers_la_suite, "; natures :", natures)


if __name__ == "__main__":
    main()
