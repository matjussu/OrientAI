"""Banc à sec de la carte v1 (ordre 2026-11-30-1825), copie de carte_v0/banc_a_sec/jouer.py, mêmes 30 questions.

Aucun modèle. Chaque vérification est une requête écrite ici, rejouable ; sa sortie est la preuve. Le verdict suit la
règle de questions.json (oui, partiel, non).
Usage : jouer.py <base> <carto_catalogue.csv> [ref_git_des_fichiers_a_plat]   (depuis n'importe où)

ADAPTATIONS v1 :
- D1 VERDICTS CALCULÉS. En v0, 16 verdicts sur 30 étaient écrits en dur (Q01, Q03 à Q08, Q12 à Q16, Q20, Q26, Q27,
  Q29, Q30 rendaient toujours la même valeur, quel que soit le compte). Rejoué tel quel, le banc n'aurait pas pu voir un
  train passer. Chaque verdict découle maintenant d'un compte, avec sa règle écrite à côté. Témoin : rejoué sur la base
  du 16/11 avec les fichiers à plat du commit de la v0, il doit redonner les verdicts de la v0, ou chaque écart se dit.
- D2 fichiers à plat lus à une référence git (3e argument, défaut : l'arbre de travail) : le « avant » se joue avec les
  fichiers de dc15f261 (v0), le « après » avec ceux du code servi.
- D3 Q11 : prepas_scei_2025.json est devenu prepas_scei_2026.json (c9401252, 21/11) ; on lit celui qui existe à la ref.
- D4 Q19 : le catalogue Parcoursup est passé en argument (data/raw n'est pas dans un worktree) ; carto 2026 des bruts.
- D5 sortie nommée par la base : resultats_<sha>.json.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[3]
BASE = Path(sys.argv[1]).resolve()
CARTO = Path(sys.argv[2]).resolve()  # D4
REF = sys.argv[3] if len(sys.argv) > 3 else None  # D2
con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)


def n(sql: str, *a) -> int:
    return con.execute(sql, a).fetchone()[0]


def plat(nom: str) -> dict | None:  # D2
    if REF is None:
        f = RACINE / "src/v2" / nom
        return json.loads(f.read_text()) if f.exists() else None
    import subprocess
    r = subprocess.run(["git", "-C", str(RACINE), "show", f"{REF}:src/v2/{nom}"], capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else None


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


def v(oui: bool, partiel: bool = False) -> str:
    return "oui" if oui else ("partiel" if partiel else "non")


def metier_faits(motif: str) -> tuple[list[str], list[str]]:
    mets = [r[0] for r in con.execute("SELECT libelle FROM noeud WHERE type_noeud='metier' AND libelle LIKE ?", (motif,))]
    return mets, faits_metier(motif)


@q("Q01")
def _():
    # règle : oui = entrées en L2 avec capacités ou conditions ; partiel = entrées en L2 sans elles ; non = aucune
    l2 = fiches("f.type='licence' AND (f.intitule LIKE '%L2%' OR f.intitule LIKE '%2e année%') AND f.espace='univ'")
    cap = champs('%l2%')
    return (v(bool(l2 and cap), bool(l2)), f"entrées en L2 en base : {l2} ; champs de capacité en L2 : {cap or 'aucun'}")


@q("Q02")
def _():
    c = n("SELECT count(*) FROM lien l JOIN noeud a ON a.noeud_id=l.de JOIN noeud b ON b.noeud_id=l.vers WHERE "
          "l.nature='compatible_reglementaire' AND a.libelle LIKE '%nformatique%'")
    tot = n("SELECT count(DISTINCT de) FROM lien WHERE nature='compatible_reglementaire'")
    return (v(bool(c)), f"liens licence vers master compatibles depuis une mention d'informatique : {c} ; "
                        f"mentions de licence ayant des compatibilités : {tot}")


@q("Q03")
def _():
    # règle : oui = licences pro de logistique dans le Nord, dont en apprentissage ; partiel = dans le Nord, sans
    # l'information d'apprentissage ; non = aucune
    w = ("(f.type_libelle='Licence professionnelle' OR f.type='licence_pro' OR f.intitule LIKE '%icence pro%') AND "
         "l.code_departement='59' AND (f.filiere LIKE '%ogisti%' OR f.intitule LIKE '%ogisti%')")
    k, app = fiches(w), fiches(w + " AND (f.apprentissage=1 OR f.espace='psup_app')")
    tot = fiches("f.type_libelle='Licence professionnelle' OR f.type='licence_pro' OR f.intitule LIKE '%icence pro%'")
    return (v(bool(app), bool(k)), f"licences pro en base : {tot} ; de logistique dans le Nord : {k}, dont en "
                                   f"apprentissage : {app}")


@q("Q04")
def _():
    # règle : oui = entrée en L3 avec conditions depuis un BTS ; partiel = le diplôme BTS SIO a des poursuites nommées
    # (licence, licence pro) sans entrée en L3 ni conditions ; non = rien
    pours = [r[0] for r in con.execute(
        "SELECT DISTINCT b.type_formation FROM lien l JOIN noeud a ON a.noeud_id=l.de JOIN noeud b ON b.noeud_id=l.vers "
        "WHERE l.nature IN ('poursuite_possible','poursuite_site','poursuite_onisep') AND l.statut<>'rejete' AND "
        "a.type_formation='bts' AND a.libelle LIKE '%ervices informatiques%'")]
    l3 = fiches("f.espace='univ' AND f.type='licence' AND (f.intitule LIKE '%L3%' OR f.intitule LIKE '%3e année%')")
    return (v(bool(l3), bool(pours)), f"poursuites nommées du BTS SIO, par type : {pours or 'aucune'} ; "
                                      f"entrées en L3 en base : {l3}")


@q("Q05")
def _():
    ind = [r[0] for r in con.execute("SELECT indicateur FROM indicateur WHERE famille='reussite' AND indicateur NOT "
                                     "LIKE '%mmopk%' AND indicateur NOT LIKE '%pass%' AND indicateur NOT LIKE 'sante%' "
                                     "AND indicateur NOT LIKE 'effectif_cohorte%'")]
    return (v(bool(ind)), f"indicateurs de réussite hors santé : {ind or 'aucun'}")


@q("Q06")
def _():
    # règle : oui = salaire ET métier pour la plupart des licences de lettres ; partiel = l'un ou l'autre en partie
    w = "f.type='licence' AND f.filiere LIKE 'Lettres%'"
    tot, sal = fiches(w), avec_fait(w, "salaire_median_net")
    m = n("SELECT count(DISTINCT f.id) FROM formation f JOIN noeud nf ON nf.formation_id=f.id JOIN lien k ON "
          "k.de=nf.noeud_id AND k.nature='releve_de' JOIN lien m ON m.de=k.vers AND m.nature IN "
          "('accessible_avec','rncp_vise') WHERE " + w)
    return (v(bool(tot) and 2 * sal >= tot and 2 * m >= tot, bool(sal or m)),
            f"licences de lettres : {tot} ; avec salaire médian : {sal} ; avec métier par le diplôme national : {m}")


@q("Q07")
def _():
    w = "f.espace='mm' AND l.code_departement='75' AND (upper(f.filiere) LIKE '%FINANCE%' OR upper(f.filiere) LIKE '%MONNAIE%')"
    k = fiches(w)
    p = n('SELECT count(DISTINCT v.id) FROM valeur v JOIN formation f ON f.id=v.id JOIN lieu l ON l.id=f.id AND l.rang=1 '
          'WHERE v.champ=? AND ' + w, 'propositions_total')
    return (v(bool(k and p), bool(k)), f"masters de finance à Paris : {k} ; avec candidats et propositions : {p}")


@q("Q08")
def _():
    # règle : oui = entrées en M2 avec capacités ou conditions ; partiel = entrées en M2 hors Dauphine, sans elles
    # (Dauphine seule ne répond pas à « un autre master » en général) ; non = Dauphine seule ou rien
    tout = fiches("f.type='master' AND f.espace='univ'")
    sise = fiches("f.type='master' AND f.espace='univ' AND f.identifiant_source LIKE 'sise:%'")
    cap = [c for c in champs('%m2%') if not c.startswith('inscrits')]
    return (v(bool(sise and cap), bool(sise)), f"entrées en M2 en base : {tout}, dont hors Dauphine (SISE) : {sise} ; "
                                               f"champs de capacité ou condition en M2 : {cap or 'aucun'}")


@q("Q09")
def _():
    w = "f.espace='mm' AND upper(f.filiere) LIKE '%MIAGE%'"
    return (v(bool(avec_fait(w, "salaire_median_net"))),
            f"masters MIAGE : {fiches(w)} ; avec salaire médian InserSup : {avec_fait(w, 'salaire_median_net')}")


@q("Q10")
def _():
    w = ("f.espace='mm' AND f.apprentissage=1 AND l.code_departement='69' AND (upper(f.filiere) LIKE '%DONNEE%' OR "
         "upper(f.specialite) LIKE '%DATA%' OR upper(f.filiere) LIKE '%DATA%')")
    k = fiches(w)
    info = fiches("f.espace='mm' AND f.apprentissage=1 AND l.code_departement='69' AND f.filiere LIKE '%INFORMATIQUE%'")
    sans_parcours = fiches("f.espace='mm' AND f.apprentissage=1 AND l.code_departement='69' AND "
                           "f.filiere LIKE '%INFORMATIQUE%' AND (f.specialite IS NULL OR f.specialite='')")
    return (v(bool(k), bool(info)),
            f"masters en apprentissage, données, Rhône : {k} ; masters d'informatique en apprentissage dans le Rhône : "
            f"{info}, dont sans parcours nommé : {sans_parcours}")


@q("Q11")
def _():
    scei = plat("prepas_scei_2026.json") or plat("prepas_scei_2025.json")  # D3
    f = sorted(scei["filieres"]) if scei else []
    return (v("PC" in f), f"filières avec intégrations par école (SCEI) : {f}")


@q("Q12")
def _():
    # règle : oui = écoles de commerce recrutant après prépa avec leurs places ; partiel = la chaîne nomme la BCE sans
    # écoles ni places ; non = rien
    s = json.dumps(plat("prepas_chaine.json"), ensure_ascii=False)
    k = fiches("f.type_libelle LIKE 'École de commerce, admission après une prépa%'")
    pl = n("SELECT count(DISTINCT v.id) FROM valeur v JOIN formation f ON f.id=v.id WHERE v.champ='ecole_places_2026' "
           "AND v.statut='disponible' AND f.type_libelle LIKE 'École de commerce, admission après une prépa%'")
    return (v(bool(pl), s.count('BCE') > 0 or bool(k)),
            f"mentions de la BCE dans la chaîne des prépas : {s.count('BCE')} ; fiches d'écoles de commerce après "
            f"prépa : {k}, avec places 2026 : {pl}")


@q("Q13")
def _():
    m = ((plat("prepas_chaine.json") or {}).get("ministere") or {}).get("banques_filiere")
    return (v(bool(m)), f"banques de la filière scientifique : « {(m or '')[:120]}... »")


@q("Q14")
def _():
    m = ((plat("prepas_chaine.json") or {}).get("ministere") or {}).get("troisieme_annee")
    return (v(bool(m)), f"règle ministérielle : « {(m or '')[:110]}... »")


@q("Q15")
def _():
    # règle : oui = concours d'admission parallèle (Passerelle, Tremplin, AST) avec écoles, places, conditions ;
    # partiel = des entrées d'écoles de commerce après bac+2 ou bac+3 existent, sans les concours ; non = rien
    ch = [c for c in champs('%passerelle%') + champs('%parallele%') + champs('%tremplin%') if 'mmopk' not in c]
    k = fiches("f.type_libelle LIKE 'École de commerce, admission après un bac+3%' OR "
               "f.type_libelle LIKE 'École de commerce, admission après une prépa ou un bac+2%'")
    return (v(bool(ch), bool(k)), f"champs d'admission parallèle hors santé : {ch or 'aucun'} ; fiches d'écoles de "
                                  f"commerce avec entrée après bac+2 ou bac+3 : {k}")


@q("Q16")
def _():
    k = fiches("f.type='ecole_ingenieur' AND (f.type_libelle LIKE '%bac+2%' OR f.type_libelle LIKE '%bac+3%' OR "
               "f.intitule LIKE '%sur titre%')")
    tot = fiches("f.type='ecole_ingenieur'")
    return (v(bool(k)), f"entrées post-bac+2 dans une école d'ingénieurs en base : {k} ; les "
                        f"{tot} fiches d'écoles d'ingénieurs sont des entrées post-bac")


@q("Q17")
def _():
    k = fiches("f.etablissement LIKE '%pitech%'")
    nat = n("SELECT count(*) FROM valeur v JOIN formation f ON f.id=v.id WHERE v.champ='ecole_rncp_type' AND "
            "f.etablissement LIKE '%pitech%'")
    return (v(bool(nat), bool(k)), f"fiches Epitech : {k} ; avec la nature du diplôme : {nat} (titre RNCP, hors V3b)")


@q("Q18")
def _():
    w = "f.etablissement LIKE '%ESSEC%'"
    cout = n("SELECT count(DISTINCT v.id) FROM valeur v JOIN formation f ON f.id=v.id WHERE (v.champ LIKE 'cout%' OR "
             "v.champ LIKE 'ecole_prix%') AND v.statut='disponible' AND " + w)
    grade = n("SELECT count(DISTINCT v.id) FROM valeur v JOIN formation f ON f.id=v.id WHERE v.champ='ecole_rncp_type' "
              "AND v.statut='disponible' AND v.valeur_texte LIKE '%grade de licence%' AND " + w)
    return (v(bool(cout and grade), bool(fiches(w))),
            f"fiches ESSEC : {fiches(w)} ; avec coût : {cout} ; avec le grade de licence affiché : {grade}")


@q("Q19")
def _():
    # Témoin (relu le 16/11) : un filtre sur la filière « architecture » ramenait 33 BTS « Architectures en métal ».
    k = fiches("f.etablissement LIKE '%rchitecture%' AND f.etablissement LIKE '%ationale%'")
    import csv
    psup = sum(1 for x in csv.DictReader(open(CARTO, encoding="utf-8-sig"), delimiter=";")  # D4
               if x["tf"].startswith("Formations d'architecture, du paysage et du patrimoine"))
    return (v(k >= psup > 0, bool(k)), f"fiches des écoles nationales supérieures d'architecture en base : {k} ; "
                                       f"formations d'architecture et de paysage au catalogue {CARTO.name} : {psup}")


@q("Q20")
def _():
    cs = [r[0] for r in con.execute('SELECT concept_id FROM concept')]
    ms = [c for c in cs if 'mastere' in c or c.startswith('ms_') or 'msc' in c]
    return (v(bool(ms)), f"concepts en base : {cs} ; sur MS ou MSc : {ms or 'aucun'}")


@q("Q21")
def _():
    w = "f.espace='psup_app' AND f.type='bts' AND f.filiere LIKE '%anagement commercial op%' AND l.code_departement='44'"
    a, t = avec_fait(w, "taux_emploi"), fiches(w)
    return (v(bool(t) and 2 * a >= t, bool(a)), f"BTS MCO en apprentissage, Loire-Atlantique : {t} ; avec taux d'emploi : {a}")


@q("Q22")
def _():
    c = champs('%rythm%')
    return (v(bool(c)), f"champs de rythme : {c or 'aucun'} (seulement « existe en alternance »)")


@q("Q23")
def _():
    m, d, f = metier_vers_fiches("ingénieur/e du son")
    return (v(bool(f), bool(m)), f"métier : {m} ; diplômes nationaux qui y mènent : {d} ; fiches : {f}")


@q("Q24")
def _():
    s = json.dumps(plat("droit_chaine.json"), ensure_ascii=False)
    return (v("CRFPA" in s or "avocat" in s.lower()),
            f"chaîne du droit : mentions « avocat » : {s.lower().count('avocat')}, « CRFPA » : {s.count('CRFPA')}")


@q("Q25")
def _():
    m, d, f = metier_vers_fiches("data scientist%")
    return (v(bool(f), bool(m)), f"métier : {m} ; diplômes nationaux : {d} ; fiches atteintes : {f}")


@q("Q26")
def _():
    # règle : oui = écoles d'ostéopathie agréées en base ; partiel = le métier est connu, sans les écoles ; non = rien
    mets, faits = metier_faits("%ostéopathe%")
    k = fiches("f.intitule LIKE '%stéopath%'")
    return (v(bool(k), bool(mets)), f"métier en base : {mets or 'aucun'} (faits : {faits}) ; écoles d'ostéopathie : {k}")


@q("Q27")
def _():
    # règle : oui = métier + DCG + DSCG ou DEC en base ; partiel = une partie ; non = rien
    mets, _ = metier_faits("%expert%comptable%")
    dcg = fiches("f.filiere LIKE '%omptabilité et de Gestion%'")
    dscg = fiches("f.intitule LIKE '%DSCG%' OR f.intitule LIKE '%upérieur de comptabilité%'")
    return (v(bool(mets and dcg and dscg), bool(mets or dcg)),
            f"métier en base : {mets or 'aucun'} ; fiches DCG : {dcg} ; DSCG et DEC (bac+5, bac+8) : {dscg}")


@q("Q28")
def _():
    # règle : oui = salaire et métier pour la plupart des BUT informatique ; partiel = une partie
    w = "f.type='but' AND f.filiere LIKE '%nformatique%'"
    tot, sal = fiches(w), avec_fait(w, 'salaire_median_net')
    return (v(bool(tot) and 2 * sal >= tot, bool(sal or avec_fait(w, 'taux_emploi_salarie_fr'))),
            f"BUT informatique : {tot} ; avec salaire médian : {sal} ; "
            f"avec taux d'emploi de l'établissement : {avec_fait(w, 'taux_emploi_salarie_fr')} ; "
            f"avec chiffre national de la mention : {avec_fait(w, 'insertion_nationale_emploi_salarie_fr')}")


@q("Q29")
def _():
    # règle : oui = projection de recrutement par métier (DARES Métiers 2030) ; partiel = un texte « marché du
    # travail » du métier (Onisep), sans projection chiffrée ; non = rien
    faits = faits_metier('développeur/euse informatique')
    proj = [f for f in faits if 'dares' in f or '2030' in f or 'projection' in f]
    return (v(bool(proj), 'marche_travail_onisep' in faits), f"faits du métier développeur informatique : {faits}")


@q("Q30")
def _():
    faits = faits_metier('infirmier/ère')
    return (v('salaire_debutant_onisep' in faits), f"faits du métier infirmier : {faits}")


if __name__ == "__main__":
    qs = json.loads((ICI / "questions.json").read_text())["questions"]
    lignes, compte = [], {"oui": 0, "partiel": 0, "non": 0}
    for x in qs:
        verdict, preuve = V[x["id"]]()
        compte[verdict] += 1
        lignes.append({**x, "verdict": verdict, "preuve": preuve})
    sha = hashlib.sha256(BASE.read_bytes()).hexdigest()[:12]
    sortie = {"base_sha_fichier": sha, "ref_fichiers_a_plat": REF or "arbre de travail", "carto": CARTO.name,
              "compte": compte, "lignes": lignes}
    (ICI / f"resultats_{sha}.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1))  # D5
    for li in lignes:
        print(f"{li['id']} [{li['public']:22}] {li['verdict']:8} {li['preuve'][:150]}")
    print(compte, "base", sha)
