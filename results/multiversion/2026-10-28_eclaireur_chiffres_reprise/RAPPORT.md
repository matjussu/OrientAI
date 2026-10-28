# Éclaireur des chiffres désignés : rapport sur les 24 tours (1er passage 5, reprise 19)

28/10/2026, Claudette 2. Ordre 2026-10-28-0840. Gos de Matteo 13732 et 13739.

- Règles : `../2026-10-28_eclaireur_chiffres/REGLE.md`, puis `REGLE.md` de ce dossier pour la reprise.
- Diagnostic du 1er passage : `../2026-10-28_eclaireur_chiffres/DIAGNOSTIC.md`.
- Mesures : `lecture.json`, `refus_meme_proposition.json`, `pertinence.json`, et les fichiers `a_relire_*.md`, relus à
  la main.
- 3 réponses : `trois_reponses.md`.

Ce n'est pas un banc de recette : aucun verdict de prod.

## 0. En bref

1. **Le mécanisme tient sa promesse sur la paire**. Aucun chiffre servi n'est attaché à une autre formation que la
   sienne : chaque chiffre servi est écrit par le code depuis la fiche du jeton. Aucune garantie rouge. Pertinence des
   chiffres rendus : 99,3 % (148 sur 149), contre 97,3 % pour la v2r. Moins de chiffres par réponse : -30 % sur les 13
   tours servis normalement des deux côtés.
2. **Son coût, c'est la perte de contenu juste, plus que l'argent.** Facturé, la reprise coûte autant que la v2r sur
   les mêmes tours (1,180 contre 1,212 USD). Mais sur 20 phrases retirées des réponses, **17 étaient justes**. Les
   causes, par ordre de poids :
   - le secours : quand l'échéance tombe pendant la réécriture, le code retire toutes les phrases relevées ;
   - deux défauts de ma règle : l'année, et le découpage aux « ; » ;
   - une lecture fautive : « 8 vœux », lu comme un effectif.
3. **La règle de même proposition reste la première cause de réécriture**, mais elle a changé de forme. Au 1er passage,
   les 25 refus étaient des lignes sans marqueur. À la reprise, sur 35 refus :
   - 20 lignes sans marqueur ;
   - 8 valeurs placées après un « ; » ;
   - 4 refus dus à mon défaut d'année ;
   - 3 propositions qui désignent deux formations.
   La v9 corrigée a fait reprendre l'identifiant dans les puces de 4 tours sur 6 concernés, pas dans les autres.
4. **Mistral était lent pendant la reprise** (débit divisé par deux environ, un appel resté 122 s sans réponse) :
   10 tours sur 19 à l'échéance, dont 7 sans aucun brouillon du modèle (secours du code). Latence, échéances et secours
   sont annotés « Mistral lent » et non interprétés. La v9 n'est donc mesurée que sur 12 tours de la reprise.
5. **Corrigé après le banc** (commit de ce rapport, tests verts) :
   - année d'un jeton daté (4 refus à tort) ;
   - unité redoublée « 56 places places » ;
   - fourchette qui reprenait son libellé dans la phrase du modèle.
   Le rejeu A et B des archives sur ce code reste à faire au prochain tour mémoire (Claudette 1 construisait).

## 1. Coût exact

| | Facturé | Prix public |
|---|---|---|
| 1er passage, 5 tours | 0,555371 | 0,829225 |
| Reprise, 19 tours | 1,180476 | 1,916477 |
| **Total, 24 tours** | **1,735847 USD** | 2,745702 USD |
| v2r, mêmes 24 tours | 1,566568 | 2,582634 |

À ajouter : les appels coupés du 1er passage (V-INF-10.0 et PIE-02.0 arrêtés en cours), **non mesurés** (supposé moins
de 0,25 USD). Plafonds tenus : 3,90 au 1er passage, 2,50 à la reprise.

## 2. Ce que Mistral a fait (annoté « Mistral lent »)

- Débit des appels au cerveau : 160 à 800 caractères par seconde à la reprise, contre 450 à 1 170 au 1er passage, une
  heure plus tôt, sur la même version.
