"""B857 : dénominateurs des taux InserJeunes des BTS, sur le CSV brut des lycées (lecture seule, aucun appel).
Lancer depuis la racine du dépôt : python docs/verite/m1-phrases/mesure_inserjeunes_denominateur.py
Si part_en_poursuite = taux_poursuite, la poursuite est rapportée à tous ; si part_en_emploi_6m = taux_emploi_6m x
(1 - poursuite), le taux d'emploi est rapporté aux seuls sortants. Le fichier des CFA n'est pas lu ici."""
import csv


def f(x):
    try:
        return float(x.replace(",", "."))
    except (AttributeError, ValueError):
        return None


n = ok_p = ok_e = 0
ecarts = []
with open("data/raw/inserjeunes_lycee_pro_bts.csv", encoding="utf-8-sig") as fh:
    for r in csv.DictReader(fh, delimiter=";"):
        if "BTS" not in (r["type_diplome"] or ""):
            continue
        tp, te6 = f(r["taux_poursuite_etudes"]), f(r["taux_emploi_6_mois"])
        pp, pe6 = f(r["part_en_poursuite_d_etudes"]), f(r["part_en_emploi_6_mois_apres_la_sortie"])
        if None in (tp, te6, pp, pe6):
            continue
        n += 1
        ok_p += abs(tp - pp) <= 1
        ok_e += abs(pe6 - te6 * (100 - tp) / 100) <= 1.5
        if len(ecarts) < 3:
            ecarts.append((r["libelle_formation"][:40], tp, pp, te6, pe6, round(te6 * (100 - tp) / 100, 1)))
print("lignes BTS avec les 4 valeurs :", n)
print("taux_poursuite = part_en_poursuite (à 1 point) :", ok_p)
print("part_en_emploi_6m = taux_emploi_6m x (1 - taux_poursuite) (à 1,5 point) :", ok_e)
for e in ecarts:
    print(" ", e)
