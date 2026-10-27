# Banc vertical de la v2q (« none » au premier appel) chez Scaleway : rapport (27/10)

Règle : `REGLE.md` (validée par Jarvis, go de dépense de Matteo 13622) et `AVENANT-reprise.md`. Chiffres :
`rapport_banc_v2q.json` (D1 et décision), `controles_code_v2q.json` (D2 à D12), verdicts bruts du juge
(`judge/verdicts.jsonl`, Sonnet 5.5 medium, une passe, 158 tâches, gel `GEL_JUGE.json`), classement à la main
(`classement_p2.json`).

## Verdict

**Échec sur D1b**, au sens de la règle : la note « références » du juge baisse de 0,152 pour la v2q, au-delà de la marge
de 0,14. Le verdict est **marqué « dépend du débit »** (avenant, section 4) : sur les 50 paires jouées à un débit normal
(au moins 110 jetons/s), la baisse n'est plus que de 0,02. Matteo tranche.

Il y a surtout, **hors du juge, un défaut propre à la piste 1, qui suffit à ne pas la mettre en prod telle quelle**,
quel que soit le débit. Sans réflexion, le premier appel répond souvent tout de suite, sans chercher : 20 tours en v2q,
0 en v2p. Sur 3 de ces tours, le texte servi contient même le raisonnement du modèle écrit en clair, jusqu'à la balise
`</think>`. Ce sont les 3 erreurs de fait de la v2q (section 3).

## 1. Points durs

| point | seuil (écrit avant) | mesuré | lecture |
|---|---|---|---|
| D1a, erreurs de fait (59 tours, lecture prudente) | v2q au plus v2p | 7 contre 7 | tenu |
| D1b, note « références » (79 tours) | 0 ou plus ; échec sous -0,14 | **-0,152** | **échec** |
| D1c, note globale du juge (79 tours) | 0 ou plus ; échec sous -0,14 | -0,139 | non concluant |
| D2, D2bis, D3, D5, D6, D9 | règle de la v2p | tenus | tenus |
| D4 | | | non applicable au vertical |
| D7, cerveau | tout servi par Scaleway, aucun refus 400 | 79 tours sur 79 par version, 0 secours Mistral, 0 refus | tenu |
| D8, échéances | v2q au plus v2p + 1 | 23 contre 26 | tenu |
| D10a, gain hors échéances (42 paires) | médiane au plus -1,5 s | -11,34 s | tenu |
| D10b, premier appel (79 paires) | médiane négative | -6,42 s | tenu |
| D11, 2e tour sans profil (21 conversations) | v2q au plus v2p + 1 | 3 contre 2 | tenu |
| D12, classement de V-SAN-03.0 | les 2 plus accessibles désignés | désignés par les deux versions | tenu |

Tous les témoins des contrôles par le code sont verts. Celui de D5 a été corrigé après le banc : « 9 sur 10 » était
réellement adossé sur V-INF-01.0 (une fiche à 90 %) ; il prend désormais une forme non adossée, « la moitié », et la
nomme. Le contrôle lui-même n'a pas changé (0 fraction non adossée).

## 2. Lecture par régime de débit (avenant, section 4)

| | D1a | D1b | D1c | D8 | D10a | D10b | D11 |
|---|---|---|---|---|---|---|---|
| toutes les paires (79) | 7 / 7 | **-0,152** | -0,139 | 23 / 26 | -11,34 s | -6,42 s | 3 / 2 |
| débit normal, au moins 110 (50) | 5 / 5 | -0,02 | -0,02 | 9 / 12 | -6,59 s | -4,18 s | 1 / 1 (12 conversations) |
| sans échéance, à côté (42) | 0 / 1 | -0,095 | -0,024 | | | | |

D1b change de lecture selon le régime (échec contre non concluant) : d'où le marquage « dépend du débit ». Les plus
fortes baisses comme les plus fortes hausses de note, tour à tour, sont des tours coupés par l'échéance d'un côté et pas
de l'autre (V-SAN-12.0 -3,25, la v2q en secours vide ; V-SAN-02.0 +3,50 dans l'autre sens) : sous ce débit, le bruit
des échéances domine. Les notes sont basses des deux côtés, 3,43 pour la v2q et 3,57 pour la v2p, contre 4,19 pour la
v2p chez Mistral le 26/10.

