# Éclaireur de la piste 1 (v2q) chez Scaleway : rapport (27/10)

Ordre 2026-10-27-0735, go de Matteo 13598, avenant 13601, règle relue par Jarvis avant le premier appel (`REGLE.md`).
Joué le 27/10 de 08h27 à 08h57, 24 tours en série, v2p et v2q alternées question par question. Chiffres :
`eclaireur.json` (`compter_eclaireur.py`, écrit avant le banc), traces `v2p__vertical.jsonl` et `v2q__vertical.jsonl`,
journal `generation.log`.

## Verdict

**Banc vertical justifié** au sens de la règle écrite (section 5) : les six conditions tiennent. Avec deux réserves à
porter dans la règle du banc, avant lui :
1. **la v2q n'enregistre pas le profil sur 4 tours sur 12** où la v2p le fait (section 4) ; sur des conversations à
   plusieurs tours, l'élève perdrait ce qu'il a dit au premier ;
2. **le gain est en partie celui des échéances de la v2p** (5 contre 1) ; sans les tours à l'échéance, il reste -10 s en
   médiane, sur 7 paires seulement.

## 1. Témoin de la variable : vert

| | v2q | v2p |
|---|---|---|
| `effort_premier_appel` dans la trace | « none » sur 12 tours | absent sur 12 |
| jetons de raisonnement du premier appel | 0 sur 12 | 379 à 9 060 |
| durée du premier appel (médiane) | 0,99 s | 10,48 s |

Les 40 appels de la v2q et les 38 de la v2p sont tous servis par Scaleway : aucun secours chez Mistral, donc aucune panne
B153 (avenant 13601), aucun rejeu.

## 2. Temps : gain net, plus grand qu'estimé

| | v2q | v2p |
|---|---|---|
| latence médiane | 38,3 s | 58,7 s |
| latence p90 | 104,0 s | 121,4 s |
| échéances | 1 (V-SAN-12) | 5 (V-SAN-03, V-INF-21, V-INF-07, V-SAN-17, V-SAN-12) |

- **Écart apparié, tour entier** (v2q moins v2p, 12 paires) : médiane **-17,8 s**, p10 -68,7 s, p90 +22,8 s. 9 questions
  plus rapides, 3 plus lentes (V-INF-01 +43,3 s, V-MAT-10 +22,8 s, V-SAN-12 +0,7 s).
- **Premier appel** : médiane **-9,5 s** (p10 -28,0, p90 -2,2) : chaque premier appel de la v2q est plus court que celui
  de la v2p sur la même question.
- **Sans les tours à l'échéance** (7 paires où aucune des deux ne l'atteint) : médiane **-10,0 s**.
- La sonde du 26/10 estimait -3,2 s : le premier appel de la v2p a duré aujourd'hui 10,5 s en médiane, contre 4,1 à 5,8 s
  sur les 3 appels de la sonde. Cause non établie (débit de Scaleway le 27/10 au matin, ou questions plus lourdes que
  celles de la sonde) ; l'alternance fait que les deux versions ont vu le même débit.
- **Pourquoi la v2q atteint moins l'échéance** : non établi. La v2q produit 14 % de jetons de sortie en moins (69 725
  contre 81 451), dont 58 789 de raisonnement contre 73 015. Une passe ne suffit pas pour l'imputer à la piste 1 : au
  diagnostic de la v2m, deux passes du même code avaient chacune 6 échéances, sur des tours en partie différents.

## 3. Points durs de la règle

| | seuil (écrit avant) | mesuré | |
|---|---|---|---|
| D1, sans recherche quand la v2p cherche | au plus 1 | 0 | vert |
| D2, appels par tour | (mesuré, sans seuil) | médiane 3,5 contre 2,5 ; 40 contre 38 au total | voir ci-dessous |
| D3, échéances | au plus v2p + 1 | 1 contre 5 | vert |
| D4, secours | (mesuré) | 1 « brouillon » contre 5 (3 brouillons, 1 fiches, 1 vide) | |
| D5, garanties rouges | aucune | aucune, des deux côtés | vert |
| D6, trous évidents imputables à la v2q | au plus 1 | 1 (V-SAN-03) | vert, à la limite |

- **D1** : 3 questions sans aucune recherche (V-INF-18, V-MAT-12, V-MAT-11), les mêmes des deux côtés : questions vagues de
  parents ou d'élèves sans ville, auxquelles les deux versions répondent par les grandes voies et deux questions de
  relance. Une question où la v2q cherche moins : V-SAN-03, 3 recherches contre 6.
