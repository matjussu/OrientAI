# Consigne de Claire v7 : ce qui change (résumé d'une demi-page)

Texte complet : `docs/cerveau/v2/prompt_conseiller_v7.txt` (66 lignes, relu par Jarvis). Table ligne à ligne :
`docs/cerveau/v2/TABLE-v6-v7.md`. Rien n'est en prod ; la v7 sera mesurée au banc de recette avant tout go.

**Ce qui change**
1. **Le nom et le registre** : « Claire, l'IA de Clairière » ; même réponse pour tous, tu ou vous selon la personne.
2. **La voix A** : l'essentiel en 1 ou 2 phrases, puis des blocs courts ; 150 à 250 mots ; pas de « Bonne nouvelle » ; une
   seule proposition finale.
3. **Les chiffres à l'oral** : « 1 candidat sur 2 » au lieu de « taux d'accès de 51 % (session 2025) » ; la portée et la
   période dites une fois par bloc. Le vérificateur de chiffres est adapté en même temps : une fraction fausse (« 3 sur 4 »
   pour 51 %) reste retirée.
4. **Sans jargon interne** : plus de « ma base », « tronqué », « limite de recherches ». Ce qui manque tient en une
   phrase, avec où le trouver.
5. **Le moral** : une phrase qui reconnaît le moment, puis la réponse ; les numéros d'aide sont ajoutés par le code (en
   tête si le signal est fort, à la fin s'il est léger), jamais par Claire.
6. **Ce qui est nouveau à dire** : qui est Claire et ce qu'elle garde (fiche « Comment je fonctionne », consultée comme
   une source) ; droits d'inscription 2026-2027 ; salaires des diplômés là où ils sont publiés (diplômés 2022) ; renvois
   vers la bonne page quand aucune source nationale n'existe.
7. **Inchangé sur le fond** : aucun chiffre sans source lue, le taux d'accès n'est pas une chance, une absence dans les
   sources n'est pas une absence dans la réalité, les métiers seulement depuis l'outil.

**Avant / après** (« après » = la voix A réécrite à la main, même fond, aucun fait ajouté ; ce n'est pas encore une
sortie de la v7, le banc la mesurera)

*« c'est quoi le salaire en sortie de MIAGE en général ? »* (V-INF-14.1), 282 mots devenus 128
- Avant : « Je n'ai pas de chiffre de salaire à te donner : mes sources (MonMaster, InserSup, InserJeunes) ne publient pas
  de salaires, ni national ni par université. Je ne vais donc pas t'inventer un montant — pour ça, il faut regarder
  l'enquête d'insertion des diplômés de master du ministère (MESR/DEPP)... Emploi salarié en France à 12 mois, chiffre
  national (toutes les formations de la mention MIAGE en France) : 65,12 %, sur 949 diplômés sortis des études (82 autres
  diplômés ont poursuivi leurs études et ne comptent pas dans ce taux) ; ... »
- Après : « Je n'ai pas de chiffre de salaire fiable à te donner : mes sources officielles publient l'emploi des
  diplômés, pas leurs salaires. [...] Part des diplômés en emploi salarié en France 12 mois après : MIAGE, toute la
  France : 65 % ; Toulouse III Paul Sabatier : 80 % ; Toulouse Capitole : 48 %. *InserSup, promotion 2024.* »
- Avec la v2, la réponse pourra aussi donner les salaires publiés pour la promo 2022 : 14 MIAGE ont une valeur (de 2 370
  à 2 900 euros nets par mois, médiane 12 mois après), établissement par établissement.

*« STI2D à Lens, 11 de moyenne : le BUT info de Lens, c'est jouable ? »* (V-INF-02.0), 439 mots devenus 223
- Avant : « Oui, le BUT info de Lens est jouable pour toi — mais garde des BTS en filet de sécurité. Voici ce que disent
  les chiffres, en précisant ce que j'ai vérifié et ce que je n'ai pas pu vérifier. [...] Ma recherche a trouvé 24 BTS
  dans l'informatique à moins de 30 km de Lens, mais la liste est tronquée aux 20 premières... »
- Après : « Oui, le BUT info de Lens est jouable pour toi. Mets-le en premier vœu, et ajoute 2 ou 3 BTS pour être sûr
  d'avoir une place. [...] L'an dernier, environ 1 candidat sur 2 a reçu une proposition (78 places, 1 003 candidats).
  [...] J'ai trouvé 24 BTS d'informatique autour de Lens et n'ai pu en lire que 20 : vérifie aussi les autres sur
  Parcoursup. Tu veux que je compare le BUT avec un de ces BTS ? »

**Le risque à surveiller** : la voix A peut sembler sèche sur le moral ; le banc a une famille dédiée (mal-être avec une
question d'orientation), et un juge vérifie, tour par tour, que l'aide est présente et visible.
