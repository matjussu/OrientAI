# Règle de tirage des 20 chiffres contrôlés (lot 3, écrite avant tout contrôle)

Ordre 2026-12-03-0852 (Jarvis), lot 3 « la vérité des réponses », Claudette 2, 03/12/2026. Cette règle est commitée
avec son script (`tirage_20.py`) AVANT que la liste soit tirée et AVANT qu'un seul chiffre soit contrôlé. Le commit qui
l'introduit précède celui qui porte la liste et celui qui porte les verdicts : c'est la preuve d'antériorité.

## Ce qu'on veut

20 chiffres « sur lesquels un élève a pris une décision ». Une décision ne se lit pas directement dans un journal ; on
prend un indice mesurable à sa place : **l'élève reprend le chiffre dans ses propres mots**, juste après l'avoir lu. Un
chiffre qu'il recopie, il s'en sert (pour garder, écarter, s'inquiéter, se rassurer). C'est un indice, pas une preuve
de décision : le rapport le dit.

## Matière

Les 9 journaux des séances retenues, `~/projets/clairiere/ref/seance-simulee-2026-12-01/sortie/<prénom>/journal.jsonl`
(Emma, Hugo, Inès, Karim, Léa, Manon, Sarah, Théo, Yanis). Les séances écartées (`_ecartees/`, `lea2/`,
`ines-claudette/`) n'en font pas partie.

## Règle

1. **Ce que l'élève a lu** : le message de l'animateur qui précède immédiatement un message de l'élève. C'est
   exactement le texte que le persona a reçu (écran rendu en texte, tronqué ou non) ; un chiffre coupé par la
   troncature n'a pas été lu et ne peut pas être tiré.
2. **Ce que l'élève a repris** : son message suivant (champ `texte`, `qui` = prénom), phases `decouverte` et
   `questions` seulement. L'entretien de fin (`entretien`) est exclu : l'élève y résume de mémoire, pas sur l'écran.
3. **Un chiffre candidat** est un nombre présent dans les deux textes, sous l'une de ces formes :
   - un pourcentage (« 22 % », « 22% ») ;
   - un montant en euros (« 178 € », « 2 420 € ») ;
   - un entier suivi, dans le message de l'élève, d'un de ces mots : places, candidats, candidatures, admis, diplômés,
     écoles, formations, vœux, fiches, km.
   Les nombres sont comparés après normalisation (espaces fines et insécables retirées, virgule décimale gardée).
4. **Exclusions** :
   - un nombre que l'élève a déjà écrit avant dans la séance (ses notes, son âge, ses moyennes : « 15,5 », « 16,5 ») ;
   - un nombre qui figure dans la question que l'élève vient de poser ;
   - les durées d'attente que l'animateur rapporte (« Tu as attendu 218 secondes ») : retirées du texte lu avant
     comparaison ;
   - les dates (jour et mois, années de 2020 à 2030 seules).
5. **Dédoublonnage** : un même couple (élève, valeur) ne compte qu'une fois, à sa première reprise.
6. **Tirage de 20** : élèves dans l'ordre alphabétique de leur identifiant (emma, hugo, ines, karim, lea, manon, sarah,
   theo, yanis) ; tour par tour, on prend pour chaque élève son prochain candidat dans l'ordre chronologique ; un élève
   sans candidat restant est sauté ; on s'arrête à 20.
7. **Ce qui est contrôlé pour chaque chiffre** : la phrase de Claire qui le porte (relue dans le texte lu), l'objet
   auquel elle l'attache (formation, mention, université, règle), puis :
   - **contre la base servie le 01/12** (fichier `06178b961537`, `~/projets/clairiere/ref/train-verite-2026-12-01/base/`),
     par l'outil du moteur servi ce soir-là (export de `169226ec`, `src_v2_sha` 1df4e873b122) ou par une requête
     SQL sur la même base ;
   - **contre la source officielle** dont la base dit le tirer (jeu de données ouvert Parcoursup 2025, InserJeunes,
     InserSup, MonMaster, Onisep, Service-public, SCEI), lue en ligne, gratuitement.
   Verdict : **juste** (le chiffre dit est celui de la source, pour l'objet auquel Claire l'attache), **faux** (il
   diffère de la source, ou il est attaché au mauvais objet), **invérifiable** (source officielle introuvable ou
   inaccessible gratuitement, ou objet indéterminable dans la phrase). Un chiffre juste à la source mais attaché au
   mauvais objet est **faux**. Pour un faux, on dit où il diverge : la base (donnée), le rendu (texte fabriqué par le
   code), ou le modèle (texte du modèle seul).
8. **Si moins de 20 candidats existent**, on contrôle tous les candidats et on le dit ; on ne complète pas à la main.

## Ce que la règle ne fait pas

Elle ne choisit pas les chiffres les plus suspects : elle prend ceux que les élèves ont repris, dans un ordre fixé
d'avance. Les chiffres déjà relevés dans les grilles comme contradictions sont traités à part (section des
contradictions du rapport) ; ils peuvent aussi sortir au tirage, ce qui est gardé tel quel.
