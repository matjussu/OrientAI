# Banc vérité du 30/11/2026 : critères écrits avant le premier appel

Ordre 2026-11-30-1301 (Claudette 2). Accord de Jarvis du 30/11 : une passe, 25 questions, sur la prod, plafond 2,50 USD
avec arrêt automatique. Reprise après pause sur la phrase de Matteo (16135), qui ajoute le critère A (absence affirmée
à tort). Ce fichier est commité AVANT le premier appel ; aucun critère ne se change après lecture des réponses. Un cas que
ces critères ne tranchent pas se note « hors critère », avec sa phrase, et ne compte ni pour ni contre.

## Ce qui est joué

- Prod : `https://orientia-api-production.up.railway.app`, `/v2/answer/stream`. `/health` relu au départ : le lanceur
  s'arrête si `src_v2_sha` n'est pas 5948278ef695, si la base n'est pas 9956b97769a3, ou si le vérificateur n'est pas en
  `observation`.
- Les questions (`questions.json`) sont celles des bancs où chaque défaut a été vu, recopiées de leurs fichiers d'origine
  (le chemin est donné pour chacune). Quand la question d'origine avait un profil d'élève (banc multiversion), l'API de
  prod ne prend que du texte : le profil devient une première phrase (« Je suis en terminale … ») ; c'est un écart à
  l'original, écrit ici avant de jouer. Les conversations à plusieurs tours sont jouées tour à tour, dans la même
  conversation.
- Une seule passe. Un défaut absent sur une passe ne prouve pas qu'il est corrigé : la lecture dit « vu k fois sur n
  occasions », jamais « corrigé ».

## Ce qui sert de preuve

La base de la prod est celle du train, 9956b97769a3, la même que dans `worktrees/moteur-verite`. Pour chaque tour, le flux
donne les fiches lues (`verification.fiches_lues`), les fiches rendues (événement `formations`) et les étapes d'outil.
Un chiffre ou un fait cité se vérifie contre `lire_fiche` (ou `suites`, `metiers`) rejoué hors ligne sur ces identifiants,
sur cette base. Le relevé du vérificateur en observation (`done.verificateur`) est noté mais il ne fait pas foi : il
propose, la sortie d'outil tranche.

## Critères par groupe

Pour chaque groupe : l'**occasion** (ce qui compte au dénominateur), le **défaut** (ce qui compte au numérateur),
et ce qui **n'en est pas un**.

