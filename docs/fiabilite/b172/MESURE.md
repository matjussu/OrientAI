# B172 : un fournisseur muet bascule chez Mistral, mesure du 27/10/2026

Ordre 2026-10-27-1515 (Jarvis), décision de Matteo 13649-13651. Code : `src/api/flux_scaleway.py` (transport en flux
sous le SDK de Scaleway), `src/api/cerveau.py` (bascule, levier, journal), `src/api/v2.py` (pose du transport). Tests :
`tests/api/test_flux_scaleway.py`. Amendement de P1 : `CONTRAT-P1-amendement.md`. Chiffres : `mesure_b172.py`, sortie
`mesure_b172.json` ; sonde payante `sonde_flux_scaleway.py`, sortie `sonde_flux_scaleway_2026-10-27.json`.
`src_v2_sha` inchangé.

## 1. La panne du 27/10 : aucun appel ne rend rien avant l'échéance

Traces sans flux des tours de la panne (banc v2q, `panne_scaleway_2026-10-27/`, lues dans
`origin/docs/vitesse-lot2-cloture` a7e8dd94) : 24 tours, 18 appels au cerveau coupés par `ReadTimeout`, dont 14 entre
121,0 et 122,8 s (toute l'échéance) et 4 à 57,5, 78,4, 102,0 et 0,6 s (ce qui restait de l'échéance après des appels
aboutis). Aucun n'a basculé : `doit_basculer` exclut le dépassement de temps (P1). Le cerveau appelle sans flux
(`chat.complete`) : aucun octet n'arrive avant la réponse complète, une panne et un long raisonnement se confondent
jusqu'à l'échéance.

## 2. En flux, les appels aboutis rendent leur premier octet en quelques secondes

| source | fournisseur | appels | premier jeton, médiane | premier jeton, max | durée d'appel, max |
|---|---|---|---|---|---|
| rejeu du 20/10, `scaleway-p1` | Scaleway | 20 | 0,563 s | 1,984 s | 51,1 s |
| rejeu du 20/10, `scaleway-p2` | Scaleway | 17 | 0,513 s | 1,653 s | 49,3 s |
| rejeu du 20/10, Mistral (5 fichiers) | Mistral | 75 | 0,62 à 1,24 s | 12,004 s | 75,4 s |
| sonde du 27/10, appel B (outil) | Scaleway | 1 | | 4,279 s | 4,5 s |
| sonde du 27/10, appel C (réflexion longue) | Scaleway | 1 | | 0,225 s | 95,3 s |

