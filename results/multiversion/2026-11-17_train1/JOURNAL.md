# Journal du banc du train 1 (17/11/2026)

- 11h12 : paquet Q01 à Q05 lancé sous `timeout -s KILL 480`. Tué à 11h20 (code 137) pendant Q04 : 5 conversations
  pouvaient durer 5 x 212 s. Jouées et enregistrées : Q01, Q02, Q03 (0,112 USD). **Q04 : coût possible, non mesuré**
  (conversation commencée, tuée avant l'écriture ; quelques centimes au plus, d'après les conversations du paquet).
- Constat : Q01 et Q03 à l'échéance de 210 s (`ReadTimeout` de l'appel de rédaction finale ; secours « vide » pour Q01,
  « fiches » pour Q03). Le 16/11, les mêmes appels prenaient 70 à 99 s (Q01) et 50 s (Q03).
- 11h21 : paquet Q04, Q05 (paquets de 2 désormais) : 64 s et 25 s, enregistrés.
- Arrêt pour diagnostic (Jarvis, 11h21). Témoin 1, gratuit (traces) : le contexte du train est plus léger (sorties
  d'outils Q01 28 721 caractères contre 35 696 le 16/11 ; Q03 7 571 contre 11 863) ; à entrée identique (Q02, 3 988
  caractères des deux côtés), l'appel final dure 28 s contre 21 s et raisonne 13 015 caractères contre 7 270. Indice
  vers le fournisseur, non établi.
- Témoin 2, payant (Q01 et Q03 sur la version servie du 16/11, commit 6ed65e84, base 2e86c1b31161) : refusé par le
  garde-fou de permissions de la session ; décision remontée à Jarvis.
- 11h25 à 11h47 : reprise (Jarvis), Q06 à Q30 par paquets de 2 : aucune échéance sauf **Q18** (212 s ; 16/11 : 12 s).
  Trace de Q18 : appel final, essai 1 « Status 500 Service unavailable » de Mistral après 52 s, essai 2 `ReadTimeout`
  à 142 s ; sorties d'outils communes identiques à l'octet au 16/11 ; le train a fait 3 recherches de plus (choix du
  modèle). Panne du fournisseur, établie par la trace.
- Durée de l'appel final (supérieur, hors échéances) : 3 à 50 s ; lycéens : aucune échéance, tour le plus long
  V-INF-14.1 à 201 s (appel final 33 s, le reste dans les outils).
- Dépense : 2,26 USD Mistral (registre), plus Q04 possible non mesurée.
- 12h10 : juge préparé (122 tâches, 21 lots, graine train1-20261117), passe lancée en tâche de fond (2 lots à la fois,
  arrêt au premier lot en échec, garde C: 10 Go). Références copiées dans le tag : `v2w_servie__superieur_avant.jsonl`
  et `chatgpt__superieur_avant.jsonl` (16/11), `v2t__vertical.jsonl` (30/10, les 16 tours des 10 conversations).
