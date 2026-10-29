# Rejeu du raisonnement : ce que le modèle délibère quand la rédaction part loin (29/10, Claudette 2)

Go de Matteo 13774 (passage 1) puis 13779 (passage 2), relayés par Jarvis. Règle :
`results/multiversion/2026-10-29_rejeu_raisonnement/REGLE.md` (sections 1 et 2, avenant section 5). Mesures :
`lecture.json` (`lire_rejeu.py`), `classement.json` (classement par catégorie, ci-dessous), textes dans `raisonnements/`
(un fichier par appel au cerveau). Rien sur la prod : remis à Jarvis pour Matteo.

## 1. L'essentiel

- **La règle de même proposition ne coûte rien** : 0 à 2 % du raisonnement des rédactions de B.
- **Ce qui allonge la rédaction de B, c'est la forme des chiffres, plus deux effets qui en découlent** :
  - B discute des jetons et des libellés (quel libellé exact, que mettre dans le jeton, valeur calculée par Clairière ou
    non) : 48 % du texte de la rédaction coupée de V-INF-03.0, 18 % de celle de V-INF-11.0 ;
  - A ne parle pas de jetons. Mais il délibère, lui, sur les arrondis oraux du v8 (quelle fraction, écart de 2,5 points
    au plus) : 22 % et 10 % sur les mêmes tours. **La v9 n'a pas ajouté une délibération sur la forme des chiffres, elle
    l'a remplacée par une plus longue** (+3 334 et +2 379 caractères) ;
  - sur V-INF-11.0, B **écrit en plus un brouillon de sa réponse, jetons compris, dans son raisonnement** : 4 594
    caractères, contre 747 chez A.
- **La prudence sur ce qui n'est pas sourcé est la plus grosse charge commune** : 21 à 42 % du texte, dans les deux bras
  (« est-ce que je peux le dire sans source », « lis sa fiche avant de la citer », modalités d'admission). Ce n'est pas
  propre au lot.
- **Aujourd'hui A coupe autant que B** : 2 tours sur 3 dans chaque bras (V-INF-03.0 et V-INF-14.0), et V-INF-14.0 est
  coupé des deux côtés **dans un appel de recherche, pas dans la rédaction**. C'est la prod (B295, chantier de la vitesse).
- **Pour les voies** : la mesure renforce (b) et lui ajoute une piste ; (a) en ressort moins sûre. Section 5.

## 2. Ce qui a été joué, et ce qu'il a coûté

- **Passage 1** (11h02 à 11h12) : V-INF-03.0, 11.0, 14.0, A et B, puis arrêt sur la réserve avant V-INF-05. **0,987746
  USD**, et **aucun texte enregistré**. Mon défaut : la recopie de `appels_cerveau` manquait dans `V2J`, dont héritent
  `v2r` et `v2r9`, et le test passait par `V2I` seule (REGLE, section 5 ; ce qui reste lisible : `PASSAGE-1.md` dans le
  dossier du passage 1).
- **Correctif** `d0ba3919`, testé par les 11 versions réellement jouées, avec un témoin rouge sur le code d'avant.
  Contrôle automatique après chaque tour, `--exige-raisonnement` (condition de Jarvis).
- **Passage 2** (après le signal de tour mémoire de Jarvis) : les mêmes 3 tours, A et B. **0,606039 USD** (`budget.json`
  de ce dossier). Le contrôle du premier tour est passé. Le texte est enregistré sur les 22 appels (11 par bras ; « 18 » dans la 1re version, compte faux), dont les 4 appels
  coupés (partiels de 7 544 à 25 644 caractères). Les 22 appels ont été servis par Scaleway, aucun secours chez Mistral.
- **Total des deux passages : 1,593785 USD.** Chaque passage avait son propre plafond de 1,20 USD (deux go).
- **Lancement interrompu** : à 11h16:07, j'ai lancé sur le go 13779 avant le signal de tour mémoire de Jarvis, arrivé
  juste après. Arrêt par PID nommé 8 s plus tard. Rien n'a été écrit (journal gardé :
  `jouer_lancement_interrompu.log`). Coût non mesurable, au plus quelques centimes, probablement nul.

## 3. Issues par tour (passage 2)

