"""Ordre 2026-10-13-1117, étape 1 : présence en base des données attendues par le juge. Lecture seule.
usage : python -I presence_base.py <base.sqlite>"""
import hashlib
import sqlite3
import sys

b = sys.argv[1]
print("base", hashlib.sha256(open(b, "rb").read()).hexdigest()[:12])
c = sqlite3.connect(f"file:{b}?mode=ro", uri=True)
J = "FROM formation f JOIN lieu l ON l.id = f.id AND l.rang = (SELECT min(rang) FROM lieu WHERE id = f.id)"
Q = {
    "INSA Toulouse (fiches)": f"SELECT f.id {J} WHERE (f.etablissement LIKE '%INSA%' OR f.etablissement LIKE '%sciences appliqu%') AND l.commune LIKE 'Toulouse%'",
    "INSA partout (fiches)": "SELECT id FROM formation WHERE etablissement LIKE '%INSA%' OR etablissement LIKE '%sciences appliqu%'",
    "psup:44425 (rendu pour « Institut national des sciences appliquées »)": "SELECT id || ' ' || etablissement FROM formation WHERE id = 'psup:44425'",
    "portail Maths/Info Lyon 1": "SELECT id || ' ' || intitule FROM formation WHERE id = 'psup:8343'",
    "masters IA, départements 44 49 85 35 56": f"SELECT f.id {J} WHERE f.espace = 'mm' AND (f.intitule LIKE '%intelligence%' OR f.specialite LIKE '%intelligence%') AND l.code_departement IN ('44','49','85','35','56')",
    "MIASHS Lille": "SELECT id FROM formation WHERE id IN ('psup:7044','psup:7089')",
    "Leconte de Lisle": "SELECT id FROM formation WHERE etablissement LIKE '%Leconte%'",
    "STAPS accès kiné Toulouse III": "SELECT id || ' ' || intitule FROM formation WHERE id = 'psup:48327'",
    "coût ISRP Paris psup:26071": "SELECT champ || '=' || coalesce(valeur_num, valeur_texte) FROM valeur WHERE id = 'psup:26071' AND champ LIKE 'cout.%' AND (valeur_num IS NOT NULL OR valeur_texte IS NOT NULL)",
    "LAS à Nancy et Vandoeuvre": f"SELECT f.id {J} WHERE f.type = 'las' AND (l.commune LIKE 'Nancy%' OR l.commune LIKE 'Vand%')",
    "PASS Clermont-Ferrand": f"SELECT f.id {J} WHERE f.type = 'pass' AND l.commune = 'Clermont-Ferrand'",
    "maïeutique ou sage-femme (toute la France)": "SELECT id FROM formation WHERE intitule LIKE '%maïeutique%' OR intitule LIKE '%maieutique%' OR intitule LIKE '%sage-femme%' OR intitule LIKE '%sages-femmes%'",
    "masseur-kinésithérapeute (toute la France)": "SELECT id FROM formation WHERE intitule LIKE '%asseur%kin%' OR filiere LIKE '%kin%'",
    "coût IFE Bordeaux psup:36255": "SELECT champ || '=' || coalesce(valeur_num, valeur_texte) FROM valeur WHERE id = 'psup:36255' AND champ LIKE 'cout.%' AND (valeur_num IS NOT NULL OR valeur_texte IS NOT NULL)",
}
for k, q in Q.items():
    r = [x[0] for x in c.execute(q)]
    print(f"{k} : {len(r)} {r[:4]}")
