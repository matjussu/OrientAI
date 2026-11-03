# Ce qu'implique vraiment Large 4

Pour Matteo. Claudette 2, 03/11/2026, ordre 2026-11-03-1644. Rien en prod. Banc prêt, non lancé : `REGLE-banc.md`. Matteo a lu cette étude et décidé (14115) : montage `bh`, aucun retrait, B392 non urgent (zéro utilisateur), à corriger plus tard avec le reste.

## En bref

- **C'est un gain de prix, pas de vitesse.** 1,8 à 4,5 fois moins cher par tour que la v2v selon le prix retenu. Sur la vitesse, rien d'établi : 50 s contre 63 s ce matin, à des heures différentes, et 72 s sur les 5 questions lourdes de la sonde.
- **Pas besoin de changer de pipeline** pour l'essayer : Large 4 tourne dans la boucle de la prod, 5 tours sur 5 sans panne. Je propose le banc sur ce montage. Le changement de pipeline devient une option, plus un passage obligé.
- **Le vrai changement, c'est la panne.** Aujourd'hui, si Mistral tombe, Clairière continue. Avec Large 4 seul, tout s'arrête. Garder Scaleway en secours ne coûte rien à vide, mais demande du code.
- **Trois décisions te reviennent** : le secours, la zéro rétention, et ce que Claire dit des données. Sur ce dernier point, il y a déjà un défaut en dehors de Large 4 : à la recette v2t, elle a répondu « rien n'est envoyé à une autre entreprise » (section 5).
- **Le prix n'est pas tranché** : seule une facture le dira. Le banc en produira une.

Sur la qualité, je ne conclus rien : c'est ta lecture de demain. La sonde (20 tours) ne l'établit pas.

## 1. Faut-il changer de pipeline ?

**Non, ce n'est pas nécessaire.** Jarvis te l'avait dit parce que Large 4 n'avait été mesuré que dans le prototype A. Je l'ai mesuré ce soir dans la boucle de la prod.

| Sonde, 5 questions, un tirage, même heure | Boucle, high | Prototype A, high (ce que tu as lu) |
|---|---|---|
| Durée moyenne | 71,9 s | 70,4 s |
| Coût moyen, prix doc UE ; catalogue UE | 0,037 ; 0,072 USD | 0,031 ; 0,061 USD |
| Appels au modèle par tour | 3,6 | 2,6 |
| Pannes, vides, secours, échéances | 0 | 0 |
| Fiches montrées ; chiffres adossés | 19 ; 77 | 27 ; 113 |

**Ce que ça établit** : la boucle marche avec Large 4, et n'est pas nettement plus lente. **Ce que ça n'établit pas** : l'écart de fiches, ni la qualité. La même question varie plus que les montages : V-INF-05 va de 30 à 110 s. A reçoit une phrase qui lui demande d'identifier chaque chiffre, et c'est sans doute elle qui explique ses fiches en plus (supposé) ; on pourrait l'ajouter à la boucle par le prompt.

**Medium ne fait pas gagner de temps** sur ces tirages, et sur V-INF-17 il ne montre plus aucune fiche, sur les deux montages. **Pourquoi aucun réglage n'accélère vraiment : 55 à 69 % du tour est le dernier appel**, dont la plus grande part est de la réflexion. Par exemple 6 629 jetons sur 7 744 pour V-INF-05 en A.

**Ce que la route devrait changer pour chaque voie** (lu dans le code ce jour) :

| Sujet | Boucle | Prototype A, en plus |
|---|---|---|
| Construction (`src/api/v2.py`, 411) | passer le modèle et le réglage ; `reasoning_effort` n'est pas transmis aujourd'hui | construire `PipelineUnCoup` |
| Empreinte | inchangée, `src/v2` ne bouge pas | `src_v2_sha` ne lit pas `src/un_coup` : à déplacer, sinon `/health` et le canary n'en voient rien |
| Étapes affichées | identiques | la lecture d'office n'affiche pas d'étape |
| Sources, secours, garde de rendu | identiques | identiques, hérités |
| Journal | à corriger : en mode Mistral, `appels_cerveau` ne garde que `zai-glm-5-3`, **les appels de Large 4 disparaîtraient du journal** | idem |
| Surveillance du fournisseur muet (B172) | à ajouter : elle n'existe que côté Scaleway | idem |
| `/health`, canary, version | nouvelle étiquette, modèle à déclarer (`MODELE` est écrit en dur), 8 listes de versions, `empreintes_attendues.json` | idem |
| Recette | banc de recette habituel | idem, plus les 4 leviers de A |
| Tests | ceux de la route restent valables | ajouter ceux de la route sur A |

**Ordre de grandeur** : la boucle est un petit lot de plomberie. A est le même lot, plus une architecture à faire entrer en prod, pour un gain qui n'est pas mesuré à ce jour.

## 2. Tout chez Mistral

**Déjà chez Mistral** : le filtre, l'embedding, le résumé pour le conseiller côté site (`/api/v1/summarize`). **Ce qui bouge** : le cerveau, seulement.

