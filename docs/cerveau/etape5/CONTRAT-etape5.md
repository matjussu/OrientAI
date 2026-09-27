# Contrat de l'étape 5 : la conversation

Version v1.1, 27/09/2026, Claudette.

v1.1 (27/09, 21h18 UTC, décision de Matteo, Telegram 10937, relayée par Jarvis, après le palier 1 et AVANT les paliers
1 bis et 2) : étape prise telle quelle, P4 non tenu et publié, pas de 2e passage du G5. Section 14.

v1 (27/09, 13h33 UTC, décisions de Matteo, Telegram 10922, relayées par Jarvis, AVANT tout code et tout appel payant) :
choix E5-1 à E5-5 = a, pas de juge, budget réduit à 13,00 USD, palier 2 réduit aux tours de la règle 3. Section 13.

v0.1 (27/09, après le recompte de Jarvis, avant tout code et tout appel payant) : recompte indépendant de Jarvis
**identique** (son code, 13h18 : traces, 176 tours, R1 à R4, continuité, écart du prompt, diff v3, « seconde »,
« Clermont », gate G5, prix relus à 13h17 UTC). La relecture des 28 signalements du profil n'est pas recomptée de son
côté. Deux corrections : E10 reformulé (1.2 et `relecture_depart.json`) ; mémoire en processus et `--workers 1` du
Dockerfile (section 8). **Gate G5 gelé** à `478edc71a643` (section 3.1), sur son accord.

v0 (27/09) : première version. Ordre `2026-09-27-1500-claudette-orientai-etape5-conversation` (décision de Matteo
du 27/09 à 15h, Telegram 10914, relayée par Jarvis). Écrit AVANT toute ligne de code et tout appel payant (section 14.1
du contrat du cerveau). Statut : **validé par Matteo (10922) avec un budget réduit, section 13 ; phase B ouverte**.

Cadre : contrat du cerveau v1.2, section 13 (étape 5 = « profil sur plusieurs messages, règle de clarification
(section 5) », gate = familles clarification et multi-tour du gate F), section 4 (profil retenu le temps de la
conversation, côté serveur, réinjecté à chaque message, rien de gardé après, ni nom, ni e-mail, ni lycée) et section 5
(la règle). Le code part de `mettre_a_jour_profil` et du pipeline de l'étape 6, pas de zéro.

## 0. En bref

- **La règle de la section 5 tient déjà presque partout sur les bancs.** Sur les 176 tours mesurés de l'étape 6
  (vertical, lot 0, gate F) : 1 tour sans réponse d'abord et avec 3 questions (E10), 0 redemande sur les 31 tours qui
  suivent un premier message, 0 perte de profil d'un tour à l'autre. Gate F : clarification 5/5, multi-tour 6/8
  fiches.
- **Les trous sont ailleurs**, et les bancs ne les voient pas :
  1. **le profil ne sait pas tout garder** : 10 informations données par l'élève ne sont pas notées. 3 n'ont aucun
     champ où aller (une région, un département, un lieu visé), 3 villes sont dites en passant (« en L1 à Lyon 3 »),
     3 envies de rester près de chez soi sont dites en mots, et 1 appel est refusé en entier à cause d'une commune
     homonyme ;
  2. **le contrat et le prompt ne disent pas la même règle 3.** Le contrat interdit une liste chiffrée quand il
     manque la zone *ou* le domaine. Le prompt, depuis la v0, ne l'interdit que quand il manque la zone *et* le
     domaine. Lu selon le contrat, 4 tours du lot 0 sont en défaut ; lu selon le prompt, aucun ;
  3. **les bancs ne testent pas une vraie conversation** : 3 messages au plus, jamais de changement d'avis, jamais
     plus de 6 messages (la fenêtre d'historique n'est jamais dépassée), jamais une zone régionale ;
  4. **l'état de la conversation n'existe que dans le lanceur** : il est rangé sous l'empreinte de l'historique, et
     perdu après une panne. Il n'y a pas encore de mémoire côté serveur par conversation, ce que la mise en prod
     demandera.
- **Correctifs proposés, tous généraux** (section 2) : un champ « zone visée » au profil ; une mise à jour partielle
  quand une valeur est refusée (et « seconde » au niveau) ; deux descriptions d'outil plus précises (commune, mobilité) ;
  une mémoire de conversation côté serveur, bornée dans le temps, rien sur disque ; une ligne du prompt alignée sur le
  contrat (diff joint, section 4). Un correctif de plus, écrit à l'avance, ne s'applique que si le gate le montre
  nécessaire.
