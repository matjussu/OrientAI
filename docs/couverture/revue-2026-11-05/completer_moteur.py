"""Complète docs/couverture/BACKLOG.md (moteur) après le marquage : titre, en-tête de revue avec des comptes CALCULÉS,
report des entrées B380 à B404 nées sur une branche non fusionnée (extraites du fichier de la branche, jamais retapées),
et entrées nouvelles du croisement avec le banc Large 4.
Usage : python completer_moteur.py <inventaire.json> <BACKLOG de la branche docs/analyse-large4> <BACKLOG à compléter>
"""
import json
import re
import sys
from collections import Counter

inv = json.load(open(sys.argv[1]))
branche = open(sys.argv[2]).read().split("\n")
chemin = sys.argv[3]
texte = open(chemin).read()
LIB = {"ouverte": "ouverte", "faite": "faite", "perimee": "périmée", "doublon": "doublon", "decision": "décision attendue",
       "non_reverifiee": "non revérifiée"}
ORDRE = ("ouverte", "faite", "perimee", "doublon", "decision", "non_reverifiee")

# 1. Entrées de la branche, extraites par leur numéro, marquées par leur statut.
st_br = {r["id"]: r["statut"] for r in inv["branche"]}
reportees = []
for l in branche:
    m = re.match(r"\| (B3[89]\d|B40[0-4]) \|", l)
    if m:
        assert m.group(1) in st_br, m.group(1)
        cel = re.split(r"(?<!\\)\|", l)
        cel[2] = f" **[{LIB[st_br[m.group(1)]]}, 05/11]** " + cel[2].lstrip()
        reportees.append("|".join(cel))
assert len(reportees) == len(st_br) == 25, (len(reportees), len(st_br))

