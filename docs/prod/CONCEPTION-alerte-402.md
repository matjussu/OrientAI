# Alerte sur les refus de paiement de Mistral (402) : conception

Ordre 2026-10-30-0840, point (b), 30/10/2026, Claudette 2. Piste validée par Jarvis le 30/10 (sonde d'un mot et refus
réels). Conception écrite avant le code ; prod sur go de Matteo.

## 1. Le problème

- Le 29/10 vers 16h08, Mistral a refusé tous les appels du workspace : `Status 402`, `"Workspace monthly spending limit
  reached"`, type `billing_workspace_monthly_spending_limit_reached` (traces : `results/multiversion/2026-10-29_recette_v2s/
  v2s__vertical_402_archive.jsonl`, 7 tours en erreur sur 8).
- Le cerveau est chez Scaleway, mais **trois appels restent chez Mistral** (`src/api/cerveau.py`, en-tête) : le filtre
  (mistral-small), l'embedding de `chercher_connaissance` (mistral-embed) et le secours du cerveau.
- Ce qu'un 402 y fait, lu dans le code :
  - filtre : exception, le tour échoue (visible pour l'élève, invisible pour les moniteurs) ;
  - embedding : `chercher_connaissance` se replie sur le lexical (`src/v2/outils.py`, `repli_lexical`), **le tour réussit
    avec une recherche dégradée, sans aucune trace hors du journal du tour** ;
  - secours du cerveau : la bascule échoue, le tour tombe en panne.
- `/health` ne le voit pas. Son bloc `mistral_cle` (`src/api/controle_cle.py`) appelle `GET /v1/models`, qui ne génère
  rien. Qu'il réponde 200 sous un plafond de dépense atteint est le constat de Jarvis du 29/10, **non remesuré ici** (on
  ne peut pas provoquer un 402 sans atteindre le plafond). La conception ne dépend pas de ce point.
- La chaîne d'alerte existe et marche : `mistral_cle.ok` à `false` fait rougir le canary (`scripts/prod/canary_health.py`,
  « clé Mistral refusée ») et fait tomber le moniteur UptimeRobot, qui cherche `"mistral_cle":{"actif":true,"ok":true,`
  dans `/health`. Relu en prod le 30/10 vers 08h50 : `{"actif": true, "ok": true, "statut": 200, ...}`.

## 2. Ce qui change

Deux sources nouvelles font passer `mistral_cle.ok` à `false`, sans toucher à l'ordre des clés que les moniteurs lisent.

**(a) Refus réels, sans coût.** L'enveloppe qui compte chaque appel (`ClientCompte`, `src/eval/multiversion/comptage.py`)
voit tous les appels à Mistral de la prod : filtre, embedding, secours du cerveau. Elle note dans un registre du processus :
- un **refus** (statut 401, 402 ou 403, lu sur l'exception) : fournisseur, statut, modèle, heure ;
- un **succès** : heure.

Le registre dit « refus en cours » si le dernier refus est plus récent que le dernier succès et date de moins de
`ORIENTIA_REFUS_FENETRE_S` secondes (3 600 par défaut). Un succès après le refus l'éteint : quand le plafond est relevé,
le premier tour réussi remet le bloc au vert, sans geste. Le client de Scaleway (`ClientCerveau.scaleway`) porte le
fournisseur `scaleway` : ses refus ne comptent pas pour la clé Mistral.

**(b) Sonde payante d'un mot, sur variable.** `ORIENTIA_CONTROLE_CLE_SONDE=1` ajoute au contrôle périodique (au plus un
toutes les 600 s, cache existant) un embedding du mot « ok » chez Mistral. Il voit le plafond même quand aucun élève ne
passe. Coût : quelques jetons par appel à 0,1 USD le million (`mistral-embed-2312`), soit environ 144 appels par jour au
plus et de l'ordre de 1e-4 USD par jour (estimation, à relire sur la console après une journée). Désactivée par défaut :
l'activer est un geste de prod.

**Rendu dans `/health`** :

```
"mistral_cle": {"actif": true, "ok": false, "statut": 402, "il_y_a_s": 12.0,
                "refus_reel": {"statut": 402, "modele": "mistral-embed-2312", "il_y_a_s": 30.5, "nombre": 3},
                "sonde": {"statut": 402}}
```

- `actif` puis `ok` restent les deux premières clés (moniteur UptimeRobot) ; `refus_reel` et `sonde` viennent après, et
  valent `null` quand il n'y a rien à dire.
- `ok` vaut `false` si `/v1/models` rend 401 ou 403 (comme avant), si la sonde rend 401, 402 ou 403, ou si un refus réel
  est en cours. `statut` porte alors le statut du refus.
- Un journal d'erreur `ALERTE_REFUS_FOURNISSEUR fournisseur=...` (Mistral comme Scaleway) est écrit au premier refus
  d'une série (pas à chaque appel), pour la lecture des journaux Railway.

## 3. Ce qui ne change pas

- Aucun comportement d'un tour : le refus est noté, puis l'exception continue son chemin comme aujourd'hui.
- Les tests de l'ordre des clés de `/health` (`tests/api/test_lot3_retrait_v1.py`) et le canary (lecture inchangée).
- Avec `ORIENTIA_CONTROLE_CLE` absent, le bloc reste `{"actif": false}` : les refus réels ne se voient que si le
  contrôle est actif, ce qui est le cas en prod.

## 4. Tests et falsification (règle 9)

- Registre : refus puis succès (éteint), refus hors fenêtre (éteint), refus de Scaleway (ignoré), statut 429 ou 500
  (ignorés : ce ne sont pas des refus de la clé), succès puis refus (en cours).
- Enveloppe : une exception 402 levée par le SDK simulé est notée ET remontée telle quelle (le tour ne change pas).
- Contrôle : refus réel en cours, `ok` faux et `statut` 402 ; sonde 402, `ok` faux ; sonde inactive, aucun appel
  d'embedding.
- `/health` : la sous-chaîne du moniteur disparaît quand un refus est en cours.
- Levier `ORIENTIA_SABOTAGE_PROD=refus_ignores` : le contrôle ignore le registre et la sonde. Le test « refus réel en
  cours » doit alors rougir ; c'est le témoin que la garantie sait échouer.

## 5. Mise en prod (sur go de Matteo)

1. Fusion de la PR (code seul, `src_v2_sha` inchangé : `src/v2` n'est pas touché ; à vérifier sur la PR).
2. `/health` relu : `refus_reel` et `sonde` à `null`, `ok` vrai.
3. Plus tard, sur go séparé : `ORIENTIA_CONTROLE_CLE_SONDE=1` sur Railway, puis lecture de la consommation Mistral après
   24 h pour confirmer l'ordre de grandeur du coût.

Retour arrière : revert du merge ; pour la sonde seule, retirer la variable.