- Échéances : 10 tours de la reprise sur 19 (1 sur 5 au 1er passage). Secours :
  - fiches (aucun brouillon du modèle) : 5 ;
  - vide (le premier appel n'a jamais répondu) : 2 ;
  - brouillon, la réécriture étant coupée : 3.
- Latence médiane : 102,4 s contre 27,2 s pour la v2r. **Non interprétable.** Questions de coût : V-INF-05.0 76 s contre
  62 s, V-INF-05.1 121 s contre 45 s (échéance), V-INF-16.0 123 s contre 22 s (appel pendu).
- Suite : rejeu ciblé plus tard, si les délais font tomber un point dur (règle du 26/10).

## 3. Oublis de repère et chiffres libres (1er brouillon)

10 chiffres libres dans 5 tours :
- **Vrais oublis** (chiffre de fiche écrit à la main) :
  - « 78 places », « la moitié des candidats », « les 2 % » (V-INF-02, 1er passage) ;
  - « 69 % en 2024, 66 % en 2023 », « 175 places » (V-MAT-02.1) ;
  - « un diplômé sur deux » (PIE-02).
  La réécriture les corrige quand elle a le temps.
- **Faux positifs du contrôle** :
  - « Je trouve 8 vœux de PASS » (V-SAN-20.1) : « vœux » fait lire un compte de formations comme un effectif ;
  - « pas neuf sur dix » / « 90 % » (PIE-02) : la fraction dite par l'élève n'est jamais exemptée (le vérificateur ne
    reconnaît pas une fraction comme venue de l'élève).
- **Trou** : « un tiers de ses admis » n'est pas lu (B281).

Jetons invalides :
- 1er passage, 5 : 3 dus à mon défaut de parenthèse imbriquée, corrigé ; 2 « Texte publié par la source ».
- Reprise, 1 : « diplômés sortis des études », libellé tronqué par le modèle ; le vrai est « diplômés sortis des études,
  suivis à 12 mois ».

## 4. Règle de même proposition : la forme exacte de chaque refus (B258)

`refus_meme_proposition.json` donne les 60 refus, ligne par ligne :

| Forme écrite par le modèle | 1er passage | Reprise |
|---|---|---|
| Ligne sans marqueur (puce sous un intertitre ou une ligne d'introduction, ou formation nommée en clair) | 25 | 20 |
| Valeur après un « ; » dans une ligne qui désigne déjà la formation (« [[id]] : [[id#Places]] places ; une proposition a été faite à [[id#Taux d'accès]] ») | 0 | 8 |
| Année écrite pour un autre jeton daté de la proposition (« [[id#Taux d'accès]] (il était de [[id#Taux d'accès@2024]] en 2024) ») : **mon défaut, corrigé** | 0 | 4 |
| Deux formations dans la proposition (« Luminy [[a]] : [[a#...]], plus une seconde entrée à Luminy [[b]] ([[b#...]]) ») | 0 | 3 |

- Relues une à une, toutes ces paires sont **justes** : le jeton porte l'identifiant de la formation dont parle la ligne.
- Tours réécrits pour cette seule règle : 4 (V-INF-05.0, V-INF-10.0, V-INF-11.0, V-SAN-19.1).
- **Ce que la v9 peut corriger** :
  - les 20 lignes sans marqueur viennent de 3 tours (V-MAT-02.1, PIE-02, et deux puces de V-INF-10.0), où le modèle
    écrit ses puces sous un intertitre « **La sélectivité, en chiffres** » sans identifiant ; ailleurs, il le reprend
    (V-SAN-19.1, V-INF-11.0, V-INF-12.0) ;
  - les 8 refus après « ; » viennent de ce que la v9 recommande elle-même le « ; » pour séparer deux formations, et que
    le modèle l'emploie aussi au sein d'une même formation.
  Une ligne du v9 (« après un point-virgule, reprends l'identifiant ») les traiterait. Hériter de la désignation avant
  le « ; » accepterait par construction une paire fausse dès que le modèle oublie le second marqueur (critère de
  falsification) : non retenu.

## 5. Phrases justes réécrites ou retirées à tort (B259)

| | Phrases retirées | dont justes |
|---|---|---|
| 1er passage | 3 | 1 (V-INF-03.0, défaut de parenthèse) |
| Reprise | 17 | 16 |

Les 16 de la reprise :
- **PIE-02 : 8.** Secours après échéance : tout le bloc « Les chiffres pour ce master » (puces sans marqueur) et la
  réponse à la question (« un diplômé sur deux »).
- **V-INF-11.0 : 4.** Secours : la ligne d'Aix (défaut d'année), Luminy (deux formations), « Côté admis ». La réponse
  servie ne montre plus que le BUT d'Arles.
- **V-INF-10.0 : 2.** Les deux puces de chiffres clés (BUT, EFREI), refusées après « ; » malgré la réécriture.
- **V-MAT-02.1 : 1.** Défaut d'année.
- **V-SAN-20.1 : 1.** « 8 vœux ».

La perte de contenu est le vrai coût mesuré du mécanisme. Elle tient à trois choses :
1. le retrait sans seconde chance quand la réécriture est coupée ;
2. deux défauts de ma règle, dont un corrigé et un à traiter par la v9 ;
3. une lecture fautive du vérificateur.

## 6. Notions mal nommées dans la forme dans la phrase (B257)

**6 sur 106 jetons de valeur** :
- 5 sur « Accès des terminales (pro / général) » : le modèle écrit « X des candidats de terminale pro ont reçu une
  proposition ». L'outil mesure la part de cette série parmi les candidats en position de recevoir une proposition, et
  sa définition dit « Ne dit pas : la chance d'un élève de cette série ». **C'est un contresens.**
- 1 sur « candidatures » pour « candidats ayant postulé ».

Le reste reprend la notion de l'outil (« a fait une proposition à X des candidats », « en emploi à 12 mois »).

## 7. Pertinence (mesure 6) et forme

- Pertinence, jugée notion par notion contre la question (liste des jugements dans `pertinence.py`) :
  - v2r9 : 148 sur 149 ;
  - v2r : 1 040 sur 1 069 (part des femmes, des boursiers, de la même académie, insertion nationale dans une question
    de sélectivité).
- Chiffres par réponse, sur les 13 tours servis sans secours des deux côtés : 136 contre 194.
- Formes au dernier brouillon :
  - 107 valeurs dans la phrase ;
  - 28 jetons de fiche ;
  - 5 fourchettes.
- Longueur médiane : 317 mots contre 303,5.

## 8. Les 3 réponses (choisies avant lecture, montrées telles que servies)

`trois_reponses.md`, v2r9 à côté de la v2r :
- **V-INF-11.0** (reprise, secours après échéance) : la ligne d'Aix manque (perte de contenu, section 5). On y voit
  aussi les deux défauts de rendu corrigés depuis : « 56 places places », « va de part sans mention : de 32 à 36 % ».
- **V-SAN-19.1** (reprise) : liste des 4 IFSI en jeton de fiche, « IFSI CH Beaune (45 places en 2025, taux d'accès
  52 % en 2025, 31 % des admis en bac technologique) ». C'est juste et lisible, mais l'année est répétée, parce que la
  conversation porte plusieurs années.
- **V-INF-05.1** (1er passage, ancien code, secours après échéance) : les coûts EPITA et Efrei sont retirés (« Texte
  publié par la source »), et il reste une phrase orpheline, « plus élevé que ce montant ».

## 9. Suites proposées (rien n'est engagé)

1. **v9 (texte à valider)**, une ligne : « après un point-virgule, reprends l'identifiant ; un intertitre ne suffit
   pas », avec l'exemple d'une liste sous intertitre.
2. **Secours sans perte** : quand l'échéance coupe la réécriture, plutôt que de retirer une phrase dont la valeur est
   hors proposition, la rendre avec le nom court de sa formation entre parenthèses. La paire reste visible et juste (la
   valeur est celle de l'identifiant), et rien n'est perdu. C'est un mécanisme, à soumettre et à tester par
   falsification.
3. **Lectures du vérificateur** (B281 et nouveaux) : « N vœux » compté comme un effectif ; fraction redite de l'élève ;
   fraction en mots après « de ses ».
4. **« Accès des terminales »** : refuser cette notion en forme dans la phrase (le code écrit alors son libellé, qui
   dit ce qu'elle mesure), ou l'écrire toujours avec sa définition. À mesurer sur archives avant le code.
5. **Rejeu A et B des archives** sur le code corrigé (année, unité, fourchette) au prochain tour mémoire.
6. Puis la recette de la v2s (avec B241, ligne du v9 B280), sur go.
