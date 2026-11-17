"""M5 : coûts mal étiquetés. Base servie en lecture seule. Compte des FICHES servies."""
import re, sqlite3, sys
from collections import Counter
B = sys.argv[1]
con = sqlite3.connect(f"file:{B}?mode=ro", uri=True)
v = {}
for i, ch, n, t in con.execute("SELECT id, champ, valeur_num, valeur_texte FROM valeur WHERE champ LIKE 'cout.%' AND statut='disponible'"):
    v.setdefault(i, {})[ch] = n if n is not None else t
typ = dict(con.execute("SELECT id, type FROM formation"))
intit = dict(con.execute("SELECT id, intitule FROM formation"))
MOIS = re.compile(r"par mois|mensuel", re.I)
PREM = re.compile(r"1re ann|1ère ann|premi[eè]re ann|en 1re|1ère année|la premi", re.I)
COND = re.compile(r"pris en charge|prise en charge|financ|éligib|eligib|reconversion|promotion professionnelle|liste principale|hors |sauf|selon (le|la|les) (statut|situation|revenu)|non boursier|boursier|quotient|revenus", re.I)
PAR_AN = re.compile(r"par an|/an|annuel|par année", re.I)
tot = {i: d for i, d in v.items() if "cout.scolarite_total_eur" in d}
print("fiches avec 'Frais de scolarité du cycle' (scolarite_total_eur) :", len(tot))
avec_an = [i for i, d in tot.items() if "cout.scolarite_annuel_eur" in d]
sans_an = [i for i, d in tot.items() if "cout.scolarite_annuel_eur" not in d]
print("  dont avec montant annuel à côté :", len(avec_an), "; sans montant annuel :", len(sans_an))
cat = Counter(); ex = {}
for i in sans_an:
    t = v[i].get("cout.texte_source", "")
    prec = t.split("(", 1)[1] if "(" in t else ""
    DEUX = re.search(r"2e|2ème|deuxi|seconde|1e ann.*2|et \\d", prec, re.I)
    if MOIS.search(prec): c = "par mois (faux formel)"
    elif PREM.search(prec) and not re.search(r"2e|2ème|deuxi|seconde", prec, re.I): c = "1re année seule (faux formel)"
    elif re.search(r"2e|2ème|deuxi|seconde", prec, re.I): c = "décomposition par année (total cohérent)"
    elif PAR_AN.search(prec): c = "précision avec un par an (fourchette annuelle selon revenus ou autre)"
    elif COND.search(prec): c = "condition de prise en charge ou de statut"
    elif not prec: c = "texte nu N euros en AAAA (période non dite)"
    else: c = "autre précision"
    cat[c] += 1; ex.setdefault(c, []).append((i, typ[i], t[:110]))
for c, n in cat.most_common():
    print(f"    {n:5d}  {c}")
    for e in ex[c][:3]: print("           ", e)
print("  sans annuel, par type :", Counter(typ[i] for i in sans_an).most_common())
print("  texte nu par type :", Counter(typ[i] for i, *_ in ex.get("texte nu N euros en AAAA (période non dite)", [])).most_common())
# condition sur tout montant affiché (total, annuel, fourchette)
cond_all = [i for i, d in v.items() if any(k in d for k in ("cout.scolarite_total_eur", "cout.scolarite_annuel_eur", "cout.fourchette_min_eur"))
            and COND.search((d.get("cout.texte_source", "").split("(", 1) + [""])[1])]
print("fiches dont un montant chiffré est affiché alors que la précision de la source porte une condition :", len(cond_all),
      Counter(typ[i] for i in cond_all).most_common(8))
# fourchettes dont la précision dit par an
fo = [i for i, d in v.items() if "cout.fourchette_min_eur" in d]
fo_an = [i for i in fo if PAR_AN.search(v[i].get("cout.texte_source", ""))]
fo_an_sans = [i for i in fo_an if "cout.scolarite_annuel_eur" not in v[i]]
print("fourchettes :", len(fo), "; dont précision 'par an' :", len(fo_an), "; et sans montant annuel lu :", len(fo_an_sans))
# cohérence total / annuel (G6-17)
inc = [(i, v[i]["cout.scolarite_annuel_eur"], v[i]["cout.scolarite_total_eur"]) for i in avec_an
       if all(abs(v[i]["cout.scolarite_total_eur"] - k * v[i]["cout.scolarite_annuel_eur"]) > 1 for k in range(1, 7))]
print("total et annuel côte à côte sans multiple entier (1 à 6 ans) :", len(inc), inc[:4])
# doubles
dbl = [i for i in typ if typ[i] == "licence" and re.search("double", intit[i], re.I)]
d178 = [i for i in dbl if v.get(i, {}).get("cout.droits_inscription_eur") == 178]
print("licences à intitulé « double » :", len(dbl), "; dont droits 178 affichés :", len(d178), d178[:5])
dd = [r[0] for r in con.execute("SELECT id FROM valeur WHERE champ='cout' AND raison LIKE 'double licence%'")]
print("fiches « double licence : deux inscriptions » (non disponible) :", len(dd))
cursus = [i for i, d in v.items() if re.search(r"double (licence|cursus|diplôme)", d.get("cout.texte_source", ""), re.I)]
print("textes source qui distinguent un montant de double cursus :", len(cursus), [(i, v[i]['cout.texte_source'][:140]) for i in cursus[:4]])
# condition de prise en charge (le montant ne s'applique pas à l'élève admis en voie initiale), distincte de « selon les revenus »
PEC = re.compile(r"pris en charge|prise en charge|financement|financé|éligib|eligib|reconversion|promotion professionnelle|liste principale|formation continue|conseil régional|région", re.I)
pec = [i for i, d in v.items() if any(k in d for k in ("cout.scolarite_total_eur", "cout.scolarite_annuel_eur", "cout.fourchette_min_eur"))
       and PEC.search((d.get("cout.texte_source", "").split("(", 1) + [""])[1])]
print("montant affiché avec une condition de prise en charge ou de public (région, reconversion, liste principale) :", len(pec),
      Counter(typ[i] for i in pec).most_common())
for i in pec[:6]: print("   ", i, v[i].get("cout.texte_source", "")[:150])
REV = re.compile(r"revenu|quotient|boursier", re.I)
rev = [i for i in cond_all if REV.search(v[i].get("cout.texte_source", "")) and i not in pec]
print("montant affiché avec une variation selon les revenus (hors prise en charge) :", len(rev))
