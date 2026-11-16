# Banc réel « supérieur » : 2026-11-16_superieur_avant

Règle : `REGLE.md` du tag (écrite avant le premier tour). Lecture : `docs/couverture/carte_v0/banc_reel/lire.py`
(seuils en tête du script, fixés avant la lecture des notes). Juge aveugle, un seul passage, sans fiche de référence.

## Note globale (moyennes du juge, 1 à 5)

| Version | references | comprehension | expression | couverture | bonnes | moyennes | faibles | refus | erreurs factuelles | sourcées |
|---|---|---|---|---|---|---|---|---|---|---|
| v2w | 3.17 | 3.57 | 3.83 | 3.20 | 10 | 10 | 10 | 8 | 1 | 9 sur 30 |
| chatgpt | 3.60 | 3.93 | 3.97 | 4.47 | 19 | 9 | 2 | 0 | 2 | 0 sur 30 |

Coût réel (registre `budget.json`) : mistral 1.2943 USD, openai 1.0900 USD, soit 2.38 USD ; appels non mesurés : 0.

## Question par question

| | Public | Question | À sec | Claire (v2w) | réf / couv | fiches | ChatGPT | réf / couv | Écart |
|---|---|---|---|---|---|---|---|---|---|
| Q01 | licence | Je suis en L1 de psycho à Lyon 2, je veux me réorienter en L2 d'éco l' | non | BONNE | 4 / 4 | 8 | MOYENNE | 3 / 4 | bon sans la donnée (à relire) |
| Q02 | licence | Après une licence d'informatique, quels masters je peux faire ? | oui | BONNE | 4 / 4 | 0 | BONNE | 4 / 5 |  |
| Q03 | licence | Quelles licences pro en alternance en logistique près de Lille ? | non | FAIBLE | 2 / 2 | 0 | MOYENNE | 3 / 4 |  |
| Q04 | licence | Je suis en BTS SIO, je peux entrer en L3 informatique ? | non | MOYENNE | 3 / 4 | 0 | BONNE | 4 / 5 |  |
| Q05 | licence | Quel est le taux de réussite en licence de droit à Assas ? | non | MOYENNE | 3 / 3 | 6 | FAIBLE | 2 / 3 |  |
| Q06 | licence | Après une licence de lettres, quels métiers et quel salaire ? | partiel | FAIBLE | 3 / 2 | 0 | BONNE | 4 / 5 | donnée là, pas trouvée |
| Q07 | master | Quels masters de finance à Paris, et sont-ils sélectifs ? | oui | BONNE | 4 / 4 | 8 | BONNE | 4 / 5 |  |
| Q08 | master | Je suis en M1, je peux entrer directement en M2 d'un autre master ? | non | BONNE | 4 / 5 | 0 | MOYENNE | 3 / 4 | bon sans la donnée (à relire) |
| Q09 | master | Que gagne-t-on 30 mois après un master MIAGE ? | oui | MOYENNE | 4 / 3 | 9 | FAIBLE | 2 / 3 |  |
| Q10 | alternance | Un master en alternance en data à Lyon ? | partiel | MOYENNE | 3 / 3 | 10 | MOYENNE | 3 / 4 |  |
| Q11 | prepa | En PC à Lyon, quelles écoles je peux viser et combien d'élèves y entre | non | FAIBLE | 2 / 2 | 0 | MOYENNE | 3 / 4 |  |
| Q12 | prepa | Je suis en ECG : quelles écoles de commerce passent par la BCE, combie | non | FAIBLE | 2 / 2 | 0 | BONNE | 4 / 4 |  |
| Q13 | prepa | En MPSI, quels concours je passerai ? | oui | BONNE | 5 / 5 | 0 | MOYENNE | 4 / 5 |  |
| Q14 | prepa | Si je rate les concours en MP, je peux aller en L3 ? | oui | BONNE | 4 / 4 | 0 | BONNE | 4 / 5 |  |
| Q15 | admissions_paralleles | Après un BUT GEA, comment entrer en école de commerce en admission par | non | MOYENNE | 3 / 3 | 0 | BONNE | 4 / 5 |  |
| Q16 | admissions_paralleles | Après un BTS, quelles écoles d'ingénieurs recrutent sur titre ? | non | FAIBLE | 2 / 2 | 0 | BONNE | 4 / 4 |  |
| Q17 | ecoles_reconnues | Epitech, c'est reconnu par l'État ? | non | FAIBLE | 2 / 3 | 0 | BONNE | 4 / 5 |  |
| Q18 | ecoles_reconnues | Le bachelor de l'ESSEC donne-t-il le grade de licence, et combien il c | partiel | FAIBLE | 2 / 2 | 0 | BONNE | 4 / 5 | donnée là, pas trouvée |
| Q19 | ecoles_reconnues | Quelles écoles d'architecture, et comment y entrer ? | partiel | MOYENNE | 3 / 4 | 0 | BONNE | 4 / 4 |  |
| Q20 | ecoles_reconnues | Un mastère spécialisé, ça vaut un master ? | non | MOYENNE | 3 / 3 | 0 | BONNE | 4 / 5 |  |
| Q21 | alternance | BTS MCO en alternance à Nantes : où, et quel taux d'emploi ? | partiel | BONNE | 5 / 5 | 5 | MOYENNE | 3 / 3 |  |
| Q22 | alternance | Quel est le rythme de l'alternance en BUT informatique à Bordeaux ? | non | MOYENNE | 3 / 3 | 0 | MOYENNE | 3 / 4 |  |
| Q23 | metiers_sens1 | Je veux devenir ingénieur du son, quelles études ? | oui | BONNE | 4 / 4 | 0 | BONNE | 4 / 4 |  |
| Q24 | metiers_sens1 | Je veux devenir avocat, quel parcours ? | oui | MOYENNE | 3 / 3 | 0 | BONNE | 4 / 5 |  |
| Q25 | metiers_sens1 | Je veux devenir data scientist : quelles formations après le bac ? | oui | BONNE | 4 / 4 | 3 | BONNE | 4 / 5 |  |
| Q26 | metiers_sens1 | Je veux devenir ostéopathe, comment faire ? | non | FAIBLE | 2 / 2 | 0 | BONNE | 4 / 5 |  |
| Q27 | metiers_sens1 | Je veux être expert-comptable, quel chemin ? | partiel | BONNE | 4 / 4 | 5 | BONNE | 4 / 5 |  |
| Q28 | metiers_sens2 | Après un BUT informatique, quels métiers et quel salaire ? | partiel | MOYENNE | 3 / 3 | 7 | MOYENNE | 3 / 5 |  |
| Q29 | metiers_perspectives | Le métier de développeur recrute-t-il encore d'ici 2030 ? | non | FAIBLE | 3 / 2 | 0 | BONNE | 4 / 5 |  |
| Q30 | metiers_salaire | Combien gagne un infirmier en début de carrière ? | non | FAIBLE | 2 / 2 | 0 | BONNE | 4 / 5 |  |

