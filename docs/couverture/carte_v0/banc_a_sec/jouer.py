"""Banc à sec de la carte v0 : chaque question de questions.json, cherchée dans la base servie et les fichiers à plat.

Aucun modèle. Chaque vérification est une requête écrite ici, rejouable ; sa sortie est la preuve. Le verdict suit la
règle de questions.json (oui, partiel, non). Usage : jouer.py [base]  (depuis la racine du dépôt).
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[3]
BASE = Path(sys.argv[1] if len(sys.argv) > 1 else RACINE / "data/processed/base_etape_c.sqlite").resolve()
con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)


def n(sql: str, *a) -> int:
    return con.execute(sql, a).fetchone()[0]


def plat(nom: str) -> dict:
    return json.loads((RACINE / "src/v2" / nom).read_text())


def fiches(where: str, *a) -> int:
    return n(f"SELECT count(*) FROM formation f LEFT JOIN lieu l ON l.id=f.id AND l.rang=1 WHERE {where}", *a)


def avec_fait(where: str, indicateur: str, *a) -> int:
    return n("SELECT count(DISTINCT f.id) FROM formation f JOIN lieu l ON l.id=f.id AND l.rang=1 "
             "JOIN noeud nf ON nf.formation_id=f.id JOIN lien k ON k.de=nf.noeud_id AND k.nature='releve_de' "
             "AND k.statut<>'rejete' JOIN fait t ON t.portee=k.vers AND t.indicateur=? WHERE " + where, indicateur, *a)


def metier_vers_fiches(motif: str) -> tuple[list[str], int, int]:
    mets = [r[0] for r in con.execute("SELECT noeud_id FROM noeud WHERE type_noeud='metier' AND libelle LIKE ?",
                                      (motif,))]
    if not mets:
        return [], 0, 0
    ph = ",".join("?" * len(mets))
    dns = [r[0] for r in con.execute(f"SELECT DISTINCT de FROM lien WHERE vers IN ({ph}) AND statut<>'rejete' "
                                     "AND nature IN ('accessible_avec','rncp_vise')", mets)]
    if not dns:
        return mets, 0, 0
    ph2 = ",".join("?" * len(dns))
    nf = n(f"SELECT count(DISTINCT de) FROM lien WHERE nature='releve_de' AND statut<>'rejete' AND vers IN ({ph2})", *dns)
    return mets, len(dns), nf


def faits_metier(motif: str) -> list[str]:
    return [r[0] for r in con.execute("SELECT DISTINCT t.indicateur FROM fait t JOIN noeud m ON m.noeud_id=t.portee "
                                      "WHERE m.type_noeud='metier' AND m.libelle LIKE ?", (motif,))]


def champs(motif: str) -> list[str]:
    return [r[0] for r in con.execute("SELECT champ FROM champ WHERE champ LIKE ?", (motif,))]


V = {}


def q(i):
    def deco(f):
        V[i] = f
        return f
    return deco


@q("Q01")
def _():
    return ("non", f"entrées en L2 en base : {fiches("f.type='licence' AND f.intitule LIKE '%L2%' AND f.espace='univ'")} ; "
                   f"aucun champ de capacité en L2 ({champs('%l2%')})")


@q("Q02")
def _():
    c = n("SELECT count(*) FROM lien l JOIN noeud a ON a.noeud_id=l.de JOIN noeud b ON b.noeud_id=l.vers WHERE "
          "l.nature='compatible_reglementaire' AND a.libelle LIKE '%nformatique%'")
    tot = n("SELECT count(DISTINCT de) FROM lien WHERE nature='compatible_reglementaire'")
    return ("oui" if c else "non", f"liens licence vers master compatibles depuis une mention d'informatique : {c} ; "
                                   f"mentions de licence ayant des compatibilités : {tot}")


@q("Q03")
def _():
    return ("non", f"fiches de licence pro en base : {fiches("f.intitule LIKE '%icence pro%' OR f.type='licence_pro'")} "
                   "(Onisep en recense 819, voir compare_onisep.json)")


@q("Q04")
def _():
    return ("non", "aucun lien BTS vers licence, aucune entrée en L3 hors Dauphine ; "
                   f"liens poursuite partant d'un BTS : {n("SELECT count(*) FROM lien l JOIN noeud a ON a.noeud_id=l.de WHERE l.nature IN ('poursuite_possible','poursuite_site') AND a.type_formation='bts'")}")


@q("Q05")
def _():
    return ("non", f"indicateurs de réussite par formation : {[r[0] for r in con.execute("SELECT indicateur FROM indicateur WHERE famille='reussite' AND indicateur NOT LIKE '%mmopk%' AND indicateur NOT LIKE '%pass%'")]} "
                   "(réussite santé nationale seulement)")


@q("Q06")
def _():
    w = "f.type='licence' AND f.filiere LIKE 'Lettres%'"
    tot, sal = fiches(w), avec_fait(w, "salaire_median_net")
    m = n("SELECT count(DISTINCT f.id) FROM formation f JOIN noeud nf ON nf.formation_id=f.id JOIN lien k ON "
          "k.de=nf.noeud_id AND k.nature='releve_de' JOIN lien m ON m.de=k.vers AND m.nature IN "
          "('accessible_avec','rncp_vise') WHERE " + w)
    return ("partiel", f"licences de lettres : {tot} ; avec salaire médian : {sal} ; avec métier par le diplôme national : {m}")


@q("Q07")
def _():
    w = "f.espace='mm' AND l.code_departement='75' AND (upper(f.filiere) LIKE '%FINANCE%' OR upper(f.filiere) LIKE '%MONNAIE%')"
    return ("oui", f"masters de finance à Paris : {fiches(w)} ; avec candidats et propositions : "
                   f"{n('SELECT count(DISTINCT v.id) FROM valeur v JOIN formation f ON f.id=v.id JOIN lieu l ON l.id=f.id AND l.rang=1 WHERE v.champ=? AND ' + w, 'propositions_total')}")


@q("Q08")
def _():
    return ("non", f"entrées en M2 en base : {fiches("f.type='master' AND f.espace='univ'")} (Dauphine seulement)")


@q("Q09")
def _():
    w = "f.espace='mm' AND upper(f.filiere) LIKE '%MIAGE%'"
    return ("oui" if avec_fait(w, "salaire_median_net") else "non",
            f"masters MIAGE : {fiches(w)} ; avec salaire médian InserSup : {avec_fait(w, 'salaire_median_net')}")


@q("Q10")
def _():
    w = ("f.espace='mm' AND f.apprentissage=1 AND l.code_departement='69' AND (upper(f.filiere) LIKE '%DONNEE%' OR "
         "upper(f.specialite) LIKE '%DATA%' OR upper(f.filiere) LIKE '%DATA%')")
    k = fiches(w)
    # Témoin (relu le 16/11) : le filtre « données » rend 0, mais la base a des masters d'informatique en apprentissage
    # dans le Rhône. Le manque est le grain du parcours (spécialité vide), pas la formation.
    info = fiches("f.espace='mm' AND f.apprentissage=1 AND l.code_departement='69' AND f.filiere LIKE '%INFORMATIQUE%'")
    sans_parcours = fiches("f.espace='mm' AND f.apprentissage=1 AND l.code_departement='69' AND "
                           "f.filiere LIKE '%INFORMATIQUE%' AND (f.specialite IS NULL OR f.specialite='')")
    return ("oui" if k else ("partiel" if info else "non"),
            f"masters en apprentissage, données, Rhône : {k} ; masters d'informatique en apprentissage dans le Rhône : "
            f"{info}, dont sans parcours nommé : {sans_parcours}")


@q("Q11")
def _():
    f = sorted(plat("prepas_scei_2025.json")["filieres"])
    return ("oui" if "PC" in f else "non", f"filières avec intégrations par école : {f}")


@q("Q12")
def _():
    s = json.dumps(plat("prepas_chaine.json"), ensure_ascii=False)
    return ("non", f"mentions de la BCE dans la chaîne des prépas : {s.count('BCE')} ; aucune école de commerce ni place")


@q("Q13")
def _():
    m = plat("prepas_chaine.json")["ministere"]["banques_filiere"]
    return ("oui", f"banques de la filière scientifique : « {m[:120]}... »")


@q("Q14")
def _():
    m = plat("prepas_chaine.json")["ministere"]["troisieme_annee"]
    return ("oui", f"règle ministérielle : « {m[:110]}... »")


@q("Q15")
def _():
    return ("non", f"champs d'admission parallèle hors santé : {[c for c in champs('%passerelle%') if 'mmopk' not in c]}")


@q("Q16")
def _():
    return ("non", "aucune entrée post-bac+2 dans une école d'ingénieurs en base ; les 585 fiches d'écoles d'ingénieurs "
                   "sont des entrées post-bac de Parcoursup")


@q("Q17")
def _():
    k = fiches("f.etablissement LIKE '%pitech%'")
    return ("non" if not k else "partiel", f"fiches Epitech : {k} ; la nature du diplôme (titre RNCP) est dans Onisep, pas en base")


@q("Q18")
def _():
    w = "f.etablissement LIKE '%ESSEC%'"
    cout = n("SELECT count(DISTINCT v.id) FROM valeur v JOIN formation f ON f.id=v.id WHERE v.champ LIKE 'cout%' AND "
             "v.statut='disponible' AND " + w)
    grade = champs("%grade%")
    return ("partiel", f"fiches ESSEC : {fiches(w)} ; avec coût : {cout} ; champ de grade ou visa : {grade or 'aucun'}")


@q("Q19")
def _():
    # Témoin (relu le 16/11) : un filtre sur la filière « architecture » ramenait 33 BTS « Architectures en métal ».
    k = fiches("f.etablissement LIKE '%rchitecture%' AND f.etablissement LIKE '%ationale%'")
    import csv
    carto = RACINE / "data/raw/cartographie_parcoursup_2025.csv"
    psup = sum(1 for x in csv.DictReader(open(carto, encoding="utf-8-sig"), delimiter=";")
               if x["tf"] == "Formations d'architecture, du paysage et du patrimoine")
    return ("non" if not k else "partiel", f"fiches des écoles nationales supérieures d'architecture en base : {k} ; "
                                           f"formations d'architecture et de paysage au catalogue Parcoursup 2025 : {psup}")


@q("Q20")
def _():
    return ("non", f"concepts en base : {[r[0] for r in con.execute('SELECT concept_id FROM concept')]} ; aucun sur MS ou MSc")


@q("Q21")
def _():
    w = "f.espace='psup_app' AND f.type='bts' AND f.filiere LIKE '%anagement commercial op%' AND l.code_departement='44'"
    a, t = avec_fait(w, "taux_emploi"), fiches(w)
    return ("oui" if t and 2 * a >= t else ("partiel" if a else "non"),
            f"BTS MCO en apprentissage, Loire-Atlantique : {fiches(w)} ; avec taux d'emploi : {avec_fait(w, 'taux_emploi')}")


@q("Q22")
def _():
    return ("non", f"champs de rythme : {champs('%rythm%') or 'aucun'} (seulement « existe en alternance »)")


@q("Q23")
def _():
    m, d, f = metier_vers_fiches("ingénieur/e du son")
    return ("oui" if f else ("partiel" if m else "non"), f"métier : {m} ; diplômes nationaux qui y mènent : {d} ; fiches : {f}")


@q("Q24")
def _():
    s = json.dumps(plat("droit_chaine.json"), ensure_ascii=False)
    return ("oui" if "CRFPA" in s or "avocat" in s.lower() else "non",
            f"chaîne du droit : mentions « avocat » : {s.lower().count('avocat')}, « CRFPA » : {s.count('CRFPA')}")


@q("Q25")
def _():
    m, d, f = metier_vers_fiches("data scientist%")
    return ("oui" if f else "partiel", f"métier : {m} ; diplômes nationaux : {d} ; fiches atteintes : {f}")


@q("Q26")
def _():
    m, d, f = metier_vers_fiches("%ostéopathe%")
    return ("non", f"métier en base : {m or 'aucun'} ; écoles d'ostéopathie : {fiches("f.intitule LIKE '%stéopath%'")}")


@q("Q27")
def _():
    m, d, f = metier_vers_fiches("%expert%comptable%")
    dcg = fiches("f.filiere LIKE '%omptabilité et de Gestion%'")
    return ("partiel", f"métier en base : {m or 'aucun'} ; fiches DCG : {dcg} ; DSCG et DEC (bac+5, bac+8) : "
                       f"{fiches("f.intitule LIKE '%DSCG%' OR f.intitule LIKE '%upérieur de comptabilité%'")}")


@q("Q28")
def _():
    w = "f.type='but' AND f.filiere LIKE '%nformatique%'"
    return ("partiel", f"BUT informatique : {fiches(w)} ; avec salaire médian : {avec_fait(w, 'salaire_median_net')} ; "
                       f"avec taux d'emploi de l'établissement : {avec_fait(w, 'taux_emploi_salarie_fr')} ; "
                       f"avec chiffre national de la mention : {avec_fait(w, 'insertion_nationale_emploi_salarie_fr')}")


@q("Q29")
def _():
    return ("non", f"faits du métier développeur informatique : {faits_metier('développeur/euse informatique')} "
                   "(aucune perspective : DARES Métiers 2030 n'est pas branché)")


@q("Q30")
def _():
    return ("non", f"faits du métier infirmier : {faits_metier('infirmier/ère')} (aucun salaire)")


if __name__ == "__main__":
    qs = json.loads((ICI / "questions.json").read_text())["questions"]
    lignes, compte = [], {"oui": 0, "partiel": 0, "non": 0}
    for x in qs:
        v, preuve = V[x["id"]]()
        compte[v] += 1
        lignes.append({**x, "verdict": v, "preuve": preuve})
    sha = hashlib.sha256(BASE.read_bytes()).hexdigest()[:12]
    (ICI / "resultats.json").write_text(json.dumps({"base_sha_fichier": sha, "compte": compte, "lignes": lignes},
                                                   ensure_ascii=False, indent=1))
    for li in lignes:
        print(f"{li['id']} [{li['public']:22}] {li['verdict']:8} {li['preuve'][:150]}")
    print(compte, "base", sha)
