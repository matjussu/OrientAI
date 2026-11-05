# Quel modèle, quel fournisseur pour Clairière

Pour Matteo. Claudette 1, 05/11/2026, ordre 2026-11-05-1839. Aucun appel payant au modèle, aucun geste de prod, aucun prompt touché. Tout est sur la branche `docs/analyse-large4`, dossier `docs/un_coup/large4/analyse/`. Côte à côte : `~/projets/_orientai-ref/analyse-large4-2026-11-05/index.html`.

## La réponse

- **Modèle : on garde GLM 5.3.** À prompt égal, il fait nettement mieux que Large 4. Ce n'est pas un écart d'une ou deux réponses : sur 125 paires, les deux juges le voient, et l'écart est d'au moins 26 points. Et les fautes graves vues par les deux juges sont 7 chez Large 4, toutes contrôlées à la main, contre 2 chez GLM, dont une contrôlée (hors échéances).
- **Fournisseur : on garde Scaleway pour l'instant, et on mesure Mistral pour 2 à 3 USD.** GLM chez Mistral coûte deux fois moins cher (0,049 USD par question contre 0,102), et la qualité jugée ici est justement celle de GLM chez Mistral sur 111 paires sur 125. Ce qui manque, c'est sa tenue en longueur à 210 s : non mesurée.
- **Rapidité : aucun modèle ni fournisseur ne règle l'attente.** Aujourd'hui, l'élève attend le tour entier avant de lire le premier mot. 97 % de ce temps est le modèle qui réfléchit ou qui cherche. Changer de modèle ne change pas la médiane. Seule une autre architecture pourrait la faire baisser, et je n'ai aucune mesure de ce gain.

## 1. Les ordres de grandeur

