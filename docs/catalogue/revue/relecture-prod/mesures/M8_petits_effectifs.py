"""M8 : pourcentages affichés sur zéro ou une poignée d'admis. Session 2025, valeurs disponibles. Lecture seule."""
import sqlite3, sys
from collections import Counter
con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
val = {}
for i, ch, n in con.execute("SELECT id, champ, valeur_num FROM valeur WHERE session='2025' AND statut='disponible' AND valeur_num IS NOT NULL"):
    val.setdefault(i, {})[ch] = float(n)
typ = dict(con.execute("SELECT id, type FROM formation"))
montre = {r[0] for r in con.execute("SELECT champ FROM champ WHERE montre_au_modele='1' OR montre_au_modele LIKE '%psup=1%'")}
PARTS = [c for c in ("part_boursiers", "part_femmes", "part_meme_academie", "part_mention_ab", "part_mention_b",
                     "part_mention_sans_mention", "part_mention_tb", "part_mention_tbf", "part_neobacheliers", "part_admis_debut_pp")]
MENTIONS = ["part_mention_ab", "part_mention_b", "part_mention_sans_mention", "part_mention_tb", "part_mention_tbf"]
TERM = ["part_acces_general", "part_acces_pro", "part_acces_techno"]
print("parts montrées au modèle :", [c for c in PARTS if c in montre])
psup = [i for i in val if i.startswith("psup:")]
avec_parts = [i for i in psup if any(c in val[i] for c in PARTS)]
avec_admis = [i for i in avec_parts if "admis_bilan_final" in val[i]]
print("fiches psup avec au moins une part 2025 affichée :", len(avec_parts), "; dont admis 2025 connus en base :", len(avec_admis))
for seuil in (0, 5, 10):
    s = [i for i in avec_admis if val[i]["admis_bilan_final"] <= seuil] if seuil == 0 else [i for i in avec_admis if 0 < val[i]["admis_bilan_final"] < seuil + (1 if seuil == 5 else 0)]
    lab = "admis = 0" if seuil == 0 else ("1 à 5 admis" if seuil == 5 else "1 à 9 admis")
    print(f"  {lab} : {len(s)}", Counter(typ[i] for i in s).most_common(6))
neo0 = [i for i in avec_parts if val[i].get("part_neobacheliers") == 0 and any(c in val[i] for c in MENTIONS)]
neo0_tous0 = [i for i in neo0 if all(val[i].get(c, 0) == 0 for c in MENTIONS)]
print("part de néo-bacheliers = 0 avec des parts de mention affichées :", len(neo0), "; mentions toutes à 0 :", len(neo0_tous0),
      Counter(typ[i] for i in neo0).most_common(8))
somme_ment_0 = [i for i in avec_parts if all(c in val[i] for c in MENTIONS) and sum(val[i][c] for c in MENTIONS) == 0]
print("cinq parts de mention présentes et de somme 0 :", len(somme_ment_0))
t0 = [i for i in val if all(c in val[i] for c in TERM) and sum(val[i][c] for c in TERM) == 0]
print("trois parts de terminale présentes et de somme 0 :", len(t0), Counter(typ[i] for i in t0).most_common(6))
ta0 = [i for i in val if val[i].get("taux_acces") == 0]
print("taux d'accès 2025 = 0 :", len(ta0), [(i, val[i].get("places"), val[i].get("candidats_ont_postule")) for i in ta0][:10])
app = [i for i in val if i.startswith("psup_app:") and val[i].get("places", 0) > 0 and val[i].get("propositions_envoyees_bilan_final") == 0]
app_n = [i for i in val if i.startswith("psup_app:") and "places" in val[i]]
print("apprentissage : places > 0 et 0 proposition :", len(app), "sur", len(app_n), "fiches psup_app avec places 2025")
