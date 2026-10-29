# Après la recette du lot : lire la délibération, et quelle voie pour désigner les chiffres (29/10, Claudette 2)

Demande de Jarvis du 29/10, après le rapport de la recette
(`results/multiversion/2026-10-29_recette_lot_chiffres/RAPPORT.md`) : piste 1 dans sa seule partie gratuite (Scaleway
rend-il le texte du raisonnement ?), et comparaison courte des voies (a), (b), (c) sur ce qui est su, sans banc. Rien
n'est codé ni joué ici. Aucun appel n'a été fait.

## 1. Le texte du raisonnement : Scaleway le rend, notre chaîne le jette

- **Scaleway le rend.**
  - Mesure du 26/10 (`docs/vitesse/lot2/sondes/sonde_glm52.json`, serveur `https://api.scaleway.ai/v1`, HTTP brut sans
    flux) : sur 3 tours réels, `glm-5.3` rend `message.reasoning_content`, 1 427 à 2 772 caractères pour 442 à 690 jetons
    de raisonnement.
  - En flux, chaque morceau porte `choices[].delta.reasoning_content` (sonde du 27/10, `docs/fiabilite/b172/MESURE.md`).
- **Le transport le garde, le SDK le perd.**
  - `src/api/flux_scaleway._rassembler` recolle bien le raisonnement dans `message.reasoning_content`.
  - Mais le SDK Mistral, qui lit cette réponse, l'ignore. Vérifié hors ligne le 29/10 : `ChatCompletionResponse.
    model_validate` sur un message qui porte `reasoning_content` rend un `AssistantMessage` sans ce champ
    (`model_extra` None, attribut absent ; `BaseModel` du SDK sans `extra="allow"`).
  - C'est pourquoi la trace n'a que des comptes de jetons.
- **Le raisonnement d'un appel coupé est récupérable aussi.**
  - À l'échéance, `TransportFlux.handle_request` lève `ReadTimeout` dans sa boucle de lecture. La liste `morceaux`
    contient alors tous les fragments reçus jusque-là, puis elle est perdue.
  - C'est exactement ce que la recette n'a pas pu lire : les 15 appels coupés en pleine écriture.
- **Codé le 29/10 (`d7fe7353`, accord de Jarvis du 29/10, 0 USD)** :
  - drapeau de banc `ORIENTIA_BANC_RAISONNEMENT=1` : `mesure` garde `raisonnement_texte`, y compris le partiel d'un
    appel coupé à l'échéance ; `ClientCerveau` le recopie dans l'entrée de l'appel (journal du tour, champ `appels`) ;
  - au banc, l'enregistrement de chaque tour porte `appels_cerveau` (échecs compris), car `appels` n'y garde que les
    appels aboutis : c'est là que se lira la délibération des coupures ;
  - jamais en prod : `/health` montre `cerveau.banc_raisonnement` et le canary rougit ;
  - drapeau absent, le transport est celui de `main` à l'octet (`tests/api/test_flux_raisonnement.py`, R1, témoin figé
    blob `02b8580a`, 8 scénarios) ; leviers `raisonnement_hors_banc` et `raisonnement_partiel_perdu`.
  - **Pour le rejeu, bras A** : l'archive de `origin/main` n'a pas ce code. Archive de `main`, puis y recopier
    `src/api/flux_scaleway.py`, `src/api/cerveau.py`, `src/eval/multiversion/lanceur.py` et
    `src/eval/multiversion/versions/v2i.py` de `d7fe7353` (rien sous `src/v2` : `src_v2_sha` de la prod inchangé, à
    relever quand même au démarrage). Poser `ORIENTIA_BANC_RAISONNEMENT=1` dans la commande des deux bras.
- **Puis le rejeu payant**, sur go de Matteo : 3 ou 4 tours coupés de la recette (V-INF-03.0, 05.0, 11.0, 14.0), en B et
  en A. Environ 1 USD estimé (0,10 à 0,15 USD par tour dans la recette).

## 2. Les trois voies, sur ce qui est su

Rappel du besoin, mesuré (`docs/chiffres/ETAT-DES-LIEUX.md`, section 5, 28/10) :
- les erreurs de fait chiffrées des bancs sont des chiffres justes attachés à la mauvaise formation ;
- dans le texte libre (v8), la paire chiffre-formation n'est lisible que pour 43,6 % des 11 199 chiffres adossés ;
- 51,4 % des chiffres n'ont aucun marqueur dans leur phrase ;
- un contrôle des paires sur ce texte trouve 1 vraie paire fausse sur 40 alertes relues.

| | (a) numéro court par valeur | (b) rédaction v8, puis un appel qui pose les jetons | (c) le code apparie sur la rédaction v8 |
|---|---|---|---|
| Appels en plus par tour | 0 | 1 (sur les tours qui donnent des chiffres) | 0 |
| Latence ajoutée | inconnue : le modèle désigne toujours en rédigeant, comme v9 et v9l, qui coupent autant l'une que l'autre (recette) | 1 appel après la 1re rédaction. Il réécrit le texte : 362 à 925 jetons de texte, médiane 740, dans les 14 rédactions finies de A (recette), soit 3 à 7 s à 130 jetons/s s'il ne raisonne pas (estimé). Avec `reasoning_effort="low"` chez Scaleway, 7 à 22 jetons de raisonnement sur 2 tours réels (sonde du 26/10). Temps du premier octet sur 15 000 à 25 000 jetons d'entrée : non mesuré | quelques millisecondes (code) |
| Coût ajouté | 0 | environ 0,05 USD par tour, entrée 20 000 et sortie 1 000 jetons au tarif de Scaleway (estimé), soit +25 à +30 % du coût d'un tour de A (0,17 USD dans la recette) | 0 |
| La paire | celle du lot : nom et valeur sortent du même identifiant, règle de même proposition (0 paire fausse sur 107 dans la recette, 0 en silence sur 2 557 fabriquées). Un numéro ne porte pas de sens : une confusion de numéro donne une autre valeur de la même formation, sans signal (supposé) | celle du lot, plus un contrôle que le lot n'a pas : le nombre écrit en v8 et la valeur du jeton posé doivent concorder. Un chiffre juste attaché à la mauvaise formation (Saint-Charles 47 %) ressort deux fois : jeton d'Aix dans une proposition qui désigne Saint-Charles (règle de même proposition), ou valeur 44 % du jeton de Saint-Charles contre 47 % écrit (supposé, non construit) | celle du vérificateur d'avant le lot : paire lisible pour 43,6 % des chiffres seulement, 1 vraie alerte sur 40. C'est ce que le lot a remplacé |
| Ce que le modèle doit faire en rédigeant | désigner (comme v9) | rien de plus qu'en v8 | rien de plus qu'en v8 |

## 3. Avis

- **(c) est écartée par la mesure, pas par principe** : sur le texte v8, la paire n'est pas lisible pour plus de la
  moitié des chiffres. Le code ne peut pas garantir ce qu'il ne lit pas. Je contredis donc la préférence pour (c), mais
  pas celle pour (b).
- **(b) est la voie que je recommande**, avec une réserve mesurée : elle ajoute un appel après la 1re rédaction. C'est
  là que la prod coupe déjà (recette, bras A : 3 de ses 4 échéances sur 12 tombent après la 1re rédaction, pendant la
  réécriture). Deux conditions avant d'en faire un lot :
  - l'appel qui pose les jetons remplace la réécriture du vérificateur quand elle est due, au lieu de s'y ajouter
    (à concevoir) ;
  - sa durée est mesurée sur des tours réels, `reasoning_effort="low"`, entrée complète. Le petit sondage du 26/10 ne
    portait pas sur une réécriture entière.
- **(a) ne se juge qu'après la piste 1** : si la délibération lue porte sur le choix des libellés, (a) peut suffire, sans
  appel de plus ; si elle porte sur la règle de même proposition ou sur la consigne en général, (a) ne changera rien.
- Ordre proposé :
  1. code du raisonnement dans la trace (hors ligne) ;
  2. rejeu ~1 USD sur go, qui lit la délibération des coupures ;
  3. conception de (b), ou de (a) si la lecture la désigne ;
  4. sonde de durée de l'appel qui pose les jetons, sur go.