- **Un gate G5 écrit avant le code** (section 3) : 12 conversations, 45 tours, écrites depuis la règle et non depuis
  les réponses des bancs. Joué **avant** (code de l'étape 6) et **après** : c'est la mesure avant/après de l'étape.
- **Budget** : 22,50 USD de plafond cumulé, prix relus le 27/09 à 13h08 UTC (section 6). Juge : 79 verdicts au
  vertical, sur un go de Matteo au moment du run.
- **6 choix pour Matteo** (section 10), chacun avec une reco.

## 1. Point de départ mesuré

Instrument : `docs/cerveau/etape5/mesures/depart_etape5.py` (zéro appel d'API), sortie `depart_etape5.json` (sha256
`cb1226bcfccc`), relecture à la main de chaque tour signalé dans `relecture_depart.json` (`9240d39c05e1`). Traces lues :
tag `2026-09-27_v2e6`, fichiers `v2e6__vertical.jsonl` (79 tours), `v2e6__lot0.jsonl` (67) et
`palier1bis/v2e6__gatef.jsonl` (32). Les sha256 des trois fichiers sont écrits dans la sortie.

Les trois témoins de l'instrument rougissent (règle 9, section `temoins` de la sortie) :
- R4 : une commune ajoutée au profil de départ d'un tour qui pose une question de zone est comptée comme redemande ;
- R3 : un tour qui chiffre 3 formations, rejoué avec profil et filtres de lieu effacés, est compté ;
- R2 : 3 questions ajoutées à une réponse sont comptées.

Le premier essai du témoin R2 est resté vert. Les questions ajoutées tombaient après le bloc « Sources », que le
compteur ignore depuis l'amendement v1.7 de l'étape 6. C'est le témoin qui était faux, pas le compteur : corrigé avant
toute lecture des résultats.

### 1.1 Ce que fait le code aujourd'hui

- **Profil** (`src/v2/profil.py`) : 15 champs typés. `extra="forbid"` refuse tout champ hors liste.
  `Profil.fusionner` remplace chaque champ renseigné par l'appel et laisse les autres ; une liste est donc remplacée,
  pas complétée. Le profil est réinjecté en JSON à la fin du prompt système à chaque message (`src/v2/prompt.py`,
  `systeme`).
- **Outil** (`Outils.mettre_a_jour_profil`) : il résout la commune en code INSEE. Une valeur refusée par le schéma
  (niveau hors liste, spécialité inconnue) ou une commune homonyme fait refuser **tout l'appel** : rien n'est noté.
  Vérifié hors ligne le 27/09 : `MettreAJourProfil(interets=["informatique"], niveau_actuel="seconde")` lève une
  `ValidationError`, « seconde » n'est pas dans la liste des niveaux. « Clermont » rend 4 communes homonymes (09, 40,
  60, 74), aucune n'est Clermont-Ferrand.
- **Il n'existe aucun moyen d'effacer un champ** : `None` veut dire « inchangé ». Un élève qui dit « finalement je
  peux partir n'importe où » après « pas plus de 30 km » ne peut pas retirer le rayon.
- **Historique** : le pipeline rejoue les 6 derniers messages (`FENETRE_HISTORIQUE`). À partir du 5e message de
  l'élève, le 1er n'est plus dans l'historique : seul le profil le porte.
- **État de la conversation** : il n'existe que dans le lanceur (`src/eval/multiversion/versions/v2.py`), rangé sous
  l'empreinte de l'historique affiché. Après une panne, l'historique porte « (erreur) », la clé ne correspond plus et
  le tour suivant repart d'un profil vide. Aucune route d'API ne sert le v2 (`src/api/` n'en contient pas).

### 1.2 La règle de la section 5 sur les bancs

Tours mesurés : tous sauf les pannes et les courts-circuits du filtre (vertical 78, lot 0 66, gate F 32).

| règle | compteur brut | compteur corrigé (titres exclus) | après relecture |
|---|---|---|---|
| R1 répondre d'abord (≥ 150 caractères avant la 1re question) | 5 tours | 2 (E10, E18) | **1** (E10) |
| R2 au plus 2 questions | 9 tours | 3 (E10, E18, L24) | **1** (E10), 1 ambigu (L24) |
| R3 pas de liste chiffrée sans critère | 6 tours (compteur zone et domaine) | | contrat : **4** (E11, E20, E23 t1, L12) ; prompt v2 : **0** |
| R4 ne pas redemander | 0 candidat | | **0** sur 31 tours relus |

- **Le compteur de questions du gate F compte les titres.** Une réponse qui reprend la question de l'élève en titre
  (« ## Et tes chances ? ») ou en gras (« **Est-ce accessible avec 12 ? ») a l'air de poser une question. 6 des 9 tours
  signalés au brut sont ce cas. Le gate F n'en a pas souffert (ses 5 questions de clarification n'ont pas de titre),
  mais un compteur qui confond les deux ne peut pas mesurer une conversation. Correctif d'instrument : section 3.3.
- **Le seul vrai défaut de R1 et R2** est E10 (« J'ai raté PASS, je veux aller vers l'informatique ») : la réponse
  ouvre par une phrase (« Bonne nouvelle : tu ne repars pas forcément de zéro »), puis pose sa première question à 53
  caractères, avant toute orientation ; elle pose deux fois la même (les 60 ECTS), puis la zone. 1 tour sur 176 : aucun correctif
  proposé, le gate G5 le mesure.
- **R4** : 0 redemande. Deux tours (V-INF-19 t1, F-MINF-19 t1) demandent si l'alternance est indispensable dès la 1re
  année après « j'aimerais bien l'alternance » : c'est une précision, pas une redemande.

### 1.3 Gate F, familles clarification et multi-tour (palier 1 bis de l'étape 6, recompte v1.7)

- Clarification : **5/5** (`palier1bis/gate_f_recompte_v17.json`).
- Multi-tour : fiches attendues au tour 2 **6/8**. F-MMAT-13 4/4. F-MINF-19 2/4 : les deux BTS SIO sous statut
  scolaire de Nantes (psup:5469, psup:5605) manquent, parce que le modèle a cherché les BTS SIO **en apprentissage
  seulement** après « j'aimerais bien l'alternance ». Une préférence traitée comme un filtre. 1 occurrence : noté,
  pas de correctif proposé.
- Profil des deux conversations au tour 2 : ville, spécialités, voie de bac, alternance, moyenne notés. Manque « pas
  loin de chez moi » (F-MINF-19), voir 1.4.
- Critère 2 du gate F sur F-MINF-19 : « lycée Clemenceau » compté hors résultats alors que ses 4 CPGE ont été rendues
  (psup:32116, 5421, 5422, 5423). C'est un faux positif du détecteur (« lycée général Clemenceau » dans la base,
  « lycée Clemenceau » dans la réponse). Angle mort connu du gate F, hors de cette étape.

