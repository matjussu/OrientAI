"""Compare deux corpus de l'étape B2 (liste JSON indentée de 2), fiche par fiche, en flux (mémoire bornée).
Usage : python ecarts_corpus.py <b2_prod.json> <b2_train.json>
Les deux corpus sortent de la même chaîne, sur les mêmes bruts : même ordre. La comparaison est faite position par
position ; chaque fiche est nommée par sa source et son `cod_aff_form` (clé lue par l'étape C, base_etape_c.py:872).
Attendu pour le train « vérité » : B510 seul (scolarite_annuel_eur vidé). Arrêt si une lecture rend 0 fiche ou si les
deux corpus n'ont pas le même nombre de fiches (règle 9 : une preuve sur zéro élément ne prouve rien)."""
import difflib
import hashlib
import re
import sys

CHAMP = re.compile(r'^    "(source|cod_aff_form)": "?([^",]*)"?,?$')


def fiches(chemin):
    """(nom, texte) de chaque fiche, dans l'ordre ; une fiche commence par « {» et finit par « }» ou « },» en colonne 2."""
    bloc, nom = [], {}
    with open(chemin, encoding="utf-8") as f:
        for ligne in f:
            if ligne.startswith("  {"):
                bloc, nom = [ligne], {}
            elif bloc:
                bloc.append(ligne)
                m = CHAMP.match(ligne.rstrip("\n"))
                if m and m.group(1) not in nom:
                    nom[m.group(1)] = m.group(2)
                if ligne.rstrip(",\n") == "  }":
                    yield f"{nom.get('source', '?')}:{nom.get('cod_aff_form', '?')}", "".join(bloc)
                    bloc = []


a = [(n, hashlib.sha256(t.encode()).hexdigest()) for n, t in fiches(sys.argv[1])]
b = [(n, hashlib.sha256(t.encode()).hexdigest()) for n, t in fiches(sys.argv[2])]
if not a or not b or len(a) != len(b):
    sys.exit(f"ARRÊT : {len(a)} fiches prod, {len(b)} train (lecture en défaut ou corpus de tailles différentes)")
noms = sum(1 for (na, _), (nb, _) in zip(a, b) if na != nb)
diff = [i for i, ((_, ha), (_, hb)) in enumerate(zip(a, b)) if ha != hb]
print(f"fiches : {len(a)} de chaque côté ; noms différents à la même position : {noms} ; fiches différentes : {len(diff)}")
ta = dict((i, t) for i, (_, t) in enumerate(fiches(sys.argv[1])) if i in set(diff))
tb = dict((i, t) for i, (_, t) in enumerate(fiches(sys.argv[2])) if i in set(diff))
cles = {}
for i in diff:
    lignes = [l for l in difflib.unified_diff(ta[i].splitlines(), tb[i].splitlines(), lineterm="", n=0)
              if l[:1] in "+-" and not l.startswith(("+++", "---"))]
    for l in lignes:
        m = re.match(r'[+-]\s*"([^"]+)"', l)
        k = m.group(1) if m else l[:40]
        cles[k] = cles.get(k, 0) + 1
    print(f"\n== #{i} {a[i][0]}")
    for l in lignes:
        print("  ", l[:200])
print("\nclés changées (nombre de lignes) :", dict(sorted(cles.items(), key=lambda x: -x[1])))