| Tour | Bras | Issue | Appels (durée, fin, jetons de raisonnement) |
|---|---|---|---|
| V-INF-03.0 | A | échéance pendant la 1re rédaction, fiches servies (123,9 s) | 4 recherches (8,5 ; 1,4 ; 5,9 ; 20,0 s), puis rédaction **coupée à 82,3 s**, 25 644 caractères de raisonnement |
| V-INF-03.0 | B | échéance pendant la 1re rédaction, fiches servies (123,8 s) | 4 recherches (31,0 ; 1,3 ; 7,0 ; 11,8 s), puis rédaction **coupée à 66,0 s**, 19 566 caractères |
| V-INF-11.0 | A | réponse complète (94,6 s) | 2 recherches (12,7 ; 32,8 s), puis rédaction 44,3 s, 3 414 jetons, 11 915 caractères |
| V-INF-11.0 | B | réponse complète (92,7 s) | 2 recherches (21,1 ; 3,4 s), puis rédaction **63,7 s, 5 483 jetons** (x 1,44 en durée, x 1,61 en jetons), 19 962 caractères |
| V-INF-14.0 | A | échéance avant la 1re rédaction, fiches servies (122,5 s) | recherche 6,7 s, puis **une recherche de 86,7 s à 8 321 jetons**, puis un appel coupé à 23,5 s |
| V-INF-14.0 | B | échéance avant la 1re rédaction, fiches servies (123,8 s) | 2 recherches (8,4 ; 17,3 s), puis un appel coupé à 93,9 s, 26 061 caractères, **qui prépare une recherche** (« Let me call » vers la fin du texte) |

- Sur V-INF-11.0, l'écart de durée de la rédaction (x 1,44) est du même ordre que celui de la recette (x 1,65 à débit
  égal, rapport du lot).
- La recette avait coupé B sur les trois tours et A sur un seul (V-INF-14.0). Aujourd'hui, A coupe aussi V-INF-03.0 :
  sa rédaction raisonne 25 644 caractères en 82 s, dont 22 % sur les arrondis.

## 4. Ce que le modèle délibère

### 4.1 Méthode, et ce qui en a été corrigé

- **La règle fixait un comptage lexical** (section 2.3, `lecture.json`). Ce comptage est **faussé** et je ne le retiens
  pas : le motif « format » attrape « formation », et « # » attrape les intertitres. Défaut vu à la lecture : A, qui
  n'écrit aucun jeton, en avait 32 à 51 %.
- **Classement retenu**, fait après la lecture et donc à prendre comme tel : chaque paragraphe du raisonnement (bloc
  séparé par une ligne vide) va dans la 1re catégorie dont un motif y figure. Les motifs sont en mots entiers et
  recopiés dans `classement.json`. Deux catégories sont ajoutées à celles de la règle, parce que le texte les impose :
  - « arrondis v8 », la contrepartie de A aux jetons de B ;
  - « prudence sur la source ».
- **Deuxième correction** : les paragraphes du brouillon de B contiennent des jetons, et ils comptaient donc comme
  « jetons ». La catégorie est recomptée sur les seuls paragraphes où le modèle parle de jetons ou de libellés ; les
  brouillons à jetons sont comptés à part.

### 4.2 Les rédactions (A en v8, B en v9), en caractères du raisonnement

| Rédaction | Total | Jetons et libellés (discutés) | Arrondis du v8 | Brouillon à jetons | Même proposition | Prudence sur la source | Portée, complétude |
|---|---|---|---|---|---|---|---|
| V-INF-03.0 A (coupée) | 25 644 | 297 (1 %) | 5 751 (22 %) | 711 | 0 | 6 483 (25 %) | 2 337 (9 %) |
| V-INF-03.0 B (coupée) | 19 566 | **9 382 (48 %)** | 0 | 145 | 0 | 4 854 (25 %) | 559 (3 %) |
| V-INF-11.0 A (finie) | 11 915 | 0 | 1 176 (10 %) | 747 | 0 | 3 754 (32 %) | 774 (7 %) |
| V-INF-11.0 B (finie) | 19 962 | **3 555 (18 %)** | 0 | **4 594** | 316 (2 %) | 6 605 (33 %) | 2 730 (14 %) |

Le reste est le contenu lui-même : quelles formations, quels chiffres retenir, quel conseil.

### 4.3 Ce que disent les hésitations

Les hésitations sont les phrases qui commencent par « Actually », « Hmm » ou « Wait ». Je les reformule ici, sans
recopier le texte.

- **B, jetons et libellés** (5 hésitations sur V-INF-03.0, 3 sur V-INF-11.0) :
  - le modèle cherche le libellé exact que l'outil écrit devant la valeur : un libellé long, avec sa parenthèse « calcul
    de Clairière », se raccourcit-il dans le jeton ?
  - il se demande ce qui va exactement dans le jeton, et rappelle la syntaxe ;
  - il revient sur le choix entre une valeur calculée par Clairière et la valeur brute.