**Mistral tombe, aujourd'hui** (lu dans le code, non exercé sur une vraie panne) : le filtre laisse passer (`RouteurV2j._sans_modele`) et un mal-être repart en réponse de crise ; l'embedding se replie sur le lexical ; Scaleway répond. **Clairière continue, un peu dégradée.** La note du 30/10 sur le 402 dit que le filtre fait échouer le tour : le code dit le contraire (B393).

**Mistral tombe, avec Large 4 seul : plus rien.** Le filet de B172 va dans un seul sens.

**Garder Scaleway en secours ?** Oui, c'est ma recommandation.
- **Coût à vide : 0.** Tarif au jeton, sans frais fixes (pages Scaleway vues par le moteur de recherche le 03/11 ; la lecture directe est refusée, 403 : à revérifier sur ta console). Tu avais raison.
- **Quel modèle** : GLM 5.3. C'est celui pour lequel le prompt est réglé et qu'on a mesuré. Scaleway liste aussi `mistral-medium-3.5-128b`, jamais mesuré chez nous. Il **ne sert pas Large 4** (`/v1/models`, 03/11).
- **Coût d'un tour en secours** : celui de la v2v, 0,127 USD. Négligeable sur une panne.
- **Le code ne le permet pas aujourd'hui.** Le sens est écrit en dur (`_ChatCerveau`). À faire : le sens inverse, le retrait du réglage `high` si Scaleway le refuse (à vérifier), les identifiants d'outils, et ajouter **402 et 404** aux motifs de bascule. Ils n'y sont pas, or ce sont justement le plafond de dépense et le retrait d'un modèle en préversion.

## 3. Quotas

Lus dans les en-têtes de nos réponses ce soir (`sondes/sonde_entetes.json`) :