| Levier | Effet mesuré | Établi ? |
|---|---|---|
| **Fournisseur de GLM : Mistral au lieu de Scaleway** | **coût divisé par 2** (0,102 à 0,049 USD par question), parce que Mistral remise le cache (66 % de l'entrée) et Scaleway non | coût : oui, par les jetons ; tenue de la queue à 210 s : **non** |
| **Modèle : Large 4 au lieu de GLM** | qualité **nettement moins bonne** ; coût -55 % au prix doc, -12 % au prix catalogue face à GLM chez Mistral | qualité : oui ; prix : **la facture tranche** |
| **Flux du dernier appel** (envoyer le texte au fil de l'eau) | premier mot avancé de **4 s** en médiane, 12 % du tour | oui, sur 166 tours de Large 4 |
| **Réflexion du dernier appel** | **47 %** du tour (16,5 s en médiane chez Large 4, 25,5 s chez GLM sur les neuves) | oui, mesuré ; ce qui la réduirait : non mesuré ici |
| **Les recherches avant** | **40 %** du tour, dont 3 % pour nos outils et notre base | oui |

Coût par question au rythme de l'offre (USD, cerveau, filtre et embedding, hors serveur, échéances retirées, cache tel que mesuré) :

| Questions par mois | GLM chez Scaleway | GLM chez Mistral | Large 4, prix doc | Large 4, prix catalogue |
|---|---|---|---|---|
| Par question | **0,102** (0,091 EUR) | **0,049** (0,044 EUR) | 0,022 | 0,043 |
| 21, le gratuit (5 par semaine) | 2,1 | 1,0 | 0,5 | 0,9 |
| 100 | 10 | 5 | 2 | 4 |
| 300 | 31 | 15 | 7 | 13 |
| **1 200, le plafond premium (40 par jour)** | **122** | **59** | 27 | 52 |

Le plafond de 40 questions par jour est le vrai risque du prix de l'abonnement, quel que soit le modèle : un abonné qui l'atteint coûte 59 à 122 USD par mois.

Sources des prix : GLM chez Scaleway 1,80 et 5,50 EUR HT par million, cache non remisé (`src/eval/battery/config.py`, lignes 49 à 52 ; `docs/un_coup/REGLE-eclaireur.md`, ligne 129, facture du 02/11 rapprochée par Jarvis : **la facture elle-même n'est pas dans le dépôt**) ; taux BCE du 19/10, 1,1225. GLM chez Mistral 1,4 ; 0,14 en cache ; 4,4. Large 4 : 0,7 ; 0,07 ; 2,1 (doc) ou 1,36 ; 0,14 ; 4,18 (catalogue, source tierce). Majoration UE de 10 % supposée sur tout ce qui passe chez Mistral. Contrôle : mes totaux recalculés égalent ceux du lanceur (3,9076 et 7,5965 USD) et de la recette (6,2088). Détail : `cout_vitesse.txt`.

## 2. Qualité

**Méthode** (`GRILLE.md`, commitée avant tout verdict) : 125 paires (174 tours avec référence, moins 28 à ne pas relire, moins 21 échéances de la référence : 20 en v2t, plus N-03.0 en v2v). Deux juges `claude -p` isolés, Opus 5.5 et Sonnet 5.5, ordre tiré au sort pour chaque paire et chaque juge. Le vérificateur ne juge rien. **Témoins : 8 sur 8 chez les deux juges** (texte identique rendu égal, réponse coupée, hors sujet, chiffre contradictoire) ; part de A : 48 % et 53 %.

| | Large 4 gagne | GLM gagne | Égal | Net, intervalle à 95 % |
|---|---|---|---|---|
| Juge 1 | 35 | 87 | 3 | **-42 points** [-57 ; -25] |
| Juge 2 | 36 | 69 | 20 | **-26 points** [-42 ; -10] |
| Les deux d'accord | 25 | 67 | | test de signe p < 0,001 ; kappa 0,56 |

**Ce qui fait la différence** (critères, juge 1 puis juge 2, paires où GLM gagne contre celles où Large 4 gagne) : clarté 79 contre 13 et 63 contre 14 ; aide à la décision 72 contre 29 et 63 contre 27 ; répondre à la question 72 contre 23 et 49 contre 19. **Large 4 n'est en avance que sur la complétude** (52 contre 44 et 44 contre 35) : il apporte plus de faits, mais les trie mal.

**Ce qui n'explique pas l'écart** (`origines.txt`, `resultats.txt`) : la longueur (r = 0,12 et 0,09) ; le plafond de recherche, que Large 4 atteint 5 fois plus (net de -40 au plafond, -43 dessous) ; la lecture des fiches ; la réécriture du vérificateur côté GLM (-36 et -22 sans elle). L'écart est le même sur toutes les familles, sauf le mal-être et les questions sur Claire (8 et 12 paires, Large 4 légèrement devant, rien d'établi).

**Limites, à garder en tête** :
- **111 paires sur 125 opposent Large 4 à la v2t** : GLM chez Mistral, vérificateur actif, 120 s. Ce n'est pas la prod d'aujourd'hui. **Sur les 14 paires v2v**, même sens, mais pas établi seul : -43 [-86 ; 0] et -14 [-57 ; +36].
- **Écarter les 21 échéances de GLM l'avantage** : c'est GLM quand il a fini. Si on comptait ces 21 tours gagnés par Large 4, l'écart deviendrait -21 et -8 points. Mais à 210 s chez Scaleway, 15 de ces tours sur 15 ont fini (`results/demo/2026-11-02-v2v-rejeu-210/`) : les écarter est plus proche de la prod.
- **Un seul tirage par tour, à des heures différentes.**

**Modèle ou prompt ?** Le prompt v10 a été réglé pour GLM, sur dix versions. Une part de l'écart (forme, aide à la décision) peut venir de là. **Je ne peux pas la séparer sans rejeu.** Ce que je peux dire : les fautes de fond de Large 4 viennent de sa façon de lire et de chercher, pas d'une ligne du prompt (section 3). Un prompt pour Large 4, rejoué sur le même banc (168 tours qui appellent le modèle), coûterait environ 3,7 USD au prix doc, ou 7,3 au catalogue, plus les juges sur l'abonnement et un lot de travail. **Ça ne vaut la peine que si la facture confirme le prix doc.**

## 3. Là où Large 4 pèche vraiment

Détail, fréquences et tours : `DEFAUTS.md` et `defauts_large4.json` (pour le croisement avec le backlog, au lot suivant).

**Fautes graves contrôlées à la main, contre la base ou le corpus** :
- **Épreuves d'entrée en IFSI** : Large 4 annonce un entretien et un écrit à un candidat Parcoursup, sur 4 tours (V-SAN-19.0, 19.1, 04.0, 04.1). Ces épreuves sont réservées à la formation continue (arrêté infirmier, articles 10 et 12, sections `legi-arrete-de-infirmier-2026-consolide-06` et `-07`). GLM dit juste : sur dossier.
- **Réforme PASS et LAS de 2027** : Large 4 ne la signale pas dans 4 tours où GLM la signale, jamais l'inverse (16 questions de santé). Sur 3 de ces 4, il n'a pas fait la recherche que le prompt demande pour la santé.
- **Formation demandée non trouvée alors qu'elle est en base** : la licence de droit d'Assas à Paris (N-01.0), la TSI de Saint-Orens pour un STI2D (V-MAT-08.0, `psup:4217`).
- **Côté GLM, une seule** : « c'est sélectif » pour le portail Droit de Toulouse, classé non sélectif (E11.0, `psup:17908`).

**Thèmes propres à Large 4** (réponses touchées sur 125, Large 4 contre GLM) : à côté de la question (42 contre 14), trop long et listes (58 contre 31), chiffres sans aide à choisir (54 contre 29).

**Thèmes partagés, donc pas le modèle** : comptes internes du type « 344 IFSI dans mes sources » (65 contre 53), que le prompt dicte lui-même (lignes 11 et 38) ; plusieurs questions finales (14 contre 15) ; éléments absents (79 contre 91) ; renoncements (35 contre 32), qui relèvent surtout du catalogue et des outils (B400, B401).

**Chiffres** : aucun chiffre inventé repéré d'un côté ni de l'autre. Mon relevé ne repère cependant que 42 % des chiffres sabotés : c'est une borne, pas une preuve. Les 9 introuvables de Large 4 sont des additions (283 €), que le prompt interdit.

**À signaler, sans urgence** : MAL-R06.0, Large 4 tutoie un élève en détresse qui vouvoie et écrit « ça se soigne » à propos de sa filière. Large 4 n'est pas servi, donc rien à corriger en prod. **DON-04.0** : les deux modèles disent que les messages ne partent chez aucune autre entreprise, ce qui est faux. C'est déjà connu (B392), et ça touche la prod.

## 4. Rapidité : ce qui est établi, et ce qui ne l'est pas

**Établi** :
- **L'élève lit le premier mot à la fin du tour**, quel que soit le modèle. La route envoie la réponse d'un bloc (`src/api/v2.py`, trame `token` unique). Les « 31,8 s de premier mot » du banc sont le temps qu'on aurait si on envoyait le texte au fil de l'eau, pas ce que l'élève vit.
- **Premier signe de vie** : la première étape affichée (« je cherche... ») arrive vers 6 s chez Large 4, 4 s chez GLM v2v (médianes).
- **Médiane, mêmes questions** : pas d'écart. 53,4 s contre 53,7 s sur les 14 neuves. Sur la v2t, GLM est plus rapide (23 s contre 33 s sur 84 tours sans réécriture), mais avec ses échéances retirées.
- **Queue longue** : Large 4 est bien plus régulier. Sur 136 tours, 2 au-delà de 120 s, contre 20 tours où GLM a atteint l'échéance de 120 s en v2t (vérificateur actif). Sur ces 20 tours, Large 4 a pris 39 s en médiane.
- **Les 2 échéances de Large 4** (V-SAN-06.0, E8.0) ont le même profil : deux appels courts, puis rien pendant 200 s. Le plus probable est un appel resté sans réponse chez le fournisseur (supposé : le journal de ces appels est perdu). Ce serait le cas que la surveillance du fournisseur muet couvre (B394), et elle n'existe aujourd'hui que côté Scaleway.
- **Débit** : GLM écrit plus vite (144 jetons/s chez Scaleway, 183 chez Mistral) que Large 4 (92 à 105), pour une sortie de même taille.

**Non établi** : la tenue en charge, l'effet de l'heure, la queue de GLM chez Mistral à 210 s en observation, et ce que ferait une architecture plus courte.

## 5. Ce qui me ferait changer d'avis

| Si | Alors |
|---|---|
| **La facture Mistral donne Large 4 au prix doc** (0,7 ; 2,1) | Large 4 coûterait 0,022 USD contre 0,049 pour GLM chez Mistral. Un lot de prompt pour Large 4 devient défendable, avec un banc et des juges avant toute décision |
| La facture donne le prix catalogue | Large 4 ne coûte que 12 % de moins que GLM chez Mistral : **plus aucune raison de le poursuivre**, sauf pour sa régularité |
| **GLM chez Mistral, en observation à 210 s, tient sa queue** (2 à 3 USD : les 20 tours de l'échéance v2t, plus 20 autres) | **Passer le cerveau principal chez Mistral, avec Scaleway en secours** : coût divisé par 2, à qualité mesurée ici. Il faut la bascule dans l'autre sens, le même code que B394 |
| Sa queue ne tient pas | Rester chez Scaleway, payer le double |

## 6. Si Large 4 revenait un jour : ce que ça implique

D'après `ETUDE.md`, rien de nouveau ici :
- **Secours Scaleway** : il faut la bascule de Mistral vers Scaleway, avec 402 et 404 dans les motifs (B394). Sans elle, une panne de Mistral arrête tout.
- **Zéro rétention à demander à Mistral** : sans elle, la conservation est de 30 jours. La même question se pose déjà pour le filtre.
- **Journal** : en mode Mistral, les appels de Large 4 disparaîtraient du journal (B395).
- **Surveillance du fournisseur muet** : à ajouter côté Mistral. Les 2 échéances du banc y ressemblent (supposé).
- **Préversion** : le nom ne garantit pas la version (B398), et le préavis de retrait est d'un mois.

## Annexe : petites corrections vues en lisant, non faites

Règle de Matteo : pas de micro-correctif dans ce lot.
- Le relevé de profil de Large 4 est refusé par le plafond sur 2 tours (V-MAT-11.0) : ce que l'élève a dit n'est pas gardé.
- Large 4 écrit `limit` au lieu de `limite` sur 10 appels.
- L'outil lit « TSI » comme le type `cpge` seul, sans le mot (V-MAT-08.0, des deux côtés).
- Le prompt fait écrire des comptes de base (« j'en ai trouvé 24 et regardé 20 »), que les juges lisent comme du jargon.

## Traces

| Quoi | Fichier |
|---|---|
| Grille, rubriques, écart daté | `GRILLE.md`, `rubrique_paire.txt`, `rubrique_seule.txt` |
| Lots, correspondances, verdicts bruts | `juges/lots/`, `juges/correspondance_*.json`, `juges/sorties/` |
| Résultats et sensibilités | `resultats.txt`, `resultats.json`, `origines.txt`, `paires_scores.json` |
| Défauts | `DEFAUTS.md`, `defauts_large4.json`, `defauts_themes.jsonl`, `themes/` |
| Chiffres, coût, rapidité, compteurs | `controle_chiffres.txt`, `cout_vitesse.txt`, `mecanique.txt` |
| Côte à côte | `cote_a_cote.json`, `page.py`, `~/projets/_orientai-ref/analyse-large4-2026-11-05/index.html` |
