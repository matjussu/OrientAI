# Recette du lot du vérificateur des chiffres : rapport (29/10, Claudette 2, pour Jarvis puis Matteo)

Règle écrite et commitée avant le premier appel : `REGLE.md` de ce dossier (go de Matteo 13766). Lectures : `lecture.json`
et `a_relire.md` (`lire_recette.py`), `analyse_coupures.json` (`analyse_coupures.py`), `trois_reponses.md`.

## 0. En bref

- **Le lot n'entre pas sous cette forme** (règle, section 3, point 5) : B et C tombent sur le critère 4 (latence) et sur
  le critère 2 (perte de contenu face à A) ; C tombe aussi sur le critère 1, par un défaut du lot (B293).
- **La cause est la durée de la 1re rédaction en v9 et en v9l**, pas Scaleway : 8 tours sur 12 coupés avant la 1re
  rédaction en B comme en C, contre 1 sur 12 pour A, à débit égal et sans aucun secours chez Mistral. La v9 allégée ne
  change rien (piste 1 de B289 réfutée).
- **Ce que le modèle délibère pendant ces coupures n'est pas lisible** : la trace ne garde ni le texte du raisonnement
  ni l'appel coupé. Le lire demande une sonde payante (section 6, piste 1).
- **Critère 3 tenu** : 0 paire fausse sur les 107 valeurs rendues par le code.
- **La prod elle-même coupe 4 tours sur 12** sur ces questions (section 5).
- **Coût exact : 5,209392 USD facturés** (37 tours), sous le plafond de 11.

## 1. Ce qui a été joué

- Trois bras le même jour chez Scaleway, en alternance par conversation (`jouer.sh`), du 29/10 de 09h17 à 10h25 (Paris) :
  A = v2r de la prod (v8), B = lot + v9 `b403fa4aefd9`, C = lot + v9l `ebf0a7091930`. Témoins de démarrage verts.
