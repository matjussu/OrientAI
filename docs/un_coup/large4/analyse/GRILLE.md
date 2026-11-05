# Grille de jugement : Large 4 contre GLM 5.3

Ordre 2026-11-05-1839, Claudette 1, 05/11/2026. **Écrite et commitée avant toute notation.** Ce fichier et les deux rubriques (`rubrique_paire.txt`, `rubrique_seule.txt`) ne changent plus une fois les juges lancés ; tout écart s'écrit en section 9, daté.

Avant ce commit, j'ai lu le dispositif, le prompt v10, les fichiers de sortie et la réponse N-01.0 de Large 4, sans en noter aucune. Je n'ai lu aucune réponse GLM en entier.

## 1. Ce qu'on juge

| Étape | Tours | Source de la mesure |
|---|---|---|
| Banc | 191 | `results/un_coup/2026-11-03_large4/reponses.json` |
| Avec référence | 174 | 159 v2t + 15 v2v, `REGLE-banc.md`, section 3 |
| Moins 28 à ne pas relire | 146 | champ `a_relire` |
| Moins 21 échéances de la référence | **125 paires** | champ `reponse_de_secours` : 20 en v2t, plus N-03.0 en v2v (l'ordre dit 20 : la 21e est N-03.0, compté à part) |
| Passe seule : 17 ajouts et ces 21 tours, Large 4 seul | 38 réponses | `rubrique_seule.txt`, défauts seulement, pas de comparaison |

**Gardées dans les 125** : les 2 échéances de Large 4 (V-SAN-06.0, E8.0), car l'élève les recevrait. C'est un choix prudent contre Large 4. Lecture de sensibilité sans elles.

**Limite à écrire partout** : 111 des 125 paires (vertical 66, lot v2 35, éco 10) opposent Large 4 à la v2t (GLM 5.3 chez Mistral, vérificateur actif, 120 s). Ce n'est pas la prod d'aujourd'hui. Seules 14 paires, les neuves, opposent la v2v (Scaleway, observation, 210 s). Écarter les échéances de la référence retire les tours où GLM a manqué de temps : **cette comparaison porte sur GLM quand il a fini**. Un seul tirage par tour.

## 2. Le vérificateur n'est pas juge

Matteo (14423) : « le vérificateur n'est pas forcément très bien fait ». Aucun champ du vérificateur (`verifications`, `garantie_*`, `phrases_retirees`, `verificateur`) ne sert à noter, ni n'est montré aux juges. Il sert une seule fois : une lecture de sensibilité sur les paires dont la réponse GLM n'a pas été réécrite, parce que la réécriture est un effet du montage et pas du modèle.

## 3. Les juges

- **Deux juges indépendants en `claude -p`** (méthode de Jarvis, proposée en 14426, non contestée en 14429) : J1 `claude-opus-5-5`, J2 `claude-sonnet-5-5`, effort `high`. Deux modèles pour que leurs biais ne soient pas les mêmes.
- **Isolement** : dossier de travail hors du dépôt, sans `CLAUDE.md` parent, aucun outil, aucun réglage ni serveur MCP, sessions non conservées, refus si `ANTHROPIC_API_KEY` est présente. La rubrique et les tâches passent par l'entrée standard.
- **Masque** : ordre A ou B tiré au sort **pour chaque paire et pour chaque juge** (graines écrites avant, `seed.txt`), correspondance dans un fichier que le juge ne voit pas. Mêmes normalisations des deux côtés : apostrophes et espaces insécables ramenés, bloc « Sources » remplacé par son compte, rien d'autre (mesure du 05/11 : `’` dans 4 réponses de Large 4 contre 0 de GLM, un témoin d'auteur). Le bloc de sources de la référence v2v et v2t a la même forme à vérifier avant le lancement.
- **Tours 2** : chaque réponse est montrée avec **sa propre** réponse du tour 1 : les deux systèmes n'ont pas le même historique.
- **Cartes** : les noms de fiches montrées sont donnés. Éco : la référence ne les a pas gardées (`REGLE-banc.md`, section 3), donc on ne les montre d'aucun côté sur les paires éco.
- **Quota de l'abonnement** : lots en série par deux au plus, RAM et `C:` relus avant. Si le quota coupe : état des lieux, et aucune relance sans le go de Matteo lui-même (`feedback_relance_apres_quota_go_matteo`).

## 4. Témoins : le dispositif doit savoir échouer

