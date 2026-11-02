# La limite du tour à 210 s : conception

Ordre 2026-11-02-1710 (Jarvis), décision de Matteo 14054 et 14056 : on assume le temps long, dans la MÊME mise en prod que le
mode observation. « Mieux vaut une vraie réponse à 150 s qu'une liste de chiffres à 120 s. » Le secours reste, tel quel, à la
nouvelle limite. Le rédacteur sans réflexion du prototype A n'est pas retenu.

## 1. Pourquoi (mesures)

- Éclaireur A du 02/11, bras prod : 3 échéances sur 12, aucune due à une réécriture (V-MAT-15 et V-INF-06 coupés pendant
  l'appel qui rédige, V-INF-05 brouillon fini à 119 s). Trace : `OrientIA-wt-uncoup/results/un_coup/2026-11-02_eclaireur_a/`.
- Recette v2t, servie par Mistral : 14 échéances sur 143 (brouillon 5, vide 5, fiches 4).

Le mode observation seul ne les supprime donc pas : c'est le premier brouillon qui est long.

## 2. La chaîne des délais

Chaque étage au-dessus du précédent :

```
moteur 210 s  <  route 240 s  <  client du site 270 s  <  relais Vercel 300 s
```

Mesures du 02/11, gratuites, aucun modèle appelé :

| Étage | Mesure | Résultat |
|---|---|---|
| Railway, `GET /v2/sonde?duree=280` en direct | client Python | 200, `done` reçu, 279,8 s |
| Vercel, `/api/v1/sonde-duree`, prévisualisation avec `maxDuration=300` (cdg1), vrai navigateur | 30, 280, 320 s | 30 et 280 : `done` reçu ; 320 : coupée sans `done` |
| Chaîne entière navigateur, relais, Railway | **non mesurée** : la prévisualisation n'a pas `ORIENTIA_API_URL` (500 lu le 02/11) | témoin après la mise en prod, vraie question, par Jarvis dans Chrome (procédure, 5.6) |

La limite Vercel exacte, entre 280 et 320 s, n'est pas fixée ; 300 est accepté au build. Le chrono du navigateur a rendu 269,7 s
pour la sonde de 280 s, alors que le serveur attend 280 s à son horloge avant `done` : écart non expliqué. La conclusion
s'appuie sur « `done` reçu », pas sur ces secondes.

## 3. Le réglage et son point d'entrée

`ORIENTIA_ECHEANCE_S` est lue une fois au démarrage par `src/api/limite_tour.py` (`choix()`), seul endroit qui décide, comme
`src/api/mode_verificateur.py` pour le vérificateur.

- **Sans variable : 120 s.** La fusion seule ne change pas la limite.
- **De 30 à 230 s** : la valeur. 230 s garde la route (260 s) sous le client du site (270 s).
- **Valeur invalide** : 120 s servent, `anomalie` le dit, canary rouge.
- **La route suit** : échéance + 30 s, soit 150 s à 120 s comme avant, et 240 s à 210 s. Une seule variable règle les deux
  étages : relever l'échéance sans la route couperait chaque long tour en `ORIENTIA_TIMEOUT`. Un
  `ORIENTIA_V2_STREAM_TIMEOUT_S` posé sous l'échéance devient une anomalie au lieu de couper le tour ; au-dessus, il est
  respecté. Le budget se lit désormais au démarrage, plus à chaque tour.
- **Un appel n'est plus coupé à 120 s** : `Pipeline.timeout_appel_ms` vaut le plus grand de `TIMEOUT_MS` et de l'échéance.
  Falsification : levier `appel_plafonne`.

`/health` gagne `v2.limite_tour` (`echeance_s`, `route_s`, `demande`, `anomalie`), le journal du tour `echeance_s`. Le canary
accepte `echeances_permises` [120, 210], et rougit sur une valeur hors liste, une route qui n'est pas au-dessus de l'échéance,
une anomalie, un bloc absent.

**Pas de changement au secours** : mêmes textes, mêmes branches, à la nouvelle limite. La règle P1 du lot C tient : un dépassement
de temps ne se rejoue pas, y compris chez Scaleway. Le silence de 15 s (B172) reste inchangé : un fournisseur muet bascule
toujours chez Mistral.

## 4. Ce qui supposait encore 120 s

| Où | Quoi | Devenu |
|---|---|---|
| `src/v2/pipeline.py` `ECHEANCE_S`, `TIMEOUT_MS` | défauts, gardés à 120 s | inchangés ; le service passe l'échéance |
| `pipeline._appel` | chaque appel plafonné à `TIMEOUT_MS` | plafonné à `timeout_appel_ms` |
| `src/api/v2.py` `BUDGET_S_DEFAUT`, `budget_s()` | 150 s, relus à chaque tour | retirés, remplacés par `limite_tour` |
| `src/api/v2.py` `fabrique_mistral` | SDK à `TIMEOUT_MS` | inchangé : le délai de chaque appel au cerveau passe par `timeout_ms`, le filtre garde 5 s |
| `scripts/prod/fumee_v2.py` `LATENCE_MAX_S` | 125 s : rouge sur un tour à 150 s | suit l'échéance lue dans `/health` + 5 s |
| `results/demo/.../temoins_prod.py` | seuil d'entrée seulement | exige la limite attendue |
| `tests/api/*` | budget réglé par variable | réglé sur le service ; deux fichiers |
| `docs/prod/CONTRAT-interface-v2.md`, section 4 | chaîne 120 / 150 / 180 / 200 | réécrite, mesure citée |
| `docs/cerveau/lotC/CONTRAT-lotC.md` | la décision de 120 s, datée | laissé : c'est l'historique |
| Site `use-tour.ts` | client 180 s | 270 s (PR site #121) |
| Site `route.ts` | `maxDuration` 200 s, commentaire | 300 s, mesure citée (#121) |
| Site, message d'expiration | calcule ses secondes depuis `timeoutMs` | rien à changer |
| Canary | ne lit pas de durée | gagne `echeances_permises` |

Le moteur écrit aussi « Je n'ai pas pu terminer ma réponse à temps » (secours) : sans durée, inchangé.

## 5. Pendant l'attente, relu dans le code

- **Ce que voit l'élève** : les étapes des outils, puis rien de neuf. `use-tour.ts` affiche `etape` et `etape_fin` ; le keepalive,
  toutes les 15 s, est ignoré. Aucun minuteur, aucun signal « toujours là ». Or c'est après la dernière étape que le tour est
  long : l'appel qui rédige, 43 à 78 s à l'éclaireur. **Arbitré par Matteo (14073), B364, dans le site #121** : une phrase après 20 s,
  puis une autre après 60 s, sans nouvelle étape. Ni progression, ni pourcentage.
- **Le bouton Arrêter** reste actif ; il coupe la lecture, pas le tour : le fil va au bout et consomme (CONTRAT-interface-v2,
  section 4). Le coût d'un abandon monte avec la limite.
- **Verrou de conversation** : pris à l'entrée, rendu à la fin du fil (`service.rendre`). Un élève qui arrête puis renvoie reçoit
  409 `CONVERSATION_OCCUPEE` jusqu'à la fin du tour abandonné, donc jusqu'à 210 s au lieu de 120 s. **Traité dans le site #121 (14073,
  B365)** : le site attend et renvoie seul, avec une phrase claire. Le moteur ne change pas ; le tour abandonné reste dans sa
  mémoire, effet sur le modèle non mesuré (B367).
- **Fils** : un tour tient un fil de `asyncio.to_thread`, pool par défaut de `min(32, cpu + 4)`, partagé avec `/health` et
  `/v2/fiches`. Des tours plus longs l'occupent plus longtemps, jusqu'à 1,75 fois. Nombre de CPU de la prod non relevé, trafic
  simultané non mesuré : **supposé sans effet** à ce trafic, à relire dans les journaux. Un seul pipeline par fil, inchangé.
- **Mémoire des conversations** : TTL de 2 h, sans rapport.

## 6. Le rejeu

Règle écrite avant tout appel, résultat, réponses côte à côte : `results/demo/2026-11-02-v2v-rejeu-210/` (`REGLE.md`, `RAPPORT.md`,
`COTE-A-COTE.md`). 3,0266 USD. 13 tours sur 15 finissent sans secours, mais **un seul au-dessus de 120 s** : ce rejeu ne montre pas que la
limite haute est la cause du gain. Il a trouvé une panne que la limite créait : un appel qui s'emballe jusqu'à 16 384 jetons de réflexion
sans texte, deux fois de suite, rendait une erreur à 173 s au lieu du secours. Corrigé : une réponse vide après relance sert le secours
(`Pipeline._cerveau`, levier `vide_sans_secours`), **dans les deux modes et quelle que soit l'échéance** : c'est le seul changement
de comportement de cette version sans variable posée.

## 7. Mise en prod et retour arrière

Le site d'abord (#121), le moteur ensuite : un client plus patient ne casse rien, l'inverse ferait expirer le client à 180 s sur
un tour de 210 s. `ORIENTIA_ECHEANCE_S=210` posée en `--skip-deploys` avec `ORIENTIA_VERIFICATEUR`, puis fusion : un déploiement.

Retour : `ORIENTIA_ECHEANCE_S=120`, un déploiement du même code. Indépendant du mode du vérificateur. Le site peut rester :
relais et client plus patients ne gênent pas un moteur à 120 s. Procédure : `PROCEDURE-prod-v2v.md`.

## 8. Ce qui n'est pas établi

- La chaîne entière sur un flux long : les deux moitiés sont mesurées séparément, le témoin vient après la prod (section 2).
- La limite Vercel exacte, et l'écart du chrono du navigateur (section 2).
- Le temps d'attente réel que les élèves acceptent : aucune mesure. C'est la décision de Matteo.
- L'effet sur le nombre de fils (section 5).
- Que la limite haute apporte plus qu'à la marge : 1 tour sur 15 au rejeu (section 6).
- L'emballement jusqu'au plafond de sortie : 2 tours sur 19 au rejeu, sur les pires ; sa fréquence en prod n'est pas connue. Il coûtera
  plus de temps à 210 s qu'à 120 s, et le journal le montrera (`appels`, `fin`).
