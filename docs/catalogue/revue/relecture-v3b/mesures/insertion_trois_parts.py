"""Point 2 de la relecture d'affichage V3b (S-13) : un taux d'emploi seul, ou trois parts qui font 100 ?

Lecture seule. Mesure, sur la base du train (79210ffe1ff4) et sur le brut InserJeunes :
1. le bloc national (InserSup, ligne « National » de la mention) : fiches qui le portent, complétude des trois valeurs ;
2. la ligne InserSup de l'établissement (vue insertion_lue) : lignes avec un taux d'emploi salarié à 12 mois, avec les deux
   effectifs, part où les poursuivants sont plus nombreux que les sortis (là où le taux seul trompe le plus), par type ;
   écart entre taux x sortis et l'entier le plus proche (la base n'a pas le nombre en emploi de l'établissement) ;
3. InserJeunes : ce que le brut publie (le fichier a trois colonnes de parts, part_en_poursuite_d_etudes,
   part_en_emploi_6_mois_apres_la_sortie, part_des_autres_situations) et si elles font 100.

    python3 -I insertion_trois_parts.py <base.sqlite> <inserjeunes_lycee_pro_bts.csv> <sortie.json>
"""
import csv, hashlib, json, sqlite3, sys
from collections import Counter
from pathlib import Path

base, ij, sortie = sys.argv[1:4]
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
out = {"base_sha256_12": hashlib.sha256(Path(base).read_bytes()).hexdigest()[:12],
       "inserjeunes_sha256_12": hashlib.sha256(Path(ij).read_bytes()).hexdigest()[:12]}
typ = dict(con.execute("SELECT id, type FROM formation"))

# 1. national
nat = {}
for i, ch, v, st in con.execute("SELECT id, champ, valeur_num, statut FROM valeur_lue WHERE champ LIKE 'insertion_nationale_%'"):
    nat.setdefault(i, {})[ch] = v if st == "disponible" else None
trois = ("insertion_nationale_emploi_salarie_fr", "insertion_nationale_sortants", "insertion_nationale_poursuivants")
complet = [i for i, d in nat.items() if all(d.get(k) is not None for k in trois)]
avec_taux = [i for i, d in nat.items() if d.get(trois[0]) is not None]
ecarts = [abs(nat[i][trois[0]] * nat[i][trois[1]] / 100 - round(nat[i][trois[0]] * nat[i][trois[1]] / 100)) for i in complet]
out["national"] = {"fiches_avec_taux": len(avec_taux), "fiches_trois_valeurs": len(complet),
                   "par_type": Counter(typ.get(i) for i in avec_taux).most_common(),
                   "poursuite_majoritaire": sum(1 for i in complet if nat[i][trois[2]] > nat[i][trois[1]]),
                   "ecart_max_au_nombre_entier": round(max(ecarts), 4) if ecarts else None}

# 2. ligne de l'établissement (InserSup)
lignes = list(con.execute("SELECT id, effectif_sortants, effectif_poursuivants, taux_emploi_salarie_fr_12m "
                          "FROM insertion_lue WHERE dispositif = 'InserSup'"))
taux = [x for x in lignes if x[3] is not None]
deux = [x for x in taux if x[1] is not None and x[2] is not None]
maj = [x for x in deux if x[2] > x[1]]
ec = [abs(x[3] * x[1] / 100 - round(x[3] * x[1] / 100)) for x in deux]
out["etablissement_insersup"] = {
    "lignes": len(lignes), "lignes_avec_taux_12m": len(taux), "fiches_avec_taux_12m": len({x[0] for x in taux}),
    "lignes_avec_les_deux_effectifs": len(deux), "poursuite_majoritaire_lignes": len(maj),
    "poursuite_majoritaire_fiches": len({x[0] for x in maj}),
    "par_type_fiches_avec_taux": Counter(typ.get(i) for i in {x[0] for x in taux}).most_common(),
    "par_type_poursuite_majoritaire": Counter(typ.get(i) for i in {x[0] for x in maj}).most_common(),
    "ecart_au_nombre_entier": {"max": round(max(ec), 4) if ec else None, "sup_0_05": sum(1 for e in ec if e > 0.05)},
}

# 3. InserJeunes, brut
rows = list(csv.DictReader(open(ij, encoding="utf-8-sig"), delimiter=";"))


def f(x):
    x = (x or "").strip().replace(",", ".")
    try:
        return float(x)
    except ValueError:
        return None


parts = [(f(r["part_en_poursuite_d_etudes"]), f(r["part_en_emploi_6_mois_apres_la_sortie"]), f(r["part_des_autres_situations"]))
         for r in rows]
pleines = [p for p in parts if None not in p]
out["inserjeunes_brut"] = {"lignes": len(rows), "lignes_trois_parts": len(pleines),
                           "somme_hors_99_101": sum(1 for p in pleines if not 99 <= sum(p) <= 101),
                           "lignes_taux_emploi_6m": sum(1 for r in rows if f(r["taux_emploi_6_mois"]) is not None)}


# 4. Trois fiches réelles (premier id, dans l'ordre, de chaque type où la poursuite est majoritaire ; master : premier id
# tout court) : la ligne telle que le moteur l'écrit aujourd'hui (_chiffres_insertion, morceaux d'emploi et d'effectifs)
# et les trois parts qui la remplaceraient (plus grand reste, entiers qui font 100).
def trois_parts(emploi, poursuite, total):
    brut = [100 * emploi / total, 100 * poursuite / total, 100 * (total - emploi - poursuite) / total]
    ent = [int(x) for x in brut]
    for k in sorted(range(3), key=lambda k: -(brut[k] - ent[k]))[:100 - sum(ent)]:
        ent[k] += 1
    return ent


exemples = {}
for t, cond in (("licence", True), ("master", False), ("but", True)):
    for i, s_, p_, tx in sorted(deux):
        if typ.get(i) == t and (p_ > s_ or not cond):
            emploi = round(tx * s_ / 100)
            a, b, c = trois_parts(emploi, p_, s_ + p_)
            nom = con.execute("SELECT intitule, etablissement FROM formation WHERE id = ?", (i,)).fetchone()
            exemples[t] = {"id": i, "fiche": f"{nom[0]} | {nom[1]}",
                           "aujourd_hui": f"Emploi salarié en France à 12 mois {str(tx).replace('.', ',')} % ; {s_} diplômés sortis "
                                          f"des études, sur lesquels porte le taux d'emploi ; {p_} autres diplômés ont poursuivi "
                                          "leurs études et ne comptent pas dans ce taux",
                           "trois_parts": f"Que deviennent les {s_ + p_} diplômés suivis, 12 mois après : {a} % en emploi "
                                          f"salarié en France, {b} % poursuivent leurs études, {c} % dans une autre situation"}
            break
out["exemples"] = exemples
json.dump(out, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