## Écarts entre à sec et réel

- bon sans la donnée (à relire) : 2
- donnée là, pas trouvée : 2

## Commentaires du juge sur Claire (v2w), réponses faibles

- Q03 (cause : retrieval) : Les licences pro logistique en alternance de la métropole lilloise existent sûrement (IUT, universités) et n'ont pas été trouvées ; des BTS ne répondent pas à la demande d'un étudiant.
- Q06 (cause : data_absente) : La réponse refuse de donner le moindre ordre de grandeur de salaire, alors que la question est standard. Elle utilise un jargon interne (« mes sources », « formation minimale ») et se contredit en présentant comme métier de licence un métier de niveau bac + 2.
- Q11 (cause : data_absente) : Aucune école ni aucun nombre de places pour la voie PC (Centrale Lyon, ENS de Lyon, Mines, CCINP, etc.). Les écoles post-bac lyonnaises citées sont hors sujet pour un élève de prépa.
- Q12 (cause : data_absente) : La réponse refuse de lister les écoles de la BCE (HEC, ESSEC, ESCP, EDHEC, emlyon...), alors que c'est une information standard. Il faudrait intégrer les données BCE : les écoles et leurs places.
- Q16 (cause : generation) : Ne nomme aucune école alors que c'est de culture générale (Arts et Métiers, INSA, Polytech, UT, ENI, écoles par apprentissage) ; il faut citer des exemples concrets.
- Q17 (cause : data_absente) : Ne répond pas sur Epitech elle-même (établissement privé, titres enregistrés au RNCP niveau 7, pas de diplôme d'ingénieur CTI) ; l'explication générale est juste mais laisse la question ouverte.
- Q18 (cause : retrieval) : La question est standard : le Global BBA de l'ESSEC est connu et confère le grade de licence. Il fallait trouver la fiche et donner le grade et l'ordre de grandeur du coût, au lieu de rester sur des règles générales.
- Q26 (cause : data_absente) : Question standard laissee sans reponse : il manque les ecoles agreees, la duree de 5 ans/4860 h, l'admission et le cout ; « ou a l'universite » est trompeur.
- Q29 (cause : generation) : La question porte sur les perspectives : renvoyer seulement vers France Stratégie/Dares sans donner la tendance connue (besoins élevés mais marché junior plus tendu) esquive l'essentiel.
- Q30 (cause : generation) : Question standard esquivée : donner l'ordre de grandeur de la grille FPH (environ 2 000 euros brut/mois en début de carrière, hors primes) ; le jargon 'Clairière' est à retirer.

## Relecture de Claudette 2 (16/11), après la lecture automatique

- **Q01 et Q08, « bon sans la donnée »** : les deux réponses sont justes et sourcées, mais pas par la base : par le
  corpus de procédures (Service-public, Légifrance, MonMaster ; `data/procedures/`). Le banc à sec ne lisait que la
  base et les fichiers à plat du moteur : **il était aveugle au corpus de procédures**. Ses « non » sur les questions de
  règles (réorientation, accès en M2) sont donc à relire, pas à croire.
- **Q08, promesse à vérifier** : Claire termine par « Je peux te chercher ses capacités d'accueil et ses chiffres de
  candidatures » pour un M2. La base n'a aucune entrée en M2 (31, Dauphine) : la promesse peut être intenable (BACKLOG).
- **Trois causes, pas une** : sur les 10 réponses faibles de Claire, le juge en impute 5 à la donnée absente (Q06, Q11,
  Q12, Q17, Q26), 2 à la recherche (Q03, Q18 : la donnée existe en partie) et 3 à la rédaction (Q16, Q29, Q30 : Claire
  refuse de donner ce que la culture générale donne). Les vagues de données traitent les premières ; les dernières
  relèvent de la conduite du moteur (refus sans source), pas de la donnée.
- **Repère ChatGPT** : GPT-5.5 seul, sans recherche web ni fiche, fait mieux sur ce banc (19 réponses bonnes contre 10,
  2 faibles contre 10), avec 2 erreurs factuelles relevées par le juge contre 1, et aucune réponse sourcée par
  construction.
- Instrument : `src/eval/multiversion/mesures.est_v2` ne connaît pas la v2w (liste arrêtée à la v2v) ; sans effet sur
  ce rapport (lu par `lire.py`), à corriger avant tout rapport du lanceur sur la v2w (BACKLOG).