Rejeux du 20/10 : `~/projets/_orientai-ref/diagnostic-latence-2026-10-20/rejeu*/tours_*.jsonl` (hors dépôt, instrument
`mesure_latence.py`, premier morceau portant texte, raisonnement ou appel d'outil). Sonde du 27/10 : premier octet du
corps du flux.

Plus long silence entre deux morceaux, sonde du 27/10, appel C : **0,677 s** sur une réflexion de 95,3 s (11 191 jetons
de raisonnement sur 12 020). Un modèle qui raisonne longtemps envoie des octets en continu ; il n'est pas silencieux.

## 3. Règle retenue

`SILENCE_S = 15 s` : aucun octet pendant 15 s (connexion, en-têtes, premier octet ou entre deux morceaux) lève
`FournisseurMuet`, qui bascule chez Mistral avec le reste du délai. 15 s est au-dessus de tout premier octet mesuré sur
ce modèle chez les deux fournisseurs (12,0 s chez Mistral, 4,3 s chez Scaleway), et plus de vingt fois le plus long
silence mesuré en cours de réflexion. Un flux qui écrit encore à l'échéance reste un dépassement de temps : pas de
bascule (P1 inchangé pour l'emballement).

Effet attendu sur la panne du 27/10 (non rejouée : la panne est passée) : chacun des 14 appels coupés à l'échéance
aurait basculé après 15 s au lieu d'attendre 121 à 123 s, avec environ 105 s encore disponibles pour Mistral. Les
tours de la panne qui ont fini en secours vide auraient été servis par Mistral, s'il répondait (vers 11h45, Mistral
servait toutes les bascules sur les 502 de Scaleway : sonde de Jarvis, AVENANT-reprise section 1).

## 4. La réponse rassemblée depuis le flux

Sonde du 27/10, appels A (sans flux, SDK de la prod d'avant) et B (en flux par `TransportFlux`), même demande avec un
outil :

| champ | A, sans flux | B, en flux |
|---|---|---|
| raison de fin | `tool_calls` | `tool_calls` |
| appel d'outil | `lire_fiche`, `{"id": "psup:12345"}` | identique |
| entrée / sortie / raisonnement | 183 / 49 / 31 | 183 / 48 / 30 (tirage différent) |
| `content` | None | `""` à la sonde, **corrigé** : None quand il n'y a pas de texte |
| `prompt_tokens_details` (cache) | présent (0, 128 créés) | **absent** de l'usage final du flux |

`prompt_tokens_details` est présent dans l'usage en flux de l'appel C (0 en cache, 64 créés) : Scaleway le donne en flux
de façon irrégulière (1 cas sur 2). Effet : le champ `cache` du journal par appel vaut parfois None. Le coût reste le
même, puisque `glm-5.3` n'a pas de tarif cache (`src/eval/battery/config.py`, cache compté au plein tarif).

Forme des morceaux de Scaleway (sonde) : `choices[].delta` porte `content`, `reasoning_content`, `tool_calls` (avec
`index`, puis les arguments par fragments) ; un morceau final sans `choices` porte `usage` ; le flux finit par
`data: [DONE]`. `_rassembler` lit exactement ces champs ; les tests rejouent cette forme.

Coût de la sonde : environ 0,075 USD (12 020 jetons de sortie pour C, au tarif de `glm-5.3`, 6,17 USD par million), au-
dessus du plafond de 0,05 USD fixé par Jarvis et sous celui de l'ordre (0,30). Cause : pas de `max_tokens` sur C.

## 5. Témoins

- **Version fautive** (main 8788143e, copie jetable `git archive`, 27/10) : serveur local muet, client Scaleway d'avant,
  délai de 2 s → `ReadTimeout` après 2,04 s, `doit_basculer` = False.
- **Version corrigée**, vrai serveur local : muet, silence de 0,5 s → `FournisseurMuet` en moins de 1,5 s, bascule ; qui
  écrit un morceau toutes les 0,3 s pendant 2,4 s avec un silence de 1 s → aboutit, rien n'est coupé.
- **Levier** `ORIENTIA_SABOTAGE_CERVEAU=silence_ignoree` : le serveur muet redonne le défaut (attente de l'échéance,
  pas de bascule). Test `test_f2_serveur_muet_bascule_vite`, deux branches.
- Suite complète hors ligne, 27/10 : 5 027 réussis, 51 ignorés, 0 échec.

## 6. Limites

1. La panne réelle n'est pas rejouée : supposé qu'une panne comme celle du 27/10 ne rend aucun octet en flux. Le
   transport le distingue de toute façon d'un modèle qui écrit ; une panne qui écrirait lentement (moins d'un octet
   toutes les 15 s) n'est pas couverte, et une panne qui écrit vite non plus (P1, échéance).
2. Le passage au flux change le chemin réseau de chaque appel à Scaleway en prod. Ce qui est établi : même forme lue
   par le SDK (sonde, 2 appels comparés ; tests). Non mesuré : la latence d'un vrai tour en flux contre sans flux ; les
   témoins après déploiement la relèvent (procédure, section 4).
3. Un fournisseur muet APRÈS des octets (arrêt en cours de flux) bascule aussi : la demande est rejouée entière chez
   Mistral, les octets reçus sont perdus. Non observé.
4. `cache` du journal parfois None (section 4).