- **A, arrondis** : il vérifie fraction par fraction l'écart permis (une valeur à 2 points de la fraction passe, une à
  5 points ne passe pas), et revient deux fois sur la même liste d'arrondis.
- **Les deux, prudence** : « puis-je l'affirmer sans source », « la consigne dit de lire la fiche avant de citer », « je
  ne dois pas décrire comment Parcoursup évalue ». B revient quatre fois de suite sur la même consigne (« lis sa fiche »)
  sur V-INF-11.0.
- **Les deux, portée** : faut-il parler de l'insertion, des BTS, des écoles privées, alors que la question ne le demande
  pas.
- **Même proposition** : aucune hésitation n'y porte, dans aucun des deux bras.

### 4.4 Les appels de recherche coupés (V-INF-14.0)

- A brûle 86,7 s et 8 321 jetons dans un appel qui choisit les fiches à lire.
- B brûle 93,9 s dans un appel qui en prépare un autre. Son texte : 42 % de prudence (faut-il lire encore une fiche
  d'alternance, faut-il vérifier le calendrier de MonMaster), 45 % de contenu, 3 % de jetons.
- La coupure de V-INF-14.0 ne dépend donc pas de la consigne des chiffres. C'est l'appel de recherche sans plafond de
  sortie (B295), dans les deux bras.

## 5. Recommandation de voie, mise à jour

Rappel de la proposition (`docs/chiffres/PROPOSITION-voie-designation.md`, section 2) :
- (a) : un numéro court par valeur ;
- (b) : rédiger en v8, puis un appel qui pose les jetons ;
- (c) : le code apparie sur la rédaction v8.

- **(b) reste la voie que je recommande, et la mesure lui donne sa raison** : ce qui allonge la rédaction v9, c'est de
  désigner en rédigeant (discussion des libellés, brouillon à jetons dans le raisonnement), pas la règle de même
  proposition. (b) retire exactement cela de la rédaction.
- **Piste neuve pour (b), non mesurée** :
  - en (b), l'arrondi peut aussi sortir de la rédaction. Le modèle écrit le nombre lu, et le code arrondit quand l'appel
    suivant pose le jeton ;
  - la rédaction perdrait alors aussi les 10 à 22 % que A consacre aux arrondis ;
  - **supposé** : rien ne dit que le modèle ne déplacera pas cette délibération ailleurs. À vérifier sur une sonde de
    durée, avec la consigne écrite.
- **Les deux conditions de (b) tiennent** :
  - l'appel qui pose les jetons remplace la réécriture du vérificateur au lieu de s'y ajouter ;
  - sa durée est mesurée sur des tours réels.
  Un jeton posé sur un texte déjà écrit ne demande pas de délibérer le libellé en rédigeant, mais il le demande dans cet
  appel-là : sa durée reste l'inconnue.
- **(a) en ressort moins sûre** : un numéro court retirerait la recherche du libellé exact, mais pas le fait de désigner
  en rédigeant. Or c'est cela qui fait écrire à B un brouillon à jetons dans son raisonnement (4 594 caractères sur
  V-INF-11.0). Je ne la recommande pas avant (b).
- **(c) reste écartée** (paire lisible pour 43,6 % des chiffres en v8).
- **Hors du lot, pour la prod** :
  - la prudence sur la source pèse 21 à 42 % du raisonnement dans les deux bras ;
  - les appels de recherche longs (B295) coupent V-INF-14.0 des deux côtés ;
  - ce sont les deux plus gros leviers de la vitesse, et ni l'un ni l'autre ne tient au vérificateur. À porter au
    chantier de la vitesse.

## 6. Limites

- 3 tours, un passage, un jour. Scaleway lent ou non ce jour-là : non mesuré à part. Le débit des rédactions finies de
  V-INF-11.0 est de 90 jetons de sortie/s (A) et 97 (B) : B n'était pas plus lent, il a écrit plus.
- Classement par motifs, fait après la lecture (section 4.1). Les ordres de grandeur sont robustes ; les pourcentages au
  point près ne le sont pas. Le raisonnement est en anglais pour l'essentiel ; les motifs couvrent les deux langues.
- Les rédactions coupées de V-INF-03.0 sont partielles : on lit ce qui a été délibéré avant la coupure, pas ce qui
  restait à faire.