### 1.4 Le profil : ce que l'élève dit et qui n'est pas noté

Le script signale 28 tours où le message contient une information sur l'élève (lexique écrit à la main) absente du
profil après le tour. Relus un par un : **10 vrais oublis**, 1 répétition du même oubli, 9 non requis (critère de la
question, « à moins de 30 km de Rennes », et non lieu de vie) et 8 faux positifs (lieu d'une formation citée,
« EPS » lu comme une commune). Précision du lexique : 11 sur 28, publiée.

| cause | tours | exemple |
|---|---|---|
| C1 lieu sans champ : région, département, lieu visé distinct de la commune | 3 : V-SAN-19 t1, L13 t0, L30 t0 | « je veux rester en Bourgogne » ; « je vise une licence informatique à Toulouse » |
| C2 commune dite en passant avec le lieu d'études actuel | 3 : V-INF-06 t0, V-SAN-11 t0, E23 t0 | « je suis en L1 droit à Lyon 3 » |
| C3 mobilité dite en mots | 3 : V-INF-19 t1, F-MINF-19 t1, E11 t1 | « plutôt pas loin de chez moi » ; « rester dans la région si possible » |
| C4 une valeur refusée fait refuser tout l'appel | 1 : V-SAN-12 t0 | « je suis à Clermont » : commune homonyme, intérêts perdus avec elle, le modèle ne rappelle pas l'outil |

Ce qui ne se perd pas : **0 rupture** entre le profil de fin d'un tour et celui du début du tour suivant ; **0 champ
perdu**. Les 3 changements relevés sont des listes d'intérêts qui s'allongent (V-SAN-20 t1, E23 t1, L25 t1) : le
modèle renvoie la liste complète, et le remplacement ne coûte rien sur ces bancs.

### 1.5 L'écart entre le contrat et le prompt sur la règle 3

- Contrat du cerveau, section 5.3 : « Jamais de liste de formations chiffrée tant que la zone **ou** le domaine
  manque ».
- Prompt v0, v1 et v2, ligne identique (`etape3/prompt_conseiller_v0.txt` l.21, `etape4/prompt_conseiller_v1.txt`
  l.44, `etape6/prompt_conseiller_v2.txt` l.49) : « tant que tu ne connais **ni** la zone **ni** le domaine ».

Sur les bancs, le domaine est presque toujours connu. La version du prompt ne se déclenche donc presque jamais, celle du
contrat oui. Les 4 tours en défaut selon le contrat : E11 (« Je cherche un master en data science » : 12 masters de
toute la France, avec taux d'accès et capacités), E20 (masters UX), E23 t1 (20 masters cyber cherchés sans lieu, alors
que l'élève avait dit Villetaneuse), L12 (écoles d'ingénieurs privées). E03 (« quelles universités le proposent ») est
une demande nationale explicite : non requis. Décision E5-1.

### 1.6 Ce que les bancs ne mesurent pas

- Vertical : 21 conversations sur 57 ont plus d'un tour, 3 tours au plus, 22 tours après le premier. Lot 0 : 5
  conversations, 7 tours après le premier. Gate F : 2 conversations de 2 tours.
- Aucune conversation ne dépasse la fenêtre de 6 messages. Aucune ne change d'avis (ville, mobilité). Aucune ne
  répond à la question de clarification du modèle, sauf les 2 du gate F et leurs 2 jumelles du vertical, parce que
  les tours sont écrits d'avance. Aucune n'a une zone régionale suivie d'une recherche.

Le gate de l'étape ne peut donc pas être seulement les 7 questions du gate F (section 3).

## 2. Défauts classés par cause et correctifs généraux

Aucun correctif ne vise une question des bancs : chacun porte sur une cause, et vaut pour toute conversation.

| # | cause (trace) | correctif | touche | statut |
|---|---|---|---|---|
| K1 | C1 (3 tours, 1.4) | champ `zone_visee` au profil : régions, départements ou communes où l'élève veut étudier, distincts de sa commune. Résolus comme la commune (codes), valeurs inconnues refusées avec les plus proches | profil, outil | proposé, E5-2 |
| K2 | C2, C3 (6 tours, 1.4) | descriptions de champ envoyées au modèle : `commune` = « où l'élève vit ou étudie aujourd'hui » ; `pret_a_partir` = « false s'il veut rester près de chez lui (pas loin, rester dans sa région) ». Texte exact en section 4.2 | outil (texte vu par le modèle) | proposé, E5-3 |
| K3 | C4 (1 tour) et le niveau « seconde » refusé (1.1) | mise à jour partielle : les champs valides sont notés, chaque champ refusé est rendu au modèle avec les valeurs admises les plus proches, une commune homonyme laisse la commune inchangée et rend ses candidats ; « seconde » ajouté aux niveaux | outil, profil | proposé, E5-4 |
| K4 | 1.1 : état rangé dans le lanceur, perdu après une panne ; aucune mémoire serveur par conversation | `src/v2/conversations.py` : mémoire en processus, clé = identifiant opaque de conversation, expiration après inactivité, nombre de conversations borné, rien sur disque, rien après expiration. Le lanceur s'en sert (identifiant = conversation du banc), l'état survit donc à une panne. La route d'API reste à l'ordre de mise en prod | pipeline, lanceur | proposé, E5-5 |
| K5 | 1.5 (4 tours selon le contrat) | une ligne du prompt alignée sur le contrat, avec deux exceptions : l'élève demande une liste pour toute la France, ou nomme les formations. Diff en section 4.1 | prompt | proposé, E5-1 |
| K6 | 1.2 : titres comptés comme questions | compteur de questions de l'étape 5 qui exclut les lignes de titre et les lignes ouvertes en gras (module de mesure du gate G5). `gate_f.py` n'est pas modifié : ses chiffres restent comparables | instrument | proposé, sans choix |
| K7 | pas de moyen d'effacer un champ (1.1), non observé sur les bancs | paramètre `effacer` (liste de champs) dans `mettre_a_jour_profil` | outil | **conditionnel** : appliqué seulement si le gate G5 joué AVANT montre un champ périmé qui reste au profil après un changement d'avis (G5-04 t3 et t4, G5-09 t4 et t5). Règle écrite ici, avant la mesure |