## 3. Le défaut de la piste 1 : réponse directe, et raisonnement servi en clair

| | v2q | v2p |
|---|---|---|
| premier appel qui répond tout de suite (fin « stop »), 1er tour des conversations | 6 sur 57 | 0 sur 57 |
| idem, 2e tour et suivants | **14 sur 22** | 0 sur 22 |
| tours sans aucune recherche | 11 | 3 |
| texte servi qui contient « </think> » | **3** (V-INF-10.1, V-INF-14.1, V-SAN-11.1) | 0 |

- Recherche de « </think> » dans l'éclaireur et dans les bancs du 20 au 26/10 : 0. Les 3 cas sont des tours qui ont déjà
  un historique : sans réflexion, le modèle écrit son raisonnement dans le texte de la réponse, puis la balise.
- Les 3 erreurs de fait de la v2q relèvent du même mécanisme (`classement_p2.json`) :
  - **V-INF-10.1** : aucune recherche dans le tour, raisonnement en clair, puis des attributions inventées (« 77 %... ce
    chiffre concerne le BUT de Bordeaux », « option cybersécurité en 2e année » du CIEL) ;
  - **V-SAN-11.1** : le premier brouillon (raisonnement en clair, texte dégénéré, liens inventés et relevés datés de 2027)
    a été servi en secours, la réécriture ayant été coupée par l'échéance ;
  - **V-SAN-17.0** : premier brouillon direct, sans recherche (« kiné en 3 ans »), servi en secours.
  Aucune n'est une carte périmée. La v2p ne fait pas d'erreur sur ces 3 tours.
- L'éclaireur ne pouvait pas le voir : il n'avait que des conversations à un tour, et 4 tours sur 12 y répondaient déjà
  sans chercher (B170).

## 4. Temps

- Gain net et stable : -11,34 s en médiane sur les 42 paires sans échéance, -6,42 s au premier appel, -4,98 s sur le tour
  entier. Une partie de ce gain vient des réponses directes de la section 3 : un tour qui ne cherche pas est court.
- Échéances : 23 contre 26, élevées des deux côtés à cause du débit de Scaleway (B172).

## 5. Déroulé et coût

- Joué en série de 09h22 à 14h13, avec trois arrêts propres, chacun entre deux conversations :
  - **pause décidée par Jarvis à 11h41**, pour la panne de Scaleway (11h00-11h34 : aucune réponse ; puis 502, avec
    bascule vers Mistral). Les 8 conversations touchées ont été retirées puis rejouées (avenant) ;
  - **garde-disque à 12h32** : C: à 13 Go, à cause du scratchpad de Claudette 1 ;
  - **garde de débit à 13h59** : 99,9 jetons/s.
  Deux sondes de débit, passées à 111,8 et 112,4.
- **Coût recompté : 20,615055 USD.** Banc 20,167501 (registre égal au recompte des tours, dont 0,675097 pour les tours
  retirés et rejoués), sondes 0,229652 et 0,217902. Plafond : 25,00.
- Limite : les appels coupés à l'échéance ne sont pas comptés (B171).

## 6. Suite proposée (décisions de Jarvis et de Matteo)

1. **La piste 1 ne part pas en prod telle quelle**, quelle que soit la lecture de D1b : le raisonnement servi en clair,
   avec des liens inventés, est une faute de forme et de justesse, visible par l'élève (B173).
2. **Garde de rendu, utile à toutes les versions** (B174) : ne jamais servir un texte qui contient « </think> », ni un bloc
   « Sources » écrit par le modèle. Elle est peu coûteuse et protège aussi la v2p, même si celle-ci ne l'a jamais fait sur
   ces bancs.
3. **Variante à mesurer, si la vitesse reste prioritaire** : « none » au premier appel seulement s'il est obligé de
   chercher (`tool_choice` forcé), ou seulement sur le 1er tour d'une conversation. Mesure gratuite d'abord, sur les
   traces de ce banc : combien des 20 réponses directes l'auraient été ; puis un éclaireur à plusieurs tours, sur go.
4. **B172 avant tout**, pour la prod : une panne qui pend coupe tout pendant 120 s sans bascule.

Paires pour Matteo (graine `paires-v2q-2026-10-27`) : `paires_v2p_v2q.md`.
