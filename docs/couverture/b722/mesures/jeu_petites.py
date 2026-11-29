"""Jeu complémentaire B722 : fiche attendue PETITE (point 4 de l'order-unblock de Jarvis, 29/11). Critère écrit et
commité AVANT tout calcul de rang (29/11, ce fichier) ; les rangs viennent de petites.py, après.

Critère :
- petite = places 2025 disponibles strictement sous la médiane de son type (médianes relevées le 29/11 sur la base
  servie 6c6761484548 : bts 20, licence 60, but 55, cpge 45, dn_made 15, autre 15) ;
- 12 cas, par type : bts 4, licence 2, but 2, cpge 2, dn_made 1, autre 1 (les types les plus nombreux de la base) ;
- tirage : les ids du type qui passent le critère, mélangés par random.Random(722), pris dans cet ordre ;
- appel : ce que le modèle ferait pour « je cherche <spécialité> en <région> » : types du type, intitule_contient = le
  dernier segment de l'intitulé après « - » (la spécialité, comme l'élève la nomme), regions = la région du premier
  lieu, limite 20 ;
- un tirage est gardé seulement si l'appel coupe la liste (plus de 20 résultats) : sinon l'ordre ne change pas ce que
  le modèle voit. Le nombre de tirages écartés pour cette raison est rendu ; ce compte ne dépend d'aucun ordre ;
- attendue = la fiche tirée elle-même. Mesure : son rang dans l'ordre complet et sa présence dans les 20 montrées, sous
  l'ordre d'avant (levier ordre_par_id) et sous R1.

Passe 2 (correction d'instrument, écrite et commitée avant de la jouer, 29/11) : en passe 1 (5_petites.txt), le
dernier segment des 4 BTS tirés (fiches en apprentissage) était « en apprentissage », pas la spécialité : l'appel
cherchait « en apprentissage » dans la région (764 à 1 296 résultats), ce qu'aucun élève ne dit. Le défaut se lit dans
le texte de l'appel, sans rang. En passe 2, le segment « en apprentissage » est sauté et la spécialité est le dernier
segment qui reste ; le reste du critère ne change pas. Les deux passes sont rendues.
"""
import random
import sqlite3

QUOTAS = {"bts": 4, "licence": 2, "but": 2, "cpge": 2, "dn_made": 1, "autre": 1}
MEDIANES = {"bts": 20, "licence": 60, "but": 55, "cpge": 45, "dn_made": 15, "autre": 15}


def candidats(base: str, passe: int = 2):
    """Par type, les ids petits dans l'ordre du tirage, avec l'appel de chacun. Aucun rang n'est calculé ici."""
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    out = {}
    for t in QUOTAS:
        ids = [i for (i,) in con.execute(
            "SELECT f.id FROM formation f JOIN valeur_lue v ON v.id = f.id WHERE f.espace IN ('psup', 'psup_app') "
            "AND f.type = ? AND v.champ = 'places' AND v.session = '2025' AND v.statut = 'disponible' "
            "AND v.valeur_num < ? ORDER BY f.id", (t, MEDIANES[t]))]
        random.Random(722).shuffle(ids)
        liste = []
        for i in ids:
            intitule, = con.execute("SELECT intitule FROM formation WHERE id = ?", (i,)).fetchone()
            region = con.execute("SELECT region FROM lieu WHERE id = ? ORDER BY rang", (i,)).fetchone()
            segments = [x.strip() for x in intitule.split(" - ")]
            if passe >= 2:
                segments = [x for x in segments if x.lower() != "en apprentissage"]
            spec = segments[-1]
            if not region or not region[0] or len(spec) < 3:
                continue
            liste.append({"id": i, "intitule": intitule,
                          "args": {"types": [t], "intitule_contient": spec, "regions": [region[0]], "limite": 20}})
        out[t] = liste
    return out
