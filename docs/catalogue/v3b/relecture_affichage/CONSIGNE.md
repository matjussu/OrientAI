# Consigne de la relecture indépendante de l'affichage (V3b couche 1)

Tu lis les sorties d'outils de Claire, l'assistant d'orientation : le texte que lit le modèle avant de répondre à un
élève. Chaque fichier donne l'appel (outil, arguments) et la sortie en entier. Contre-relecture du 19/11, sur la base
reconstruite et le code final : `S-01` à `S-38` rejouent à l'identique les 38 appels du 18/11 (pour vérifier chaque
constat d'hier) ; `F-*` sont des cas choisis exprès ; `N-*` sont dix sorties neuves tirées au hasard. Tu n'as accès ni au dépôt ni aux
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
   - « 1re année » seule : le prix de la 1re année et la suite telle que l'Onisep la dit, sans moyenne ;
   - un prix « par an » publié par l'Onisep avec un total qui ne couvre qu'une partie du cursus : le prix par an, puis
     « le total publié, N euros, ne couvre que k années sur les d du cursus » ; jamais de « prix du cursus » ni de
     moyenne calculée sur ce total (décision du 18/11) ;
   - un « par an » qui ne vaut que pour certaines années n'est jamais présenté comme le prix annuel.
6. **Places** (document du ministère des places 2026) :
   - chaque voie se lit avec son nom (« Concours propre : 50 places », « après une prépa, BCE : … ») ;
   - l'admission sur titres se dit « admission sur titres (concours propre de l'école) » une fois par groupe, puis les
     nombres par ANNÉE DU PROGRAMME avec le niveau d'entrée : « 2e année du programme (entrée après un bac+1) », ou « (le
     document ne dit pas à quel niveau d'études elle correspond) » ; jamais « 2e année » seule, qui se lirait comme
     l'année d'études de l'élève (décision du 18/11) ;
   - un total écrit se dit « en tout, toutes voies confondues », et ses parties ne s'y ajoutent pas ;
   - une égalité sans « dont » se dit « le document ne dit pas si elles s'ajoutent à la voie principale » ;
   - des places sans campus, données à plusieurs lieux, se disent « Places de ce programme, tous campus de l'école
     confondus (le document ne précise pas le campus) » : chaque ligne du document est UN programme, jamais « toutes les
     places de l'école » (décision du 18/11) ;
   - des places d'un campus ne vont qu'à ce campus (D5 : jamais à un lieu partenaire) ;
   - « non communiqué par l'école » n'est ni zéro ni un blanc ;
   - toute ligne de places dit « Claire ne connaît ni les épreuves ni les dates ».
7. **Emploi** (InserSup) :
   - PARTOUT (fiches d'école, mais aussi licences, masters, BUT et chiffres nationaux) : trois parts entières qui font
     100 (emploi salarié en France, poursuite d'études, autre situation), dites sur « les N diplômés suivis », jamais un
     taux d'emploi seul, ni un taux national seul (décision de Matteo 15782, 18/11) ;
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
10. **Style** : pas d'emoji, AUCUN tiret long (« — », « – »), y compris dans les textes repris d'une source ; AUCUN
    « jeu » (« jeu fr-esr-… »), y compris dans la ligne « Sources : » : on dit « données fr-esr-… » (décisions du 18/11).
11. **Un seul prix** (décision de Jarvis du 18/11) :
   - une fiche d'école donne son prix sur sa seule ligne « Prix » ; aucune ligne « Frais de scolarité … » ni « Texte
     publié par la source » à côté, et ces noms ne figurent pas non plus dans « autres chiffres » ;
   - sur une fiche d'apprentissage gratuite pour l'apprenti, la ligne dit d'abord « gratuit pour l'apprenti », le prix
     hors apprentissage seulement après ; jamais un prix seul ;
   - dans une comparaison, la case de coût d'une école renvoie au prix de l'école donné plus bas.
12. **Corrections de la base** (relecture de la prod, PR B, 18/11) :
   - apprentissage : chaque lien dit « (même établissement) » ou « (autre établissement de la commune) » ;
   - sélectivité : dite seulement quand la source la dit ; sinon rien, ni « sélective » ni « non sélective » ;
   - coût : un montant dont la période n'est pas dite n'est jamais présenté comme « du cycle » ou « par an » ; un montant
     soumis à une condition (prise en charge, financement, région) n'est pas donné comme le coût de la formation ;
   - certificats de spécialisation : une recherche de ce type rend aussi les fiches « Certificat de Spécialisation - … » ;
   - places de santé : LAS 1 et LAS 2 ou 3 se disent séparément avec leur somme ; des parts qui ne font pas le total le
     disent (« ces parts ne font pas le total : le document compte aussi des places pour d'autres publics ») ;
   - lieu : un lieu dont la ville et le point se contredisent se dit « lieu des cours à vérifier sur la fiche
     officielle », sans distance ni ville composée ;
   - données manquantes : jamais « page publique non relevée » ; un chiffre de la session 2025 absent de la page vient des
     données ouvertes 2025, dit comme tel ;
   - insertion absente : la raison dit ce qui est su (« aucune ligne InserSup trouvée pour ce diplôme sous l'identifiant
     de cet établissement »), jamais une cause (effectif trop faible, diplôme absent) ;
   - aucun mot de notre collecte dans un texte montré (« table », « jeu », « non relevé », « étape B », « UAI »,
     « cartographie », « mesuré le », « collecté »).

## Format de réponse

`REPONSES.md`, un bloc par fichier :

```
## S-01 (puis F-01, N-01, etc.)
- verdict : conforme | non conforme
- écarts : <ligne citée> -> règle n
```
