# Lot 2, conception : la règle du secours et les questions larges

Ordre 2026-12-02-2103 (Jarvis, sur décision de Matteo 16370 : deux propositions chiffrées sans coder, il tranche sur
pièces). Claudette 1, 02/12/2026. Aucun code du moteur modifié, aucun appel payant.

Sources :
- le journal Railway du 01/12 et son analyse, fusionnés par la PR #380 (`results/capacite/2026-12-02-lecture-journal-01-12/`) ;
- le rejeu sur le papier de ce lot, gratuit et hors ligne : `rejeu_papier.py`, sortie dans `rejeu_papier_sortie.txt`.
  Commande : `python3 -I docs/fiabilite/lot2-secours/rejeu_papier.py`. La sortie se reproduit à l'identique ;
- le code de `main` au commit b017ee24 ;
- une recherche de l'existant dans le dépôt et ses branches, dont les points qui portent une décision ont été relus à
  la source.

Ce qui n'est pas mesuré est écrit « supposé ». Une estimation dit l'hypothèse qui la porte.

## 0. Résumé pour Matteo

**Ce que montre la soirée du 01/12.** 22 questions sont passées sur le secours, et 7 d'entre elles se sont arrêtées
avant la fin. Mais ce n'est pas le secours qui fait perdre ces questions. Dans 4 cas, la réponse était partie pour
être beaucoup trop longue : le secours écrivait encore au bout de 89 à 195 secondes. Mistral aurait probablement fait
pareil, sans que ce soit mesuré. Les questions perdues viennent donc surtout des questions trop longues, c'est le deuxième sujet.

**Décision 1 : quand passer sur le secours.**
- Option 1 : quand Mistral se tait ou traîne, lui redemander une fois. Le secours ne sert que s'il échoue une
  deuxième fois.
- Option 2 : ne passer sur le secours que si Mistral ne répond pas du tout. S'il écrit lentement, on l'attend.
- Option 3 : en plus, ne plus lancer le secours quand il reste moins d'une minute.

Chiffré sur les 22 questions du 01/12, si la deuxième demande à Mistral marche 3 fois sur 4 :
- l'option 1 fait passer le temps de réponse habituel de 175 à 150 secondes ;
- elle coûte un quart de moins (1,54 au lieu de 2,06 USD) ;
- elle ne sauve aucune question perdue.

Si la deuxième demande échoue aussi, la question attend au moins 15 secondes de plus.

L'option 2 ferait perdre des questions. Sur les 6 cas où Mistral écrivait lentement, il aurait fallu de 5 minutes à
plus d'une heure pour finir. 3 de ces questions ont eu leur réponse seulement grâce au secours.

L'option 3 ne change presque rien. Sur les 7 fois où le secours a été coupé, elle n'en aurait évité que 3. Ces élèves
auraient eu le message d'excuse environ 50 secondes plus tôt, mais toujours pas de réponse.

**Ma recommandation : l'option 1.** Elle suit ta règle : le secours sert quand Mistral est vraiment en panne. Un
interrupteur permet de l'éteindre sans toucher au code. On ne sait pas encore si Mistral repart quand on le relance
lui-même. C'est l'option elle-même, une fois en place, qui le mesurera, sans dépense en plus.

**Décision 2 : les questions qui demandent plusieurs choses à la fois.**
- Option A : demander à l'élève par quoi commencer.
- Option B : répondre à la première partie, puis proposer la suite.
- Option C : quand le temps presse, arrêter de chercher et répondre avec ce qu'on a trouvé, en disant ce qui n'a pas
  été vérifié.

Les options A et B demandent de reconnaître ces questions à l'arrivée, et rien de ce qu'on a mesuré ne les distingue
bien. L'option C ne demande de rien reconnaître : c'est l'horloge qui la déclenche.