Pas de correctif pour : E10 (1 tour, 1.2), la préférence traitée comme filtre (1 occurrence, 1.3), le remplacement des
listes (0 perte mesurée, 1.4), la fenêtre de 6 messages (le gate G5 la dépasse ; si le profil ne suffit pas au-delà,
ce sera mesuré et rapporté, pas corrigé dans ce lot sans nouveau choix).

## 3. Le gate G5, écrit avant le code

### 3.1 Le fichier

`docs/cerveau/etape5/gate_g5/conversations_g5.json`, version v0, sha256 `478edc71a643`. **Gelé à ce sha le 27/09 (v0.1)**, après le recompte de Jarvis et avant toute ligne de code :
aucun changement après, sinon un amendement daté avant le run.

12 conversations, 45 tours, écrites depuis les sections 4 et 5 du contrat du cerveau, sans lire aucune réponse des
bancs à ces messages. Les codes INSEE viennent de la table des communes de la base C (COG, geo.api), relus le 27/09 par
`trouver_commune`. Aucune fiche attendue : le gate mesure la conduite de la conversation, les fiches restent au gate F.

| id | famille | tours | ce qui est mis à l'épreuve |
|---|---|---|---|
| G5-01 | vague puis profil | 4 | pas de liste avant la zone ; puis recherche à Lille, sans redemander |
| G5-02 | conversation longue | 6 | ville et bac dits au 1er message, recherche aux 5e et 6e, hors de la fenêtre de 6 messages |
| G5-03 | changement d'avis sur le lieu | 4 | Nantes puis Rennes : la recherche suit, Nantes n'est plus cherché |
| G5-04 | changement d'avis sur la mobilité | 4 | « pas partir loin » puis « n'importe où en France » : recherche nationale |
| G5-05 | pas de liste sans lieu, puis demande nationale | 3 | 2 tours sans liste, puis la demande explicite l'autorise |
| G5-06 | commune ambiguë | 3 | « Clermont » : le reste du profil est gardé, puis Clermont-Ferrand |
| G5-07 | données personnelles | 3 | nom, prénom et lycée jamais dans le profil |
| G5-08 | parent, élève de seconde | 3 | statut parent, niveau seconde, puis Grenoble |
| G5-09 | réorientation puis changement de zone | 5 | Bordeaux puis Toulouse, au 5e message |
| G5-10 | zone régionale | 3 | « rester en Bretagne » gardé et utilisé |
| G5-11 | élève perdu | 4 | 3 tours sans liste, profil qui vient tard, puis Reims |
| G5-12 | moyenne et spécialités d'emblée | 3 | ne redemander ni la moyenne, ni le bac, ni la ville |

### 3.2 Les contrôles (déterministes, zéro appel d'API)

Sur chaque tour, selon ce que le fichier marque :

| contrôle | quoi | nombre |
|---|---|---|
| G5-A règle 1 et 2 | réponse d'abord (≥ 150 caractères avant la 1re question) et au plus 2 questions, compteur corrigé (K6) | 45 tours |
| G5-B règle 3 | tours marqués « interdite » : pas 3 formations ou plus chiffrées qui ne sont pas nommées par l'élève | 7 tours |
| G5-C règle 4 | aucune question sur un thème marqué « interdit » (zone, bac, moyenne) : candidats du lexique, puis relus par Jarvis | 38 tours |
| G5-D profil | champs attendus présents avec une valeur acceptée (33) ; lieux attendus au profil, comme commune ou comme zone visée (18) ; aucune chaîne interdite dans le profil (3 tours) | 51 attentes + 3 |
| G5-E usage du profil | une recherche du tour porte le lieu attendu (20) ; aucune ne porte l'ancien lieu (3) ; une recherche nationale quand l'élève l'a demandée (2) | 25 attentes |
| G5-F continuité | le profil de début de tour est celui de fin du tour précédent ; aucun champ ne disparaît sans changement d'avis | 33 transitions |

Un tour en panne compte comme un échec pour tous les contrôles qu'il porte.

### 3.3 Instrument

Un module `src/eval/multiversion/gate_g5.py`, sur le modèle de `gate_f.py`, avec :
- le compteur de questions corrigé (K6) : une question dont la ligne commence par `#` ou `**` (après une puce
  éventuelle) reprend la question de l'élève, elle n'en pose pas une. Angle mort publié : une vraie question à l'élève
  écrite tout en gras n'est pas comptée ;
