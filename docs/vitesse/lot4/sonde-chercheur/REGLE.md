# Sonde du chercheur rapide (S1 et S2) : règle écrite avant tout appel

Ordre 2026-12-02-2258 (Jarvis), go de dépense de Matteo (16386) : **0,15 USD au plus**. Option D du cadrage
(`docs/vitesse/lot4/CADRAGE.md`, sections 3.4 et 6, étape 1). Écrite et commitée par Claudette 1 le 03/12, **avant le
premier appel** ; toute modification après le premier appel est datée et justifiée en fin de fichier.

## 1. La question

Le petit modèle `mistral-small-2603`, sans réflexion, obligé d'appeler un outil, choisit-il au premier appel d'un tour
les mêmes recherches que GLM 5.3 (le cerveau de prod) ? Combien de temps met-il, et réfléchit-il ?

**Ce que la sonde ne mesure pas** : les appels de recherche suivants (ils demandent d'exécuter les outils et de rendre
leurs résultats, c'est le rôle du banc éclaireur, étape 3 du cadrage), la rédaction, la qualité de la réponse.

## 2. Les questions

- **Lot A, 01/12** (verdict) : les premiers tours des conversations de la séance simulée, avec leur question relevée par
  le pont, hors récapitulatifs et reprises (ils dépendent de la mémoire du compte, dont n=13 « On reprend là où on
  s'était arrêté ») et hors gestes d'interface relevés comme question (n=21 et n=63, « [toucher: Envoyer] »). Tours
  retenus (rang `n` du journal) : **4, 12, 20, 29, 32, 43, 46, 59, 68, 71** (10). Les tours en bascule ou coupés plus
  tard gardent leur première décision, seule comparée. **Référence GLM** : les phrases d'attente du tour réel, produites
  le 01/12 par le générateur de phrases d'avant B810 (fonction déterministe de l'outil et de ses arguments), rattachées à
  un appel par la règle de `docs/vitesse/lot4/mesures/ventilation.py` (`classer_appels` : dernier appel fini 0,3 s
  avant la phrase). **R1, première décision de recherche** : les recherches rattachées au premier appel qui porte au
  moins une phrase de recherche (sur n=32 et n=46, l'appel 0 ne porte aucune phrase de recherche : profil seul ou appel
  sans phrase relevée), dédoublonnées par clé. **Tour** : toutes les recherches du tour. Limite connue de ce
  rattachement : il ignore la durée des outils, et l'heure d'une phrase de résultat n'est pas fiable (le pont échantillonne
  l'écran) ; à la frontière d'un appel court, une recherche peut tomber dans l'appel voisin (n=71 : « Centrale Supélec »,
  8,2 s, rattachée à l'appel 1 de 3,9 s). Une recherche mal rattachée ne fausse que le dénominateur de R1 ; le taux
  contre le tour entier, lu à côté, n'en dépend pas.
- **Lot B, 02/11** (lu à part, sans seuil) : les 12 questions du banc éclaireur A de `feat/archi-un-coup`
  (`results/un_coup/2026-11-02_eclaireur_a/tours.jsonl`, bras `prod`), toutes en premier tour. **Référence GLM** : les
  outils de tout le tour, avec leurs arguments exacts (`trace.outils`) ; le journal ne dit pas quel appel les a
  demandés. Cette prod était la v2t (consigne v10, GLM chez Scaleway) ; le chercheur reçoit la consigne et le catalogue
  de la v2x : écart connu, la lecture le dit.

## 3. L'entrée du chercheur

- **Capturée par le code de prod, réseau coupé** (`capturer.py`, `unshare -rn`) : service v2x construit par
  `src.api.v2.demarrer()` depuis `~/projets/clairiere/moteur` (reflet de la prod), base servie, faux client qui
  enregistre les messages et le catalogue du premier appel au cerveau puis arrête le tour. Le filtre est remplacé par un
  verdict « dans le sujet » (aucun appel). Date du tour : celle de la séance (01/12 pour A, 02/11 pour B). Profil vide,
  aucune mémoire (`memoire={}`) : premier tour d'un compte neuf. Supposé : c'est l'état des comptes de la séance à leur
  premier tour (non vérifié pour la mémoire).
- Capture jouée le 03/12 (avant tout appel payant) : moteur `fbefc4a6`, v2x, `src_v2_sha` b7c935009469, consigne v12
  `4e8134864012`, 11 outils, `tool_choice` « auto », `temperature` 0,3. Entre la prod du 01/12 (fusion `78986780`) et
  `fbefc4a6`, la consigne et le catalogue n'ont pas changé (`git diff 78986780 fbefc4a6 -- src/v2/outils.py
  src/v2/pipeline.py` : B810 n'a touché que les phrases et un levier de sabotage, non posé) : l'entrée du lot A est celle
  que GLM a reçue, au profil et à la mémoire près.
- **Ajouts du rôle**, et seulement eux :
  - un outil `fini`, sans paramètre, décrit ainsi : « Appelle cet outil quand aucune autre recherche n'est utile pour
    répondre : tu as ce qu'il faut, ou la question n'en demande pas. » ;
  - un paragraphe ajouté à la fin de la consigne (préfixe du cache inchangé) : « Rôle de ce tour : tu choisis
    seulement les recherches. Tu n'écris pas la réponse : un autre modèle l'écrira avec ce que tu auras trouvé. Quand
    aucune autre recherche n'est utile, appelle l'outil fini. » ;
  - `tool_choice` = `"any"` (outil imposé, forme de l'API Mistral ; une autre forme rendue refusée par l'API est une
    panne d'instrument, section 6).
- Appel : `POST https://api.eu.mistral.ai/v1/chat/completions`, `model` = `mistral-small-2603`, `temperature` = 0,3
  (`TEMPERATURE` de `src/v2/pipeline.py`), **aucun** paramètre de réflexion envoyé, pas de flux. Clé lue dans
  `~/projets/clairiere/moteur/.env` par le script (jamais dans un shell).
- **Deux tirages par question**, dans l'ordre : A puis B, question par question, tirage 1 puis 2. 22 questions, 44
  appels au plus. Coût attendu, avant mesure : environ 9 000 jetons d'entrée par appel (consigne de 14 000 caractères,
  catalogue de 20 000), soit 0,06 USD pour 44 appels (supposé, le témoin du premier appel le mesure).

