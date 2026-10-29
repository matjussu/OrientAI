# Où Claire réfléchit trop : cartographie par type d'appel (29/10, Claudette 2)

Demande de Matteo (13790, relayée par Jarvis) : analyser tous les endroits où Claire réfléchit trop, pour la vitesse et
le coût. 0 USD : lecture des 22 appels au cerveau capturés au rejeu du 29/10. Ces appels portent sur 3 questions
d'informatique, tour 0, bras A (prod, v8) et B (v9). Pour chaque poste, une piste par **mécanisme** : une donnée ou un
outil qui retire la délibération. Jamais une consigne qui interdit de réfléchir.

Sources : `results/multiversion/2026-10-29_rejeu_raisonnement_p2/` (`raisonnements/`, `cartographie.py` et `.json`,
`echantillon_manuel.json`, `etiquettes_manuelles.json`).

## 1. Méthode, et pourquoi elle a changé

- **Types d'appel** :
  - recherche : fin `tool_calls`, ou appel coupé qui prépare un outil ; 17 appels, 351 s de raisonnement ;
  - rédaction : 5 appels, dont 3 coupés, 266 s de raisonnement.
  - Le filtre (mistral-small) ne raisonne pas. Aucune réécriture n'a eu lieu sur ces 6 tours.
  - Secondes de raisonnement : durée de l'appel × (jetons de raisonnement ÷ jetons de sortie), ou la durée entière pour
    un appel coupé.
- **Le classement automatique n'est pas retenu.** Deux jeux de motifs ont donné deux tableaux très différents. Un
  contrôle à la main de 27 paragraphes a trouvé environ 12 bonnes attributions : le modèle raisonne parfois en
  français, et les motifs confondaient ce raisonnement avec un brouillon de réponse.
- **Classement retenu : à la main, sur un échantillon** :
  - 40 paragraphes de recherche et 30 de rédaction ;
  - tirés au hasard avec remise, avec un poids égal à leur longueur (graine 13790) ;
  - classés sur leurs 200 premiers caractères ;
  - les parts portent un intervalle de confiance à 95 % (Wilson). Les secondes = part × secondes de raisonnement du type.

## 2. La carte

