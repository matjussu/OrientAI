"""M13 : fiches dites « nouvelle au catalogue 2026 » dont l'ancienneté se voit dans la base (lecture seule)."""
import json, sqlite3, sys
con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
ids = json.load(open(sys.argv[2]))
q = lambda s, *a: con.execute(s, a).fetchall()
num = lambda i: int(i.split(":")[1])
neuves_raison = {r[0] for r in q("SELECT DISTINCT id FROM valeur WHERE raison LIKE '%nouvelle au catalogue 2026%'")}
print("raisons « nouvelle » :", q("SELECT raison, count(*), count(DISTINCT id) FROM valeur WHERE raison LIKE '%nouvelle au catalogue 2026%' GROUP BY 1"))
pref = {"psup": "psup:", "app": "psup_app:"}
neuves_sc = {pref[e] + g for e, v in ids["ids_neuves"].items() for g in v}
nonpub = {pref[e] + g for e, v in ids["ids_sans_chiffres_publies"].items() for g in v}
en_base = {r[0] for r in q("SELECT id FROM formation")}
print("neuves du catalogue (session_catalogue) en base :", len(neuves_sc & en_base), "; dont sans chiffres publiés :", len(nonpub & en_base))
print("fiches portant une raison « nouvelle » :", len(neuves_raison), "; hors liste des neuves :", len(neuves_raison - neuves_sc))
vieilles = {r[0] for r in q("SELECT DISTINCT id FROM valeur WHERE session IN ('2023','2024') AND statut='disponible' "
                            "AND source_id IS NOT NULL")} & neuves_raison
print("dites nouvelles ET valeur 2023 ou 2024 disponible en base :", len(vieilles),
      q("SELECT type, count(*) FROM formation WHERE id IN (%s) GROUP BY 1 ORDER BY 2 DESC" % ",".join("?" * len(vieilles)), *sorted(vieilles)))
for s in ("2023", "2024", "2025"):
    m = q("SELECT max(CAST(substr(v.id, instr(v.id, ':') + 1) AS INTEGER)) FROM valeur v JOIN formation f ON f.id=v.id "
          "WHERE f.espace IN ('psup','psup_app') AND v.session=? AND v.statut='disponible' AND v.champ IN ('places','taux_acces','voeux_phase_principale')", s)[0][0]
    sous = [i for i in neuves_raison if num(i) <= m]
    print(f"plus grand code avec un chiffre {s} en base : {m} ; dites nouvelles à code <= : {len(sous)} "
          f"(psup {sum(i.startswith('psup:') for i in sous)}, app {sum(i.startswith('psup_app:') for i in sous)})")
m24 = q("SELECT max(CAST(substr(v.id, instr(v.id, ':') + 1) AS INTEGER)) FROM valeur v JOIN formation f ON f.id=v.id "
        "WHERE f.espace IN ('psup','psup_app') AND v.session='2024' AND v.statut='disponible' AND v.champ IN ('places','taux_acces','voeux_phase_principale')")[0][0]
sous = sorted(i for i in neuves_raison if num(i) <= m24)
print("par type (code <= max 2024) :", q("SELECT type, count(*) FROM formation WHERE id IN (%s) GROUP BY 1 ORDER BY 2 DESC" % ",".join("?" * len(sous)), *sous))
print("exemples :", sous[:8])
# G6-13 : alternance « oui (session 2025, S1) » sur une fiche dite nouvelle
r = q("SELECT count(DISTINCT v.id) FROM valeur v WHERE v.champ='alternance' AND v.session='2025' AND v.statut='disponible' "
      "AND v.valeur_texte='oui' AND v.id IN (SELECT id FROM valeur WHERE raison LIKE '%nouvelle au catalogue 2026%')")
print("dites nouvelles avec « Existe en alternance : oui » daté session 2025 :", r)