## 4. Définitions

Chaque appel d'outil du chercheur est réduit à la phrase que le générateur d'avant B810 en aurait faite
(`phrase_ancienne.py`, recopie de `src/v2/pipeline.py` et `src/v2/outils.py` à `42b760ae^`) ; les outils du lot B
aussi, depuis leurs arguments exacts. Les phrases du lot A sont celles du pont. Toutes passent ensuite par le même
lecteur (`comparer.py`), qui en tire l'outil et une clé. Normalisation : minuscules, sans accents ; « mots » = mots de 3
lettres ou plus ; « proches » = indice de Jaccard des mots de 0,5 ou plus.

| Outil (début de phrase) | Clé |
|---|---|
| `chercher_formations` (« je cherche les formations ») | types nommés (libellés de `TYPES_PHRASE`) ; lieu (après « à », « près de », « dans le département ») ; reste du texte |
| `chercher_masters` (« je cherche les masters ») | lieu ; reste du texte |
| `chercher_connaissance` (« je cherche dans les procédures officielles : ») | thème (T1 à T9), ou « libre » |
| `suites` (« je cherche les suites officielles de ») | mention, ou « cette » |
| `metiers` (« je cherche le chemin vers le métier », « les métiers du », « de cette formation ») | genre (métier, mention, cette) et texte |
| `trouver_formation` (« je retrouve « X » ») | texte X |

- Une **recherche** est un appel d'un de ces six outils (« encore » et « recherche refusée, je la reformule » retirés
  avant lecture). Ne sont pas des recherches, et ne comptent ni pour ni contre : `mettre_a_jour_profil`, `lire_fiche`,
  `comparer`, `ma_liste`, `trouver_commune`, `lister_valeurs`, `fini`.
- **Même recherche** (critère du verdict) : même outil, et :
  - `chercher_formations` : même lieu (les deux absents, ou le premier mot du lieu identique), et types en commun ; si
    aucun des deux ne nomme de type, restes de texte proches ;
  - `chercher_masters` : même lieu, et restes proches ou vides tous les deux ;
  - `chercher_connaissance` : même thème ;
  - `suites`, `metiers` : même genre, et textes proches (ou « cette » des deux côtés) ;
  - `trouver_formation` : textes proches.
- **Même outil** (lu à côté, sans seuil) : même outil, quels que soient les arguments.
- **Recherche retrouvée** : une recherche de la référence à laquelle une recherche du chercheur répond au critère ; une
  recherche du chercheur ne sert qu'une fois (appariement glouton dans l'ordre de la référence).
