# Plan d'exécution du périmètre C jusqu'au 18/01/2027

Ordre 2026-11-16-1340, arbitrage de Matteo 15538. Claudette 2, rédigé le 16/11, envoyé le 17/11. Les volumes
viennent de `docs/couverture/carte_v0/` ; les durées sont des **estimations** (étalons en section 6). Rien ne part en
prod sans go de Matteo relayé par Jarvis.

## 1. Verdict

**C tient sur le papier, à deux Claudette, avec une marge de 3 jours ouvrés, et à une condition : les gos de Matteo
pendant les fêtes** (trains du 22/12 et du 12/01). Ce n'est pas le code qui borne le calendrier, ce sont les recettes
et les décisions : c'est ce que le retour d'expérience de l'éco-gestion a mesuré (1 h 47 de code, 14 h 39 actives).
Les écoles privées passent en dernier ; ce sont elles qui glissent si un train échoue sa recette.

## 1 bis. Où en est la répétition (V1a), 16/11 au soir

- Témoin vert : la chaîne de main, rejouée depuis les bruts verrouillés, redonne le corpus de la base servie
  (`8b4c63e7f491`) et une base d'empreinte canonique `47892be34907`, celle que `/health` annonce. Étape C : 5 min 18 s,
  pic 3,4 Go. Le point d'accès unique ne change rien sans catalogue (même run).
- Catalogue 2026 : 2 194 formations neuves classées sur 2 752 (refusées avec motif : 463 codes inconnus en 2025, 83
  ambigus, 16 départements non établis, 1 commune absente) ; règle des codes ambigus contrôlée sur 2025 : 2 287 justes,
  1 fausse sur 2 288 tranchées.
