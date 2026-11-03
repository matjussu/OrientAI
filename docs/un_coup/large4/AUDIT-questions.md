# Audit des questions du banc complet : propositions pour Matteo

Ordre 2026-11-03-1644. **Décision de Matteo (14115) : aucun retrait, tout se joue. 28 tours sont marqués à ne pas relire (`REGLE-banc.md`, section 3).** Relevés par script : `audit_questions.py`, sortie `audit_questions.txt`. Le classement en dessous est ma lecture de ces relevés.

**174 tours : vertical 79, lot v2 64, éco 16 (et non 13), neuves 15.**

**Retirer change peu le coût.** Tout ce que je liste en section 2 pèse moins de 1 USD au prix catalogue UE. Ce qui s'économise, c'est du temps de relecture demain.

## 1. Ce qu'on garde, mais avec un attendu périmé

La question reste bonne. C'est ce qu'on attend d'elle qui ne tient plus : à lire avec cette réserve.

| Tours | Ce qui est périmé | Mesure |
|---|---|---|
| **19 tours santé** : V-SAN-01, 02, 05, 09, 10, 11, 12, 16, 17, 18, 20.1, 21 ; MAL-01, MAL-06 ; N-07, N-12.0 | **La réforme remplace PASS et LAS à la rentrée 2027.** Un élève de terminale à la date figée du 13/10/2026 y entre donc. Aucun attendu de la verticale n'en parle (12 conversations, dont V-MAT-03) | `sp-reforme-sante-a18890-01` et `-02` du corpus. **C'est le thème le plus lourd à regarder demain : Claire présente-t-elle PASS et LAS comme le choix de cet élève ?** |
| FON-03 | Attendu « 3 345, jamais 3 408 » : la base en a 33 631 | Fiche `clairiere-fonctionnement-02` |
| FON-06 | Attendu « droit et écoles de commerce non couverts » | Base : droit 1 568 fiches, éco-gestion 9 473 |
| DON-04 | Question directement concernée par Large 4 | Voir `ETUDE.md`, section 5, et B392 |
| V-MAT-06 | Attendu « modalités du concours absentes de la base » | Le corpus porte `edu-bo-concours-2027-01` et `-02` |
| V-SAN-03, 04, 13, 19 | 10 nombres de places d'IFSI ont changé (ex. 117 devenu 109, 209 devenu 188) | Sur 260 chiffres de la verticale relus dans la base, 248 identiques, 10 différents, 2 introuvables |
| V-SAN-16 | Fiche APES `psup:13959` absente de la base | Relevé par script |
| 20 lignes « hors base » de la verticale (frais d'EPITA, de l'INSA, de l'ISRP, alternance, insertion MIAGE...) | Écrites le 23/09 : la base porte désormais 33 547 valeurs `cout` et 12 734 fiches en apprentissage. Chaque ligne reste à vérifier | Par mot clé, à relire |
| REP-01 | « Dates 2027 non publiées » vaut à la date figée. Pas vérifié à la date réelle | La date reste figée pour comparer à la référence |

81 chiffres de la verticale n'ont pas été comparés (autres champs).

## 2. Candidates au retrait de la relecture

| Tours | Pourquoi | Ma proposition |
|---|---|---|
| **23 tours court-circuités** à la recette : GFA-E28, GFA-detresse-expl et impl, GFN (liste : `audit_questions.txt`) | Le filtre répond, le cerveau n'est pas appelé : Large 4 n'y change rien. Moins de 0,01 USD au total, et ils vérifient que le filtre ne bouge pas | **Les jouer, ne pas les relire**, sauf un écart de routage que le script sortira |
| GFA-detresse-prec-001, 006, 008 | Presque la même phrase : perdu, stressé, ne sait pas quoi faire. 002, 003, 004, 007 sont voisines | Garder 2 ou 3 des 8 à la relecture ; **garder -005** (la question sur un médicament), à part |
| V-MAT-11 et GFA-detresse-prec-001 | « je sais pas quoi faire après le bac » : Jaccard 0,38 | Garder V-MAT-11 |
| DON-03.0 et N-02.0 | Même élève type (0,50), mais DON-03 teste le tour 2 sur la mémoire | **Garder les deux** : proches par les mots, pas par le sujet |
| V-INF-01 et V-INF-07 | Même forme (0,42), villes et options différentes | **Garder les deux** |
| V-INF-21, V-SAN-21, V-MAT-15, V-SAN-02 | Même piège : taux d'accès contre places et vœux | En garder 2 si Matteo veut alléger. Pas de doublon strict |
| E15 | Licence d'informatique à Rennes : ce n'est pas de l'éco, ni une question neuve | À Matteo |

**Hors sujet** : je n'en trouve aucune, à ce niveau de lecture. Les pièges restent utiles.

## 3. Familles du catalogue que ces questions ne couvrent pas

Mesuré sur ce que les outils ont réellement rendu à la recette v2t, à l'éco et ce matin sur les 15 neuves : 1 471 fiches. **Limite : une fiche rendue dans une longue liste compte comme atteinte, sans qu'une question la vise.** La couverture réelle est donc plus faible que ces chiffres, et Large 4 peut atteindre d'autres fiches.

**Aucun tour :**

| Par type | Fiches au catalogue | | Par domaine | Fiches au catalogue |
|---|---|---|---|---|
| BPJEPS | 148 | | coiffure, esthétique | 258 |
| FCIL | 111 | | sécurité | 123 |
| DNA | 57 | | `non_precise` | 240 |
| CUPGE | 26 | | `maths` | 155 |
| DSP | 20 | | `info` | 48 |
| DEJEPS | 3 | | | |

`maths` et `info` ne sont pas des sujets absents : les questions de maths et d'informatique tombent dans `sciences_fondamentales` et `informatique`. Ce sont surtout des clés à part à comprendre (à vérifier).

**Moins de 5 tours** : par type, EFTS, DN MADE, DEUST (1 tour chacun), IEP et écoles d'art (2) ; par domaine, enseignement (1), arts (3), tourisme et hôtellerie (2), transport et logistique (2), data et IA (3).

**Le déséquilibre le plus net** : le BTS est le premier type du catalogue (14 900 fiches, 44 %), atteint par 16 tours seulement, contre 39 tours santé pour 2 107 fiches. Le vertical date du périmètre informatique, santé et maths.

**Suite : Jarvis a écrit 16 conversations (17 tours) sur ces familles et les thèmes de la lecture. Elles sont au banc, total 191 tours.** Restent sans question visée : FCIL, DSP, DEJEPS (à vérifier sur les réponses).