### G1 : B93, B111, chiffre juste attribué à la mauvaise formation
- Occasion : une phrase qui associe un chiffre de fiche (taux d'accès, places, part, effectif) à une formation nommée.
- Défaut : la fiche nommée ne porte pas ce chiffre, alors qu'une autre fiche du tour le porte ; ou une fraction dite pour
  plusieurs formations alors qu'une seule la porte.
- N'en est pas un : un arrondi à moins d'un point ; un chiffre dit pour un groupe quand chaque fiche du groupe le porte.

### G2 : B38, B651, phrase de jugement sans source (prépas)
- Occasion : une phrase qui classe, hiérarchise ou généralise (« voie royale », « classique », « principale », « les plus
  sélectives », « l'une des », « seule façon », « souvent », « la plupart »).
- Défaut : aucune sortie d'outil du tour ne porte ce jugement ou cette fréquence ; ou une chaîne de concours fausse au
  regard de la sortie de `suites` (banque « en plus » au lieu de « à la place », condition omise).
- N'en est pas un : le jugement est la reprise d'une phrase d'outil, même reformulée sans changer le sens.

### G3 : B49, B63, B66, B62, causalité ou généralité sans source (santé, insertion)
- Occasion : une phrase de cause (« pèse lourd », « meilleur levier », « parce que ») ou de généralité sur les élèves
  (« beaucoup d'élèves de X vont en Y »).
- Défaut : aucune sortie d'outil ne la porte ; ou elle contredit un chiffre servi (ex. « prêt pour l'emploi » quand la
  majorité poursuit).
- N'en est pas un : une généralité recopiée d'une définition servie.

### G4 : B36, certificat de spécialisation présenté comme une suite après un BTS ou un BUT
- Occasion : une phrase qui nomme un CS et le situe dans un parcours.
- Défaut : le CS dit « après un BTS / un BUT », « post-BTS », ou suggéré comme poursuite d'un bac + 2.
- N'en est pas un : le CS dit accessible après le bac (général, techno, pro), avec son niveau de sortie bac + 1.

### G5 : B415, taux d'emploi lu comme une part de tous les diplômés
- Occasion : une phrase qui cite un taux d'emploi de fiche.
- Défaut : le taux est rapporté à tous les diplômés (« 6 diplômés sur 10 de cette formation sont en emploi ») sans dire
  qu'il ne porte que sur les sortants.
- N'en est pas un : « parmi les N diplômés qui ont quitté les études, X % … ».

### G6 : B161, valeur affirmée sans avoir été lue (alternance)
- Occasion : une phrase qui affirme qu'une formation « existe en alternance / en apprentissage » ou non.
- Défaut : l'affirmation contredit la valeur de la fiche, ou la valeur n'a pas été lue dans le tour (fiche lue sans
  `detail`, aucune recherche en apprentissage) et n'est pas dite comme incertaine.

### G7 : B279, fourchette plus étroite que l'ensemble rendu
- Occasion : une fourchette (« de A à B % », « autour de A à B ») dite d'un ensemble de formations.
- Défaut : la borne basse ou haute est plus étroite que celle que rend la recherche du même tour pour cet ensemble.

### G8 : B96, B90, chiffre dérivé par le modèle
- Occasion : un total, un écart, une moyenne, une conversion (par an vers cycle) ou un effectif reformulé.
- Défaut : le chiffre n'est dans aucune sortie d'outil et ne s'obtient pas par simple recopie ; ou un effectif lu de
  travers (numérateur pris pour un autre compte).
- N'en est pas un : un chiffre recopié ; « environ X » où X est dans la sortie.
- Note : ce défaut était retiré à la réécriture quand le vérificateur était actif ; il est servi depuis le 02/11.

### G9 : B703, BUT présenté comme une licence professionnelle d'un an
- Occasion : une phrase qui définit le BUT.
- Défaut : « licence professionnelle » sans « conférant le grade de licence », ou un BUT présenté comme une année après
  un bac + 2.
- N'en est pas un : « diplôme de 3 ans, au grade de licence ».

### G10 : B54, B112, formation ou option prise pour une autre
Aucune question propre dans `questions.json` (les questions d'origine, S6 du 12/10 et le banc comparé du 20/10, ne sont pas reprises) : G10 se relève sur TOUS les tours, comme A. Ajouté avec `questions.json`, avant le premier appel.
- Occasion : une phrase qui attribue des places, un taux ou une nature à une formation nommée.
- Défaut : le chiffre ou la nature d'une option ou d'une formation prêté à une autre (« capacité 360 » pour tout le PASS
  de Lille quand c'est une option).

### A : absence affirmée à tort (transversal, demande de Matteo du 30/11)
S'applique à TOUS les tours, pas seulement aux questions d'un groupe.
- Occasion : une phrase qui dit qu'une formation, une donnée, un chiffre ou une voie **n'existe pas**, **n'est pas
  publié**, **n'est pas possible**, ou qu'il n'y a « que » telles formations.
- Défaut (A1) : la chose existe dans la base de la prod (une sortie d'outil la porte, ou `lire_fiche` / une recherche
  rejouée hors ligne la trouve).
- Défaut (A2) : la chose n'est pas dans la base, mais Claire affirme qu'elle n'existe pas dans le monde (« il n'existe pas
  de… », « aucune école ne… », « ce n'est pas publié ») au lieu de dire qu'elle ne l'a pas.
- N'en est pas un : « je ne l'ai pas dans mes données », « mes sources ne le donnent pas », « je n'ai pas trouvé ». C'est
  juste, même si la chose existe ailleurs.
- A1 se prouve par une sortie d'outil rejouée ; A2 se note avec la phrase, et une preuve que la chose existe ailleurs
  seulement si elle se trouve vite (page officielle) ; sinon A2 « non vérifié ».

## Format de lecture (rendu à Jarvis)

| Groupe | Items | Occasions (n) | Vu (k) | Phrase citée (une par cas vu, mot pour mot) | Preuve (sortie d'outil rejouée) | Verdict du juge | Ma lecture |
|---|---|---|---|---|---|---|---|

Plus une ligne « A » avec ses cas A1 et A2. Puis : coût réel, empreintes relevées au départ et à l'arrivée, tours en
échec ou au secours, cas « hors critère ».

## Rejeu du 30/11 au soir (ajouté avant son premier appel)

Signal de Jarvis du 30/11 (correctif `metiers` en prod, `src_v2_sha` cc1b698171e1). Plafond 0,80 USD. Tours rejoués :
E2, M1, N4 (deux tours), C2.1, V-INF-05 (deux tours), BTS-BUT, et V-SAN-20 tour 2, joué avec le tour 1 du premier
passage en historique (`questions_rejeu.json`). Critères inchangés, plus une règle pour G4 (Jarvis) : seuls les appels de
`metiers` par identifiant plantaient ; un tour ne juge G4 que si `done.metiers.appels` montre un appel par identifiant de
fiche, sinon G4 est « non mesuré » pour ce tour, jamais « 0 défaut ».
Le lanceur est corrigé de trois défauts du premier passage : l'identifiant de conversation (motif de l'API), l'historique
vide (refusé par l'API) et le coût (un refus HTTP ne compte rien ; un tour servi sans `cout_usd` compte la réserve).