- **Recherche en trop** : une recherche du chercheur qui n'apparie aucune recherche du **tour entier** de GLM (lot A :
  toutes les phrases du tour réel ; lot B : tous les outils de la trace).
- **Fini trop tôt** : un tirage où le chercheur appelle `fini` sans demander aucune recherche, alors que la référence
  R1 en compte au moins une (lot A) ou que le tour de GLM en a fait (lot B). Un tirage sans recherche et sans `fini`
  (profil seul) n'est pas un fini trop tôt : il compte 0 recherche retrouvée, et il est compté à part (un tour de
  boucle de plus dans l'option D).
- `fini` demandé dans la même réponse que des recherches : compté à part, sans effet sur le verdict.

## 5. Seuils (verdict sur le lot A, les deux tirages mis ensemble)

**S1, choix des recherches.** Taux de recherches retrouvées = recherches de R1 retrouvées / recherches de R1, sommées
sur les questions et les tirages. Lu à côté, sans seuil : le même taux contre le tour entier.
- **Tenu** : taux de 70 % ou plus **et** fini trop tôt dans au plus 10 % des tirages où GLM a cherché.
- **Échec** : taux sous 50 %, **ou** fini trop tôt dans plus de 25 % de ces tirages.
- **Non concluant** : entre les deux, ou moins de 10 recherches dans R1 sur le lot A (échantillon trop mince).

Pourquoi 70 % et pas plus : la référence est un seul tirage de GLM, qui ne se reproduit pas lui-même à l'identique
(non mesuré ici ; un rejeu de GLM coûterait environ 0,03 USD par appel, réflexion comprise, hors plafond). Le seuil laisse
cette marge ; il est fixé avant de lire un seul résultat.

**S2, vitesse et réflexion.**
- **Tenu** : sur 100 % des appels aboutis, `reasoning_tokens` nul ou absent de l'usage et aucun bloc de réflexion
  (`thinking`) dans le message rendu ; durée médiane d'un appel (horloge du script, requête entière) de 3 s ou moins,
  aucun au-delà de 10 s.
- **Échec** sinon.

Le lot B ne porte aucun seuil : il est lu tour par tour, pour Matteo (taux de couverture du tour, recherches en trop,
fini trop tôt).

## 6. Arrêts, plafond, témoins

- **Témoin d'instrument au premier appel** (arrêt de toute la sonde s'il manque un élément) : statut 200 ; modèle rendu
  `mistral-small-2603` ; `usage.prompt_tokens` d'au moins 5 000 (la consigne et le catalogue sont bien partis) ; au moins
  un appel d'outil dans la réponse ; aucun texte servi n'est attendu.
- **Plafond** : coût de chaque appel calculé sur l'usage rendu (0,15 USD par million de jetons d'entrée, 0,60 par million
  en sortie, tarifs de `src/eval/battery/config.py`). Avant chaque appel : si le cumul plus 1,2 fois le coût du dernier
  appel dépasse 0,15 USD, arrêt. Le compte s'écrit dans `sonde.jsonl` après chaque appel.
- **Arrêt sur panne** : 3 appels en échec (statut non 200, réseau) de suite, arrêt. Aucun appel rejoué au-delà de 1
  essai.
- **Témoins du comparateur, gratuits, joués avant la sonde** (`comparer.py --temoins`) : (1) la référence GLM comparée à
  elle-même doit rendre 100 % de recherches retrouvées et 0 en trop ; (2) la référence comparée aux recherches d'une
  autre question (permutation circulaire du lot A) doit rendre un taux nettement plus bas. Si (1) n'est pas à 100 % ou si
  (2) ne baisse pas, le comparateur est faux : pas de sonde. (3) Le lecteur de phrases doit relire les phrases du lot B
  produites par `phrase_ancienne.py` et rendre pour chaque outil la clé tirée directement de ses arguments (types, lieu,
  thème) : un écart est un défaut du lecteur.

## 7. Ce qui sera rendu

`sonde.jsonl` (une ligne par appel : question, tirage, outils et arguments, usage, durée, coût), `resultats.txt` (sortie
de `comparer.py`), `RAPPORT.md` (verdict contre cette règle, établi, non établi, étape suivante chiffrée, résumé pour
Matteo).

## 8. Modifications après le premier appel

(aucune)