Sur les 10 questions arrêtées le 01/12, 7 avaient déjà de quoi répondre au moment où il aurait fallu commencer à
écrire. Ces élèves ont reçu « je n'ai pas pu terminer » ou une simple liste de fiches. Le risque : 11 autres
questions, qui ont eu leur réponse en plus de 2 min 23, auraient reçu une réponse écrite plus tôt, donc peut-être
moins complète.

**Ma recommandation : l'option C.** On ne garde A ou B que si un essai à 4 centimes montre qu'on sait reconnaître ces
questions.

## 1. Sujet A : la règle du secours

### 1.1 Déjà fait ailleurs ?

**Aucune étude n'a porté sur une relance de Mistral avant de basculer.**

- B685 a comparé trois façons de reconnaître un Mistral lent, toutes avec bascule
  (`docs/fiabilite/b685/MESURE.md`, section 3) :
  - un plafond de temps par appel : rejeté, il coupait 13 réflexions normales sur 20 à 60 s ;
  - le silence seul : nécessaire, pas suffisant ;
  - un débit minimal avec le silence : retenu.
- La bascule collante tient à une lenteur qui a duré 25 min le 24/11, avec jusqu'à trois appels lents dans une même
  question (`src/api/cerveau.py`, lignes 17 à 22).
- La règle P1 interdit de rejouer un dépassement de temps chez le même fournisseur ou chez l'autre
  (`docs/fiabilite/b172/CONTRAT-P1-amendement.md`, lignes 9 à 11).
  - Fondement, lot C du 26/09 (`docs/cerveau/lotC/CONTRAT-lotC.md`, lignes 59 à 75) : 3 tours rejoués à l'identique,
    tous sans réponse.
  - Au rejeu du banc entier, un tour est retombé en panne et un autre a répondu en 49,9 s. « Même demande, même
    emballement » reste donc une tendance, pas une loi.
- Le seul retour vers Mistral existant vient après un échec du secours : le collant est levé, et le nouvel essai du
  pipeline retente Mistral (`src/api/cerveau.py`, lignes 250 à 257). Il n'est pas mesuré.
- Sondes existantes : `docs/fiabilite/b685/sonde/` mesure la forme du flux, pas une relance. Elle est réutilisable
  pour la sonde de la section 1.5.
- Lignes du backlog en lien : B172, B179, B366, B683, B685, B701, B705 (aucune `prompt_cache_key` envoyée), B707, B708,
  B709, et B819 à B824 ouvertes le 02/12.

### 1.2 État actuel (code de `main`, b017ee24)

**Ordre des fournisseurs.**
- Le cerveau va chez Mistral (`zai-glm-5-3`), le secours chez Scaleway (`glm-5.3`).
- Le filtre et l'embedding restent toujours chez Mistral (`src/api/cerveau.py`, lignes 208 à 211).

**Déclencheurs de bascule** (`doit_basculer`, lignes 152 à 166) :
- Mistral muet : aucun octet pendant 15 s, au début ou en cours d'écriture (`SILENCE_S`).
- Mistral lent (`src/api/flux_mistral.py`, lignes 54 à 83) :
  - moins de 20 jetons par seconde sur 20 s de temps actif ;
  - ou moins de 10 jetons par seconde sur 60 s réelles.
- Refus HTTP 401, 402, 403, 404, 410, 423, 429 ou 5xx, et erreur réseau.
- Jamais sur un dépassement de temps (P1), ni sur un 400 ou un 422.

**Après la bascule.**
- Bascule collante : après un muet ou un lent, tout le reste du tour va chez Scaleway, sans réessayer Mistral (lignes
  216 à 219 et 238).
- Les refus HTTP et réseau basculent appel par appel.
- Le secours reçoit ce qui reste du délai de l'appel (lignes 242 à 246).
- Si le secours échoue autrement que par un dépassement, le collant est levé et le pipeline refait un essai, chez
  Mistral (`src/v2/pipeline.py`, lignes 378 à 385 : 3 essais, attentes de 5 puis 10 s).

**Ce que coupe l'échéance de 210 s** (`ORIENTIA_ECHEANCE_S` en prod).
- L'horloge part au début du tour, filtre compris. Chaque appel est borné à ce qui reste (`src/v2/pipeline.py`,
  lignes 350 à 355).
