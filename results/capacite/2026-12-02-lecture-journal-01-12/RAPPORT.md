# Lot 2, étape 1 : lecture gratuite du journal du 01/12 (coût, lenteur, bascules, élèves simultanés)

Ordre 2026-12-02-2013 (Jarvis), option A du cadrage du lot 2 validée par Matteo (Telegram 16354). Claudette 1, 02/12/2026.
**Aucun appel payant, aucun banc, aucun code modifié.** Lecture du journal Railway de la séance simulée du 01/12, du
code de `main` (b0f867ba) et de la documentation publique de Mistral.

Fichiers de ce dossier :
- `journal-moteur-railway-2026-12-01.txt` : copie du journal (sha256 `f424977ab863961fb23e101061773ba5802642630a08b76403f6b613f10e4dfb`),
  versionnée ici parce que `ref/` n'existe que sur ce PC (B807) ;
- `questions-reliees.json` : chaque tour du journal relié à la question de l'élève (pont du site), par l'heure de fin ;
- `analyse.py` : tous les chiffres ci-dessous, `python3 -I analyse.py > sortie.txt` ; `sortie.txt` : sa sortie.
- Complément du 02/12 au soir : les limites et l'usage du compte, **lus par Jarvis dans la console Mistral, 02/12**
  (session de Matteo), recopiés dans `analyse.py` (`CONSOLE`, `LIMITES`) et rapprochés du journal (section 5).

Toutes les heures sont en UTC (Paris = UTC+1). Sauf mention, « coût » = coût facturé (entrée en cache au tarif cache).

## 0. Résumé pour Matteo

**Combien ça coûte.** Une question coûte en général 7 centimes de dollar. La moitié coûte moins de 0,069 USD, 9 sur 10
moins de 0,145 USD, la plus chère 0,30 USD. Les définitions courtes (« c'est quoi un BUT ») coûtent 1 centime ; les
questions pratiques (argent, logement) 4 centimes ; comparer deux voies 12 centimes. Les 83 questions de la séance ont
coûté 6,56 USD comptés par le moteur, dont 2,06 USD chez le fournisseur de secours. **C'est un minimum** : quand un
appel est interrompu, le moteur ne le compte pas, mais Mistral le facture (sa console le montre). Chez Mistral, il manque
ainsi environ 24 % au compte du moteur. Le coût réel tourne donc plutôt autour de 9 centimes par question en moyenne.
Les « 5 EUR » de ta console du 01/12 mêlaient le moteur (environ 4,73 EUR) et les élèves joués par l'animateur
(Mistral Large, 3,25 EUR) ; total de la soirée : 7,97 EUR.

**Pourquoi c'est lent.** Presque tout le temps est passé à attendre que le modèle réfléchisse. Avant chaque recherche
et avant d'écrire, il « pense » en silence : 91 % de ce qu'il produit est cette réflexion, que l'élève ne voit pas. Une
question fait en général 3 allers-retours avec le modèle (deux recherches de 10 s, une rédaction de 27 s). Le reste
(recherches dans la base, vérification) prend environ 1 seconde. Sans incident, une réponse prend 56 s ; avec un
incident chez Mistral, 175 s.

**Pourquoi on passe sur le secours.** Ce n'est jamais Mistral qui a refusé nos demandes (aucun refus pour excès de
trafic, aucune erreur serveur). Ce sont 22 appels sur 231 où Mistral a accepté la demande puis s'est tu 15 secondes, ou
a écrit trop lentement. Le moteur abandonne alors et passe chez Scaleway. Chaque passage coûte du temps : en moyenne 20 s
perdues chez Mistral avant de basculer, puis Scaleway reprend tout depuis le début. Ce n'est pas la limite de ton compte :
elle autorise 32 millions de jetons par minute pour ce modèle, et on en a envoyé au plus 163 000 (0,5 %).

**Le nombre d'élèves en même temps.** Il y en a eu très peu : 2 séances à la fois, au plus 3 questions en même temps,
souvent une seule. Mistral a aussi calé quand une seule question tournait (8 fois sur 121 appels faits seul), et deux
réponses coupées l'ont été sans aucune autre question en cours. Avec une autre question en parallèle, ça calait un peu
plus souvent (13 % contre 7 %), mais sur si peu de cas la différence peut être due au hasard. **Ce journal ne permet
pas de dire que le nombre d'élèves a gêné le test.** Il montre surtout un Mistral irrégulier ce soir-là, entre 19h20 et
21h20 heure de Paris.