- **Arrêt sur décision de Jarvis** (29/10, après le point d'étape à mi-banc) : critère 4 tombé pour B et C sans retour
  possible. Le lanceur a été arrêté (kill du `jouer.sh`, PID nommé) pendant la conversation V-INF-21 ; le tour de C en vol
  est allé au bout pour ne pas jeter un appel payé.
- **Joué** : 12 tours par bras, sur 8 conversations du vertical (V-INF-02, 03, 05, 10, 11, 12, 14, 16), plus V-INF-21.0
  par C seul. **Lu** : les 12 tours joués par les trois bras ; V-INF-21.0 (C seul) est exclu de toute comparaison.
  PIE-02 (lot v2) n'a été joué par aucun bras.
- **Coût facturé** : A 2,072205, B 1,461848, C 1,519909, C V-INF-21.0 0,155430 ; total 5,209392 USD (`budget.json`,
  conversation la plus chère 0,42921). A coûte plus que B et C parce que B et C sont coupés avant d'écrire.

## 2. Fournisseur réel du cerveau (demande de Jarvis)

| | A | B | C |
|---|---|---|---|
| appels au cerveau servis par Scaleway | 49 | 36 | 39 |
| appels passés en secours chez Mistral | 0 | 0 | 0 |
| débit médian (jetons de sortie par seconde) | 138,9 | 130,7 | 122,9 |

- Lu dans le journal par appel du tour (`appels`) : `ClientCompte` y écrit le modèle demandé, `glm-5.3` chez Scaleway,
  `zai-glm-5-3` pour le secours chez Mistral (`src/api/cerveau.py`, `_ChatCerveau.complete`). Un appel à Scaleway en
  échec n'y figure pas, mais il serait suivi d'un appel de secours, et il n'y en a aucun.
- « serveur : https://api.eu.mistral.ai » dans l'empreinte est un champ statique de la classe de version
  (`versions/v2.py`), pas une mesure. Le budget range tout sous « mistral » parce que le lanceur déduit le fournisseur
  du nom de modèle de la version (`lanceur.fournisseur`) ; le coût, lui, est calculé au tarif de Scaleway
  (`config.PRICES["glm-5.3"]`).

## 3. Critères (règle, section 3), sur les 12 tours appariés

| | A | B | C |
|---|---|---|---|
| échéances | 4 | 9 | 9 |
| dont avant la 1re rédaction | 1 | 8 | 8 |
| échéances sur un tour où A n'en a pas | - | 6 | 6 |
| secours servis | brouillon 3, fiches 1 | fiches 8, brouillon 1 | fiches 6, vide 2, brouillon 1 |
| latence médiane du tour | 97,2 s | 121,8 s | 121,1 s |
| 1re rédaction médiane (rédactions finies seulement) | 37,8 s | 37,5 s (0,99 x A) | 35,6 s (0,94 x A) |
| phrases retirées | 5 | 1 | 1 |
| repères « chiffre à vérifier sur sa fiche officielle » | 0 | 0 | 0 |
| valeurs rendues par le code | - | 44 (4 réponses) | 63 (4 réponses) |

1. **0 phrase juste retirée, hors chiffres libres.**
   - B : tenu. La seule phrase retirée (V-INF-02.0) porte « environ un sur deux », chiffre libre adossé de façon
     ambiguë (50 % : 4 porteurs). Mais les places et le taux de Lens partent avec elle, et la réécriture qui l'aurait
     reformulée a été coupée par l'échéance.
   - C : **tombé**. V-INF-11.0, phrase juste : « une proposition a été faite à [[psup:2701#Taux d'accès]] des candidats
     en 2025, contre [[psup:2701#Taux d'accès@2024]] en 2024 », relevée « année écrite 2025, valeur de 2024 ». C'est un
     défaut du contrôle d'année (B293, section 6) : le jeton daté suivi de sa propre année est jugé contredit. Paire
     suspecte, réécriture coupée par l'échéance, phrase retirée : la réponse perd les places, les candidats et le taux
     d'accès d'Aix, que A donne.
2. **Aucune perte de contenu due au mécanisme face à A** : **tombé pour B et pour C.** Sur les 6 tours où B a une
   échéance et pas A (V-INF-02.0, 02.1, 03.0, 05.0, 11.0, 14.1), l'élève reçoit 5 fois la liste brute des fiches au lieu
   d'une réponse, et une fois le brouillon amputé d'une phrase. Pour C (V-INF-02.1, 03.0, 05.0, 11.0, 12.0, 14.1) : 4 fois
   les fiches, une fois « Je n'ai pas pu terminer ma réponse à temps » sans rien (V-INF-12.0), une fois le brouillon
   amputé. En plus, V-INF-10.1 : A et C sont tous deux en échéance, mais A sert son brouillon et C ne sert rien.
3. **Paire 0 fausse : tenu.** 107 valeurs rendues par le code dans 8 réponses (B : V-INF-02.0, 10.1, 12.0, 16.0 ; C :
   V-INF-02.0, 10.0, 11.0, 16.0), relues ligne à ligne : chacune est dans une proposition qui désigne sa formation, ou
   porte le nom écrit par le code. Les 17 noms écrits (B 2, C 15) désignent la bonne formation, dont deux « (dans
   l'ordre : A ; B) » justes (C, V-INF-10.0 et 11.0). Le chiffre national de V-INF-10.0 (C) est dit « au niveau
   national », jamais nommé. Une valeur dérivée relue sur son jeton : « 84 % ont eu une mention » est
   `Part des admis avec mention` de psup:4345. Réserve : seules 8 réponses sur 24 ont rendu des valeurs, la relecture
   porte sur peu de texte.
4. **Latence : tombé pour B et pour C.** 9 échéances contre 4 pour A. La médiane de la 1re rédaction (0,99 et 0,94 fois
   celle de A) tiendrait le seuil de 1,3, mais elle ne compte que les rédactions qui ont fini : 4 sur 12 en B et en C,
   11 sur 12 en A. Elle est biaisée vers les cas rapides et ne se lit pas comme un succès.
5. **Choix : ni C ni B. Le lot n'entre pas sous cette forme.**

## 4. Ce qui se passe pendant les coupures (demande de Jarvis)

Lu dans `analyse_coupures.json`. Ce que la trace garde : par appel, la durée, la raison de fin et le nombre de jetons de
raisonnement. Ce qu'elle ne garde pas : le texte du raisonnement (jamais journalisé, `pipeline.py` n'en garde que la
longueur), et l'appel coupé lui-même (l'exception part avant le journal). Pour un appel coupé, la durée minimale est le
délai qui lui restait (« échéance de X s dépassée, le flux écrit encore »), et ses jetons sont **estimés** à cette durée
fois le débit médian du bras.

- **Sur les 16 coupures avant la 1re rédaction (8 en B, 8 en C), 15 sont des appels qui écrivent encore** après 9 à
  101 s (B : 28 à 84 s, C : 9 à 101 s), soit environ 1 100 à 12 400 jetons estimés, sans avoir fini. La 16e (B,
  V-INF-02.1) est l'échéance atteinte avant l'appel, après l'appel de 16 384 jetons décrit plus bas. Une 1re rédaction
  finie de A raisonne **3 985 jetons** en médiane (11 rédactions). **10 des 15 appels coupés ont écrit plus de 60 s**
  (B 6, C 4) : au moins 7 400 jetons estimés, près de deux fois une rédaction de A, et sans avoir fini.
- **L'appel coupé vient après 1 à 4 recherches** (B : médiane 3, C : médiane 2,5), autant que A avant sa rédaction (2
  à 4). Que l'appel coupé soit la rédaction est **supposé** : il peut aussi être un appel qui choisit une recherche de
  plus, la trace ne le dit pas.
- **Les rédactions qui finissent ne sont pas plus longues** : médiane 4 236 jetons en B (4 rédactions), 4 068 en C (4),
  3 985 en A (11). Le v9 ne rallonge donc pas toutes les rédactions : une partie finit comme en v8, une autre part très
  loin. Supposé, à partir de ces seuls comptes : la distribution est bimodale.
- **Le raisonnement déborde aussi dans les appels de recherche**, avant la rédaction : médiane 1 339 jetons par appel
  de recherche en B, 1 004 en C, 792 en A. En B, deux appels de recherche à 12 839 jetons (V-INF-14.1, 89 s) et
  **16 384 jetons sans un mot de texte, fin `length`** (V-INF-02.1, 104,6 s, le tour entier). Le plafond de sortie du lot
  vitesse est éteint (`PLAFOND_ACTIF = False`, B149) : 16 384 est la limite par défaut du fournisseur (supposé, non
  mesuré). A a aussi des appels longs (8 272 jetons en rédaction sur V-INF-03.0, 8 922 en recherche sur V-INF-14.0),
  mais aucun au-delà de 9 000.
- **L'entrée n'explique pas l'écart** : à la 1re rédaction, 12 600 à 27 300 jetons d'entrée en A, du même ordre en B et en C
  (le prompt v9 ajoute quelques centaines de jetons).
- **Ce que le modèle délibère** (choix des libellés, règle de même proposition, forme des jetons) : **non établi.**
  Aucune donnée de ce banc ne permet de le dire. La mesure hors ligne du 28/10 chez Mistral (`docs/chiffres/mesures/
  latence_v9.json`) le laissait déjà prévoir : raisonnement de la 1re rédaction 1,65 fois plus long en v9, peu lié au
  nombre de jetons écrits (corrélation 0,3 ; déjà 1,68 fois sans aucun jeton). Une hypothèse compatible : la
  délibération porte sur la consigne elle-même (comment désigner) plus que sur chaque jeton. Elle reste à vérifier.
- **La v9l ne réduit rien** : 8 coupures sur 12 comme la v9. Les deux lignes retirées (puce et intertitre, B286)
  n'étaient pas la cause. Ce qui reste commun à v9 et v9l, c'est la section des chiffres désignés : jeton de valeur,
  libellé exact, citation.

## 5. La prod (bras A) à part

A est la v2r servie depuis le 28/10. Sur ces 12 tours, chez Scaleway le même jour : **4 échéances sur 12** (V-INF-05.1,
10.0, 10.1, 14.0) ; 3 après la 1re rédaction (réécriture coupée, brouillon servi), 1 avant (V-INF-14.0, liste des
fiches servie). Latence médiane 97 s. C'est le même ordre que le 27/10 pour la v2p (4 échéances sur 9 de ces tours,
`results/multiversion/2026-10-27_banc_v2q/`). Une réponse servie sur trois, sur ces questions, l'est par un secours. Ce
constat ne dépend pas du lot ; il est à porter au chantier de la vitesse, pas à cette recette.

## 6. Pistes, par mécanisme, sans banc

1. **Lire la délibération avant de toucher au prompt** (sonde, sur go). Le seul moyen de savoir ce que le modèle
   délibère. Code hors ligne : garder le texte du raisonnement dans la trace d'un banc (champ à part, jamais en prod).
   Que Scaleway rende ce texte n'est **pas établi** : la sonde du 26/10 (`docs/prod/mesures/journal_par_appel/
   sonde_raisonnement_2026-10-26.json`) n'a lu que des comptes. Première étape gratuite : lire la forme de la réponse
   du SDK sur une trace existante, sinon un appel minuscule (quelques centimes). Puis rejouer 3 ou 4 des tours coupés
   (V-INF-03.0, 05.0, 11.0, 14.0) en B et en A : environ 1 USD estimé (0,10 à 0,15 USD par tour mesuré ici), sur go.
2. **B293, défaut du contrôle d'année** (gratuit, hors ligne) : un jeton daté suivi de sa propre année n'est jamais
   contredit. Test sur la phrase réelle de V-INF-11.0, levier de sabotage. Ne change pas la latence, mais aurait évité
   le retrait de la phrase juste de C.
3. **Retirer la délibération du chemin critique** (à concevoir, sans banc pour l'instant). Le mécanisme du lot tient
   ses garanties côté code (critère 3, falsifications) ; ce qui coûte, c'est que le modèle désigne pendant qu'il
   rédige. Trois formes possibles, aucune mesurée :
   - (a) désignation plus simple à écrire : un numéro court par valeur, donné par l'outil (« [[psup:7520#3]] »), au lieu
     d'un libellé à recopier exactement. Moins de choix à faire, moins de délibération (supposé) ;
   - (b) rédaction en v8, puis un second appel court qui remplace chaque chiffre par son jeton. Un appel de plus, mais
     sans raisonnement long (supposé ; `reasoning_effort="low"` chez Scaleway n'écrit aucun raisonnement, Q5 du 26/10,
     un seul cas mesuré) ;
   - (c) le code apparie lui-même chiffre et valeur dans une rédaction v8, comme le vérificateur avant le lot. C'est
     ce que le lot a remplacé, avec ses refus à tort mesurés : à ne rouvrir que si (a) et (b) échouent.
   La piste 1 dit laquelle viser : si le modèle délibère sur les libellés, (a) ; sur la règle de proposition, (b).
4. **Le plafond de sortie** (B149, éteint le 26/10) : il ne corrige pas le v9, mais un appel de recherche à 16 384
   jetons sans texte (V-INF-02.1) est une dépense que rien ne borne aujourd'hui, en prod aussi. À rouvrir avec le
   chantier de la vitesse, pas avec ce lot.

## 7. Les trois réponses choisies avant lecture

En entier dans `trois_reponses.md`, A, B, C côte à côte.

- **V-INF-11.0** (Saint-Charles, lieu concurrent) : A répond complètement en 93 s, avec les deux BUT et les cinq
  licences chiffrés. B : coupé, l'élève reçoit la liste brute des fiches. C : coupé après le brouillon, qui est servi ;
  bonne structure, noms justes, mais la phrase d'Aix (places, candidats, taux d'accès) est retirée par B293.
- **V-INF-05.1** (coût sur cinq ans) : les trois bras sont en échéance. A sert son brouillon, une réponse utile mais
  amputée (les coûts des années 4 et 5 manquent, les frais de 3 ans ne sont qu'en tête). B et C servent la liste brute
  des fiches.
- **PIE-02.0** (fraction de l'élève, chiffres nationaux) : **non joué**, la recette a été arrêtée avant le banc lot v2.

## 8. Écarts à la règle, et ce qui a changé en cours de route

- **Arrêt à 36 tours sur 72**, sur décision de Jarvis : critères 1 à 3 lus sur ce qui a été joué. Le critère 3 ne porte
  que sur 8 réponses.
- **`lire_recette.py` modifié en cours de banc**, sans toucher aux critères : (i) décompte des appels Scaleway et des
  secours Mistral par tour et par bras (demande de Jarvis) ; (ii) lecture restreinte aux tours joués par les trois bras
  (V-INF-21.0, joué par C seul, exclu).
- **`git_commit` des lignes** : cddfc244 au départ, puis 2bc424d0 pour les tours de B et C joués après le commit de
  `docs/chiffres/INTEGRATION-v2s.md` (documentation seule, `src_v2_sha` inchangé, vérifié par les empreintes du
  lanceur). Le bras A tourne sur l'archive de origin/main, sans `git_commit`.