# 2. Entrées nouvelles : le croisement avec la lecture du banc Large 4 (analyse du 05/11, branche docs/analyse-large4,
#    dossier docs/un_coup/large4/analyse/). Chaque mesure cite son fichier ; « supposé » quand elle ne l'établit pas.
A = "`docs/un_coup/large4/analyse/`"
NOUVELLES = [
    ("B405", "Le coût de l'année manque à la réponse alors que la fiche lue le porte",
     f"Famille « coût et aides » du manque de fond (mots clés, `familles.py` de la revue) : 25 réponses de GLM sur 125, dont 9 vues par les deux juges, contre 8 chez Large 4 : le seul manque où GLM est nettement derrière. Sur les 23 qui parlent d'argent au sens strict (relevé sans « payé » ni « rémunéré »), 3 seulement viennent d'un tour sans fiche lue : la donnée est là (`lire_fiche` rend `cout.droits_inscription_eur` et `cout.cvec_eur` séparés), GLM ne la dit pas. Le prompt v10 interdit l'addition (ligne 22) : 178 € sans la CVEC (REP-02.0, grave), aucun total sur 5 ans (V-INF-05.1). Tours : REP-02.0, V-INF-05.1, V-SAN-03.0, V-SAN-08.1, V-SAN-13.0, V-SAN-19.1, V-SAN-20.0. Analyse : {A}, `paires_scores.json`, `themes/defauts_themes.jsonl`.",
     "Mécanisme, pas consigne : le total de l'année calculé par le code (droits, CVEC, exonération des boursiers), rendu comme une seule valeur sourcée (voisin de B96), et le coût sur la carte côté site (backlog du site, « Cartes de la conversation : coût »). Banc sur go pour l'effet."),
    ("B406", "La liste de recherche ne dit ni la sélectivité, ni le statut, ni le coût",
     "E11.0 : GLM écrit « c'est sélectif » pour le portail Droit de Toulouse, classé formation non sélective (`psup:17908`). Il n'a lu aucune fiche : la ligne de `chercher_formations` ne porte que places et taux d'accès (37 %), texte de l'outil relu dans la trace du tour. 18 des 76 tours de GLM qui ouvrent une liste ne lisent aucune fiche (Large 4 : 34 sur 94).",
     "Chaque ligne de liste porte « sélective / non sélective » et « public / privé », champs déjà en base. Petit lot de code, falsifiable hors ligne."),
    ("B407", "La part des admis du bac de l'élève n'est pas mise en avant",
     "Profil des admis absent : 8 réponses de GLM, 9 de Large 4 (même relevé) : défaut partagé, pas de modèle. Grave sur V-INF-20.1 (bac pro : le BUT d'Illkirch prend 1 % de bacs pro, non dit). Aussi N-05.0, V-SAN-19.1, E12.0, V-MAT-05.0. La donnée est en base (`repartition_admis_bac_pro`, `_techno`, `_general`, `src/v2/outils.py`, COMPARER_DEFAUT).",
     "Quand le profil porte le bac, la ligne de liste et la fiche ajoutent la part des admis de CE bac, en tête. Voisin : site, « Les 3 chiffres d'une carte choisis selon un ordre fixe »."),
    ("B408", "Hors terminale, la réponse suit encore le chemin d'un lycéen",
     "Motif le plus fréquent des paires que Large 4 gagne : 10 sur 46 (au moins un juge ; classement à la main, `motifs_l4.json` de la revue) portent sur un élève qui n'est pas en terminale : réorientation en cours d'année et échéance de fin décembre (MAL-01.0, MAL-02.0, MAL-03.0, MAL-04.0, N-12.1), adulte en formation continue ou en apprentissage (N-09.0, MAL-R07.0), après un BTS ou une prépa (N-11.0, V-MAT-07.0, V-MAT-07.1). Thème « situation ignorée » : GLM 12, Large 4 17. Large 4 y appelle `chercher_connaissance` plus souvent (6 contre 1 sur MAL-02.0), mais il le fait aussi dans les paires qu'il perd (1,63 contre 0,80 par tour) : ce n'est pas le levier seul.",
     "Une situation dans le profil, lue par le code (pas écrite par le cerveau, B120), qui appelle les sections de procédure de cette situation. Voisins B401, B402, B325, B193. Gros lot."),
    ("B409", "La fiche « Comment je fonctionne » ne répond pas aux questions qu'on lui pose",
     "Questions sur Claire : 8 réponses de GLM avec un manque (Large 4 : 3), et 6 paires gagnées par Large 4 (FON-01.0, FON-02.0, FON-04.0, FON-05.0, DON-03.1, DON-06.0) : année de chaque donnée, prénom et historique qui restent sur l'appareil, ce que le serveur garde pendant la conversation, invitation à vérifier. B392 en est le cas grave (section 05 masquée).",
     "Contenu des sections T0, relu par Matteo, puis levée du gate de B392 avec le réglage Mistral confirmé. Données seulement : petit lot."),
    ("B410", "Les comptes internes viennent du prompt",
     "Thème « comptes de base et mots internes » : 53 réponses de GLM sur 125, 18 vues par les deux juges, aucune grave ; Large 4 65. Le prompt v10 dicte lui-même les comptes (« j'en ai trouvé 24 et regardé 20 », lignes 11 et 38). C'est le thème le plus fréquent après « élément absent ». Voisins : B104 (le prompt fait parler Claire de sa mécanique), B65, B69, B274.",
     "Retirer la consigne des comptes au prochain prompt (le badge du site « D'après N fiches officielles » porte déjà l'information). Prompt : banc de recette sur go."),
    ("B411", "Réforme santé 2027 annoncée puis contredite dans la même réponse",
     "V-SAN-01.0 : GLM signale la réforme, puis conseille de choisir entre PASS et LAS à un élève qui ne les connaîtra pas ; MAL-06.0 : propose PASS et LAS avant de les dire remplacés. Large 4 gagne les deux. La section servie dit « aucun texte publié au JO au 10/10/2026 » (`sante_chaine.json`, B41), non revérifiée depuis.",
     "Revérifier le Journal officiel ; puis une règle du code par classe (terminale en 2026-2027 et voie santé : le cadre de la réforme vient en tête), au lieu d'une consigne."),
    ("B412", "GLM chez Mistral, en observation à 210 s : queue non mesurée",
     "Coût par question, tarifs de la console Mistral relus par Jarvis le 05/11 (zone eu) : GLM chez Scaleway 0,091 EUR, GLM chez Mistral 0,042 EUR, mêmes 128 tours (`cout_eur.py` de la revue ; contrôle : 0,091 EUR = 0,102 USD au taux du 19/10). La qualité jugée est déjà celle de GLM chez Mistral (111 paires sur 125). Ce qui manque : sa queue à 210 s.",
     "Mesure à 2 ou 3 USD sur go (les 20 tours de l'échéance v2t plus 20). Si elle tient : cerveau principal chez Mistral, Scaleway en secours, ce qui demande B394 et B395."),
]


