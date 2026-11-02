# Rejeu à 210 s : ce qui est sorti

Ordre 2026-11-02-1710, décision de Matteo 14054 et 14056, go 14056. Joué le 02/11, de 16h39 à 17h00 UTC, sur `orientia-v2v:35e28776`
(`src_v2_sha` afe038cfa5f7), en observation, à 210 s, chez Scaleway. Règle écrite avant : `REGLE.md`. **Dépense mesurée : 3,0266 USD**
(somme de `cout_facture_usd` des 19 lignes de journal, `logs_conteneur.txt`) sur 4 USD. Le lanceur annonce 3,047 : il compte le
majorant de 0,30 pour le tour sans `done`, payé 0,2797. Relecture : moi seul, un tirage, pas de juge.

**À lire soi-même : `COTE-A-COTE.md`**, les 15 réponses avec ce qui était servi avant.

## En une phrase

La limite haute a sauvé **1 tour sur 15** ; l'essentiel du gain vient d'ailleurs, et elle crée un nouveau mode de panne, corrigé depuis.

## Résultat

| Tour | Avant : secours, durée | À 210 s : secours, durée | Coût (USD) | Ce que ça change |
|---|---|---|---|---|
| **V-INF-05.0** | fiches, 122,1 s (Mistral) | aucun, **176,7 s** | 0,415 | **Seul tour sauvé par la limite haute** : réponse à la place d'une liste |
| V-INF-06.0 | fiches, 123,3 s (Scaleway, éclaireur) | aucun, 73,3 s | 0,228 | réponse à la place d'une liste |
| V-MAT-15.0 | fiches, 121,8 s | aucun, 40,7 s | 0,118 | réponse à la place d'une liste |
| V-INF-18.0 | vide, 125,3 s | aucun, 31,3 s | 0,071 | réponse à la place d'un message vide |
| V-SAN-11.0 | vide, 123,1 s | aucun, 80,6 s | 0,146 | idem |
| V-MAT-10.0 | vide, 124,3 s | aucun, 87,8 s | 0,190 | idem |
| V-MAT-14.1 | vide, 123,2 s | aucun, 13,6 s | 0,059 | idem |
| FON-06.0 | vide, 120,2 s | aucun, 43,6 s | 0,122 | idem |
| V-INF-12.0 | brouillon, 121,6 s | aucun, 24,1 s | 0,105 | plus rapide, fond équivalent |
| V-SAN-07.0 | brouillon, 121,7 s | aucun, 37,6 s | 0,126 | idem |
| V-SAN-15.0 | brouillon, 123,2 s | aucun, 12,8 s | 0,093 | idem |
| V-INF-19.1 | brouillon, 121,6 s | aucun, 38,6 s | 0,096 | idem |
| **V-SAN-20.1** | brouillon, 121,9 s | aucun, 68,6 s | 0,184 | **plus rapide, mais une erreur de fond** (ci-dessous) |
| **V-INF-14.0** | fiches, 123,1 s | **fiches, 204,1 s** | 0,367 | **rien de gagné : la même liste, 81 s plus tard** |
| **V-INF-04.1** | fiches, 123,1 s | **erreur `REPONSE_VIDE`, 172,9 s** | 0,280 | **régression, corrigée depuis** (ci-dessous) |

Plus 4 tours de contexte, 0,427 USD (`tours_de_contexte` de `tours.json`). 13 tours sur 15 finissent sans secours. Tous les appels sont
servis par Scaleway. Médiane 43,6 s, sur un échantillon choisi parmi les pires : ni médiane ni taux de la prod ne s'en déduisent.

## Lecture selon la règle écrite avant

- **Premier critère, au moins 12 sur 15 finissent sans secours sous 210 s : tenu (13).**
- **Second critère, pas plus de défauts de fond que dans ce qui était servi : pas tenu à la lettre.** Une liste de chiffres ne porte
  aucune affirmation fausse ; V-SAN-20.1 en porte une, là où la réponse servie avant était juste. La règle dit qu'un tel tour compte
  contre : il est nommé ici.