**Faut-il un test payant ?** Non. Les deux lectures gratuites sont faites (console Mistral, par Jarvis) : la limite du
compte est 200 fois au-dessus de ce qu'on envoie, et les appels interrompus sont facturés. Les pannes ne viennent donc
pas de la limite de notre compte ; le plus probable est une irrégularité de Mistral lui-même, sans preuve directe. Un
test payant chez nous ne la distinguerait pas de notre charge à un prix raisonnable (section 6) : mieux vaut la suivre
en prod, gratuitement.

## 1. Coût d'une question

**Établi** (83 tours, champ `cout_facture_usd` de chaque ligne de tour ; recalcul par modèle aux tarifs de
`src/eval/battery/config.py`, égal au centime près : 6,5561 contre 6,5561) :

| | min | médiane | moyenne | p90 | max | somme |
|---|---|---|---|---|---|---|
| Facturé (cache au tarif cache) | 0,0005 | **0,0690** | 0,0790 | **0,1447** | 0,2998 | 6,556 |
| Tarif plein | 0,0005 | 0,0908 | 0,1039 | 0,1785 | 0,3131 | 8,626 |
| Sans bascule (60 tours, hors refus du mur) | 0,0006 | 0,0527 | 0,0669 | 0,1310 | 0,2541 | 4,017 |
| Avec bascule (22 tours) | 0,0005 | 0,1138 | 0,1154 | 0,2091 | 0,2998 | 2,539 |

- Répartition : Mistral 4,50 USD (cerveau 4,46, filtre 0,037, embedding 0,0003, titres et mémoire `/v2/court` 0,0037 sur
  57 appels) ; Scaleway 2,06 USD pour 37 appels de secours aboutis.
- Cache chez Mistral : 57,5 % de l'entrée du cerveau servie en cache (1 643 008 sur 2 859 386 jetons). B683 mesurait 75 %
  en série (161 tours v2w) ; c'est la première mesure avec des conversations simultanées.
- Une bascule double environ le coût d'un tour (médiane 0,114 contre 0,053) : Scaleway ne remise pas le cache, et il
  reprend la conversation entière.

**Par famille de question.** Définition des familles : par le BESOIN de l'élève, pas par ses mots, une famille par tour ;
le classement est le mien (02/12), écrit dans `analyse.py` (`FAMILLES`), et `sortie.txt` imprime chaque question sous sa
famille pour qu'il soit relu. 67 tours ont leur question (pont du site, écart de fin 0,3 à 8,3 s), plus 4 du rejeu et 6
du mur, rapprochés par leur script (`rejeu.sh`, `mur.sh`).

