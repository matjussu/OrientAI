"""M2 : chiffres de page absents (« page publique non relevée ») alors que le doublon open data caché est en base.
Base servie en lecture seule. Compte des fiches SERVIES touchées, par paire (champ montré, doublon caché)."""
import sqlite3, sys
B = sys.argv[1]
con = sqlite3.connect(f"file:{B}?mode=ro", uri=True)
q = lambda s, *a: con.execute(s, a).fetchall()
print("règles :", q("SELECT champ, montre_au_modele FROM champ WHERE champ IN ('candidats_ont_postule','voeux_phase_principale',"
      "'candidats_classes','classes_phase_principale','candidats_ont_choisi_d_integrer','admis_bilan_final',"
      "'repartition_admis_bac_general','part_bac_general_neobacheliers_bilan_final','capacite_accueil','capacite_campagne_2025',"
      "'candidatures_campagne_precedente','candidats_pp_open_data','taux_acces')"))
PAIRES = [("psup", "candidats_ont_postule", "2025", "voeux_phase_principale", "2025"),
          ("psup", "candidats_classes", "2025", "classes_phase_principale", "2025"),
          ("psup", "candidats_ont_choisi_d_integrer", "2025", "admis_bilan_final", "2025"),
          ("psup", "repartition_admis_bac_general", "2025", "part_bac_general_neobacheliers_bilan_final", "2025"),
          ("mm", "capacite_accueil", None, "capacite_campagne_2025", None),
          ("mm", "candidatures_campagne_precedente", None, "candidats_pp_open_data", None)]
union = set()
for esp, montre, sm, cache, sc in PAIRES:
    sql = (f"SELECT a.id FROM valeur a JOIN formation f ON f.id = a.id AND f.espace = ? "
           f"JOIN valeur b ON b.id = a.id AND b.champ = ? AND b.statut = 'disponible' {'AND b.session = ?' if sc else ''} "
           f"WHERE a.champ = ? AND a.statut = 'non_disponible' AND a.raison = 'page publique non relevée' {'AND a.session = ?' if sm else ''}")
    args = [esp, cache] + ([sc] if sc else []) + [montre] + ([sm] if sm else [])
    ids = {r[0] for r in q(sql, *args)}
    union |= ids
    raisons = q(f"SELECT raison, count(*) FROM valeur a JOIN formation f ON f.id=a.id AND f.espace=? WHERE a.champ=? "
                f"AND a.statut='non_disponible' {'AND a.session = ?' if sm else ''} GROUP BY 1 ORDER BY 2 DESC LIMIT 4",
                *([esp, montre] + ([sm] if sm else [])))
    print(f"{esp} {montre} absent, {cache} en base : {len(ids)} fiches ; raisons de l'absence : {raisons}")
print("union des fiches touchées :", len(union))
print("par type (psup) :", q("SELECT type, count(*) FROM formation WHERE id IN (%s) GROUP BY 1 ORDER BY 2 DESC" %
                              ",".join("?" * len(union)), *sorted(union))[:12])
# concordance quand les deux existent
for esp, montre, sm, cache, sc in PAIRES[:3] + PAIRES[4:5]:
    r = q(f"SELECT count(*), sum(a.valeur_num = b.valeur_num) FROM valeur a JOIN formation f ON f.id=a.id AND f.espace=? "
          f"JOIN valeur b ON b.id=a.id AND b.champ=? AND b.statut='disponible' {'AND b.session=?' if sc else ''} "
          f"WHERE a.champ=? AND a.statut='disponible' {'AND a.session=?' if sm else ''}",
          *([esp, cache] + ([sc] if sc else []) + [montre] + ([sm] if sm else [])))
    print(f"concordance quand les deux sont en base, {montre} = {cache} : {r[0][1]} égaux sur {r[0][0]}")
print("sessions de capacite_accueil / capacite_campagne_2025 :", q("SELECT champ, session, count(*) FROM valeur WHERE champ IN ('capacite_accueil','capacite_campagne_2025') GROUP BY 1,2"))
print("fiche publique relevée (disponible) par espace :", q("SELECT f.espace, v.statut, count(*) FROM valeur v JOIN formation f ON f.id=v.id WHERE v.champ='fiche_publique_annee_en_cours' GROUP BY 1,2"))
print("formations servies par espace :", q("SELECT espace, count(*) FROM formation GROUP BY 1"))