| Modèle | Jetons/min | Requêtes/min | Tours/min que ça permet |
|---|---|---|---|
| **Large 4** (Mistral) | 30 000 000 | 4 000 | environ 850 |
| Filtre, mistral-small | 2 000 000 | 2 000 | environ 950 |
| Embedding | non dit | 1 440 | environ 480 (supposé : 3 par tour) |
| **GLM 5.3** (Scaleway, aujourd'hui) | 2 000 000 | 600 | **environ 44** |

Base : 35 000 jetons par tour pour Large 4, 45 000 pour la prod (15 tours, ce matin).

**Large 4 relève ce plafond d'un facteur 10 environ.** Mais **ce n'est pas lui qui lâchera le premier en lancement.** Le serveur tourne en un seul processus, sans doute 32 tours simultanés au plus (supposé : réglage par défaut de Python, jamais mesuré sous charge). À 60 s le tour, ça fait environ 32 tours par minute.

**Ce que je suppose** : que le chiffre de Scaleway est par minute (l'en-tête ne le dit pas), et que ces limites valent pour le workspace. **Ce que je ne sais pas** : le quota de jetons par mois, absent des en-têtes, et le plafond de dépense, que seule ta console montre. Lui a déjà coupé le 29/10.

## 4. Coût

Par tour, estimé par jetons, UE comprise pour Large 4 (+10 % supposé, **non compté dans mes chiffres de ce matin**, vérifié dans le code) :

| | Par tour | Pour 10 000 tours |
|---|---|---|
| **v2v** (15 tours, ce matin) | 0,127 USD | 1 270 USD |
| Large 4, prix doc (0,7 ; 0,07 ; 2,1) | 0,028 à 0,037 USD | 280 à 370 USD |
| Large 4, prix catalogue (1,36 ; 0,14 ; 4,18, **source tierce, non confirmé par Mistral**) | 0,055 à 0,072 USD | 550 à 720 USD |

- La fourchette va des 15 neuves en A (bas) aux 5 questions lourdes en boucle (haut). **Le banc donnera un chiffre sur 174 tours.**
- 10 000 tours est un volume d'illustration : je n'ai pas mesuré le trafic réel.
- **La doc de Mistral ne mentionne aucune promotion.** Deux sources tierces parlent d'un tarif double, une troisième donne 0,68 et 2,09 comme prix de lancement. Je ne tranche pas. Le banc dépensera entre 5 et 11 USD : **la facture répondra.**
- Priority Tier, à 1,75 fois avec un engagement de service : source tierce, non confirmé.

## 5. Données

**Il y a un défaut, à corriger quelle que soit la décision sur Large 4.**

**La section 05 n'est pas lue par Claire.** Son gate `mistral_reglage` la masque tant qu'il n'est pas levé, et les procédures de prod relues (jusqu'à la v2t) ne le lèvent pas. Claire ne dit donc pas « Scaleway à Paris ». Pire, sans cette section :

- recette v2t, 30/10, DON-04, « est-ce que mes messages sont envoyés à une autre entreprise ? » : **« Non : d'après ma fiche de fonctionnement, rien n'est envoyé à une autre entreprise »**, et « tes messages restent chez Clairière ». C'est faux ;
- v2s, même question : « rien n'y mentionne d'envoi », plus prudent, mais c'est le même trou.

Un tirage à chaque fois, sur une version antérieure. La prod sert le même corpus avec le même masque (lu, non rejoué). **À traiter à part, pas avec Large 4** (B392).

**Ce qui change avec Large 4** :
- le destinataire principal devient Mistral. **Ce n'est pas un nouveau destinataire** : il reçoit déjà chaque message et les 4 précédents, par le filtre ;
- le texte de la section 05 devient faux (« hébergé par Scaleway », « passent par Mistral si Scaleway ne répond pas ») : à réécrire, à te faire relire, puis index recalculé et nouvelle empreinte du corpus ;
- **le gate est donc concerné** : il faudra le lever avec le bon texte. Sa raison d'être, la conservation chez Mistral, devient le sujet central ;
- les textes du site : je n'en trouve aucun qui nomme un fournisseur (`Reglages.tsx` dit seulement que l'historique reste sur l'appareil). Rien à changer, à ce que j'ai lu.

**Ce que tu dois décider** :
1. **Demander la zéro rétention à Mistral.** Sans elle : conservation 30 jours glissants pour l'abus (politique lue par Jarvis). Chez Scaleway, la fiche dit jusqu'à deux semaines dans des cas rares. La question se pose déjà pour le filtre.
2. **Ce que Claire dit**, une fois ce réglage connu.

## 6. Risques de la préversion

| Sujet | Ce qu'on sait |
|---|---|
| Statut | Public Preview, v26.10 (doc lue le 03/11) |
| **Identifiant figé ?** | **Non.** `/v1/models` donne `mistral-large-4` et l'alias `mistral-large-4-0`, aucune version datée, aucune date de retrait (03/11). Le modèle peut changer sous le même nom sans qu'on le voie : **nos bancs ne le détecteraient pas, et le canary non plus** |
| Retrait | Préavis d'un mois contre six en disponibilité générale, 404 après (source tierce, non confirmé). Chez nous, un 404 ferait échouer tous les tours tant que la bascule ne le couvre pas |
| Engagement de service | Aucun en Standard (source tierce) |
| **Poids** | **Sortis** : `mistralai/Mistral-Large-4-1T-A52B` sur Hugging Face, licence MIT modifiée. Revendre l'accès au modèle exige une licence de Mistral |
| **Hébergeur européen** | **Je n'en connais aucun.** La page Hugging Face n'indique aucun fournisseur au 03/11, et Scaleway ne le liste pas. Des sources tierces citent OpenRouter, Nvidia et Microsoft Foundry : ni vérifiés, ni européens par eux-mêmes |
| L'héberger nous-mêmes | Hors de portée : l'exemple officiel utilise 8 cartes graphiques |

**Inconnu à ce jour** : le prix, la date de disponibilité générale, le comportement sous charge, et si la version change en cours de route.

**Ce qui protège** : le secours Scaleway, surtout. Et un petit banc de contrôle rejoué régulièrement, à concevoir, pour voir un changement de comportement.

**Là où le prompt v10 gêne Large 4**, sans rien y changer ici :
- **Il cherche beaucoup** : plafond de 6 recherches atteint sur 11 tours sur 15 ce matin, contre 2 sur 15 pour la prod. Ça coûte un appel de plus, sans dégât vu.
- **« Une seule proposition de suite »** : sur V-INF-17, les 4 montages finissent par 2 ou 3 questions. Sur les 4 autres questions, une seule.
- **Le relevé est à la marge**, sur peu de réponses lues : j'ai lu en entier V-SAN-07 et V-INF-17 sur les 4 montages, le début de V-INF-05 sur 2. Pas les autres.

## 7. Découpage vers la prod

Aucune date : tout dépend de ta lecture.

1. **Banc de cette nuit, ta lecture demain.** Si la qualité ne suit pas, on s'arrête là.
2. **Lot du fournisseur** : Large 4 dans la route, surveillance du fournisseur muet, bascule inverse vers Scaleway (402 et 404 compris), journal, `/health`, canary, version. Hors prod, tests et leviers.
3. **Lot des données** : ta décision sur la zéro rétention, le texte de la section 05, le gate, l'index.
4. **Prompt, seulement si ta lecture le demande** : le v10 est réglé pour GLM.
5. **Recette** contre la référence, comme d'habitude.
6. **Prod sur ton go**, avec retour arrière par variable.

Indépendant de tout ça, et à faire avant : **le défaut de DON-04** (B392).

## Traces

| Quoi | Où (`OrientIA-wt-uncoup/`) |
|---|---|
| Sonde | `docs/un_coup/large4/sondes/`, `results/un_coup/2026-11-03_sonde_large4/` (`lire.txt`, `reponses.json`) : 20 tours, 0,55 USD au prix doc, 1,18 USD au catalogue UE, plafond 1,50 |
| Banc | `REGLE-banc.md`, `src/un_coup/banc_large4.py`, `tests/un_coup/test_banc_large4.py` (35 verts, hors ligne) |
| Questions | `AUDIT-questions.md`, `audit_questions.txt` |
| Identifiants | `identifiants_front.mjs` : la regex du front sur le texte de N-01.0 |
| Backlog | `docs/couverture/BACKLOG.md`, B392 à B404 |
