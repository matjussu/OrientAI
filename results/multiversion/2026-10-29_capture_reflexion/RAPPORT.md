# Banc de capture de la réflexion : rapport (29/10, Claudette 2)

Go de Matteo 13795. Règle : `REGLE.md` de ce dossier (sections 1 à 4, avenant du 402). Mesures :
- `v2r__vertical.jsonl` : 19 tours, avec le texte du raisonnement de chaque appel ;
- `budget.json` ;
- `echantillon.json`, les étiquettes manuelles `lot0.txt` à `lot8.txt` et `etiquettes.json` ;
- `cartographie.json`, produit par `lire_capture.py`.

Cartographie précédente, sur 22 appels d'informatique : `docs/vitesse/CARTOGRAPHIE-reflexion.md`. Rien sur la prod :
remis à Jarvis pour Matteo.

## 1. L'essentiel

- **Joué** : 15 conversations entières (5 INF, 5 SAN, 5 MAT), 19 tours, la prod v2r chez Scaleway.
  - **2,230681 USD** facturés, plafond 6 (estimation de la règle : 3,3).
  - Aucun refus 402 de Mistral (garde après chaque conversation ; une pause à V-SAN-09, voir l'avenant).
  - 68 appels au cerveau, texte du raisonnement capturé sur tous.
- **Recherche** : 39 appels, 465 s de raisonnement. **Le choix d'outil prend 52 % [44-60]**, environ 242 s. C'est le
  plus gros poste du banc, et il confirme la cartographie précédente (40 %).
- **Rédaction** : 19 appels, 630 s. Pas de poste dominant :
  - brouillon de la réponse dans le raisonnement, 21 % ;
  - relecture des résultats, 21 % ;
  - structure et portée, 19 % ;
  - savoir hors des données, 18 % ;
  - relecture d'une règle du prompt, 11 %.
- **Réécriture** : 10 appels, 192 s. **La forme des chiffres en prend 35 % [28-43]**. Les réécritures elles-mêmes sont
  dues **5 fois sur 6 à des chiffres**, et le modèle y refait ses arrondis sous la correction du vérificateur. La voie (b)
  retire précisément cela.
- **Le savoir hors des données pèse moins qu'en informatique seule** : 15 % des recherches et 18 % des rédactions, contre
  30 à 37 % au rejeu. Il est surtout en santé (22 % des recherches : la réforme de 2027, le concours de kiné, les frais
  d'IFSI rappelés de mémoire). En maths, il tombe à 3 % des recherches.

## 2. La carte

Méthode, fixée par la règle avant tout appel :
- types d'appel par `lire_capture.py` ;
- 150 paragraphes par type, tirés au hasard avec remise et pondérés par la longueur (graine 13795) ;
- classés à la main sur leurs 200 premiers caractères, huit postes ;
- intervalle à 95 % (Wilson) ;
- secondes = part × secondes de raisonnement du type.

| Poste | Recherche (39, 465 s) | Rédaction (19, 630 s) | Réécriture (10, 192 s) |
|---|---|---|---|
| Choix d'outil | **52 % [44-60], ~242 s** | 6 %, ~38 s | 7 %, ~13 s |
| Savoir hors des données, prudence | 15 % [10-22], ~71 s | 18 % [13-25], ~113 s | 14 %, ~27 s |
| Lecture des résultats | 12 %, ~56 s | **21 % [15-28], ~130 s** | 15 %, ~29 s |
| Structure et portée | 10 %, ~46 s | **19 % [13-26], ~118 s** | 11 %, ~22 s |
| Brouillon dans le raisonnement | 1 % | **21 % [16-29], ~134 s** | 15 %, ~29 s |
| Relecture d'une règle du prompt | 5 %, ~22 s | 11 % [7-17], ~67 s | 3 % |
| Forme des chiffres | 1 % | 3 % | **35 % [28-43], ~67 s** |
| Compréhension | 5 %, ~22 s | 2 % | 0 % |

Par domaine (part des paragraphes de l'échantillon), les écarts qui comptent :
- **recherche** :
  - choix d'outil : 47 % en INF, 59 % en SAN, 44 % en MAT ;
  - savoir hors des données : 13 % en INF, 22 % en SAN, 3 % en MAT ;
  - lecture des résultats : 32 % en MAT ;
- **réécriture** : forme des chiffres, 51 % en SAN et 63 % en MAT, contre 5 % en INF.

## 3. Ce que recouvrent les deux plus gros postes

- **Choix d'outil, dans les recherches** :
  - lire une fiche ou s'en tenir à la recherche (« la recherche donne déjà places et taux d'accès, faut-il lire ? ») ;
  - les paramètres : nom exact d'une filière, rayon, types, tri, thème de `chercher_connaissance` ; une recherche refaite
    parce que le nom de filière était faux (« D.E Ergothérapeute ») ;
  - le décompte des recherches permises (« j'ai un nombre limité de recherches par message ») ;
  - le plan des appels en bloc, souvent réécrit d'un appel à l'autre de la même conversation.
- **Forme des chiffres, dans les réécritures** :
  - la réécriture lit le message du vérificateur (« ces chiffres ne sont dans aucun résultat d'outil : 80 % dit en
    fraction… retire-les ») ;
  - elle refait alors ses arrondis un par un (« 77,1 % : 3 sur 4, écart 2,1, permis ») ;
  - elle se demande si une fraction non relevée l'aurait été (« 5 sur 6 n'est pas dans la liste, mais elle n'a pas été
    relevée »).

## 4. Une piste par mécanisme

| Poste | Mécanisme (donnée ou outil, jamais une consigne qui interdit de réfléchir) | Statut |
|---|---|---|
| Choix d'outil : lire la fiche ou non | **Lecture d'office avant la rédaction** : le code lit en détail les formations que la recherche rend en tête, ou les résultats de recherche portent déjà les champs que la question demande (répartition des admis, coût, alternance) | supposé, à mesurer |
| Choix d'outil : paramètres | Outils qui résolvent le texte de l'élève (filière, commune, type) et disent ce qu'ils ont compris ; un nom de filière faux renvoie les plus proches au lieu de zéro résultat | en partie en prod (B72, B74 à B76) |
| Choix d'outil : budget de recherches | **Le compteur dans la sortie de l'outil** (« il te reste N recherches dans ce message ») | supposé |
| Recherche qui s'emballe | **Plafond de sortie par appel** (B295), par une requête dont le corps est vérifié (B296) | à faire, touche la prod |
| Forme des chiffres, réécriture | **Voie (b)** : les chiffres sortent de la réécriture, l'arrondi est fait par le code ; ici, 5 réécritures sur 6 ne seraient plus dues | conçue, éclaireur en cours |
| Savoir hors des données (santé surtout) | Les sections de la réforme de 2027, du concours de kiné et des frais d'IFSI rendues par l'outil quand la question les touche, et la description de l'outil qui dit ce qu'il couvre (le modèle hésite à l'appeler, puis se rappelle de mémoire) | à vérifier dans `data/procedures` |
| Lecture des résultats (rédaction) | Résultats rendus en tableau court par formation, triés, réduits aux champs de la question | supposé |
| Brouillon dans la rédaction | Pas de donnée qui le retire. Le seul levier est l'effort de raisonnement de l'appel de rédaction, à mesurer par une requête qui l'envoie vraiment (B296) | ouvert, banc |
| Structure et portée | Pas de mécanisme sûr | ouvert |
| Relecture d'une règle | Une règle que le code garantit ne demande plus de délibération (exemple : l'arrondi en voie (b)) ; les autres restent | au cas par cas |

## 5. Limites

- 19 tours, un jour. Le classement est à la main, par une seule personne, sur 200 caractères par paragraphe. Les postes
  « structure et portée » et « savoir hors des données » se recouvrent par endroits.
- **Une étiquette en trop** (51 au lot 5) a été vue par le contrôle de longueur du script et retirée à sa place avant le
  calcul.
- Les secondes sont réparties au prorata des caractères (vitesse supposée uniforme dans un appel).
- Les écarts avec la cartographie du rejeu viennent en partie du domaine (le rejeu était tout en informatique) et en
  partie de l'échantillon (70 paragraphes contre 450).