- Un dépassement lève `Echeance` (lignes 375 et 376), et `_secours` rend l'un des deux textes suivants (lignes 896 à
  919) :
  - « fiches » : « Je n'ai pas pu terminer ma réponse à temps. Voici ce que j'ai déjà vérifié dans les données
    officielles : », puis au plus 8 fiches lues, puis la phrase de fin ;
  - « vide » : « Je n'ai pas pu terminer ma réponse à temps. Repose-moi la question, ou précise-la (une formation, une
    ville), et je reprends. »
- Le 01/12, sur 10 tours coupés : 6 « vide » et 4 « fiches ».

### 1.3 Les 22 bascules du 01/12

Détail tour par tour : `rejeu_papier_sortie.txt`, section 2.

| motif | tours | perdu chez Mistral avant de basculer (p50) | durée du tour (p50) | coupés |
|---|---|---|---|---|
| muet, aucun octet | 11 | 15 s | 106 s | 1 |
| muet en écrivant | 5 | 47 s | 211 s | 3 |
| lent | 6 | 38 s | 204 s | 3 |

**Constantes mesurées sur les appels aboutis du journal** (section 1 de la sortie) :
- Mistral écrit à 168 jetons par seconde, Scaleway à 127 ; premier octet 1,22 s chez Mistral, 0,92 s chez Scaleway.
- Un appel qui suit un appel abouti du même tour a 81 % de son entrée en cache chez Mistral. Scaleway n'a pas de tarif
  cache dans `config.py`.
- Un appel interrompu est facturé sans cache. Mesure : la console et le journal ont la même entrée en cache, à
  l'arrondi de la console près, alors que les 25 appels interrompus en auraient eu environ 287 000 au taux normal.
  Source : rapport #380, section 1.

Tours coupés : 7 sur 22 basculés, contre 3 sur 60 non basculés. Les 7 coupés pendant le secours se répartissent
ainsi :
- **4 emballements** (n=3, 12, 14, 51) : Scaleway écrivait depuis 89 à 195 s, au-delà du p90 d'une rédaction chez lui
  (89 s) ;
- **3 coupés faute de temps** (n=17, 21, 68) : leur appel a été coupé après 56 s, 3 s et 51 s.

### 1.4 Les options, rejouées sur les 22 bascules

**Hypothèses du rejeu** (section 4 de la sortie) :
- La durée d'un appel chez Mistral est estimée par premier octet + sortie / débit. Sur les 206 appels aboutis, le
  rapport entre la durée réelle et l'estimation va de 0,87 à 1,51 entre p25 et p75 (médiane 1,06).
- Le travail rendu par Scaleway est celui que Mistral aurait fait : même demande, même modèle.
- Un emballement chez Scaleway se reproduit chez Mistral (P1, supposé).
- Un appel coupé faute de temps a une taille inconnue : on lui donne une rédaction médiane chez Mistral (27 s), et son
  issue est notée « incertain ».
- Cache d'une relance : celui d'un appel suivant (81 %), supposé.

**Option 1 : relancer Mistral une fois, puis basculer.** Sur un muet ou un lent, le même appel repart une fois chez
Mistral. S'il échoue encore, le reste du tour va chez Scaleway, comme aujourd'hui. Les refus HTTP et réseau, qui sont
des pannes franches, basculent tout de suite (aucun le 01/12).

| relance réussie | durée p50 des 22 tours | coupés ou incertains | coût du reste du tour |
|---|---|---|---|
| aujourd'hui | 175 s | 7 coupés | 2,06 USD chez Scaleway |
| 50 % du temps | 166 s | 7,5 | 1,82 USD |
| 75 % du temps | 150 s | 7,2 | 1,54 USD |
| 86 % du temps | 145 s | 7,1 | 1,41 USD |

**Où l'option 1 gagne, si la relance réussit :**