- **Ce que le seuil ne dit pas.** 12 des 13 finissent sous 120 s, donc auraient fini à l'ancienne limite. Ce rejeu **ne montre pas** que
  c'est la limite haute qui les sauve. Trois causes se mêlent, que je ne sais pas démêler ici : Scaleway contre Mistral pour les références
  de la recette, l'absence de réécriture, et le hasard du tirage. V-MAT-15.0 et V-INF-05.0 étaient déjà chez Scaleway à l'éclaireur, et y
  tombaient à l'échéance : passer à 40,7 s pour le premier relève du tirage.

## Ce que je retiens du fond

**V-SAN-20.1, erreur.** « Kiné et ergo [...] on n'y entre pas directement après le bac. » Faux pour l'ergothérapie : la même réponse cite le
DE du CHU de Bordeaux sur Parcoursup à 6 %, et le brouillon servi à la recette disait « l'ergothérapie se tente dès le bac ». Aucun
relevé de chiffre du vérificateur : seule la lecture d'office y était due, et elle est éteinte en observation. Elle n'aurait peut-être
rien changé : je ne l'ai pas rejoué.

**Phrases sans source**, qu'on pouvait attendre sans réécriture, aucune fausse à ma lecture : « beaucoup d'élèves de ta situation commencent
sur place » et « chemin fréquent » (V-INF-12.0) ; « beaucoup refusent la proposition (coût, autre école choisie) » (V-INF-05.0) ; « une LAS
maths est souvent un vœu de repli » (V-MAT-15.0) ; « les postes hospitaliers sont souvent pris par concours » (V-SAN-15.0). V-INF-18.0
répond sans aucun chiffre ni fiche : général, utile, non sourcé. À vérifier : « Carquefou (2 km) » (V-INF-19.1).

**Chiffres.** Relevés du vérificateur sur 6 tours (3, 1, 1, 1, 2 phrases, 0 citation invalide). Recoupe hors ligne contre la base v2t,
approximative car elle ne connaît pas les recherches du tour : ce qu'elle relève est de la forme non lue (« 1 candidat sur 6 »), des
arrondis (« près de 3000 » pour 2 965 lu avant), des chiffres de procédure (1 000 €, données SIES) et des places de listes de recherche.
**Je n'ai trouvé aucun chiffre faux, sans l'avoir établi pour chacun.**

## Le mécanisme des deux échecs

Dans les deux, un appel part en réflexion jusqu'au plafond de sortie du fournisseur : **16 384 jetons, tous de réflexion, raison `length`,
aucun texte, 76 à 94 s** (`appels` des lignes de journal).

- V-INF-04.1 : appel 2, `length` à 94 s ; la relance, `length` à 76 s ; le pipeline rendait une chaîne vide, donc une erreur pour l'élève
  à 173 s. À 120 s, l'échéance coupait avant et le secours servait. **Corrigé après ce rejeu** : une réponse vide après relance sert le
  secours (`_cerveau`, levier `vide_sans_secours`). **Le correctif n'a pas été rejoué en réel**, seulement en test : ce tour servirait
  sa liste à 173 s environ.
- V-INF-14.0 : `length` à 78 s, relance coupée à l'échéance, secours « fiches » à 204 s.

`length` n'apparaît dans aucun tour des recettes v2s et v2t, ni du bras prod de l'éclaireur (`appels_modele`, relevé le 02/11) ; ici, 2 tours
sur 19. **Une limite de temps ne soigne pas cet emballement** : elle lui laisse le temps d'aller au plafond. Le plafond de sortie (L3) avait
échoué chez Mistral le 26/10 ; chez Scaleway, un seul cas mesuré. À regarder hors de ce lot.

## Ce que ce rejeu ne mesure pas

Les limites écrites dans `REGLE.md` : échantillon des pires tours, un tirage, ma seule lecture, pas de passage par le relais Vercel.
Le mode observation et la limite haute sont joués ensemble : ce rejeu ne sépare pas leurs effets.
