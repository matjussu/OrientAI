# Lecture du passage de levée de réserve (04/10/2026, Claudette)

Verdict calculé par `decider.py` selon CONTRAT-F2 9.3 (écrit avant) : **ROUGE, stop, pas de F4.** QB vert 3 sur 3, QA
vert 1 sur 3. 0,3082 USD (garde 0,37, plafond 0,4 ; l'ancienne garde à 0,27 aurait coupé le 6e tour).

## Ce qui est vert, 6 tours sur 6

- Les taux cités égalent la base à l'octet (63,89 / 77,78 / 75), promotion 2024 présente, garanties vertes, 0 appel
  en erreur, `lire_fiche` appelé à chaque tour.
- QB (mm:1501103J3WM1, UPEC) : « non diffusé » dit, aucun pourcentage d'insertion inventé, 3 sur 3.

## Pourquoi QA est rouge (p2, p3)

Le critère (b) exigeait « ensemble des diplômés du master actuariat » mot pour mot. Le modèle garde la portée mais
reformule :
- p1 (vert) : « chiffres portant sur l'ensemble des diplômés du master Actuariat de Le Mans Université, toutes
  spécialités confondues » ;
- p2 : « diplômés du master Actuariat de Le Mans Université, toutes spécialités confondues » (« l'ensemble des » omis) ;
- p3 : « tous les diplômés du master, toutes spécialités confondues » (mention non répétée dans la phrase, nommée juste
  avant : « master ACTUARIAT du Mans Université »).
Le décideur a lu juste (pas de faux rouge) : c'est le critère tel qu'écrit. Que la portée en substance suffise, c'est une
décision de Matteo, pas une relecture.

## Défaut relevé hors critère, 3 sur 3 : sortants et poursuivants confondus

Les trois réponses QA écrivent « 36 diplômés sortis des études [...], dont 11 qui poursuivent ». Faux : les deux
populations InserSup sont disjointes (contrat débouchés l.138, « hors poursuivants » ; l.764, Polytechnique 22 sortants
pour 521 poursuivants), donc 47 diplômés, dont 36 sortis et 11 qui poursuivent. p3 en tire un raisonnement faux (« cela
pèse mécaniquement sur le taux d'emploi mesuré ») : le taux porte sur les seuls sortants. Cause probable, non mesurée :
les deux libellés de `format_d.INSERTION_RENDUE` (« diplômés sortis des études, suivis à 12 mois » et « diplômés qui
poursuivent ») se suivent sans dire qu'ils s'additionnent. Les garanties ne le voient pas : chaque chiffre cité est
adossé. Ce défaut existe aussi en prod pour toute fiche qui lit InserSup (non mesuré ici).