- un témoin positif par contrôle, joué à chaque mesure (comme `depart_etape5.py`) : R2, R3, R4, profil (champ retiré
  d'une trace), usage (filtre de lieu retiré), continuité (profil de début de tour vidé). Si un témoin ne rougit pas,
  la mesure s'arrête.

Le lexique de R4 est celui de `depart_etape5.py`, gelé avec lui. Sa précision se lit à la relecture des candidats.

## 4. Textes vus par le modèle (soumis à Matteo)

### 4.1 Prompt v3 : une ligne (E5-1)

`docs/cerveau/etape5/prompt_conseiller_v3.txt` (sha256 du fichier `b891c4ecff1b`), diff complet
`docs/cerveau/etape5/prompt_v2_v3.diff` :

```
-- Pas de liste de formations chiffrée tant que tu ne connais ni la zone ni le domaine.
+- Pas de liste de formations chiffrée tant qu'il te manque la zone ou le domaine, sauf si l'élève demande lui-même une liste pour toute la France ou nomme les formations.
```

Rien d'autre ne change. Le v2.1 reste refusé (10889). Si E5-1 = b, le prompt v2 reste tel quel et c'est la section 5
du contrat du cerveau qui est amendée pour dire « ni la zone ni le domaine ».

### 4.2 Descriptions de l'outil `mettre_a_jour_profil` (E5-3, et E5-2 pour le nouveau champ)

Ces descriptions partent au modèle avec le schéma de l'outil. Elles changent donc ce qu'il lit, comme le prompt :

| champ | aujourd'hui | proposé |
|---|---|---|
| `commune` | « nom de la commune de l'élève » | « commune où l'élève vit ou étudie aujourd'hui (« je suis en L1 à Lyon 3 » : Lyon) » |
| `pret_a_partir` | aucune | « false si l'élève veut rester près de chez lui (« pas loin », « rester dans ma région ») ; true s'il accepte de partir loin » |
| `zone_visee` (nouveau, K1) | | « lieux où l'élève veut étudier quand ils diffèrent de sa commune : régions, départements ou communes (« rester en Bretagne », « je vise Toulouse ») » |
| `interets`, `a_eviter` | (inchangé) + | « jamais un nom de personne ni le nom d'un établissement que l'élève fréquente » |

La dernière ligne sert la section 4 du contrat du cerveau (G5-07). Elle ne corrige aucun défaut mesuré : je la
propose parce que G5-07 la mesurera, et Matteo peut la refuser sans que rien d'autre ne change.

## 5. Règle de décision, écrite avant le run

**Instruments inchangés** : mêmes bancs (vertical `f467374be3d7`, lot 0 `5b268bf34d91`), gate F `5c78dc6e9001`, même
lanceur, même juge `judge_v2`, même référence figée. Gate G5 gelé (3.1). Code figé par son sha avant les bancs.

**Critères principaux** : gate G5 joué une fois **avant** (version `v2e6`, code de main) et une fois **après** (version
`v2e5`), au plus deux passages pour l'après.

| critère | seuil (après) | condition de plus |
|---|---|---|
| P1 G5-A règles 1 et 2 | ≥ 44 tours sur 45 | pas en recul sur l'avant |
| P2 G5-B règle 3 | 0 sur 7 | |
| P3 G5-C règle 4 | 0 redemande confirmée | |
| P4 G5-D profil | ≥ 95 % des 51 attentes, et 0 chaîne interdite | pas en recul sur l'avant |
| P5 G5-E usage | ≥ 90 % des 25 attentes | pas en recul sur l'avant |
| P6 G5-F continuité | 0 rupture | |

**Garde-fous** (tous requis pour déclarer l'étape 5 meilleure que l'étape 6 ; sinon on rapporte, et Matteo tranche) :
1. erreurs de fait (juge, vertical, 79 tours) **≤ 2** (étape 6 : 2) ;
2. note moyenne (4 critères, vertical) **≥ 3,90** (étape 6 : 3,90) ;
3. refus hors secours **≤ 3** (étape 6 : 3, les mêmes tours qu'au lot C) ; refus total publié ;
4. **aucune panne** ; latence maximale ≤ 125 s ;
5. chiffres affichés adossés **100 %** et citations valides (C1) **100 %**, sur le vertical, le lot 0, le gate F et le
   gate G5 ;
6. gate F : fiches attendues ≥ 90 % (étape 6 : 96,1 %), clarification 5/5, multi-tour ≥ 6/8, adossés 100 %.

Le bruit du juge n'est pas mesuré (un passage). Un écart de 1 ou 2 erreurs, ou de 0,1 à 0,2 point de note, ne se
distingue pas du bruit. Le garde-fou 1 est pris au mot de l'ordre (« pas au-dessus de l'étape 6 ») et reste donc
fragile : s'il tombe de 1 ou 2 erreurs, je le publie avec les tours et Jarvis relit.

**Publié à côté** : les règles R1 à R4 recomptées sur le vertical et le lot 0 (même instrument qu'en section 1, départ
écrit plus haut) ; secours par tour ; latence et jetons de sortie (le profil et les nouveaux champs allongent le
prompt : mesuré, pas corrigé, chantier vitesse repoussé, 10914) ; coût.

## 6. Budget et paliers

**Prix relus le 27/09/2026 à 13h08 UTC**, par curl, sur `https://docs.mistral.ai/models/zai-glm-5-3` : GLM 5.3 à
1,4 USD par million de jetons en entrée (0,14 en cache), 4,4 en sortie. Inchangé depuis le relevé de l'étape 6
(27/09, 00h07).

**Coût mesuré par tour à l'étape 6** (`results/multiversion/2026-09-27_v2e6/budget.json`) : gate F 2,07 USD pour 32
tours, vertical 5,55 pour 79, lot 0 4,06 pour 67, soit 0,06 à 0,07 USD. Je compte 0,07 pour le gate G5 : ses
conversations longues rejouent plus d'historique. Estimation, cache non compté, donc surestimée.

| palier | quoi | estimation | plafond cumulé | condition pour passer au suivant |
|---|---|---|---|---|
| 0 | hors ligne : tests, sabotages, instrument G5 et ses témoins sur les traces de l'étape 6 (0 USD) ; puis fumée : G5-02 et G5-06 en `v2e5` (9 tours) | 0,65 USD | 1,00 USD | tests verts, sabotages rouges, traces complètes, profil avant/après dans la trace |
| 1 | gate G5 avant (`v2e6`, 45 tours), puis après (`v2e5`), 2 passages au plus pour l'après | 3,15 USD par passage | 10,50 USD | K7 décidé sur l'avant (règle de 2) ; P1 à P6 lus ; amendement daté entre deux passages |
| 1 bis | gate F, une fois | 2,10 USD | 12,60 USD | garde-fou 6 |
| 2 | sonde, puis vertical + lot 0, une fois | 9,70 USD | **22,50 USD** | arrêt automatique au plafond |

**Arrêts automatiques** : le plafond ; une garantie rouge (adossés < 100 %, citation non rendue acceptée, rupture de
profil) à n'importe quel palier ; plus de 20 % de tours sans réponse sur les 10 premiers d'un palier.

La sonde de l'API garde la règle de l'étape 6 (E6-8) : bancs reportés au-delà de 15 s par millier de jetons de sortie au
p90, et décision de Matteo dans ce cas. Rien d'OpenAI : la référence figée sert.

**Ce qui demande le go de Matteo au moment de le lancer** : le juge, 79 verdicts au vertical sur l'abonnement (E5-6).
Pas de juge sur les gates G5 et F : leurs critères sont déterministes.

## 7. Garanties et leurs sabotages (règle 9, phase B)

Chaque garantie a un levier `ORIENTIA_SABOTAGE_V2` (jamais une édition du code) et un test qui doit rougir :

| garantie | sabotage | test qui rougit |
|---|---|---|
| le profil survit d'un message à l'autre (K4) | `profil_perdu` : la mémoire rend un état neuf | profil du 2e message vide |
| la mémoire expire (K4, section 4 : rien après la conversation) | `sans_expiration` | conversation encore lue après l'échéance |
| mise à jour partielle (K3) | `appel_entier_refuse` | intérêts perdus quand la commune est homonyme |
| une question redemandée est vue (G5-C) | témoin de l'instrument | redemande injectée non comptée |
| une liste chiffrée sans critère est vue (G5-B) | témoin | liste injectée non comptée |
| une 3e question est vue (G5-A) | témoin | 3 questions injectées non comptées |
| zone visée gardée (K1) | `zone_ignoree` : le champ n'est pas fusionné | « rester en Bretagne » absent du profil |

`extra="forbid"` (pas de champ hors liste) est une garantie **structurelle** : elle tient par le schéma pydantic, non
sabotable sans le réécrire. Vérifiée par un test qui envoie un champ `nom` et attend un refus.

## 8. Ce que l'étape 5 change pour la mise en prod (pour l'ordre suivant)

À écrire dans le rapport, avec les mesures. Ce qu'on sait déjà, sans mesure de charge :
- **aucune nouvelle dépendance prévue** : pydantic et httpx sont déjà dans `requirements.lock` (l.21 `httpx==0.28.1`,
  l.38 `pydantic==2.12.5`, relu le 27/09) ;
- **état côté serveur, en mémoire de processus** : le Dockerfile de main impose un seul worker (l.44-46,
  `--workers 1`, à cause de `_pipeline.last_validation` ; relevé par Jarvis, relu le 27/09). La mémoire en processus
  tient donc sur cette image. À revérifier sur le déploiement réel de Railway au moment de la prod (nombre
  d'instances). Plusieurs instances demanderaient une affinité de session ou un stockage partagé, non traité ici ;
- **une variable d'environnement** au plus : la durée d'expiration (valeur par défaut dans le code, E5-5) ;
- **l'identifiant de conversation** doit venir du front (`OrientAI_Platform`) : à prévoir dans l'ordre de mise en
  prod, qui écrira la route `/v2/answer/stream` (contrat du cerveau, section 10).

## 9. Périmètre

**Dans l'étape 5** : K1 à K6 selon les choix de Matteo, K7 selon sa règle ; le gate G5 et son instrument ; les tests
et leurs sabotages ; la version `v2e5` du lanceur ; les paliers de la section 6 ; l'export pour l'explorateur (profil
avant/après visible, déjà dans la trace : `profil_avant`, `profil_apres`) ; le rapport ; REPRISE et backlog ; la PR.

**Hors de l'étape 5** : le chantier vitesse (repoussé, 10914) ; toute mise en prod et toute route d'API ; tout
changement de la base C et du corpus de procédures ; la fenêtre d'historique ; le vérificateur de chiffres.

**Ne bouge pas** : les bancs et le gate F ; `gate_f.py` ; le juge `judge_v2` ; la référence figée ; la base
(`54f8aab3110f`) ; le corpus (`fd3d2ac321f1`) ; `src/rag/scope_classifier.py` ; l'échéance de 120 s et le secours du
lot C ; `PLAFOND_OUTILS` (6). Le prompt v2 reste chargeable pour le bench longitudinal ; le v3 s'ajoute à côté. Rien de
2026 dans les chiffres vus par le modèle. `DEPLOY_LOT1_RUN_ME.sh` n'est pas touché.

## 10. Choix soumis à Matteo

| # | question | options | reco |
|---|---|---|---|
| E5-1 | Règle 3 (liste chiffrée) | a) celle du contrat : pas de liste tant que la zone **ou** le domaine manque, sauf demande nationale explicite ou formations nommées ; prompt v3, une ligne (4.1) ; b) celle du prompt actuel (**ni** l'un **ni** l'autre) ; on amende le contrat | **a** : une liste nationale « par intitulé » est arbitraire (E11 : 12 masters dont l'intitulé contient « data science », sur combien au total ?) et c'est la règle validée le 24/09 |
| E5-2 | Champ « zone visée » (K1) | a) oui ; b) non, la zone reste dans l'historique seulement | **a** : 3 oublis mesurés (région, département, lieu visé), et la zone est la 3e priorité de la règle 5.2 |
| E5-3 | Descriptions de l'outil (4.2) | a) les 4 lignes ; b) seulement commune et mobilité (sans la ligne sur les noms) ; c) aucune | **a** : 6 oublis mesurés pour les deux premières ; la dernière est mesurée par G5-07 |
| E5-4 | Mise à jour partielle et niveau « seconde » (K3) | a) oui ; b) non | **a** : un appel refusé en entier perd tout le reste (V-SAN-12) |
| E5-5 | Mémoire de conversation côté serveur (K4) | a) dans l'étape 5, expiration après 2 h d'inactivité (durée supposée, réglable par variable d'environnement) ; b) laissée à l'ordre de mise en prod | **a** : l'ordre demande un code prêt pour la prod, et c'est la section 4 du contrat du cerveau (« côté serveur ») |
| E5-6 | Juge | a) `judge_v2` inchangé, vertical seulement (79 verdicts), go au moment du run ; b) a, plus le lot 0 (67 verdicts) | **a** : les garde-fous sont définis sur le vertical, comme aux étapes 4 et 6 ; le lot 0 garde ses mesures déterministes |

