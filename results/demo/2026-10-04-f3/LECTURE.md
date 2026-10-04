# Re-banc F3 : lecture (Claudette, 04/10/2026)

Les chiffres et le verdict sont dans `RAPPORT.md` et `decision.json`, calculés par `decider.py`. Ce qui suit est ma
lecture : elle explique le verdict, elle ne le change pas.

## Verdict de la règle écrite avant : PAS de go F4

Un seul critère échoue, le 1 : Q1 à Q3 doivent lire la base ET désigner au moins une formation, dans 3 passes sur 3.
Aucune des 9 réponses ne désigne de formation. Les autres critères :
- 2, suites adossées : 36 tours sur 36 ;
- 4, hors maths inchangé : garanties identiques, 0 appel en erreur (1 le 03/10), coût moyen par tour × 1,114 ;
- 6, C4 hors maths : 0 déclenchement, donc 0 retrait ;
- 3, chiffre d'insertion de master : **non éprouvé**, puisqu'aucune des 36 réponses n'en cite un. Une preuve sur zéro
  chiffre ne passe pas.

## Pourquoi le critère 1 échoue (mesuré dans les réponses)

- **Q1** (« J'aime les maths... Quelles options ? ») : 3 passes sur 3, aucun outil qui lit la base, seulement
  `mettre_a_jour_profil`. La réponse présente les voies (licence, prépa, école, BUT, BTS), puis pose deux questions,
  sur le bac et la zone. C'est la règle de clarification du prompt v4 (« pas de liste de formations chiffrée tant
  qu'il te manque la zone ou le domaine »), appliquée telle quelle. Le filtre `domaines` existait, mais il n'a jamais
  été appelé avec « maths ». Ses 6 appels, sur Q8 et Q9, portent tous sur « info ».
- **Q2 et Q3** : `suites` est appelé dans les 6 tours, la base est donc lue. Mais `suites` rend des **mentions de
  master**, pas des fiches : rien à désigner. Le critère supposait qu'une suite mènerait à des formations désignées.
  Avec cet outil, ce n'est pas le cas.

## Ce que le banc montre en plus du verdict

- Q3, comparée au 03/10 : en passe 1, la réponse donne la liste officielle 2026, avec le libellé validé F0-3 et le
  nombre réel de masters par mention (Informatique 220, Mathématiques et applications 95...). Le 03/10, elle donnait
  des secteurs MonMaster comme des suites. Une phrase reste inexacte : « pour les autres mentions (actuariat,
  MEEF...), je n'ai pas encore le détail », alors que l'outil venait de rendre 9 masters d'Actuariat.
- C4 s'est déclenché 2 fois, sur Q3 en passes 1 et 2, à chaque fois seul. Après réécriture, la garantie est verte et
  aucune phrase n'a été retirée. Latence de ces tours : 36,1 s et 15,6 s, contre une médiane de 10,8 s pour Q3 sans C4.
  Ce que C4 a relevé dans le brouillon n'est pas visible : la trame ne porte que la réponse finale. Limite de mesure.
- `suites` a aussi été appelé sur Q4 (BUT info ou licence info), 3 fois sur 3 : il y est pertinent.
- Coût réel : 0,6721, 0,6469 et 0,5681 USD par passe, soit 1,8871 au total (estimation : 0,6 à 0,8 par passe).

## Pour décider (questions à Matteo, pas tranchées ici)

Je ne recommande pas de réécrire le critère 1 après avoir vu le résultat : c'est exactement ce qu'une règle écrite
avant interdit. Si Matteo juge qu'il était mal posé pour une question de voies comme Q2 ou Q3, c'est sa décision, à
tracer comme telle. Les deux causes ne relèvent pas du même levier :
1. **Q2 et Q3 (outil)** : `suites` pourrait rendre, pour chaque mention, quelques masters de la base avec leur
   identifiant, ce qui les rend désignables. C'est du code, sans prompt. Le choix des masters montrés, sans zone
   connue, reste une question (au hasard ? les plus gros ?).
2. **Q1 (prompt)** : le modèle obéit à la règle de clarification du v4. Le faire chercher avant de connaître la zone
   veut dire changer une règle de prompt validée, ou accepter Q1 comme clarification conforme. Dans les deux cas,
   c'est une décision de Matteo, pas une micro-règle.
Reco : pas de F4 sur ce banc. Si Matteo valide le levier 1, un F2 bis outil seulement, puis un re-banc sur la même
règle (environ 1,9 USD, mesuré ici). Q1 reste un choix de prompt, à part.
