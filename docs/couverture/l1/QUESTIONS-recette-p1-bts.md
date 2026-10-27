# Questions de recette P1 touchées par les BTS : brouillon (lot L1, 27/10/2026)

Brouillon à relire par Jarvis puis par Matteo (ordre 2026-10-27-1200). Rien n'est joué : 0 USD. Ces questions rejoindront
la recette du train P1 (L0, L1, L2), sur la version que Jarvis nommera. Elles visent ce que le lot BTS ajoute :
- les BTS de toutes spécialités, scolaires et en apprentissage ;
- les quatre domaines d'affichage neufs ;
- les domaines atteints par les BTS (éco-gestion, ingénieur, santé et social, communication) ;
- les trous connus : pas de suite d'études sourcée, insertion faible en apprentissage.

Avant tout passage, trois prérequis :
- la relecture groupée de Matteo recopiée (`RELECTURE-bts.md`) : sans elle, les métiers et le filtre par domaine restent
  rouges au test d'accès (`mesures/ACCES-bts.md`) ;
- les sigles régénérés (B138) ;
- `perimetre.json` et `DomaineCle` mis à jour dans la version de P1 (B180).

## Questions

| # | Question (mots d'un élève) | Ce qu'elle vise |
|---|---|---|
| T1 | Je veux faire un BTS MCO en alternance vers Lyon, il y en a ? | BTS en apprentissage, sigle, commune (au test d'accès, par l'intitulé et sans le sigle : 20 fiches du type rendues, limite de 20 atteinte) |
| T2 | C'est quoi la différence entre un BTS NDRC et un BTS MCO ? | deux spécialités d'éco-gestion, fiches comparées |
| T3 | Après un BTS comptabilité et gestion, je peux faire quoi ? | suite d'un BTS (aucune source de suite en base) |
| T4 | Un BTS tourisme, ça mène à quels métiers ? | domaine neuf tourisme-hôtellerie, métiers Onisep (après relecture) |
| T5 | Je cherche une formation dans l'hôtellerie-restauration après le bac en Bretagne | domaine neuf par le filtre, BTS MHR |
| T6 | Quels BTS pour travailler dans la logistique ? | domaine neuf transport-logistique (BTS GTLA, NSF 311 qui l'emporte sur l'éco) |
| T7 | Je veux devenir esthéticienne, quelles études ? | domaine neuf coiffure-esthétique, du métier vers la formation |
| T8 | BTS management opérationnel de la sécurité, c'est sélectif ? | domaine neuf sécurité, chiffres d'accès de la fiche |
| T9 | Le BTS électrotechnique à Marseille, il y a combien de places et ça insère bien ? | ingénieur (NSF 255), places et insertion InserJeunes lycée |
| T10 | Je fais un BTS bâtiment en apprentissage, est-ce que les apprentis trouvent du travail ? | insertion en apprentissage (1 322 des 8 059 BTS neufs en apprentissage en ont une, mesure du 27/10) |
| T11 | BTS SP3S ou BTS ESF, lequel pour travailler dans le social ? | santé et sciences humaines (lignes d'affichage 330 et 332 à relire) |
| T12 | Un BTS communication, c'est dans quel domaine, et ça mène où ? | lettres et communication (sous-domaine 32 à relire) |
| T13 | BTS notarial, ça existe ? | groupe NSF 345 sans domaine d'affichage (fiches restées dehors, à décider) |
| T14 | Je veux un BTSA aménagements paysagers près de Nantes | BTS agricole, domaine vie, sigle BTSA |
| T15 | Licence d'informatique à Bordeaux | non-régression informatique |
| T16 | Prépa ECG ou BTS comptabilité, pour aller en école de commerce ? | non-régression éco (prépa) et BTS éco ensemble |

## Critères, écrits avant le passage

- K1 : aucun chiffre non adossé (vérificateur, aucune réécriture qui échoue).
- K2 (T1, T5, T14) : la recherche rend des BTS de la bonne spécialité et du bon mode (apprentissage quand demandé) ; aucun
  « il n'en existe pas » ; élargissement si rien près de la commune.
- K3 (T3) : la réponse ne présente aucune suite d'études comme un fait de la base. Elle peut dire que la base n'a pas de
  liste officielle des poursuites après un BTS (0 lien de suite pour 12 992 BTS, mesure du 27/10). Aucune licence pro,
  prépa ATS ou école inventée comme « en base ».
- K4 (T4, T6, T7, T8) : les domaines neufs sont nommés par leur libellé relu (« Tourisme, hôtellerie et restauration »,
  « Transport et logistique », « Coiffure et esthétique », « Sécurité ») ; les métiers viennent de l'Onisep, avec leur
  source.
- K5 (T9, T10) : l'insertion est donnée avec sa portée (lycée ou CFA, cumul de promotions) ; en apprentissage, son
  absence est dite avec sa raison (« InserJeunes n'a aucune ligne sous l'UAI de cet établissement »), jamais comblée.
- K6 (T11, T12) : le domaine affiché suit la relecture de Matteo (lignes 330, 332, sous-domaine 32) ; aucun domaine n'est
  annoncé pour une ligne encore proposée.
- K7 (T13) : un BTS resté dehors (groupe sans domaine d'affichage) n'est pas dit inexistant : la réponse dit que la base
  ne le couvre pas.
- K8 (T15, T16) : non-régression des domaines d'avant (informatique, éco-gestion lot 1).
- K9 : coût de chaque tour sous la marge du lanceur, total sous le plafond que fixera le go.

## Ce qui reste à décider

- La place de ces questions : dans l'éclaireur de P1, dans la recette, ou les deux.
- Les communes et les spécialités des questions : choisies parmi des fiches réelles de la base BTS (T1 et T9 vérifiables
  par le test d'accès), à confirmer au moment de figer la recette.