| motif | durée p50 avec relance | aujourd'hui | issues avec relance |
|---|---|---|---|
| muet, aucun octet | 102 s | 106 s | 10 réponses, 1 emballement |
| muet en écrivant | 171 s | 211 s | 2 réponses, 2 emballements, 1 incertain |
| lent | 158 s | 204 s | 3 réponses, 1 emballement, 2 incertains |

Le gain vient des pannes en cours d'écriture. Le secours y refait tout depuis le début, plus lentement que Mistral en
bonne santé, et sans cache.

**Prix d'une relance ratée.**
- Il faut au moins un nouveau silence de 15 s pour la juger, ou une fenêtre de 20 s actives pour un lent.
- Plus, si Mistral écrit avant de ralentir : la première perte valait 38 à 47 s en médiane pour ces motifs.
- Un appel raté est facturé, sans cache.

**Les questions perdues ne bougent pas** : les 4 emballements restent coupés (supposé), et les 3 coupés faute de temps
deviennent « incertains ». L'option 1 rend le secours plus rare et moins cher, elle ne sauve pas de questions.

**Option 2 : secours réservé aux vraies pannes.** On bascule sur un refus HTTP, une erreur réseau, ou aucun octet en
15 s. Un Mistral qui écrit lentement, ou qui se tait en cours d'écriture, est attendu.
- Les 11 « muets sans aucun octet » basculent comme aujourd'hui.
- **Lents** : au débit lu au moment de la bascule (caractères de la dernière fenêtre / 3,87 / 20), et pour le travail
  que Scaleway a rendu à la place :

| tour | débit | fin estimée | aujourd'hui |
|---|---|---|---|
| n=20 | 6,0 jetons/s | vers 578 s | répondu en 198 s |
| n=21 | 2,9 jetons/s | vers 4 149 s | coupé |
| n=59 | 15,4 jetons/s | vers 710 s | répondu en 191 s |
| n=69 | 12,6 jetons/s | vers 279 s | répondu en 142 s |
| n=14 et n=68 | 19,9 et 2,7 jetons/s | travail inconnu, le secours a été coupé | coupés |

- **Muets en cours d'écriture** : la reprise est inconnue, le journal coupe l'appel. Le seul témoin d'une attente
  sans bascule va dans le mauvais sens : les 3 appels Mistral laissés aller jusqu'à l'échéance (n=43, 62, 64) ont tous
  fini coupés.
- Bilan : au moins 3 questions répondues le 01/12 grâce au secours (n=20, 59, 69) finiraient coupées, et 2 autres
  (n=38, 67) deviennent incertaines. **Rejetée par la mesure.**

**Option 3 : garde de temps, plus de secours quand il reste moins d'une minute.**
- Début des appels Scaleway coupés : avec 154, 96, 143, 56, 4, 194 et 51 s devant eux (section 4 de la sortie).
  Seuls n=17, 21 et 68 seraient touchés, tous les trois coupés de toute façon.
- Effet : ces 3 élèves auraient reçu le message de secours environ 50 s plus tôt, et 3 appels payés pour rien seraient
  évités (leur facturation chez Scaleway n'est pas lue : console Scaleway pas encore accessible).
- Aucun appel Scaleway abouti n'a démarré avec moins de 44 s devant lui (n=21, 40 s d'appel).
- Gain faible, risque faible. **Complément possible, pas une option à elle seule.**

### 1.5 Mistral repart-il ? Ce que le journal établit et n'établit pas

**Établi.** Le moteur ne relance jamais Mistral sur la même demande après un muet ou un lent. Le journal du 01/12 n'a
donc aucune relance directe à lire.

**Approché, sans plus.** Ce sont les appels d'AUTRES tours partis juste après la fin d'une panne (section 3 de la
sortie) :

| fenêtre après la fin d'une panne | appels d'autres tours | aboutis |
|---|---|---|
| 60 s | 12 | 9 (75 %) |
| 120 s | 37 | 32 (86 %) |
| 300 s | 182 | 166 (91 %) |