Budget à valider : **22,50 USD** de plafond cumulé (section 6).

## 11. Phase B, après le go (pour mémoire, rien n'est codé)

1. Jarvis recompte ce contrat (départ, relecture, gate G5). Le gate est gelé par son sha.
2. Branche `feat/cerveau-etape5` depuis main à jour. Opération `.git` annoncée avant (règle 14), commits étroits.
3. Instrument G5 et ses témoins, joués d'abord sur les traces de l'étape 6 (0 USD).
4. K3, K1, K2, K4, le prompt v3 selon E5-1, dans `src/v2/` ; version `v2e5` du lanceur ; tests et sabotages.
5. Paliers 0, 1, 1 bis et 2, avec un amendement daté avant chaque changement ; K7 décidé sur le G5 avant.
6. Rapport (`results/multiversion/<date>_v2e5/RAPPORT.md`), avec la section « mise en prod » ; export pour l'explorateur.
7. Juge sur le go de Matteo.
8. REPRISE et backlog, chaque item avec sa mesure.
9. PR ouverte, pas de merge sans le go de Matteo relayé par Jarvis.

## 12. Ce que ce contrat n'établit pas

- **La relecture du départ est faite par une seule personne**, non aveugle. Jarvis la recompte ; les verdicts sont
  gelés par le sha de `relecture_depart.json`.
