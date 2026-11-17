"""M9 : fiches servies dont la sortie porte la définition courte fausse du taux d'accès ou de part_admis_debut_pp.
Lecture seule. La définition s'écrit sur toute ligne du champ montrée (valeur disponible ou non)."""
import sqlite3, sys
con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
q = lambda s, *a: con.execute(s, a).fetchall()
print("définitions en base :", q("SELECT champ, definition FROM champ WHERE champ IN ('taux_acces','part_admis_debut_pp')"))
for champ in ("taux_acces", "part_admis_debut_pp"):
    print(champ, "fiches avec une ligne (tout statut), par espace :",
          q("SELECT f.espace, count(DISTINCT v.id), sum(v.statut='disponible') FROM valeur v JOIN formation f ON f.id=v.id "
            "WHERE v.champ=? GROUP BY 1", champ))
    print(champ, "fiches avec au moins une valeur disponible :",
          q("SELECT count(DISTINCT id) FROM valeur WHERE champ=? AND statut='disponible'", champ))
# écart entre le taux affiché et « ont reçu une proposition » (propositions envoyées / candidats PP), psup 2025
r = q("SELECT count(*), sum(abs(t.valeur_num - 100.0*p.valeur_num/c.valeur_num) >= 5) FROM valeur t "
      "JOIN valeur p ON p.id=t.id AND p.champ='propositions_envoyees_bilan_final' AND p.session='2025' AND p.statut='disponible' "
      "JOIN valeur c ON c.id=t.id AND c.champ='voeux_phase_principale' AND c.session='2025' AND c.statut='disponible' AND c.valeur_num>0 "
      "WHERE t.champ='taux_acces' AND t.session='2025' AND t.statut='disponible'")
print("psup 2025 : fiches comparables, dont taux affiché à 5 points ou plus de propositions/candidats :", r)
# pages relevées : « ont pu recevoir » / « ont postulé » = taux d'accès ?
r = q("SELECT count(*), sum(abs(t.valeur_num - 100.0*a.valeur_num/b.valeur_num) < 1) FROM valeur t "
      "JOIN valeur a ON a.id=t.id AND a.champ='candidats_ont_pu_recevoir_une_proposition' AND a.session='2025' AND a.statut='disponible' "
      "JOIN valeur b ON b.id=t.id AND b.champ='candidats_ont_postule' AND b.session='2025' AND b.statut='disponible' AND b.valeur_num>0 "
      "WHERE t.champ='taux_acces' AND t.session='2025' AND t.statut='disponible'")
print("pages relevées : taux d'accès = ont pu recevoir / ont postulé à moins d'1 point :", r)
