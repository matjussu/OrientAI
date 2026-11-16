# Contrat site-moteur : la réponse ne se perd plus (reprise d'un tour)

Version 1.0, 16/11/2026, Claudette 1, ordre 2026-11-16-1105. v0.2 : réponse introuvable après un redémarrage, section 6.1 (réserve de Jarvis). v1.0 : choix de Matteo 1 A, 2 A, 3 A (15539), go des lots. v1.1 : précisions du lot M (journal, avis qui attend le lecteur présent). v1.2 : précisions des lots S1 et S2 (issue `echec`, déclencheurs, identité du visiteur, plafond des visiteurs, gel non mesuré). v1.3 : témoin `/health`. v1.4 : corrections de la relecture indépendante du 16/11 (`TOUR_ARRETE`, course pendant `reserve`, conversation contrôlée, défaut vrai de `texte_envoye`, texte livré par une reprise, `compte`, gel à la déconnexion). **Choix tranchés par Matteo le 16/11 (15539) : 1 A, 2 A, 3 A.**
Copie à l'octet dans les deux dépôts : moteur `docs/reprise/`, site `docs/reponse-retrouvee/`. Mêmes vecteurs :
`CONTRACT-vecteurs.json`, produits par `gen_vecteurs_reprise.py`, jamais tapés à la main.
Mesure qui motive le contrat : `docs/reponse-retrouvee/PHASE1-MESURE.md` du site (16/11, `3b88763`).

## 1. Principe

Aujourd'hui, le moteur va au bout du tour et le paie, mais la réponse n'existe que dans le flux. Quand le navigateur lâche ce
flux, elle est perdue (phase 1, constats 1 et 2).

Avec ce contrat, **le tour vit dans le moteur, et le flux n'en est qu'une fenêtre.** Les trames d'un tour sont produites et
gardées par le moteur, que quelqu'un les lise ou non. Le site peut rouvrir une fenêtre sur le même tour (« reprise »), et la
reprise rejoue tout depuis la première trame, puis suit le tour s'il n'est pas fini.