| Famille | tours | coût médian | p90 | max | latence médiane | basculés | coupés |
|---|---|---|---|---|---|---|---|
| Définition courte (c'est quoi X) | 5 | 0,013 | 0,023 | 0,024 | 16 s | 0 | 0 |
| Vie pratique (argent, logement, alternance, salaire) | 11 | 0,040 | 0,090 | 0,091 | 39 s | 2 | 0 |
| Reprise de la conversation (récapitulatif) | 7 | 0,063 | 0,108 | 0,129 | 56 s | 0 | 0 |
| Démarches et stratégie (vœux, dossier, calendrier, plan B) | 6 | 0,068 | 0,161 | 0,185 | 48 s | 2 | 0 |
| Question large à plusieurs volets | 6 | 0,077 | 0,149 | 0,179 | **211 s** | 4 | **4** |
| Une formation ou un concours précis | 13 | 0,082 | 0,136 | 0,143 | 75 s | 4 | 1 |
| Chercher ou lister des formations | 18 | 0,091 | 0,186 | 0,300 | 98 s | 4 | 3 |
| Comparer ou choisir entre deux voies | 10 | 0,122 | 0,214 | 0,229 | 109 s | 4 | 1 |
| Non reliée (témoins, tour sans question relevée) | 6 | 0,039 | 0,061 | 0,072 | 40 s | 2 | 1 |
| Refusée par la limite gratuite | 1 | 0,0005 | | | 1 s | 0 | 0 |

**Établi par la console Mistral (lue par Jarvis, 02/12 ; section 5) : les appels interrompus sont facturés.** Un appel
interrompu (muet, lent, échéance) n'a aucun jeton dans le journal : 25 chez Mistral, 7 chez Scaleway. Sur la fenêtre de
la console (17h20-20h30 UTC, 79 tours), pour `zai-glm-5-3`, en jetons :

| | console | journal (appels aboutis) | écart | appels interrompus (estimation) |
|---|---|---|---|---|
| Requêtes | 216 | 192 | 24 | 25 |
| Entrée en cache | 1,58 M | 1 580 352 | 0 | |
| Entrée hors cache | 1,4 M | 1 106 507 | environ 293 000 | environ 354 000 |
| Sortie | 643 270 | 517 381 | 125 889 | au plus 143 299 |

- Le cache et l'embedding (94 requêtes, 3 270 contre 3 266 jetons) tombent juste, et les 208 requêtes de
  `mistral-small-2603` égalent les 400 réponses aboutis de Mistral du journal moins les 192 du cerveau : la fenêtre et
  la source sont les mêmes. L'écart du cerveau a la taille des appels interrompus : 24 requêtes pour 25 appels, une
  entrée du même ordre (la console arrondit à 0,1 M près, l'estimation reprend l'entrée de la demande rejouée chez
  Scaleway), une sortie sous la borne haute. Une autre source d'appels au cerveau sur la même clé dans la fenêtre n'est
  pas exclue, mais rien ne l'indique.
- **Coût manquant chez Mistral : 0,97 USD** aux tarifs de `config.py`, soit **+24 %** sur les 4,05 USD comptés pour le
  cerveau dans la fenêtre. Sur la séance, le coût moyen d'une question passe d'environ 0,079 à environ 0,091 USD, et
  davantage pour les tours basculés ou coupés. La part de Scaleway (borne haute 0,53 USD) n'est pas lue : sa console
  n'est pas encore accessible.
- La console compte en euros, au catalogue de l'organisation (1,31, 0,13 et 4,11 EUR par million pour l'entrée, le
  cache et la sortie, soit nos tarifs USD à environ 1,07). Part du moteur chez Mistral dans la fenêtre : environ
  4,73 EUR. Les « 5 EUR » lus par Matteo le 01/12 (16250) comprenaient l'animateur des élèves joués
  (`mistral-large-4-0` par Vibe, 509 requêtes, 3,25 EUR), qui n'est pas le moteur ; total de la fenêtre : 7,97 EUR.

**Ce qui n'est pas établi :**
- Des familles de 5 à 18 tours, choisies par des élèves simulés : l'ordre des familles est une indication, pas une
  mesure stable. Les familles sont un classement à la main, relisible mais pas vérifié par un second lecteur.

## 2. Où part le temps d'un tour

**Établi** (champs `latences_pipeline` et `appels` de chaque tour) :

| | sans bascule (61 tours) | avec bascule (22 tours) |
|---|---|---|
| Latence médiane | **56 s** (p90 150 s) | **175 s** (p90 211 s) |
| Filtre (mistral-small) | 0,9 % | 0,5 % |
| Appels au cerveau aboutis chez Mistral | **89,3 %** | 14,1 % |
| Appels perdus chez Mistral (muet, lent, échéance) | 7,4 % | 22,8 % (médiane 20 s par tour) |
| Appels aboutis chez Scaleway | | 40,6 % |
| Appels perdus chez Scaleway (échéance) | | 20,8 % |
| Reste : outils, vérificateur, divers | 2,4 % (médiane 1,4 s) | 1,2 % |

- **Le temps est celui du modèle**, pas du moteur : filtre 0,63 s et « reste » 1,03 s de médiane par tour, sur 82 tours.
- Un tour fait 3 appels au cerveau en médiane (p90 5, max 8). Chez Mistral (206 appels aboutis) : un appel de
  recherche (fin `tool_calls`) dure 9,9 s en médiane (p90 36 s), un appel de rédaction (fin `stop`) 27 s (p90 67 s).
- **91,4 % des jetons écrits par le modèle sont de la réflexion** (525 537 sur 574 996 chez Mistral ; 90,2 % chez
  Scaleway). Sortie médiane par appel : 1 354 jetons, p90 7 853, max 27 241.
- Mistral démarre vite et écrit vite quand il répond : premier octet 1,2 s en médiane (p90 6,4 s), débit 168 jetons par
  seconde après le premier octet. La lenteur vient donc de la **quantité** de réflexion et du **nombre d'appels
  successifs**, pas du débit.
