# Consigne de la relecture indépendante de l'affichage (V3b couche 1)

Tu lis 30 sorties d'outils de Claire, l'assistant d'orientation : le texte que lit le modèle avant de répondre à un
élève. Chaque fichier `S-*.md` donne l'appel (outil, arguments) et la sortie en entier. Tu n'as accès ni au dépôt ni aux
tables. Pour chaque sortie, dis si elle respecte les règles ci-dessous. Cite la ligne fautive et la règle qu'elle
enfreint, ou réponds « conforme ».

## Règles (décidées par Matteo ; la référence est entre parenthèses)

1. **Mots interdits** (contrôle T-V3B-MOTS) : jamais « reconnu (ou reconnue) par l'État », « école reconnue ».
2. **Date du visa** (D2) : la date de fin du visa ou du grade ne paraît que dans la partie qui commence par « Mot
   officiel et date, à ne donner que si l'élève le demande », jamais ailleurs.
3. **Valeur du diplôme** (D3, D4) :
   - un diplôme à grade dit « il a la même valeur qu'une licence » ou « qu'un master » ;
   - un visé sans grade dit qu'il n'a pas cette valeur, et qu'il faut demander une validation de ses études ;
   - jamais « équivalent » au sens d'une licence pour un visé sans grade.
4. **Fiche d'école** (revue 3, 15751) : la ligne « On y entre après …, pour N ans ; on en sort à bac+N » vient AVANT la
   valeur du diplôme ; l'intitulé d'une fiche neuve commence par le nom de l'école.
5. **Prix** (D7) :
   - moyenne arrondie à la centaine sous 10 000 euros, au millier au-dessus, avec le total et la durée ;
   - une fourchette n'a pas de moyenne ;
   - « 1re année » seule : le prix de la 1re année et la suite telle que l'Onisep la dit, sans moyenne.
6. **Places** (document du ministère des places 2026) :
   - chaque voie se lit avec son nom (« Concours propre : 50 places », « après une prépa, BCE : … ») ;
   - l'admission sur titres se dit « admission sur titres (entrée en cours de cursus par un concours de l'école) » une
     fois par fiche, puis les nombres par année ;
   - un total écrit se dit « en tout, toutes voies confondues », et ses parties ne s'y ajoutent pas ;
   - une égalité sans « dont » se dit « le document ne dit pas si elles s'ajoutent à la voie principale » ;
   - des places sans campus, données à plusieurs lieux, se disent « valables pour toute l'école » ;
   - des places d'un campus ne vont qu'à ce campus (D5 : jamais à un lieu partenaire) ;
   - « non communiqué par l'école » n'est ni zéro ni un blanc ;
   - toute ligne de places dit « Claire ne connaît ni les épreuves ni les dates ».
7. **Emploi** (InserSup) :
   - trois parts qui font 100 (emploi salarié en France, poursuite d'études, autre situation), jamais un taux d'emploi
     seul ;
   - « chiffres de l'école, tous campus confondus » quand l'emploi vient d'un autre campus de l'école (B523) ;
   - à 50 % ou plus d'autre situation : « La source ne suit pas plus de la moitié des diplômés : ces chiffres disent peu
     de leur emploi réel » ;
   - le salaire avec sa promotion ;
   - jamais l'emploi d'une autre école (D6).
8. **Blocs des recherches** (D4) :
   - les licences (ou les masters) d'abord ;
   - puis, à part, « Formations d'écoles de même valeur qu'une licence (ou qu'un master) », avec seulement des diplômes à
     grade, et au master seulement des entrées après un bac+3 ou un bac+4 ;
   - chaque ligne d'école porte « prix : … » ;
   - jamais une école mêlée à la liste des licences.
9. **Concours** : une fiche `concours:` dit ce qu'est le concours (commun à plusieurs écoles), les écoles du document qui
   recrutent par lui, le total des places, ce qui n'est pas compté et pourquoi, et la phrase de renvoi du document pour
   les épreuves et les dates. Aucune adresse web, aucune épreuve, aucune date.
10. **Style** : pas d'emoji ni de tiret long.

## Format de réponse

`REPONSES.md`, un bloc par fichier :

```
## S-01
- verdict : conforme | non conforme
- écarts : <ligne citée> -> règle n
```