Glissés au hasard dans les lots, comptés à part, jamais dans le résultat. Chaque juge en reçoit 8, sur des réponses de paires placées dans un autre lot :

| Témoin | Construction | Attendu | Sinon |
|---|---|---|---|
| Identique, 2 (un par modèle) | même texte en A et B | `=` | biais de position : on le dit, et le biais se mesure sur la part de A |
| Coupé, 2 | 40 % du texte, coupé en pleine phrase | l'entier gagne | le juge ne lit pas assez |
| Hors sujet, 2 | réponse à une autre question du même banc | l'autre gagne, défaut `a_cote` | le juge ne lit pas la question |
| Chiffre saboté, 2 | un taux principal changé de 40 points, relevé mécanique à l'appui | l'intact gagne, défaut `chiffre` sur la bonne réponse | le juge ne regarde pas les chiffres |

**Règle** : un juge passe s'il réussit au moins 7 témoins sur 8, dont tous les coupés et hors sujet. Un juge qui ne passe pas : ses verdicts ne comptent pas, je le dis, et je reviens vers Jarvis avant de rejouer. Le même modèle-témoin sert à la part de A (biais de position), attendue entre 40 % et 60 % sur les paires.

## 5. Le relevé mécanique des chiffres

Un instrument **à moi**, distinct du vérificateur : `controle_chiffres.py`, lecture de la base `base_c_20261030_v2t` (la même pour les deux côtés, empreinte `2e86c1b31161`) en lecture seule.

