# Consigne de la vérification bornée (dossier 3, V3b couche 1, 19/11 après-midi)

Dernière passe avant le banc. Tu ne vérifies QUE les cinq points ci-dessous, décidés après la contre-relecture du matin ;
le reste a été relu. Chaque fichier donne l'appel (outil, arguments) et la sortie en entier. Les fichiers `F-*`, `N-*`,
`S-*` rejouent des sorties du dossier précédent sous leur nom ; `B-*`, `P-*` et `T-*` sont tirés au hasard.

## Les cinq points

1. **Concours commun dans une case d'admission sur titres** (`F-15`, `B-*`) : quand une case nomme un concours commun
   (Sésame, ACCÈS, Passerelle, Ecricome Tremplin, BCE, EGC...), elle se lit par le nom du concours seul, avec son année
   du programme et son niveau d'entrée ; jamais « admission sur titres » ni « concours propre de l'école » devant elle.
   « Concours propre de l'école » ne sert qu'à une case qui ne nomme rien, ou un concours de l'école.
2. **Places de la porte de la fiche** (`N-07`, `N-08`, `P-*`, et toute fiche) : la fiche dit « On y entre après … ».
   Ses places ne montrent aucun niveau d'entrée inférieur à celui-là (« après une prépa » vaut un bac+2). Si le programme
   recrute aussi avant cette entrée, une phrase le dit sans nombre (« ces places ne sont pas pour cette entrée ») ; si la
   fiche porte aussi la ligne d'un autre programme de l'école qui ne commence pas à cette entrée, une phrase le dit et ses
   nombres ne sont pas repris ; si le document n'a aucune case au niveau de la fiche, elle le dit (« aucune place pour
   cette entrée »). Chaque niveau d'entrée est celui du programme de SA ligne.
3. **Places Parcoursup** : « Ce ne sont pas les places Parcoursup de cette formation dans cette ville (ligne « Places »
   de la fiche) » ne sort que si la fiche a une ligne « Places » chiffrée ; jamais « plus haut ».
4. **Insertion absente** : la raison dit ce qui est vrai de CETTE formation (« aucune statistique d'insertion publiée
   n'est rattachée à cette formation »), jamais « pour ce type de formation ».
5. **Formes** : la phrase d'un total partiel garde sa ponctuation (« (selon l'Onisep, tarif 2026) ; le total publié,
   N euros, ne couvre que… ») ; une égalité à une seule partie dit quelles cases portent le même nombre ; dans une
   comparaison, la case de coût d'une école renvoie au prix de l'école donné plus bas, et une fiche d'apprentissage
   gratuite dit « gratuit pour l'apprenti » d'abord ; une borne de coût sur des formations dont certaines sont privées
   sans coût publié dit qu'elles sont hors du compte.

## Format de réponse

`REPONSES.md`, un bloc par fichier :

```
## F-15
- point(s) : 1
- verdict : conforme | non conforme
- écarts : <ligne citée> -> point n
```