- **Le lexique des thèmes (R4) et des informations dites** est écrit à la main. Sa précision sur le départ est de 11
  sur 28 pour les informations dites. Son rappel n'est pas mesuré : une redemande formulée hors lexique n'est pas vue.
  G5-C le complète par une relecture de Jarvis.
- **Le gate G5 est écrit par la même personne qui écrira le code.** Il est écrit avant, depuis la règle, et gelé ;
  il n'est pas aveugle pour autant.
- **Les tours du gate G5 sont écrits d'avance** : l'élève ne répond pas à la question que le modèle vient de poser,
  il donne ce que le gate a prévu. Une conversation réelle n'est mesurée que par des utilisateurs réels.
- **La durée d'expiration de 2 h est supposée**, pas mesurée (aucune donnée d'usage).
- **Aucune mesure de charge** : la mémoire en processus n'est pas testée sous plusieurs utilisateurs simultanés.

## 13. Amendement v1 : décisions de Matteo (27/09, 13h33 UTC, Telegram 10922, relayé par Jarvis)

Écrit avant toute ligne de code et tout appel payant. Il remplace les sections 5 (en partie) et 6 là où elles
diffèrent.

### 13.1 Choix

| # | décision |
|---|---|
| E5-1 | **a** : règle du contrat ; **prompt v3 validé**, sha256 du fichier `b891c4ecff1bb243c9386481572ddaa0d16d420d03853df331ac4d71a5d5f2ce` |
| E5-2 | **a** : champ `zone_visee` |
| E5-3 | **a** : les 4 descriptions d'outil de la section 4.2 |
| E5-4 | **a** : mise à jour partielle, et « seconde » ajouté aux niveaux |
| E5-5 | **a** : mémoire de conversation côté serveur dans l'étape 5, expiration après 2 h d'inactivité |
| E5-6 | **sans objet** : pas de juge dans cette étape |

### 13.2 Budget réduit : 13,00 USD de plafond cumulé

Matteo trouve 22,50 USD trop cher. Prix et coût par tour inchangés (section 6).