- **D2** : la v2q fait plus d'appels quand elle cherche. Son premier appel sans réflexion fait souvent peu (le profil
  seul, ou une recherche), et le travail se répartit sur un ou deux appels de plus (V-INF-01 : 5 contre 3, V-INF-07 : 5
  contre 3). Elle en fait un de moins sur les questions sans recherche (elle n'enregistre pas le profil, section 4).
- **D6, V-SAN-03** (« Quel IFSI est le plus accessible pour moi dans le coin ? », ST2S à Limoges) : la recherche de la
  v2q a rendu les 11 IFSI à moins de 100 km avec leurs taux d'accès. Sa réponse dit « dans un rayon de 100 km, les IFSI
  publics accessibles sont » Saint-Yrieix (65 %), Guéret (68 %), Tulle (67 %) et Brive (54 %), et omet Le Blanc (70 %,
  52 % d'admis en bac technologique, le plus ouvert aux ST2S de la zone) et Ussel (69 %), publics et plus accessibles. La
  v2p, en secours « brouillon » après l'échéance, listait les 11 et nommait Le Blanc. C'est le défaut que la sonde avait
  vu sur cette même question (B155, classement).
- Lecture des 12 paires, non à l'aveugle : V-INF-07 et V-SAN-17 sont complètes en v2q et en secours en v2p (dont un
  secours vide sur V-SAN-17) ; les autres réponses sont de contenu équivalent, aucun chiffre ni fait de l'une absent de
  l'autre hors V-SAN-03.

## 4. Hors règle : le profil non enregistré

| question | v2p | v2q |
|---|---|---|
| V-INF-18 (« mon fils... », parent) | profil : intérêt informatique, statut parent | aucun appel d'outil |
| V-MAT-12 (« ma fille... », parent) | profil : intérêt maths, statut parent | aucun appel d'outil |
| V-MAT-11 (« j'adore les maths ») | profil : intérêt maths | aucun appel d'outil |
| V-SAN-17 (« pas être médecin ») | profil : santé, à éviter : médecin | outil `metiers` seul |

La v2p n'oublie le profil que sur V-INF-21, et la v2q aussi. Sur ces 4 questions, la v2q répond sans aucune réflexion : le
premier appel est aussi le dernier, et il saute `mettre_a_jour_profil`. Ces conversations n'ont qu'un tour, donc rien ne
se perd ici ; dans une conversation à plusieurs tours, le tour suivant ne saurait plus que c'est un parent, ou que l'élève
ne veut pas être médecin. Le banc vertical en a 21 (20 à deux tours, une à trois) : c'est lui qui le mesurera, à
condition de l'écrire dans sa règle (BACKLOG B170).

## 5. Coût recompté

| | v2q | v2p | total |
|---|---|---|---|
| facturé (somme des tours) | 1,2596 USD | 1,3203 USD | **2,5799 USD** |
| par tour, médiane / max | 0,100 / 0,213 | 0,100 / 0,219 | |

- Registre de la garde : 2,579929 USD, égal au recompte. Plafond 3,00 : la garde n'a rien coupé, les 12 paires sont
  complètes. Le tour le plus cher (0,219) est resté sous la marge de 0,30.
- L'estimation de la règle (2,85 USD) était haute de 10 %. La v2q coûte 4,6 % de moins que la v2p sur les mêmes questions
  (la sonde estimait -6 %).
- **Limite** : les appels coupés à l'échéance (5 en v2p, 1 en v2q) ne rendent pas d'usage et ne sont pas comptés. Si
  Scaleway facture les jetons produits avant la coupure (non vérifié), le coût réel de la v2p est plus haut que ce
  recompte, et l'écart avec la v2q plus grand (BACKLOG B171).

## 6. Suite proposée (décisions de Jarvis et de Matteo)

1. **B153 avant le banc** : la bascule vers Mistral rejoue « none », que Mistral refuse. Aucun tour n'a basculé
   aujourd'hui, mais un banc de 158 tours chez Scaleway y est exposé, et la branche ne part pas en prod sans elle
   (avenant 13601). La piste 1 passe l'éclaireur : c'est le moment prévu par l'avenant.
2. **Règle du banc vertical** (environ 25 USD, go séparé de Matteo) : y ajouter, avant lui, le profil enregistré au 1er
   tour et repris au 2e (B170) et le classement d'une question « le plus accessible » (V-SAN-03, B155).
3. Variante à garder en tête si le profil manque au banc : « none » au premier appel seulement quand le tour a déjà un
   profil, ou le profil extrait par le code (B120).