- Avec bascule : le temps perdu chez Mistral avant de basculer (15 s au minimum pour un silence, 27 à 108 s pour une
  lenteur), puis Scaleway reprend la demande entière, sans cache. Ses appels aboutis ont un premier octet de 0,9 s et un
  débit de 127 jetons par seconde.

**Ce qui n'est pas établi :** la part du temps où l'élève voit quelque chose (phrases d'attente) contre celle où il ne
voit rien. Le journal ne la porte pas ; les captures du pont (`attente`) la portent pour les 66 questions des séances,
non lues ici.

## 3. Pourquoi on passe sur le secours

**Ce que dit le code de `main`** (`src/api/cerveau.py`, `src/api/flux_mistral.py`, `src/api/flux_scaleway.py`, lus le
02/12 à b0f867ba) : le cerveau est servi par Mistral (`zai-glm-5-3`), Scaleway en secours (`glm-5.3`). Un appel bascule
chez Scaleway sur :
- **muet** (`FournisseurMuet`) : aucun octet pendant 15 s (`SILENCE_S`), avant le premier octet ou entre deux morceaux ;
- **lent** (`FournisseurLent`) : moins de 20 jetons par seconde sur 20 s de temps actif, ou moins de 10 sur 60 s réelles ;
- un statut HTTP de `STATUTS_BASCULE` (401, 402, 403, 404, 410, 423, 429), un 5xx, ou une erreur réseau.

Jamais sur un dépassement de temps (règle P1). Muet et lent sont **collants** : le reste du tour va chez Scaleway (B685).

**Établi, raison de chaque bascule** (champs `appels[].echec` et `motif`) : 22 tours basculés sur 83. Échecs chez
Mistral :

| Motif | appels | durée perdue |
|---|---|---|
| Muet sans aucun octet (la demande acceptée, rien ne vient) | 11 | 15,0 s chacun |
| Muet après avoir commencé (le flux s'arrête 15 s) | 5 | 25 à 72 s (médiane 47 s) |
| Lent (débit sous le minimum) | 6 | 27 à 108 s (médiane 38 s) |
| Échéance de 210 s atteinte chez Mistral (P1, pas de bascule) | 3 | 9, 90 et 210 s |

- **Aucun 429 ni aucune erreur 5xx** dans les appels du tour (0 échec de type `HTTP`) ; dans tout le journal, une seule
  réponse non 200 de Mistral, un 503 sur `GET /v1/models` (contrôle de santé de la clé) à 22h36, après la séance.
  **Aucune bascule n'est donc venue d'un refus pour excès de trafic** : toutes viennent d'un Mistral qui a accepté la
  demande puis s'est tu ou a ralenti.
- Les 37 appels servis par Scaleway portent leur motif : 14 « muet », 4 « lent », et 19 « collant » (les appels suivants
  du même tour).
- **10 tours coupés à l'échéance de 210 s**, dont 7 passés par Scaleway. Les 7 se terminent tous par Scaleway encore en
  train d'écrire à l'échéance (`ReadTimeout`), après un appel perdu de 15 à 108 s chez Mistral. Les 3 autres n'ont jamais
  quitté Mistral : un appel unique qui a écrit pendant 210 s sans finir (n=62), 6 appels sans panne qui ont épuisé le
  temps : 5 appels aboutis puis un 6e coupé (n=43) ; 3 longs appels, le dernier coupé (n=64). Séquences complètes : `sortie.txt`, section 3.

**Débit autorisé par le contrat Mistral, lu par Jarvis dans la console, 02/12** (`https://admin.mistral.ai/plateforme/limits`,
région Global) : `zai-glm-5-3` **32 000 000 jetons par minute et 66,67 requêtes par seconde** ; `mistral-small-2603`
2 000 000 et 33,33 ; `mistral-embed-2312` 20 000 000 et 24. La documentation publique (`https://docs.mistral.ai/deployment/ai-studio/tier/`,
relue le 02/12) dit seulement que ces limites sont fixées par organisation et par modèle, et ne documente pas le code
renvoyé au dépassement. Ce qu'on a envoyé au plus fort : 10 appels au cerveau et 162 788
jetons (entrée et sortie) dans une même minute ; au plus 4 réponses de Mistral journalisées dans une même seconde et 16 dans une même minute (toutes routes, filtre et embedding compris). **Soit 0,5 % de la
limite en jetons et environ 6 % en requêtes par seconde : notre trafic est loin de la limite du compte.** (Au passage : GLM 5.3 n'est pas dans le tableau des
dépréciations de la page des modèles ; c'est GLM 5.2 qui y est retiré le 31/10, avec GLM 5.3 comme remplaçant.)

**Ce qui n'est pas établi :**
- **La cause des silences et des lenteurs de Mistral.** Notre limite de compte est écartée : 0 réponse 429, et un pic
  à 0,5 % de la limite en jetons. Il reste une capacité irrégulière de Mistral pour ce modèle tiers ce soir-là
  (section 4), compatible avec tout le journal mais sans preuve directe. Pour l'appuyer, gratuit : la page d'état de
  Mistral pour le 01/12 au soir (non lue).
- Pourquoi Scaleway a écrit jusqu'à l'échéance dans 7 tours : il reprend la demande entière, sans cache, avec ce qui
  reste du temps (de 3 à 195 s) ; ses appels aboutis du soir vont de 0,9 à 139 s. Le journal ne distingue pas un
  Scaleway lent d'un Scaleway qui réfléchit longtemps : il n'a pas de contrôle de débit (B708).

## 4. Élèves en même temps, bascules et coupures

**Établi** (heures de début reconstituées : fin du tour moins `latence_s` ; fenêtre d'un appel = début du tour + filtre +
appels précédents, le « reste » de 1 s étant ignoré) :
- **La charge du test était faible.** La file des séances (`file.sh`) en lançait **2 à la fois** (`xargs -P 2`, mémoire
  du poste). Au plus **3 tours simultanés** sur toute la soirée (témoins ou mur par-dessus), au plus 2 autres appels au
  cerveau en cours au départ d'un appel. En moyenne sur 10 minutes : 0,1 à 1,4 élève servi à la fois.
- **Mistral a calé même seul.** Taux d'appels muets ou lents selon le nombre d'autres tours en cours au départ :

| Autres tours en cours | appels Mistral | muets ou lents | durée médiane des aboutis | débit médian |
|---|---|---|---|---|
| 0 | 121 | 8 (6,6 %) | 11,8 s | 178 jetons/s |
| 1 | 93 | 12 (12,9 %) | 15,1 s | 166 jetons/s |
| 2 | 17 | 2 (11,8 %) | 6,5 s | 127 jetons/s |

  Test exact de Fisher, seul (8/121) contre accompagné (14/110) : **p = 0,12**. Sur 24 tours joués seuls, 2 ont basculé
  et ont été coupés à 210 s (n=3 à 18h22, n=17 à 18h53).
- **Les incidents sont groupés dans le temps**, de 18h22 à 20h16 UTC (19h22 à 21h16 à Paris), et ne suivent pas la
  charge : la tranche de 18h40 compte 3 pannes avec 1,0 élève en moyenne, celle de 19h30 une seule avec 1,4. Les 11
  tours lancés après 20h20 (mur, fin de la séance d'Hugo, rejeu ; 0,1 à 0,6 élève en moyenne) n'ont eu aucune panne.
- **Le rejeu de Jarvis** (20h39-20h47, un élève à la fois) a reposé 4 questions perdues ou proches : 111, 70, 85 et
  145 s, sans bascule. Il montre que ces questions aboutissent seules à cette heure-là. Il ne montre pas que la charge
  les avait fait échouer : à 20h39, Mistral n'avait plus eu de panne depuis 20h16, et rien ne distingue « seul » de
  « plus tard dans la soirée ».

**Ce qui n'est pas établi :**
- **Que le nombre d'élèves a gêné le test.** L'écart de 6,6 % à 12,9 % peut venir du hasard (p = 0,12). Le tableau par
  tour (2 basculés sur 24 tours seuls, 20 sur 59 accompagnés) va dans le même sens, mais il est biaisé : un tour qui
  bascule dure plus longtemps, donc chevauche plus d'autres tours. Il ne dit pas le sens de la cause.
- Ce qui se passerait à 10 ou 30 élèves (une classe) : jamais approché, rien dans ce journal.
- **Pour l'établir** : il faudrait jouer les mêmes questions, à la même heure, seules et en parallèle (section 6).

## 5. Leviers, chiffrés, NON tranchés

Liste pour décision de Matteo. Aucun n'est codé ni proposé comme acquis.

| Levier | Ce que le journal en dit | Ce qui manque |
|---|---|---|
| Page d'état de Mistral du 01/12 au soir | Gratuit ; la limite du compte est lue (0,5 % atteint) | Non lue |
| Questions larges : demander de préciser, ou découper | 6 sur 6 à 191 s ou plus, 4 coupées (B819) | Effet d'une relance sur la qualité, non mesuré |
| Moins de réflexion par appel | 91 % de la sortie est de la réflexion ; chez Mistral `reasoning_effort=low` raisonne autant que le défaut (sonde du 26/10, `docs/vitesse/lot1/sondes/repli_mistral.json`) | Un levier qui marche chez Mistral n'est pas connu |
| Moins d'appels par tour | 3 appels en médiane, une recherche = 9,9 s, une rédaction = 27 s | Une architecture en un seul appel existe en branche (`feat/archi-un-coup`), non lue ici |
| Seuil de silence plus court (15 s) | Gagnerait au plus 5 s sur 11 muets sans octet ; mais 11 appels aboutis sur 206 ont eu un premier octet au-delà de 10 s (max 14,9 s) : ils seraient coupés à tort (B824) | |
| Échéance plus longue que 210 s | 7 coupures sur 10 sont Scaleway en train d'écrire | Le temps qu'il lui aurait fallu, inconnu |
| Scaleway principal | Premier octet 0,9 s, aucun muet ce soir-là ; coût 0,106 contre 0,042 USD par question (B683) | Sa régularité sous charge, non mesurée (B113) |

## 6. Verdict : faut-il un banc payant ?

**Non.** Le coût, la décomposition du temps et la raison de chaque bascule sont établis par le journal. Les deux lectures
gratuites (console Mistral, lues par Jarvis le 02/12) ont comblé les deux trous :
1. **La limite du compte n'est pas en cause** : 32 000 000 jetons par minute pour `zai-glm-5-3`, notre pic en a
   envoyé 162 788 (0,5 %) ; aucune réponse 429. Même dix fois la charge du 01/12 (une classe, extrapolation linéaire non
   mesurée) en resterait à environ 5 %.
2. **Les appels interrompus sont facturés** : l'écart entre la console et le journal a leur taille (section 1), +24 %
   sur le cerveau chez Mistral.

**Ce que ça change à l'avis du premier envoi.** La première version de ce rapport gardait un banc de charge « à décider
après les deux lectures », au cas où une limite basse du compte expliquerait les pannes. Elle ne les explique pas. Les
pannes du 01/12 sont alors celles de Mistral lui-même (silences et lenteurs, même quand une seule question tournait). Un
banc joué chez nous mesurerait surtout la variabilité de Mistral à l'heure du banc : il ne la distinguerait pas de
l'effet de notre charge, sauf à jouer les deux bras entrelacés à la même heure, sur un grand nombre d'appels. Pour
l'effet faible observé (6,6 % contre 12,9 % de pannes, puissance 80 %, risque 5 %), il faudrait environ 365 appels par
bras, soit 240 tours : environ 22 USD au coût réel moyen de 0,091 USD. Le plus court qui ait un sens (10 élèves
simultanés contre un par un, 120 tours) coûterait environ 11 USD ; à 5 élèves (60 tours), environ 5,5 USD. Les deux
dépassent le plafond de 5 USD, et ne verraient qu'un effet fort.

**Ce qui répondrait mieux, sans banc** : relever en prod, tour par tour, les silences et lenteurs de Mistral (le journal
les porte déjà : B822), et lire la page d'état de Mistral aux heures des pannes. Si Matteo veut une décision de
fournisseur, la question devient « Mistral régulier ou non pour ce modèle tiers », qui se lit sur la durée, pas sur un
banc d'une heure.

## 7. Backlog

Ouverts par ce lot dans `docs/couverture/BACKLOG.md` (numéros confirmés par Jarvis le 02/12) : B819 (questions larges),
B820 (coût non compté des appels interrompus ; facturés, établi par la console), B821 (limite du contrat Mistral ;
fermé par la lecture de la console), B822 (Mistral muet ou lent même seul ; notre limite écartée), B823 (Scaleway
jusqu'à l'échéance après bascule), B824 (marge du seuil de silence). Chaque ligne porte sa mesure, prise dans ce
rapport.