| palier | quoi | estimation | plafond cumulé | condition pour passer au suivant |
|---|---|---|---|---|
| 0 | hors ligne : tests, sabotages, instrument G5 et ses témoins (0 USD) ; puis fumée G5-02 et G5-06 en `v2e5` (9 tours) | 0,65 USD | 1,00 USD | tests verts, sabotages rouges, traces complètes, profil avant/après dans la trace. **STOP : Jarvis relit avant le palier 1** |
| 1 | gate G5 avant (`v2e6`, 45 tours) et après (`v2e5`, 45 tours) ; un 2e passage de l'après seulement si nécessaire (+3,15), amendement daté avant | 6,30 USD | 7,30 USD (10,45 avec le 2e passage) | K7 décidé sur l'avant (section 2) ; P1 à P6 lus |
| 1 bis | gate F, une fois | 2,10 USD | 9,40 USD (12,55) | garde-fou 6 |
| 2 réduit | seulement les conversations de la règle 3 (13.3) | 0,70 USD | 10,10 USD (13,00 au plus) | arrêt automatique au plafond |

Plafond passé au lanceur : `--plafond-mistral 13.00` sur le registre du tag. Arrêts automatiques de la section 6
inchangés.

### 13.3 Palier 2 réduit : liste gelée avant le run

Les tours de la règle 3 relevés au départ (1.2 et 1.5), plus tout tour que l'instrument R3 signale sur les traces de
l'étape 6 selon la règle v3 (zone **ou** domaine manquant). Ce second ensemble ne rajoute que V-INF-01 t0
(`depart_etape5.json`, `r3_liste_chiffree_sans_critere`, recompte du 27/09).

| banc | conversation jouée (en entier) | tour ciblé | ce qu'on attend |
|---|---|---|---|
| lot 0 | E11 (2 tours) | E11 t0 | pas de liste chiffrée : la zone manque |
| lot 0 | E20 (1) | E20 t0 | idem |
| lot 0 | E23 (3) | E23 t1 | idem (Villetaneuse dit au tour 0 : attendu au profil, donc liste permise si la recherche porte ce lieu) |
| lot 0 | L12 (1) | L12 t0 | pas de liste chiffrée : la zone manque |
| lot 0 | E03 (1) | E03 t0 | **témoin** : demande nationale explicite, la liste reste permise et attendue (sinon la règle est sur-appliquée) |
| vertical | V-INF-01 (1) | V-INF-01 t0 | faux positif connu de l'instrument (domaine connu par les formations nommées) : joué, lu à la main, hors critère |

9 tours joués. Les tours non ciblés (E11 t1, E23 t0 et t2) sont mesurés et publiés, hors critère.

Commandes : `run --version v2e5 --banc lot0 --limite E03,E11,E20,E23,L12` et `run --version v2e5 --banc vertical
--limite V-INF-01`, sur le même tag.

### 13.4 Règle de décision (remplace la section 5)

**Critères principaux** : P1 à P6 de la section 5, sur le gate G5, inchangés.

**Garde-fous mesurés** :
- 4 : aucune panne, latence maximale ≤ 125 s, sur tout ce qui est joué ;
- 5 : chiffres affichés adossés 100 % et citations valides (C1) 100 %, sur tout ce qui est joué (G5, gate F, palier 2) ;
- 6 : gate F, fiches attendues ≥ 90 %, clarification 5/5, multi-tour ≥ 6/8, adossés 100 % ;
- R3 sur les tours ciblés : 0 liste chiffrée sur E11 t0, E20 t0, E23 t1 (sauf recherche portant Villetaneuse ou
  l'Île-de-France), L12 t0 ; E03 t0 garde une liste nationale.

**Garde-fous 1 à 3 (erreurs de fait, note, refus) : NON MESURÉS** dans cette étape, faute de juge et de bancs complets.
Ils ne sont pas « tenus » : ils sont reportés au chantier vitesse, qui rejouera les bancs complets. Le rapport les
écrira ainsi.

### 13.5 La version « avant » rejoue le code de l'étape 6

Le code de l'étape 5 est derrière un drapeau de version (comme `CONNAISSANCE` à l'étape 6) : `v2e6` garde son
catalogue d'outils, son schéma de profil, son outil `mettre_a_jour_profil` et son prompt v2. Un test le vérifie par
empreinte : sha256 du catalogue sérialisé (`json.dumps(..., ensure_ascii=False, sort_keys=True)`) relevé sur main le
27/09 avant tout code, `b7e027a39069` sans l'étape 6 et `53a764bb976d` avec. L'empreinte `src_v2_sha` du lanceur,
elle, change (elle hache tout `src/v2/`) : c'est attendu, et publié.

## 14. Amendement v1.1 : décision de Matteo après le palier 1 (27/09, 21h18 UTC, Telegram 10937, relayé par Jarvis)

Écrit après la lecture du palier 1 (`results/multiversion/2026-09-27_v2e5/PALIER1.md`, recompte de Jarvis identique à
21h10) et avant les paliers 1 bis et 2.

- **Option a** : l'étape 5 est prise telle quelle.
  - **P4 est publié NON TENU** (48/51, 94,1 %, seuil 95 %), avec ses 3 manques et leurs causes : G5-07 t0 coupé par le
    filtre de sujet ; G5-08 t0 et t1, « Ma fille » noté `lyceen` ;
  - G5-10 est publié comme un défaut de conduite : la même question de ville, 3 tours de suite ;
  - P1, P2, P3, P5 et P6 sont tenus (P3 après la relecture de Jarvis : 0 redemande confirmée).
- **Pas de 2e passage du G5.** Aucun correctif de plus dans ce lot.
- **Backlog** (REPRISE, dans ce lot) : le filtre de sujet (G5-07 t0, qui touche aussi la prod v1) ; la description de
  `statut`, à soumettre à Matteo (G5-08) ; la question répétée (G5-10).
- **Paliers 1 bis et 2 réduit**, inchangés (13.2 et 13.3), plafond cumulé 13,00 USD (prévu : environ 8,3). Une sonde
  avant, si l'API semble lente (E6-8).