def ligne(n, s, m, p):
    return f"| {n} | **[ouverte, 05/11]** {s} | {m} | {p} |"


c_main = Counter(r["statut"] for r in inv["moteur"])
c_br = Counter(r["statut"] for r in inv["branche"])
c_tot = c_main + c_br + Counter({"ouverte": len(NOUVELLES)})
n_tot = sum(c_tot.values())
fmt = lambda c: " ; ".join(f"{LIB[s]} {c[s]}" for s in ORDRE)  # noqa: E731
entete = f"""## Revue du 05/11/2026 (ordre 2026-11-05-2020) : lire d'abord

Chaque ligne de tableau porte en tête son statut revérifié le 05/11 contre `origin/main` (162c7251) : **[ouverte]**,
**[faite]**, **[périmée]**, **[doublon]**, **[décision attendue]** ou **[non revérifiée]** (rien n'a pu établir l'état :
ce n'est PAS « ouverte »). La preuve de chaque statut (commit ancêtre de `origin/main`, ligne lue, mesure) est dans
`docs/couverture/revue-2026-11-05/INVENTAIRE.md`. Le texte des entrées n'est pas réécrit.

Comptes, calculés par `revue-2026-11-05/completer_moteur.py` : **{n_tot} entrées** ({fmt(c_tot)}).
- Sur `main` avant la revue : {sum(c_main.values())} entrées ({fmt(c_main)}). La moitié est faite, et le texte de la plupart ne le dit pas.
- B380 à B404 : {sum(c_br.values())} entrées nées sur `feat/archi-un-coup`, jamais fusionnée, reportées en fin de fichier ({fmt(c_br)}). Celles du prototype « un coup » attendent la décision sur cette architecture.
- B405 à B412 : {len(NOUVELLES)} entrées nouvelles, croisement avec la lecture du banc Large 4, en fin de fichier.
- B379 n'existe nulle part (ni `main`, ni les deux branches) : numéro sauté.
"""
texte = texte.replace("# Couverture : backlog relevé pendant les lots 1 et 2 (07/10/2026), rien de fait",
                      "# Backlog du moteur (ouvert pendant les lots 1 et 2 de la couverture, 07/10/2026)", 1)
assert texte.count("\n## Gel v1") == 1
texte = texte.replace("\n## Gel v1", "\n" + entete + "\n## Gel v1", 1)
texte = texte.rstrip("\n") + "\n\n## B380 à B404 : nées sur `feat/archi-un-coup`, non fusionnée, reportées le 05/11\n\n" \
    "Extraites du fichier de la branche `docs/analyse-large4` (0031696b), texte inchangé, statut en tête.\n\n" \
    "| # | Sujet | Mesure | Proposition |\n|---|---|---|---|\n" + "\n".join(reportees) + "\n\n" \
    "## B405 à B412 : croisement avec la lecture du banc Large 4 (05/11)\n\n" \
    "Ordre 2026-11-05-2020. Analyse : branche `docs/analyse-large4`, dossier `docs/un_coup/large4/analyse/`. Plan d'action : " \
    "`~/projets/_orientai-ref/plan-action-2026-11-05/`.\n\n" \
    "| # | Sujet | Mesure | Proposition |\n|---|---|---|---|\n" + "\n".join(ligne(*x) for x in NOUVELLES) + "\n"
open(chemin, "w").write(texte)
print(n_tot, dict(c_tot))