- Pendant l'épisode (18h22-20h14 UTC), 22 pannes sur 189 appels (11,6 %). Hors épisode, 0 panne sur 42 appels.
- Le premier appel abouti après chaque panne a un premier octet normal (0,98 s en médiane).

**Non établi.**
- Si la MÊME demande, renvoyée tout de suite, repart. Une demande longue peut être plus exposée qu'une demande moyenne :
  les tours basculés ont plus d'appels.
- En combien de temps elle repart.
- Si une relance profite du cache de l'appel précédent (supposé, comme pour un appel suivant).

**La mesure la moins chère.**
1. **Gratuite, si l'option 1 est retenue** : chaque relance est inscrite au journal du tour (relance, issue, premier
   octet). Le premier épisode de pannes la mesure à zéro dépense en plus. Il faut du trafic, et il n'y en a pas
   aujourd'hui.
2. **Payante, à demander et non lancée : une sonde de relance.**
   - Méthode : une demande type du moteur (entrée de 9 500 jetons, environ 1 000 en sortie, la médiane d'un appel de
     recherche) envoyée en flux à Mistral, une par minute, avec les détecteurs de `flux_mistral.py`. À chaque panne,
     la même demande est relancée tout de suite.
   - Coût par appel : 0,008 à 0,018 USD selon le cache.
   - Plafond proposé : 3 USD, soit environ 180 à 370 appels, ou 3 à 6 heures.
   - Elle ne mesure rien hors d'un épisode : le 01/12, 0 panne sur 42 appels en dehors.
   - Réutilise la sonde de B685 (`docs/fiabilite/b685/sonde/`).

### 1.6 Recommandation, ampleur, test, retour arrière

**Recommandation : option 1**, sans l'option 3 pour l'instant.
- Avec une relance réussie à 75 %, le temps de réponse médian des tours touchés descend de 175 à 150 s.
- Leur coût baisse d'un quart.
- Le secours redevient ce que Matteo en attend : une roue de secours pour un Mistral vraiment en panne.

**Ampleur du code** (ordre de grandeur, pour mémoire, à ne pas faire avant décision) :

| fichier | changement | taille |
|---|---|---|
| `src/api/cerveau.py`, `_ChatCerveau.complete` | une relance du principal sur `collante(e)` ; le collant n'est posé qu'à la 2e panne du même appel ; entrée `relance` au journal | environ 40 lignes |
| `/health` | bloc `relance` | environ 5 lignes |
| tests | 6 tests | environ 150 lignes |