Ce qui ne change pas :
- le billet, le verrou par conversation et par compte, le budget, la forme des trames (contrat d'interface v2), le relais ;
- l'état de travail de Claire dans le moteur (profil déduit, derniers messages, chiffres et fiches lus : `src/v2/pipeline.py`, `EtatConversation`), qui contient déjà la réponse et dure 2 h d'inactivité (`src/v2/conversations.py`, `TTL_DEFAUT_S`). Ce n'est pas la conversation de l'élève : celle-ci reste dans « Vos questions » et, avec un compte, sur nos serveurs, sans durée (politique de confidentialité, section 2). La reprise ne crée **aucune donnée nouvelle** : les trames vivent dans le même processus que cet état de travail, jamais sur disque, 2 h au plus après la fin du tour.

## 2. Interrupteurs

| Côté | Variable | Valeurs | Défaut | Effet |
|---|---|---|---|---|
| moteur | `ORIENTIA_REPRISE` | `off`, `on` | `off` | `off` : comportement d'avant pour l'avis (section 5), route de reprise en 404 `REPRISE_COUPEE`. La production des trames est la même dans les deux cas (section 3) |
| site | `CLAIRIERE_REPRISE` | `on`, autre | fermé | figé au build, comme `CLAIRIERE_COMPTES`. Fermé : le client d'avant |

Témoin côté moteur : `/health`, bloc `reprise` (`etat`, `garde_s`, `tours_gardes`), le dernier du JSON ; la variable posée seule ne prouve rien.

Ordre d'allumage : moteur déployé en `off`, site déployé en `on`, puis moteur passé en `on`. Un site allumé devant un moteur en
`off` reçoit des 404 de reprise, et montre « réponse non retrouvée » (section 7.4) au lieu de « Connexion perdue ». À aucun moment
une question ne reste comptée sans que sa réponse ait pu être retrouvée (section 6.1).

## 3. Moteur : production et lecture

- **Producteur.** Un par tour, lancé avec le tour (`lancer`). Il fait ce que fait aujourd'hui `flux` (étapes, échéance de la route, `sources`, `formations`, `token`, `done` ou `error` ou `mur`, journal du tour), mais il range chaque trame dans `tour.trames` au lieu de la céder. Il ne dépend d'aucun lecteur. Il pose `tour.fin` à la fin : `normale`, `aide_seule`, `erreur` ou `mur`. Les keepalive ne sont pas rangés.
- **Lecteur.** Un par flux ouvert (premier envoi ou reprise). Il cède les trames rangées depuis l'index 0, puis attend les suivantes, avec un keepalive toutes les `HEARTBEAT_S` sans trame neuve. Il s'arrête après la trame terminale. Quand il cède la trame `token`, il pose `tour.texte_envoye = True` (même sens qu'aujourd'hui : la trame est partie vers l'élève). Un lecteur qui se ferme ne touche ni au producteur ni au fil.
- **Plusieurs lecteurs** d'un même tour reçoivent les mêmes trames, dans le même ordre (deux onglets, une reprise pendant que le premier flux vit encore).
- **Garde.** Un tour reste lisible `ORIENTIA_REPRISE_GARDE_S` après la fin de son producteur, 7 200 s par défaut, la durée de l'état de travail du moteur (`memoire_ttl_s`). La purge est paresseuse, à chaque ouverture de lecteur. Un redémarrage (mise en prod, panne) oublie tout, comme l'état de travail du moteur : les réponses en attente sont perdues, et le site les rend (section 6.1).
- **Journal.** La ligne de tour est écrite par le producteur, une seule fois, à la fin réelle, que l'élève soit là ou non. `flux_quitte_avant_la_fin_du_tour` disparaît, remplacé par `lecteur_ferme_avant_la_fin` (request_id, `trames_cedees`). `reprise_ouverte` (request_id, `trames_rangees`, `fini`) et `reprise_inconnue` notent les reprises, et `tour_arrete` l'arrêt. `fin_apres_le_flux` ne reste que pour un tour coupé par la limite de la route (`ORIENTIA_TIMEOUT`), dont le fil va au bout après la trame terminale.

## 4. Routes du moteur

### 4.1 `POST /v2/answer/stream` (inchangée pour l'appelant)

Mêmes entrée, sorties et codes. Seule différence : le flux rendu est un lecteur du tour. Refus nouveau : un billet portant
`usage` = `reprise` ou `arret` reçoit 401 `BILLET_INVALIDE`.

### 4.2 `POST /v2/answer/reprise` (nouvelle)

- Bearer et billet comme la route du flux. Corps : `{"conversation_id": "<cid>"}`.
- Billet : le billet v1 du contrat comptes, avec `usage` = `"reprise"`, le `tour_id` du tour à reprendre, le `sujet` et le `cid` de l'élève. Il est vérifié par `billets.verifier`, puis par ces trois règles :
  - `usage` doit valoir `reprise` ;
  - le tour doit être connu et non purgé ;
  - son `sujet` et son `cid` doivent être ceux du billet.
- Aucun verrou, aucune réservation, aucun budget, aucun appel de modèle.
- Ne passe pas par `deja_lance` ni par `marquer` : un même billet de reprise peut servir plusieurs fois pendant ses 300 s.

| Cas | Réponse |
|---|---|
| tour connu, même sujet et même cid | 200 `text/event-stream`, lecteur depuis l'index 0 |
| `ORIENTIA_REPRISE` = `off` | 404 `REPRISE_COUPEE` |
| tour inconnu ou purgé, sujet ou cid différents | 404 `TOUR_INCONNU`, le même dans les trois cas : on ne dit pas qu'un tour existe à qui ne le possède pas |
| tour arrêté par l'élève (4.3), à son propriétaire (même sujet, même cid) | 404 `TOUR_ARRETE` : arrêté n'est pas oublié, le site ne solde rien et attend l'avis `quitte` (relecture du 16/11, constat 2) |
| billet absent, faux, expiré ou d'un autre usage | 401 `BILLET_INVALIDE` |
| limite de débit du sujet | 429, comme les autres routes |

### 4.3 `POST /v2/answer/arret` (nouvelle)

- Le bouton Arrêter de l'élève. Même billet, avec `usage` = `"arret"`. Corps : `{"conversation_id": "<cid>"}`.
- Effet : `tour.arrete = True`. Les lecteurs ouverts se ferment après une trame `error` de code `ARRETE`. La reprise rend 404. Le fil ne s'annule pas (`asyncio.to_thread`) : il va au bout, et son coût entre au budget comme aujourd'hui.
- Réponse : 204, que le tour soit connu ou non (idempotent, ne dit rien de l'existence). 401 `BILLET_INVALIDE` comme ailleurs.

## 5. Avis du moteur (contrat comptes, section 4)

`ORIENTIA_REPRISE` = `off` : exactement le comportement d'avant. `fin` = `quitte` si le dernier lecteur s'est fermé avant la
trame terminale, et l'avis part à la fin du fil.

`ORIENTIA_REPRISE` = `on`, **choix A de Matteo, recommandé** (section 9, question 1) :
- l'avis part à la fin du producteur, avec la `fin` qu'il a posée (`normale`, `aide_seule`, `erreur`, `mur`). Si un lecteur est ouvert à cet instant, l'avis attend qu'il ait fini de céder ses trames (au plus `DELAI_AVIS_QUITTE_S`, 30 s), pour que `texte_envoye` dise vrai pour l'élève resté sur la page. Sans lecteur, il part tout de suite, avec `texte_envoye` = faux ;
- un élève parti avant la fin donne donc `fin` = `normale` : la question compte, comme une question lue, et sa réponse l'attend ;
- **tour arrêté** (4.3) : `fin` = `quitte`, `texte_envoye` = la valeur du moment. La règle 4.3 du contrat comptes s'applique telle quelle : sans texte, la question ne compte pas.

Variante B, si Matteo la choisit :
- l'avis d'un tour fini sans lecteur attend la première trame `token` cédée par une reprise (`fin` = `normale`), ou la purge (`fin` = `quitte`, `texte_envoye` = faux : la question ne compte pas) ;
- le site doit alors porter `CLAIRIERE_SOLDE_PANNE_MINUTES` au-delà de la garde (130 min), faute de quoi il solde en panne avant que l'avis n'arrive ;
- un redémarrage du moteur perd les avis en attente : le site les solde en panne, en faveur de l'élève.

La règle du site (`solde`, compteur.ts) ne change dans aucun des deux cas.

## 6. Site : relais

- `POST /api/v1/ask/reprise`, corps `{conversation_id, tour_cle}`.
  - Le relais retrouve le sujet par l'identité de l'appel (cookie de session, ou visiteur), calcule `tour_id = tourIdDe(sujet, tour_cle)`, signe un billet `usage: "reprise"` et relaie `/v2/answer/reprise` comme il relaie le flux (même passage direct, même signal de coupure, mêmes en-têtes, `x-request-id` = `tour_id`).
  - Aucune réservation et aucun décompte. Codes rendus au navigateur :
    - 404 `TOUR_ARRETE` du moteur : passé tel quel, la règle 6.1 n'est pas appelée ;
    - 404 `TOUR_INCONNU` du moteur : règle 6.1 ; 409 `TOUR_EN_PREPARATION` si le tour n'est encore que réservé, sinon 404 `TOUR_INCONNU` ;
    - 404 `REPRISE_COUPEE` (moteur en `off`, ou billet refusé par le moteur : un 401 est une configuration fausse, jamais relancé) ;
    - chaque 404 porte `compte` (vrai, faux, ou `null` si le site n'en sait rien), lu dans la ligne `tours` : la ligne de l'élève ne dit « Cette question ne compte pas » que si `compte` vaut faux.
  - Sans secrets du billet : 404 `REPRISE_COUPEE` sans appel. Comptes fermés : le sujet vient de l'adresse du jour, comme à l'envoi (limite ci-dessous).
  - **Texte livré par une reprise** : le relais lit le flux qu'il passe ; à la première trame `token`, il marque `texte_envoye` = vrai dans `tours` (« jamais rendue si lue », relecture du 16/11, constat 4).
- `POST /api/v1/ask/arret`, corps `{conversation_id, tour_cle}` : même calcul, billet `usage: "arret"`, relaie `/v2/answer/arret`, rend 204.
### 6.1 Réponse introuvable : la question est rendue

Le moteur rend 404 `TOUR_INCONNU` pour un tour qu'il ne connaît pas : pas encore lancé par le relais, oublié (redémarrage, garde passée), ou demandé sous une autre conversation. Le relais regarde alors la ligne `tours` de (sujet, `tour_cle`), sous le verrou du tour. Deux principes (relecture du 16/11) : une question ne reste jamais comptée sans réponse retrouvable, **et ne devient jamais gratuite par une reprise**.

| Ligne `tours` | Ce que fait le relais |
|---|---|
| absente (comptes fermés, ou tour jamais réservé) | rien, `compte` = `null` |
| conversation différente de celle de la reprise (`conversation_hache` ≠ sha256 du cid) | rien : une reprise envoyée sous une autre conversation reçoit aussi « inconnu », et ne solde jamais rien |
| `reserve` (le relais n'a pas encore lancé le tour au moteur) | rien ; 409 `TOUR_EN_PREPARATION`, la reprise est à refaire |
| `reserve` depuis plus que le délai de panne (`CLAIRIERE_SOLDE_PANNE_MINUTES`, 10 min : le relais est mort avant d'appeler le moteur) | la solde en panne : la question est rendue, et le client ne relance plus sans fin (contre-relecture du 16/11) |
| `lance` (le moteur range le tour AVANT que le relais ne le marque lancé : `demarrer_production` est appelé avant la réponse du flux ; ne plus le connaître, c'est avoir redémarré) | la solde en panne tout de suite, aucun avis ne viendra : la question est rendue |
| `solde`, `commercial` = 1 et `texte_envoye` = faux (réponse finie, jamais cédée à l'élève) | rend la question (`quotas` moins 1, `commercial` à 0), pose `rendue_introuvable_le`. Le plafond des visiteurs suit le coût, pas la question (revue du 05/11) : il reste |
| `solde` avec `texte_envoye` = vrai, ou déjà rendue | rien : la réponse a été lue, ou la question est déjà rendue |

Il faut trois colonnes nouvelles dans `tours` (migration `0015_reprise.sql`, rejouable) : `texte_envoye` (boolean, **défaut vrai, qui le reste** : un tour dont on ne sait rien, soldé avant l'allumage, compte pour lu et n'est jamais rendu ; l'avis écrit la vraie valeur reprise ouverte, le relais la passe à vrai quand une reprise livre le texte), `texte_livre_le` (timestamptz, posé par le relais à cette livraison : un avis relancé qui arrive après la reprise ne peut plus remettre `texte_envoye` à faux ; mesuré sur la sonde du 16/11, cas proxy iPhone, site injoignable 47 s) et `rendue_introuvable_le` (timestamptz). Elles ne sont lues ni écrites que reprise ouverte : la migration se joue en prod avant l'allumage, le code peut partir avant elle.

Limite assumée : une réponse dont le texte a été livré, puis perdu avant d'être rangé sur l'appareil (onglet fermé à cet instant), n'est pas rendue. Le cas joue contre l'élève, et il est étroit.

- Un tiers ne peut rien reprendre : le `tour_id` se calcule avec le secret du sujet, à partir de l'identité de l'appel. Une `tour_cle` volée ne sert à rien sous une autre identité. L'identité d'un visiteur est son cookie (`identite.ts`), pas son adresse : changer de réseau ne change pas son sujet. **Limite assumée** : comptes fermés (relais de L1 seul), le sujet vient de l'adresse du jour ; un téléphone qui passe du Wi-Fi à la 4G a alors un autre sujet, et sa reprise rend `TOUR_INCONNU`. Un visiteur sans cookie n'a aucun tour à reprendre : 404 sans appel au moteur.

## 7. Site : client

1. **La question en attente porte sa clé.** Le message de l'élève est rangé avec `tour_cle`. Une conversation dont le dernier message est une question avec `tour_cle`, sans réponse et sans marque d'issue, est **en attente**. Issues : `arretee` (Arrêter, `TOUR_ARRETE`), `introuvable` (404 de la reprise, question non comptée), `perdue` (404 de la reprise, décompte inconnu ou compté), `echec` (le moteur a répondu par une panne : la ligne de 4.3 revient au rechargement, sans reprise inutile).
2. **Le tour vit au-dessus des pages.** L'exécution du tour passe de la page de conversation (`useTour`) à un fournisseur posé dans la coquille, indexé par conversation. Changer de page dans Clairière ne coupe plus rien (constat 3). La page de conversation n'est qu'une vue de ce tour. L'arrivée animée de la réponse ne joue que si la page est affichée à cet instant. Sinon, la réponse est là, sans animation, au retour.
3. **Reprise automatique.** Pour une conversation en attente sans flux vivant dans l'onglet, le client ouvre `/api/v1/ask/reprise`, et traite les trames par le même code que le premier envoi. Déclencheurs :
   - l'arrivée sur le site, et l'ouverture de la page de la conversation ;
   - le retour de l'onglet au premier plan (`visibilitychange`, `pageshow`, `focus`) et le dégel d'une page (`resume`) ;
   - le retour du réseau (`online`) ;
   - une coupure du flux qui n'est pas un Arrêter (essais à 1 s, 3 s, 10 s, puis toutes les 30 s tant que l'onglet est visible et en ligne).

   Ce qui couvre les trois issues possibles de Safari sur iPhone :
   - page gelée seulement : le flux reprend seul s'il a survécu, sinon la coupure déclenche la reprise (le gel n'a pas été mesuré : le gel CDP sans écran ne gèle rien, correction de PHASE1-MESURE.md) ;
   - connexion fermée : reprise au retour au premier plan (mesuré sur le proxy : coupure TCP réelle, `visibilitychange` synthétique) ;
   - onglet rechargé : reprise à l'ouverture (mesuré : rechargement, fermeture puis réouverture).
4. **Issues.**
   - 404 `TOUR_INCONNU` ou `REPRISE_COUPEE` avec `compte` = faux : la question est marquée `introuvable`, ligne « Cette réponse n'a pas pu être retrouvée. Cette question ne compte pas. », bouton « Reposer la question » (un tour neuf, une nouvelle `tour_cle`). Jamais « Connexion perdue » dans ce cas.
   - Même code avec `compte` vrai ou `null` : marquée `perdue`, ligne « Cette réponse n'a pas pu être retrouvée. », même bouton. La ligne ne promet rien qu'elle ne sait (relecture du 16/11, constat 5).
   - 404 `TOUR_ARRETE` : marquée `arretee`, ligne 4.4.
   - 409 `TOUR_EN_PREPARATION` : comme une coupure, la reprise est refaite.
   - Coupure du réseau : « Connexion perdue. La réponse s'affichera au retour du réseau. », sans bouton, effacée dès que la reprise reçoit une trame.
5. **Deux onglets.** Un seul onglet lit un tour à la fois : verrou du navigateur `navigator.locks` nommé `clairiere-tour:<tour_cle>`. L'autre onglet montre l'attente, et la réponse arrive par la synchronisation du stockage qui existe déjà. Si l'onglet qui lisait se ferme, le verrou se libère et l'autre reprend. La réponse se range une fois par `tour_id` (une deuxième écriture du même tour est ignorée).
6. **Arrêter** appelle `/api/v1/ask/arret`, puis coupe le flux. La question est marquée `arretee`, ligne 4.4 comme aujourd'hui, jamais de reprise.
6 bis. **Fin de session** (`quitterAppareil`, `viderCetAppareil`) : le signal `clairiere:quitter-appareil` part AVANT l'effacement ; les tours en vol se coupent et le stockage se fige jusqu'au chargement qui suit. Sans lui, une réponse arrivée entre l'effacement et la navigation réécrivait l'appareil vidé (relecture du 16/11, constat 6).
6 ter. **Conversation supprimée pendant son tour** : l'état de son tour part avec elle, et aucun point « Nouvelle réponse » n'est posé.
7. **Signe pendant la navigation** (section 9, question 3) : dans « Vos questions », la conversation en attente porte le symbole de Claire qui respire et le libellé accessible « Claire répond ». Une réponse arrivée pendant que l'élève était ailleurs porte un point et « Nouvelle réponse », jusqu'à l'ouverture. Au téléphone, le bouton du menu porte le même point. Mouvement réduit : symbole fixe.

## 8. Vecteurs

`CONTRACT-vecteurs.json`, sections :
- `billets` : billets de reprise et d'arrêt signés, et leurs refus ;
- `reprise` : réponses de la route selon l'état du tour ;
- `lecture` : suites de trames rejouées ;
- `avis` : `fin` et `texte_envoye` selon le départ, l'arrêt et l'interrupteur, avec le solde du site attendu ;
- `introuvables` : ce que fait le relais d'un 404 `TOUR_INCONNU` selon la ligne `tours` et la conversation de la reprise (section 6.1), I1 à I10.

Le moteur les rejoue dans `tests/api/test_reprise.py`, le site dans `src/lib/reprise/__tests__/vecteurs.test.ts`. Le billet de reprise du site est
vérifié par le vérificateur du moteur : c'est le croisement des deux côtés.

## 9. Ce que Matteo tranche

1. **Quand la question compte** :
   - A, recommandé : quand Claire a fini de répondre, même si l'élève était ailleurs ;
   - B : seulement quand l'élève revient lire la réponse.
2. **Combien de temps une réponse pas encore vue attend** : 2 h après la fin du tour, recommandé (la durée de l'état de travail du moteur, pas celle des conversations, qui restent gardées), ou moins. Plus long demanderait de garder les réponses sur disque : hors de ce contrat.
3. **Le signe pendant la navigation** :
   - recommandé : symbole et point dans « Vos questions », et un point sur le menu du téléphone ;
   - en plus, possible : une ligne discrète en bas de l'écran à l'arrivée, « Claire a répondu. Voir ».

Conséquence de A, à valider avec : les conditions d'utilisation, section 4, deviennent « Une question compte quand Claire a fini
de vous répondre, même si vous avez quitté la page : sa réponse vous attend 2 heures. Une question arrêtée avant la réponse ne
compte pas. »

## 10. Hors contrat

- Garder une réponse au-delà de la mémoire du moteur (2 h), par exemple dans le stockage chiffré du compte.
- Prévenir l'élève hors du site (notification, e-mail).
- La reprise d'un titre ou d'un résumé de mémoire : le titre suit la règle d'avant, avec un repli sur la question.