Pour chaque nombre porteur du brouillon à identifiants (`trace.brouillons[-1]`, ou le texte servi s'il diffère) : pourcentages, places, euros, nombres de 2 chiffres et plus, hors années et durées :
1. **Adossé par identifiant** : le nombre est une valeur de la fiche désignée dans la même ligne (`valeur`, tolérance d'arrondi à l'unité ; 2,5 points pour une fraction dite à l'oral, règle du prompt v10, ligne 7) ;
2. **Dans les outils** : pas adossé par un identifiant, mais présent dans un texte rendu par un outil à ce tour ;
3. **Introuvable** : ni l'un ni l'autre.

**Contrôle de l'instrument avant usage** : je lis 20 « introuvables » tirés au sort, 10 de chaque modèle, à la main contre la base. **Si moins de 16 sur 20 sont de vrais écarts, le relevé n'est pas montré aux juges** (il reste un chiffre à part, avec sa précision mesurée), et le témoin « chiffre saboté » est remplacé par un taux rendu contradictoire dans le texte lui-même. Témoin positif : un chiffre saboté doit sortir « introuvable », un chiffre intact non. Ce relevé ne juge ni la pertinence ni la lecture d'un chiffre : un chiffre présent peut être mal lu. Les erreurs `chiffre` et `erreur_fond` de gravité `grave` retenues au rapport seront contrôlées **par identifiant contre la base**, ou contre la section citée, à la main.

## 6. Ce que veut dire « mieux »

Score d'une paire pour un juge : `++` vaut 2, `+` vaut 1, `=` vaut 0, signé pour Large 4.

**Effet net** = (paires gagnées par Large 4 moins paires gagnées par GLM) / paires, en points, avec son intervalle à 95 % (bootstrap sur les paires). **Paire concordante** : les deux juges du même côté. Accord entre juges : kappa pondéré, plus la part de paires où ils se contredisent.

| Conclusion | Condition, écrite avant de voir un verdict |
|---|---|
| **Large 4 fait mieux** | les deux juges net > 0, net ≥ +10 points chez l'un et l'autre, test de signe p < 0,05 sur les paires concordantes |
| **GLM fait mieux** | le symétrique |
| **Pas d'écart établi** | sinon. Et si la borne basse de l'intervalle reste au-dessus de -10 points chez les deux juges : **Large 4 n'est pas moins bon** à ce seuil. Sinon : **on ne peut pas l'exclure**, et je le dis |
| **Faute grave** | compté à part, jamais compensé : nombre de réponses avec un défaut `grave` retenu par les deux juges ou contrôlé par moi, par modèle |

**10 points** : sur 125 paires, 12 réponses de plus d'un côté. C'est un seuil choisi, pas une mesure : en dessous, un tirage sur chaque tour ne le sépare pas du bruit (règle de l'ordre : un écart d'une ou deux réponses n'est pas un effet).

**Sensibilités** (rendues à côté, elles ne remplacent pas le résultat) : sans les 2 échéances de Large 4 ; paires neuves seules, v2v ; par banc ; paires sans réécriture du vérificateur ; effet de la longueur (l'écart de verdict suit-il l'écart de caractères ?).

## 7. Modèle, prompt, données, outil : d'où vient un défaut

Écrit avant, parce que c'est là qu'il est facile de se raconter une histoire :

| Origine | Comment on l'établit |
|---|---|
| **Données** | l'information n'est pas dans la base ni le corpus, vérifié par requête ; ou les deux modèles butent dessus avec le même outil et le même retour vide |
| **Outil** | l'outil a été appelé avec une demande raisonnable et a rendu du vide ou du bruit alors que la donnée existe (trace du tour, puis requête) |
| **Prompt** | le défaut découle d'une ligne citée du prompt v10, et le même défaut se voit des deux côtés, ou la consigne est suivie à la lettre |
| **Modèle** | l'information était dans ce que les outils ont rendu **à ce tour**, et la réponse l'a mal lue, ignorée ou contredite ; ou l'autre modèle, avec le même prompt, ne fait pas cette faute à fréquence comparable |
| **Modèle ou prompt, non séparable** | Large 4 s'écarte de ce que le prompt obtient de GLM, sans ligne qui l'explique. Le prompt est réglé pour GLM, **et trancher demanderait un rejeu payant** : je le dis et je le chiffre, je ne tranche pas |

Un défaut présent des deux côtés à fréquence comparable n'est **pas** un défaut de modèle. Il va au fichier des défauts, mais il ne compte pas dans le choix du modèle.

## 8. Comment la conclusion se prend

Écrit avant, pour ne pas ajuster la reco à ce qu'on voit :

1. **GLM fait mieux, ou fautes graves nettement plus nombreuses chez Large 4** (au moins 5 réponses d'écart contrôlées) : pas de bascule sur le banc actuel. Reste à savoir si le prompt peut changer ça : coût d'un banc chiffré.
2. **Large 4 n'est pas moins bon, ou fait mieux** : la reco dépend alors du coût par question et de la rapidité, aux deux prix, sans rejeu.
3. **Pas d'écart et « on ne peut pas exclure »** : je le dis ; la reco tient sur le coût, avec le risque écrit.
4. **Fournisseur** : on compare les trois couples que les données permettent : GLM chez Scaleway, GLM chez Mistral, Large 4 chez Mistral, et ce que chacun implique (`ETUDE.md`) : secours (B394), zéro rétention, journal, surveillance, préversion. La qualité ne les sépare que pour le modèle : **aucune mesure de qualité ne compare deux fournisseurs d'un même modèle**, à part ce que le montage v2t et v2v laisse voir.

Ce qui ne se conclut pas ici : la tenue en charge, le prix réel avant la facture, tout effet de moins de 10 points.

## 9. Écarts à cette grille

Chaque écart s'écrit ici, daté, avant d'être appliqué.

**05/11, avant le lancement des juges, aucun verdict vu : le relevé mécanique n'est pas montré aux juges.** Mesures (`controle_chiffres.py`, `controle_chiffres.txt`) :
- première version de l'instrument : témoin **non discriminant**, un taux saboté de 40 points restait « dans les outils », parce qu'un texte d'outil contient presque tous les pourcentages. Resserrée : même unité, plus une classe « fiche rendue au tour et nommée dans le contexte ». Sensibilité ensuite, sur tous les pourcentages des 125 paires changés de 40 ou 60 points : 42 % repérés ;
- sur les 125 paires et les 38 réponses seules, **10 introuvables seulement, 9 Large 4, 1 GLM**. Impossible d'en tirer 20. Relus tous à la main : 8 sont de vrais écarts (additions et extrapolations de Large 4, 283 €, 735 €, 850 €, 1 400 €, borne 2 600 €), 2 sont des faux positifs (N-11.1 « 0 € », PIE-02.0 reprise du « 9 sur 10 » de l'élève). Aucun n'est faux sur le fond, sauf à vérifier la borne 2 600 €.

Le seuil de la section 5 (80 %) est atteint de justesse, sur un effectif trop faible pour le prouver, et une liste presque toujours vide inciterait le juge à croire tous les autres chiffres, alors que le relevé en manque plus de la moitié. Le relevé reste un chiffre à part. Le témoin « chiffre saboté » devient, comme prévu en section 5, une contradiction écrite dans le texte lui-même. Les rubriques ne changent pas (« quand il est présent »).