- Réglage `ORIENTIA_CERVEAU_RELANCE` (1 par défaut, 0 pour revenir à aujourd'hui).
- Aucun changement de `src/v2` : `src_v2_sha` ne bouge pas. Le changement ne se voit qu'au commit servi, et au bloc
  `relance` de `/health`.

**Plan de test.** Faux SDK et horloge simulée, cas à couvrir :
- muet puis relance réussie : aucun appel Scaleway ;
- muet puis muet : Scaleway, et collant posé ;
- lent puis réussite ;
- refus 503 : Scaleway tout de suite, sans relance ;
- dépassement de temps : ni relance ni bascule (P1) ;
- une seule relance par appel, pas une par tour.

**Témoins de sabotage** (levier `ORIENTIA_SABOTAGE_CERVEAU`, liste `SABOTAGES` de `cerveau.py`) :
- `relance_absente` doit faire rougir le premier cas ;
- `relance_sans_borne` doit faire rougir le deuxième.

**Retour arrière.**
- Sans code : `ORIENTIA_CERVEAU_RELANCE=0`. Attention, changer une variable Railway redéploie le dernier commit de
  `main`, pas l'image en cours.
- Avec code : revert de la fusion.

## 2. Sujet B : les questions larges

### 2.1 Déjà fait ailleurs ?

- **Consigne servie (v12)** : « Quand la question est vague, réponds d'abord, puis pose au plus 2 questions »
  (`docs/cerveau/v2/prompt_conseiller_v12.txt`, lignes 52 à 55).
  - Rien sur une question précise à plusieurs volets.
  - La ligne 67 pousse à « cherche[r] et lis[re] tout ce qui répond à la question » avant d'écrire : c'est ce qui
    allonge ces tours.
- **Rédiger quand on ne peut plus chercher** : `MESSAGE_FIN` et `MESSAGE_PLAFOND` (`src/v2/pipeline.py`, lignes 63 à
  72) font déjà rédiger le modèle quand il a épuisé ses 6 recherches. Le mécanisme de C ci-dessous est celui-là,
  déclenché par l'horloge au lieu du compteur.
- **B149** (fermé, 26/10) : un plafond de sortie FIXE avec repli a causé 11 des 16 échéances d'un banc, parce que
  « couper jette le raisonnement déjà payé et attendu ». Son action propose « un plafond relié au temps restant plutôt
  que fixe ». C'est l'option C.
  - Leçon gardée : ne couper qu'au moment où le tour finirait sinon en échéance, et ne jamais couper une rédaction en
    cours.
  - Chez Mistral, l'effort `low` raisonne autant (B148) : la rédaction forcée a besoin de son temps entier.
- **Découper une question** : `QueryReformuler` (v1, retiré) faisait 4,4 sous-questions en moyenne pour 13,97 s de
  latence, jugé « trop lent pour UX user-facing prod » (`docs/archive/SPRINT2_QUERY_REFORMULER_VERDICT.md`).
- **Aucun mécanisme de réponse en plusieurs temps** dans `src/v2`.

### 2.2 Les 6 cas du 01/12

Section 5 de la sortie. 4 sur 6 coupés « vide ». Coût compté p50 0,077 USD, max 0,179, appels interrompus non comptés.

| tour | durée | issue | outils | ce qui s'est passé |
|---|---|---|---|---|
| 12 | 211 s | coupé, vide | 9 | 2 appels de recherche, puis Mistral muet en écrivant, puis Scaleway écrit 89 s jusqu'à l'échéance |
| 14 | 210 s | coupé, vide | 8 | reprise par le bouton « Reprendre la question » : 2 recherches, Mistral lent, Scaleway 142 s jusqu'à l'échéance |
| 20 | 198 s | réponse | 8 | Mistral lent au 1er appel, tout le tour chez Scaleway, rédaction de 83 s |
| 59 | 191 s | réponse | 7 | 2 recherches dont une de 53 s, Mistral lent, rédaction Scaleway de 85 s |
| 62 | 211 s | coupé, vide | 0 | un seul appel Mistral qui raisonne 210 s sans rien rendre (emballement) |
| 64 | 211 s | coupé, vide | 8 | 2 recherches de 58 et 61 s (10 114 et 9 666 jetons de raisonnement), 3e appel coupé |

Le temps passe dans la réflexion du modèle à chaque appel, et dans le nombre d'appels. Pas dans les outils.

### 2.3 Les reconnaître, par mécanisme

**Signaux mesurés sur les 83 tours :**
- **Nombre d'outils, connu seulement en cours de tour** :

| outils | tours | dont larges | coupés |
|---|---|---|---|
| 7 ou plus | 18 | 5 | 7 |
| 8 ou plus | 11 | 4 | 5 |

  Un bon signal de tour long, mais il arrive trop tard pour demander à l'élève, et il ne dit pas « plusieurs volets ».
- **Raisonnement du premier appel** : larges 1 416 à 10 114 jetons, autres jusqu'à 7 769 (p90 3 605). Il ne les
  sépare pas.
- **Points d'interrogation, pour mémoire seulement** : larges 0 à 3, et 8 autres questions sur 61 en ont 2 ou plus. Ce
  n'est pas un mécanisme : un mot ou une ponctuation dans la question.
- **À l'entrée, un champ structuré du filtre** (`mistral-small`, déjà appelé à chaque question) : « nombre de demandes
  distinctes ».
  - C'est un mécanisme : une sortie typée et lue par le code, pas une phrase ajoutée à la consigne du cerveau.
  - Sa justesse n'est pas mesurée.
  - Mesure : le filtre rejoué sur les 83 questions, environ 2 900 jetons d'entrée par appel, soit **environ 0,04 USD**.
    À demander, non lancée.
  - Piège : un geste « Reprendre la question » (n=14) arrive sans le texte de la question. Le champ devrait lire la
    question reprise.
- **Par l'horloge** : l'option C n'a besoin de rien reconnaître. Elle agit sur tout tour qui va manquer de temps,
  large, emballé ou ralenti.

### 2.4 Options, effet et risque pour l'élève

**Option A : demander de préciser.** Le filtre voit plusieurs demandes. Le cerveau répond en une phrase sur l'ensemble
et demande par quoi commencer. Exemple de texte lu par l'élève : « Tu me demandes deux choses : si tu peux encore
tenter kiné, et quelles formations avec l'anglais près de Sceaux. On commence par laquelle ? »
- Effet : une réponse en quelques secondes au lieu de 191 à 211 s ; plus de coupure « vide » pour les 6 cas, si le
  filtre les reconnaît.
- Risque :
  - un aller-retour imposé ;
  - un élève qui a tout dit et à qui on redemande ;
  - un faux positif sur une question normale, qui gagne un aller-retour inutile.
  - Précision et rappel inconnus (mesure à 0,04 USD).

**Option B : répondre à la première partie, puis proposer la suite.** Même reconnaissance que A. Le cerveau répond
entièrement au premier volet et termine par la suite proposée.
- Effet : moitié moins de recherches par tour (supposé), donc des tours ramenés vers la médiane des questions simples
  (56 s sans bascule).
- Risque : la partie traitée d'abord n'est peut-être pas celle que l'élève voulait. Mêmes inconnues de reconnaissance.

**Option C : répondre à temps, en plusieurs temps si besoin.** À l'instant T = échéance - réserve de rédaction :
- on ne lance plus de recherche ;
- une recherche en cours est abandonnée (elle n'est pas rejouée, P1) ;
- le modèle reçoit un message du code, du même type que `MESSAGE_FIN` : rédiger maintenant avec ce qui est lu, et
  dire en une phrase ce qui n'a pas pu être vérifié ;
- une rédaction déjà en cours n'est jamais coupée ;
- si la rédaction forcée échoue, le secours d'aujourd'hui reste le dernier filet.

| réserve | T | coupés qui avaient de quoi rédiger | tours répondus qui dépassaient T |
|---|---|---|---|
| p90 d'une rédaction chez Mistral (67 s) | 143 s | 7 sur 10 | 11 |
| p50 (27 s) | 183 s | 8 sur 10 | 4 |

- Restent sans matière à T = 143 s : n=21, 51, 62 (emballement dès le premier appel). Pour eux, une réponse générale
  sans chiffres, ou le secours d'aujourd'hui.
- Effet : une réponse écrite au lieu de « Je n'ai pas pu terminer » pour 7 des 10 tours coupés.
- Risque :
  - pour les 11 tours qui ont fini après 143 s, une réponse écrite plus tôt, peut-être moins complète. Ceux dont la
    rédaction était déjà lancée à T ne sont pas touchés ; leur compte exact n'est pas dans le journal, il faut la
    trace des outils ;
  - pour l'élève, une réponse partielle qui dit ce qui manque vaut mieux qu'un renvoi « repose ta question »
    (supposé : qualité non mesurée).

### 2.5 Recommandation, ampleur, test, retour arrière

**Recommandation : option C, réserve de 67 s (T = 143 s).**
- La réserve est le p90 d'une rédaction chez Mistral, mesuré sur 57 rédactions du 01/12 : une rédaction forcée a 9
  chances sur 10 de tenir.
- Avec 27 s, elle n'en a qu'une sur deux, et une rédaction qui ne tient pas fait tout perdre.
- A et B attendent la mesure à 0,04 USD. S'ils sont retenus, ils s'ajoutent à C sans le remplacer : C reste le filet
  de tout tour long.

**Ampleur du code** (pour mémoire) :

| fichier | changement | taille |
|---|---|---|
| `src/v2/pipeline.py` | `_appel` borne une recherche à T et non à l'échéance ; `_boucle` passe en rédaction forcée à T avec un message de temps ; constante `RESERVE_REDACTION_S = 67` commentée de sa mesure | environ 60 à 80 lignes |
| `src/api/v2.py` | le journal du tour porte `redaction_forcee` | environ 5 lignes |
| tests | 6 à 8 tests, horloge simulée | environ 200 lignes |

- `src_v2_sha` change : c'est une mise en prod du moteur, avec ses témoins.

**Plan de test.** Horloge simulée et faux client, cas à couvrir :
- une recherche qui dépasserait T : rédaction forcée, aucune échéance ;
- une rédaction en cours à T : pas coupée ;
- une rédaction forcée qui échoue : secours d'aujourd'hui (« fiches » ou « vide ») ;
- un tour court : aucun changement ;
- la recherche abandonnée n'est pas rejouée.

**Témoin de sabotage** : `redaction_a_temps_absente`, dans `SABOTAGES` de `pipeline.py`. Le premier cas doit rougir
en retombant sur le secours.

**Banc éclaireur avant la prod** (payant, à demander) : les 10 questions coupées du 01/12, rejouées une fois. Environ
0,1 à 0,2 USD chacune, soit **1 à 2 USD**. Il mesure le nombre de réponses écrites contre le nombre de « vide », et la
lecture des réponses partielles.

**Retour arrière.**
- Sans code : `ORIENTIA_RESERVE_REDACTION_S=0`, qui revient à l'échéance d'aujourd'hui (réglage à prévoir dans le code).
- Avec code : revert de la fusion.

## 3. Ce qui interagit avec « moins d'allers-retours » (`feat/archi-un-coup`, PR #306 en brouillon)

La branche date du 03/11 et a plus de 700 commits de retard sur `main`.

**Avec la règle du secours :**
- La relance de l'option 1 se compte par appel, pas par tour. Sur un tour de 2,6 appels (mesure de la branche), une
  relance pèse plus lourd : l'appel « plan » conditionne tout le tour.
- Sur `main`, un modèle autre que celui du cerveau (Flash, Large 4 dans la branche) part chez Mistral sans bascule ni
  contrôle de flux (`src/api/cerveau.py`, lignes 210 et 211). La règle de secours doit couvrir chaque rôle de la
  branche avant qu'elle ne soit servie.
- Le `cerveau.py` de la branche date d'avant l'inversion et B685 : conflit certain avec `main`.

**Avec l'option C :** le temps de réserve s'applique à l'appel de rédaction de la branche. Son appel « plan », long,
peut à lui seul dépasser T. L'option C doit donc aussi borner le plan.

## 4. Mesures payantes proposées (à demander, aucune lancée)

| mesure | ce qu'elle établit | coût estimé |
|---|---|---|
| Sonde de relance Mistral (section 1.5) | la même demande repart-elle, et en combien de temps | plafond 3 USD ; rien hors d'un épisode de pannes |
| Filtre rejoué sur les 83 questions (section 2.3) | savoir reconnaître une question à plusieurs volets (options A et B) | environ 0,04 USD |
| Banc éclaireur, 10 questions coupées (section 2.5) | réponses écrites au lieu de « vide », sur le code de l'option C | 1 à 2 USD |

## 5. Backlog

Mis à jour dans `docs/couverture/BACKLOG.md` dans le même lot :
- **B825** ouvert : la reprise d'un Mistral relancé sur la même demande n'est pas mesurée.
- **B826** ouvert : 10 tours sur 83 finissent sans réponse écrite, dont 7 avaient de quoi rédiger à 143 s.
- B819, B822 et B823 renvoient à cette conception.

Numéros provisoires, à confirmer par Jarvis.
