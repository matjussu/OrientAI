# Contrat v2 (comptage et conversations gardées) : vecteurs et réponse de C2

Claudette 2 (moteur), 12/11/2026, ordre 2026-11-12-1319, étape 1. Répond à
`_orientai-ref/recuperation-conversations-2026-11-12/CONTRACT.md` (Jarvis, même jour). Rien n'est codé côté moteur.

- Vecteurs : `CONTRACT-vecteurs-relecture.json` (sha256 en tête de l'envoi), générés par `gen_vecteurs_relecture.py`.
  Le fichier v1 `CONTRACT-vecteurs.json` n'est pas touché.
- Références : moteur `origin/main` 758e27c7, site `origin/main` ac61880, relus le 12/11.

## 1. Objections au contrat (à trancher avant validation)

**O1. Le billet doit rester en `v: 1` ; `relecture` y est facultatif, absent = faux.** Le contrat écrit « requis en v2 ».
Mesure du 12/11 : le vérificateur de 758e27c7 (`src/api/billet.py`, `c.get("v") != 1` → `forme`) refuse le vecteur BR11
(charge en `v: 2`) et accepte BR1 à BR7 (charge v1 portant `relecture`). Un site qui passe le billet en v2 avant le
moteur coupe donc **tous** les tours ; en v1 avec un champ de plus, l'ordre de déploiement est libre. Après mon lot, un
`relecture` présent mais non booléen est refusé en `forme` (BR8 à BR10), comme tout autre champ mal typé. Un bit levé
sur un visiteur ou un témoin ne refuse pas le tour : il est servi, jamais copié, avec une anomalie au journal (BR5, BR6).

**O2. Les champs v2 de l'avis ne doivent jamais décider du solde.** Mesure du 12/11 : le site refuse aujourd'hui un avis
v2 en 400 (`AvisSchema`, `v: z.literal(1)`, `avis.ts:24` ; `routes.ts:129`) ; le moteur réessaie sur un 400 (seuls 200,
401, 404 l'arrêtent, `avis.py`), puis l'avis est perdu et le tour soldé en panne au bout de 10 minutes. Proposé : le site
valide les champs v1 comme aujourd'hui (400 s'ils sont faux, AV-R7, AV-R8) et les champs v2 à part : illisibles, le
tour est soldé comme en v1 et aucune ligne de comptage n'est écrite (AV-R1 à AV-R6). Une faute sur un thème ne doit pas
toucher à la facturation. Côté moteur, j'ajoute 400 aux statuts qui arrêtent les essais.

**O3. Ordre de déploiement imposé** : site qui accepte v2 d'abord, moteur ensuite. La variable du moteur
`ORIENTIA_RELECTURE` a trois états : absente ou `off` (avis v1, aucune copie : la fusion seule ne change rien),
`comptage` (avis v2), `copie` (avis v2 et copies). Une valeur inconnue vaut `off` avec une anomalie dans `/health` :
ici l'état fermé est l'arrêt, pas le service.

**O4. `rien_trouve` : « au moins un outil vide » compterait les recherches affinées.** Le modèle relance souvent une
recherche vide avec d'autres termes (fréquence supposée, non mesurée : je la mesurerai sur le banc du lot 1). Proposé :
`rien_trouve` vrai si le tour a fait au moins une recherche (`recherches` du JSON) et qu'**aucune** n'a rendu de
résultat (AV8 contre AV9). Si Matteo préfère « au moins une », c'est une ligne à changer.

**O5. `conversation` et `rang` sont à retirer de la copie** (c'est aussi ma réponse au point E2). Le site sait déjà la
conversation d'un tour : `retirerSiSensible` lit `conversation_hache` sur la ligne du tour (`conversations.ts:66`), et
il connaît l'ordre des tours. Le moteur, lui, ne reçoit que `cid` brut (billet, `billet.py`) et numérote dans sa mémoire
de 2 h, qui repart à 1 après un redémarrage. Deux sources pour la même chose, c'est une incohérence qui attend d'arriver :
le site dérive les deux du `tour_id`. Si C1 tient à `conversation`, c'est le `cid` brut, et le site refuse une copie dont
le `cid` ne correspond pas au tour.

**O6. La « trace de Claire » de la décision 5 manque à la copie.** Les champs du contrat disent quels outils, pas ce
que Claire a cherché, et c'est ce qui explique un échec. Proposé : `etapes`, liste de `{outil, args, n}` (arguments de
l'appel, caviardés comme le texte ; `n` = nombre de résultats), voir CP1 et CP3. `fiches_lues` sort de la copie : c'est
la longueur de `fiches`. Et `outils` en sort aussi (validation de C1, 12/11) : une seule source, `etapes[].outil` ;
`outils` reste dans l'avis v2, pour le comptage.

**O7. Trois étiquettes de plus.** La section 4.2 retire date de naissance, employeur d'alternance et liens de profils
sans leur donner d'étiquette. Proposé : `[date de naissance]`, `[employeur]`, `[lien]` ; un code postal prend
`[adresse]`. `retraits` porte toujours les dix clés, à zéro si rien n'est retiré (forme fermée, CP-R4).

## 2. E3 : thème d'un tour de détresse court-circuité

**`hors_sujet`, sans appel de classement.** Même règle pour une aide seule (`fin = aide_seule`). Raisons :
- la crise par la regex vitale ne passe par aucun modèle (`routeur.py`, `classify` rend avant l'appel) ; la classer
  ajouterait un envoi du texte le plus sensible à Mistral, pour une statistique ;
- la ligne de comptage porte déjà `sensible` et `court_circuit` : la console sépare ces tours des vrais hors sujet.

Une détresse **avec** question (non court-circuitée, le cerveau a répondu) est classée normalement (AV5). Invariants que
le moteur garantit et teste : `court_circuit` ou `fin` dans `mur`, `aide_seule` ⇒ `outils = []`, `fiches_lues = 0`,
`rien_trouve = false` ; `reformulation` est faux sur un tour court-circuité ; un nom d'outil hors du catalogue part en
`inconnu` (AV14), jamais la chaîne du modèle.

## 3. E1 : signalement et abandon (fermé le 12/11, proposition de C1 retenue)

L'abandon est déjà dans l'avis (`fin = quitte`). Pour le signalement, le moteur rend le **thème** du tour dans la
réponse de `POST /v2/signalements` : `{id, theme}`. Le thème est connu tant que le tour est dans la mémoire de 2 h du
moteur ; au-delà, ou pour un tour jamais vu (redémarrage), ou avec `ORIENTIA_RELECTURE=off`, `theme` vaut `inconnu`,
une 17e valeur propre à cette réponse, jamais dans l'avis (vecteurs `signalements`, `themes_signalement`). Le site tient
un compteur agrégé à part, sans lien du tour vers la ligne de comptage.

## 4. La copie, côté moteur

- En-tête `x-clairiere-copie`, signature comme l'avis, secret `CLAIRIERE_COPIE_SECRET` (CP-R1 : signée avec le secret
  des avis, refusée).
- Envoyée **après un avis rendu 200** du même tour, jamais avant ni sans : le site revérifie contre la ligne du tour,
  qui doit porter l'avis. Table de décision complète : `envois` (21 cas, une condition qui manque et rien ne part).
- Préparée en mémoire, un essai, un second à 5 s sur erreur réseau ou 5xx, puis oubliée. Rien sur disque.
- Corps limité à 64 Kio ; au-delà le moteur ne l'envoie pas et le compte (CP-R6).
- Forme stricte côté site : aucune clé inconnue (CP-R3).
- **Filet du site, proposé** : une regex e-mail et téléphone à la réception ; un passage trouvé, la copie est refusée
  (204, rien écrit) et un compteur de fuites monte (CP-R7, CP-R8). Le banc du moteur vise 0 fuite ; ce filet attrape ce
  qui passerait quand même, pour un coût nul.

## 5. Effacements (site), un ajout

Le contrat D efface les copies d'une conversation à l'arrivée d'un avis `sensible` ou `sante_ecartee`. Il faut aussi
**marquer** la conversation et refuser ses copies suivantes : après un redémarrage, le moteur ne sait plus qu'elle était
souillée. Et proposé : un tour soldé en panne **sans avis** efface aussi les copies de sa conversation, puisqu'on ne
sait pas s'il était sensible (`effacements`).

## 6. Ce qui n'est pas dans le contrat mais coûte

Décision de Matteo (15221, 12/11) : le thème, le drapeau santé et la reformulation sont demandés **au routeur, dans
l'appel qu'il fait déjà** (`src/v2/routeur.py`, mistral-small, JSON, température 0, `max_tokens` 200), pas dans un appel
séparé. Deux conditions mesurées, sinon retour à l'appel séparé : le banc détresse du routeur rejoué avant et après,
même résultat ; la latence ajoutée mesurée (médiane, p90) et `max_tokens` suffisant. Rien ne change aux champs de
l'avis v2 ni à E3 (la crise par regex court-circuite avant l'appel).

Conséquence côté moteur : le routeur est dans `src/v2`, donc `src_v2_sha` change. Pour qu'une fusion seule ne change
pas le filtre servi, la consigne actuelle reste à l'octet avec `ORIENTIA_RELECTURE=off` ; la consigne étendue ne sert
qu'en `comptage` ou `copie`. Les mesures sont payantes et attendent le go de Matteo.

## 7. Amendement H (12/11, demande de Jarvis) : la copie porte ce qui l'a filtrée

Deux champs de plus dans la copie, requis, 12 caractères hexadécimaux chacun :
- `consigne_classement_sha` : empreinte de la consigne du classement séparé (`src/relecture/classement.py`, `CONSIGNE`),
  la même que `relecture.consigne_classement_sha` de `/health` ;
- `caviardage_sha` : empreinte de `src/relecture/caviardage.py` ET des données que ses règles lisent (`prenoms.json`,
  `communes.json`), même calcul que `src_v2_sha`. Choix de C2 : une liste de prénoms changée change le caviardage autant
  que le code.
Vecteurs : CP1 à CP4 les portent (valeurs DE TEST `aaaaaaaaaaaa` et `bbbbbbbbbbbb`) ; CP-R9 (champ absent) et CP-R10
(valeur qui n'est pas de l'hexadécimal sur 12) sont refusés en 400.