| Poste | Recherche (17 appels, 351 s) | Rédaction (5 appels, 266 s) |
|---|---|---|
| **Choix d'outil** (quel outil, quels paramètres, quelles fiches lire) | **40 % [26-55], ~140 s** | 0 % |
| **Savoir hors des données, et prudence** (fait rappelé de mémoire, « puis-je l'affirmer ») | **30 % [18-45], ~105 s** | **37 % [22-54], ~98 s** |
| Lecture et récapitulatif des résultats | 12 % [5-26], ~44 s | 20 % [10-37], ~53 s |
| Structure et portée (quoi inclure) | 10 % [4-23], ~35 s | 13 % [5-30], ~35 s |
| Brouillon de phrases de la réponse | 2 % [0-13], ~9 s | 13 % [5-30], ~35 s |
| Forme des chiffres (arrondis, jetons, libellés) | 0 % | 10 % [3-26], ~27 s |
| Relecture d'une règle du prompt | 0 % | 7 % [2-21], ~18 s |
| Compréhension de la question et du profil | 5 % [1-17], ~18 s | 0 % |

**Lecture** : les deux plus gros postes sont le choix d'outil dans les recherches, et le savoir hors des données dans les
deux types d'appel. Ensemble, ils font environ 340 s sur 617 s de raisonnement. Relire une règle du prompt pèse peu.

### Ce que recouvre « savoir hors des données »

Ce n'est surtout pas de la prudence vague : c'est le modèle qui **cherche dans sa mémoire un fait que nos données ne lui
donnent pas**, puis hésite à l'écrire. Sur les 23 paragraphes de ce poste dans l'échantillon :
- **ce qu'enseigne un diplôme** : la différence entre BTS SIO et CIEL, les options, les spécialités utiles au BUT ;
- **les noms et l'histoire des établissements** : « Université de Toulouse » contre « Toulouse Capitole » après une
  fusion, un label de fédération, le nom officiel d'une mention de licence ;
- **le cadre réglementaire** : l'arrêté de compatibilité licence-master, le calendrier de MonMaster ;
- **le sens d'un indicateur** : l'InserSup « emploi salarié » compte-t-il l'alternance ? un taux d'accès n'est pas une
  chance ; les spécialités des admis ne sont pas publiées ;
- **les distances** entre villes.

### Ce que recouvre « choix d'outil »

- Faut-il lire en détail la fiche de telle formation, alors que la recherche a déjà donné ses chiffres clés ?
- Quels paramètres passer : nom de filière exact, communes, types, rayon ?
- Faut-il appeler `suites`, `comparer`, `chercher_connaissance` en plus ?
- Le cas extrême est sur V-INF-14.0 : A passe 86,7 s et 8 321 jetons à préparer un seul bloc d'appels.

## 3. Une piste par mécanisme, poste par poste

| Poste | Mécanisme proposé (donnée ou outil) | Ce qu'il retire | Statut |
|---|---|---|---|
| Choix d'outil : « lire la fiche ou pas » | **Lecture d'office avant la rédaction** : le code lit en détail les formations que la recherche rend en tête (M5 le fait déjà après le brouillon ; le faire avant) | la décision de lire, et un appel de plus | supposé ; coût en entrée à mesurer |
| Choix d'outil : paramètres | Outils qui acceptent le texte de l'élève (filière, commune, sigle), le résolvent et **disent ce qu'ils ont compris** (lignée B72, B74 à B76) | l'hésitation sur le nom exact d'un paramètre | partiellement en prod |
| Choix d'outil : recherche qui s'emballe | **Plafond de sortie par appel de recherche** (B295) | ne retire pas la délibération, la borne : 8 321 jetons, et 16 384 à la recette | à faire, touche la prod |
| Savoir : ce qu'enseigne un diplôme | Dans la fiche, **un bloc « ce que la formation enseigne », sourcé** (référentiel du diplôme : options du BTS, parcours du BUT) | le rappel de mémoire et l'hésitation à l'écrire | donnée à construire |
| Savoir : noms d'établissements | **Nom officiel et historique dans la base** (fusion, ancien nom, label de fédération), rendus par l'outil | les allers-retours sur l'identité d'un établissement | donnée à construire |
| Savoir : cadre réglementaire | **Réponse de `suites` et des procédures avec leur statut** (compatibilité indicative ou impérative, avec la source), et calendrier de MonMaster dans `chercher_connaissance` | le rappel d'un arrêté de mémoire | en partie dans `data/procedures` (à vérifier) |
| Savoir : sens d'un indicateur | **Étendre les définitions « dit / ne dit pas »** rendues avec chaque chiffre, qui existent pour certains champs : InserSup et alternance, spécialités non publiées | l'interprétation à partir de rien | donnée à compléter |
| Savoir : distances | **Distance depuis la commune de l'élève** dans chaque résultat, quand le profil la connaît | « je ne devrais pas donner la distance de mémoire » | outil à compléter |
| Lecture des résultats | Résultats **triés et réduits** aux champs que la question demande | le récapitulatif dans le raisonnement | supposé, à mesurer |
| Forme des chiffres | **Voie (b)** et l'arrondi par le code (`docs/chiffres/CONCEPTION-voie-b.md`) | jetons, libellés et arrondis | conçu, en cours |
| Brouillon dans la rédaction | Pas de donnée qui le retire ; le seul levier est un **paramètre**, `reasoning_effort` de l'appel de rédaction | — | à mesurer sur banc (risque de qualité) |
| Structure et portée | Pas de mécanisme sûr. Un plan de réponse posé par le routeur est possible (supposé) | — | ouvert |

## 4. 22 appels suffisent-ils ?

**Non, pour décider ; oui, pour orienter.**
- Les intervalles restent larges (± 13 à 17 points).
- Un seul domaine (informatique), le tour 0 seulement, 5 rédactions dont 3 coupées, aucune réécriture.
- Le poids des postes par domaine n'est pas connu : on ne sait pas si le savoir hors des données pèse autant en santé ou
  en maths.
- Les deux premiers postes ressortent assez nettement pour lancer les premières pistes sur données (lecture d'office,
  contenu des diplômes, noms d'établissements).

**Banc de capture proposé, sur go de Matteo** :
- **Version** : la prod (v2r aujourd'hui, ou v2s si elle y est), prompt v8, chez Scaleway, `ORIENTIA_BANC_RAISONNEMENT=1`,
  un seul bras : on observe, on ne compare pas.
- **Tours** : 15 conversations du vertical, réparties en 5 INF, 5 SAN et 5 MAT, en entier (tours 0 et 1). Cela donne 25
  à 30 tours. Le tour 1 apporte les réécritures (6 rédactions sur 12 en avaient une due, recette et rejeu) et la mémoire
  de la conversation. Choix des conversations par script, graine écrite dans la règle.
- **Coût** : environ 0,17 USD par tour (moyenne de A à la recette, 2,072205 USD pour 12 tours), soit **4,5 à 5,1 USD**.
  **Plafond proposé : 6 USD**, contrôle d'artefacts après le 1er tour (règle de Matteo 13779).
- **Lecture** : même méthode, 150 paragraphes par type d'appel (intervalle de ± 8 points environ), par domaine, et les
  réécritures à part.
