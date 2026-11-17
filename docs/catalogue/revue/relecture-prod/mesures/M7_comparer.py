"""M7 : fiches sur lesquelles comparer écrit « sans objet » pour un coût, par état réel du coût de la fiche ; fiches pour
lesquelles comparer n'a aucune ligne (aucun champ par défaut). Champs par défaut : src/v2/outils.py:68 et :73 (6f0c6b1a)."""
import sqlite3, collections
from pathlib import Path
B = Path.home() / "projets/.orientia-bases-ref/train1_0cf2d76283bc.sqlite"
con = sqlite3.connect(f"file:{B}?mode=ro", uri=True)
DEF = ("taux_acces", "places", "capacite_accueil", "repartition_admis_bac_general", "repartition_admis_bac_techno",
       "repartition_admis_bac_pro", "candidats_ont_postule")
COUT = ("cout.droits_inscription_eur", "cout.scolarite_annuel_eur", "cout.scolarite_total_eur")
champs = collections.defaultdict(dict)
for i, ch, st in con.execute("SELECT id, champ, statut FROM valeur"):
    champs[i][ch] = st
ids = [r[0] for r in con.execute("SELECT id FROM formation")]
etat = collections.Counter()
sans_aucun_cout = 0
for i in ids:
    c = champs.get(i, {})
    if all(k in c for k in COUT):
        continue
    if not any(k in c for k in COUT):
        sans_aucun_cout += 1
    if c.get("cout") == "non_disponible":
        etat["coût inconnu (cout non_disponible)"] += 1
    elif "cout.gratuit_pour_l_apprenti" in c or "cout.gratuit_en_apprentissage" in c:
        etat["gratuit pour l'apprenti"] += 1
    elif "cout.fourchette_min_eur" in c:
        etat["fourchette"] += 1
    elif c.get("cout") == "disponible":
        etat["coût publié sous une autre forme (texte, CVEC...)"] += 1
    else:
        etat["aucune ligne de coût"] += 1
print("fiches auxquelles manque au moins un des 3 champs de coût de comparer :", sum(etat.values()), "sur", len(ids))
print("dont aucun des 3 :", sans_aucun_cout)
for k, v in etat.most_common():
    print(" ", k, v)
vide = [i for i in ids if not any(k in champs.get(i, {}) for k in DEF + COUT)]
print("fiches sans aucun champ par défaut de comparer (comparaison vide) :", len(vide),
      collections.Counter(x.split(":")[0] for x in vide))

# Affinage : ce que porte réellement la fiche quand comparer écrirait « sans objet » sur un coût.
fin = collections.Counter()
for i in ids:
    c = champs.get(i, {})
    present = tuple(k.split(".")[1][:12] for k in COUT if k in c)
    if c.get("cout") == "non_disponible":
        fin["inconnu (cout non_disponible) : 'sans objet' faux, la fiche dit 'non disponible'"] += 1
    elif "cout.gratuit_pour_l_apprenti" in c or "cout.gratuit_en_apprentissage" in c:
        fin["apprentissage gratuit : 'sans objet' au lieu de 'gratuit pour l'apprenti'"] += 1
    elif "cout.fourchette_min_eur" in c:
        fin["fourchette publiée : 'sans objet' au lieu de la fourchette"] += 1
    elif present == ("droits_inscr",):
        fin["droits d'inscription seuls (public) : 'sans objet' sur la scolarité, juste"] += 1
    elif present:
        fin[f"scolarité partielle {present} : 'sans objet' sur le champ manquant"] += 1
    elif c.get("cout") == "disponible":
        fin["coût en texte seulement : 'sans objet' au lieu du texte"] += 1
    else:
        fin["aucune ligne de coût (univ)"] += 1
print("\naffinage :")
for k, v in fin.most_common():
    print(" ", v, k)