- La chaîne va au bout sur le catalogue 2026 (étape C : 4 min 29 s, pic 2,9 Go) et produit 33 159 formations ; **la base
  est refusée par 15 contrôles bloquants**, comme prévu par leur conception : ils portent des listes relues sur la
  session 2025 (formations « attendues » sorties du catalogue, neuves sans domaine décidé). Reste à faire pour V1a :
  trier ces contrôles (conséquence normale d'un catalogue neuf, à rendre paramétrique, ou défaut), écrire la session
  du catalogue sur les fiches (`derniere_session` vaut encore 2025 partout), puis test d'accès et éclaireur.

## 2. Lots

| Lot | Contenu | Qui | Début | Fin visée | Dépend de |
|---|---|---|---|---|---|
| V1a | Répétition générale sur le catalogue 2026 : module `session_catalogue`, chaîne branchée, base à blanc, témoin, test d'accès, éclaireur | Claudette 2 | 16/11 | 24/11 | rien |
| V2 | Entrées en cours d'études et licences pro : L2, L3, licences pro (formations à part entière), M2 (existence par SISE, insertion par InserSup), poursuites nationales (Onisep fiches formations) ; sans capacités | Claudette 2 | 24/11 | 04/12 | V1a (chaîne) |
| VM | Métiers : 431 métiers Onisep manquants, sens « je veux devenir X » par les formations minimales requises, salaires de début (texte Onisep relu, « selon l'Onisep ») | Claudette 1 | ~20/11 (sa fin d'ordre) | 04/12 | rien côté base ; moteur `metiers` |
| P1 | **Train 1** : base du catalogue 2026 + VM + V2, recette, procédure de prod | les deux | 04/12 | 09/12 (prod sur go) | V1a, V2, VM |
| V3a | Prépas des autres filières (SCEI : PC, PT, TSI, BCPST ; BCE si sourçable) | Claudette 1 | 07/12 | 11/12 | rien (fichier à plat du moteur) |
| V1b | **Catalogue 2027** (ouverture le jeudi 17/12) : même chaîne, fichier d'entrée changé ; MonMaster 2026 s'il paraît (l'an dernier : 04/12) | Claudette 2 | 17/12 | 19/12 | V1a |
| P2 | **Train 2** : base du catalogue 2027 + V3a, recette, prod | les deux | 19/12 | 22/12 (prod sur go) | V1b |
| V3b | Écoles privées reconnues (Onisep, RNCP, InserSup des diplômes visés ; visa, grade, titre affichés) | Claudette 1 puis les deux | 10/12 | 08/01 | V1b pour la base finale |
| P3 | **Train 3** : V3b et ce qui a glissé, recette, prod | les deux | 08/01 | 13/01 (prod sur go) | V3b |
| — | Marge | | 13/01 | 18/01 | |

Pourquoi un train sur le catalogue 2026 avant le 2027 : la base servie porte la session 2025, dont 2 747 formations ne
sont plus au catalogue ; la 2026 en est plus proche que la 2025, et le train 1 rode en prod la chaîne qui servira le
17/12. Si Matteo préfère n'aller en prod qu'une fois sur le 2027, P1 devient une recette sans prod : rien d'autre ne
change.

## 2 bis. Revue humaine avant chaque train (Matteo 15569, relayé par Jarvis le 16/11)

Avant le go de prod de CHAQUE train (1, 2, 3), en plus des contrôles, des témoins et du banc :
- une **page de revue de 20 fiches neuves ou modifiées**, tirées au hasard par un script (graine écrite dans la page,
  tirage rejouable), **stratifiées par famille** du train : années ouvertes, licences pro, MEEF, M2 neufs, poursuites,
  métiers (selon ce que le train porte) ;
- chaque fiche **telle que Claire la lit** (sortie de `lire_fiche`), chaque valeur avec sa source cliquable ;
- **lisible sur iPhone** : une fiche par bloc, aucun tableau large ;
- Matteo ou Ella la parcourt en 10 minutes et signale. **Une erreur trouvée = on cherche toutes ses sœurs** (même
  règle, même source) avant de livrer, et on ajoute le contrôle qui l'aurait attrapée.

Durée ajoutée par train : environ une demi-journée (script, page, lecture, sœurs éventuelles), comprise dans la marge.

## 3. Dépendances et règles de partage

- **Une construction de base à la fois** sur la machine (verrou `clairiere-lourd`). Mesure du 16/11 : étapes A, B et B2
  en 28 s, 38 s et 49 s, jusqu'à 2,2 Go de mémoire ; l'étape C a été **arrêtée par manque de mémoire** (environ 700 Mo
  libres, quatre sessions Claude et Chrome ouverts), son pic n'est pas mesuré. Construire quand rien d'autre de lourd
  ne tourne ; deux constructions en même temps ne tiennent pas.
- **Étape C en deux commandes** (`--sans-controles` puis `--controler-seulement`), chacune sous les 10 min d'une
  commande : mesuré le 16/11 sur secteur, 4 min 28 pour la construction (2,9 Go) et 1 min 40 pour les contrôles (170 Mo),
  contre 5 min 37 en un seul processus, verdict identique à l'octet (`docs/catalogue/processus-a-part/MESURE.md`).
- **Disque** : C: à 14 Go libres le 16/11 (arrêt sous 10 Go). Le disque Linux vit dans un fichier sur C: : chaque
  construction complète écrit environ 1 Go (corpus et base). Les bases à blanc se suppriment après leur diff.
- **Un seul dépôt, deux agents** : chacun son worktree, commits étroits, toute opération sur `.git` annoncée (règle 14).
- V2 et V3b ajoutent des fiches hors Parcoursup et MonMaster : il faudra un **espace neuf** dans la base (comme `univ`
  pour Dauphine). Conception commune aux deux, écrite une fois, en V2.

## 4. Coût des recettes, par lot

| Lot | Plafond annoncé | Étalon |
|---|---|---|
| V1a, éclaireur | 2,00 USD | méthode, règle 2 (~0,15 USD par question neuve) |
| P1, recette | 15,00 USD | P2 du 29/10 : 15,44 USD |
| P2, recette | 12,00 USD | même chaîne qu'en P1, moins de questions neuves |
| P3, recette | 15,00 USD | |
| Éclaireurs de V2, VM, V3a, V3b | 1,00 USD chacun | |
| **Total** | **48,00 USD** | visé ~45 : je demande avant de dépasser 45 |

## 5. Risques, dans l'ordre

1. **Recette non concluante** d'un train : un second cycle coûte 3 à 5 jours (REX de l'éco). Couvert par la marge
   une fois ; deux fois, V3b glisse après le 18/01.
2. **Gos pendant les fêtes** : P2 vise le 22/12. Si le go vient après le 04/01, P2 et P3 fusionnent (un seul train vers
   le 12/01), sans changer le reste.
3. **Formations neuves non classées** : 546 sur 2 752 au catalogue 2026 (codes jamais vus en 2025, dont la licence
   professorat des écoles). Elles entrent par des lignes de table relues, pas par du code ; le 2027 en apportera
   d'autres, à relire le 17/12.
4. **Mémoire de la machine** (6 Go) : l'étape C de la base actuelle n'a pas tenu le 16/11 avec les autres sessions
   ouvertes. Les bases de V2 et V3b seront plus grosses. Parade : construire au calme, mesurer le pic à chaque fois.
5. **ODbL** : la question va sur la liste de l'avocat (décision D2 de Matteo) ; si sa réponse arrive contraire avant le
   18/01, VM, V2 (poursuites) et V3b en dépendent.

## 6. Étalons des durées

- Couverture totale (6 530 à 33 547 formations), 27/10 à 29/10 : 2,5 jours de calendrier à deux, chaîne déjà là.
- Lot Dauphine (un site, 130 fiches), 22/10 à 30/10 : 8 jours.
- Éco-gestion : 14 h 39 actives pour 1 h 47 de code.
