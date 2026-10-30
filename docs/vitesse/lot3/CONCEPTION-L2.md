# Lot L2 du chantier vitesse : réécriture des seuls chiffres sans réflexion (conception)

Ordre 2026-10-30-0840, 30/10/2026, Claudette 2. Écrite avant le code ; go de conception de Jarvis du 30/10. **Aucun banc
sans go de Matteo** : la section 7 chiffre le budget, elle ne l'engage pas. Mesures de référence :
`docs/vitesse/lot3/PHASE0-et-PLAN.md` et `docs/vitesse/lot3/mesures/` (branche `feat/verificateur-chiffres`, commits
3b228fc6 à 6ffe698c).

## 1. Le mécanisme

Quand la réécriture est due **aux seuls chiffres** (relevés « non adossés » ou « mal nommés », et rien d'autre : ni
absence, ni citation, ni suite, ni F06, ni métier, ni lecture d'office), l'appel de réécriture part :
- avec `reasoning_effort: "none"` chez Scaleway ;
- sans outils.

Toute autre réécriture, et tous les autres appels du tour, ne changent pas. Le prompt ne change pas (v8). Le vérificateur
et le nettoyage restent derrière la réécriture, comme aujourd'hui.

C'est la seule étape que le code sait « simple » d'avance (décision de Matteo : GLM sans réflexion sur les étapes
simples ; le premier appel du tour reste exclu, v2q et B173).

## 2. Pourquoi, en chiffres

- 46 tours sur 165 ont une réécriture, 37 pour les seuls chiffres (phase0.txt §3). Avec les tours coupés pendant une
  telle réécriture : 47 tours.
- Dans une réécriture, la forme des chiffres prend 35 % du raisonnement (capture du 29/10) ; une réécriture dure 24 s en
  médiane, son texte seul fait 592 jetons en médiane contre 3 266 jetons de sortie.
- Projection (projection.txt) : durée médiane d'un tour −11 s à 119 et à 150 jetons/s ; échéances 55 → 46 à 119 jetons/s,
  37 → 28 à 150 ; coût −2,6 % (raisonnement retiré de 36 réécritures).
- « Sans outils » : sur les 47 tours, la réécriture pour chiffres n'a appelé un outil que 6 fois (3 `lire_fiche`).

## 3. Risques et ce qui les garde

| Risque | Mesure ou garde |
|---|---|
| Des chiffres faux reviennent dans la réécriture, faute de réflexion | le vérificateur relit la réécriture et le nettoyage retire ce qui n'est pas adossé (inchangé). Référence : après réécriture, des relevés restent dans 4 tours sur 47, et 23 phrases sont retirées dans 15 tours. Critère de l'éclaireur, section 6 |
| Le raisonnement servi en clair (« </think> », B173) | garde de rendu B174, en prod depuis le 27/10 ; compté à part à l'éclaireur (0 attendu) |
| Une réécriture plus pauvre (contenu perdu) | juge D1a et D1b au banc ; lecture de 3 réponses choisies avant l'éclaireur |
| `none` non envoyé (le SDK jette `low` et `medium` sans erreur, B296) | test qui capture le corps de la requête et y exige `"reasoning_effort": "none"` |
| Bascule chez Mistral d'un appel `none` : Mistral refuse `none` (400, B148), la bascule échouerait (B153) | la bascule retire `reasoning_effort` du rejeu chez Mistral, avec un test qui rougit sans la correction. Ce n'est pas une nouvelle bascule : celle de la prod, par appel, depuis le 20/10 |

## 4. Le code (version v2u, nom fixé par Jarvis)

- `src/v2/pipeline.py` : `_appel` et `_boucle` reçoivent un effort et un drapeau « sans outils » pour cet appel seulement ;
  dans `_cerveau`, `chiffres_seuls = (non_adosses or mal_nommes) and not absences and not procedure` ; la trace porte
  `reecriture_effort: "none"`. B305 (garde de temps à 30 s) est déjà sur la branche (a3f467a9).
- `src/api/cerveau.py` : B153, `reasoning_effort` retiré du rejeu chez Mistral.
- `src/api/v2.py` : version v2u déclarée (`ATTENDU`, `docs/prod/empreintes_attendues.json`) ; v2u se rebase sur `main` après
  la fusion de v2t (Dauphine, Claudette 1), comme l'a fixé Jarvis.
- `src/eval/multiversion/versions/v2u.py`, et pour les bancs une variante à échéance longue des deux bras (attribut
  `ECHEANCE` des versions de banc, 600 s) : l'échéance de 120 s est appliquée ensuite en temps normalisé
  (`src/eval/multiversion/temps_normalise.py`, f8071a70), règle adoptée par Jarvis le 30/10.
- Annonce à Jarvis avant chaque fichier de `src/v2` et de `src/api` édité (Claudette 1 édite `outils.py`, `perimetre.py`,
  `prompt.py`).

Tests, chacun avec son levier de falsification (`ORIENTIA_SABOTAGE_V2`, jamais posé en prod) :
- réécriture pour chiffres seuls : `none` envoyé et aucun outil ; levier `reecriture_avec_reflexion` (le test rougit) ;
- réécriture aux causes mêlées (chiffres et absence, chiffres et citation) : effort par défaut et outils permis ;
- corps de requête capturé : `"reasoning_effort": "none"` présent (témoin B296) ;
- bascule chez Mistral d'un appel `none` : `reasoning_effort` absent du rejeu ; levier `bascule_garde_effort` ;
- empreintes de la v2u, et la v2s qui refuse de démarrer sur ce code.

## 5. Ce qu'on n'attend pas de L2

Il ne touche ni aux 23 tours coupés avant toute rédaction, ni au choix d'outil, ni au coût de l'entrée : ce sont L3 et
L4. Il ne corrige pas les chiffres faux que la réécriture corrige aujourd'hui « en réfléchissant » : s'il en laisse
passer plus, le nettoyage les retire, et c'est mesuré (section 6).

## 6. Éclaireur, puis banc

Les deux bras joués en alternance le même jour, chez Scaleway, à échéance longue : A = v2s (la prod), B = v2u
(B305 + L2), base P2.

**Éclaireur** : 12 conversations du banc vertical où une réécriture pour chiffres seuls a eu lieu (liste tirée par
script des traces de la phase 0, graine écrite dans la règle de l'éclaireur), environ 16 tours par bras. Il passe si :
- C1 : temps normalisé médian des réécritures pour chiffres de B au plus la moitié de celui de A ;
- C2 : tours où des relevés restent après la réécriture : B au plus A + 1 ;
- C3 : phrases retirées par le nettoyage : B au plus A + 2 ;
- C4 : 0 « </think> » servi, 0 échec de requête dû à `none` ;
- C5 : lecture par Jarvis de 3 réponses choisies avant l'éclaireur, sans perte de fond.
Contrôle d'artefacts après le 1er tour (règle de Matteo 13779) : l'effort envoyé est relevé dans la trace.

**Banc** (si l'éclaireur passe) : banc vertical, 79 tours par bras, juge Sonnet 5.5 medium en `claude -p` (abonnement).
- D1a : erreurs de fait de B au plus celles de A (lecture prudente).
- D1b : note « références » de B au moins celle de A moins 0,14 (marge habituelle).
- Temps normalisé : médiane de B au moins 5 s sous celle de A (projeté −11 s), p90 de B au plus celui de A.
- Échéances simulées à 120 s : B au plus A.
- Coût médian par tour au prix de Scaleway : B au plus A.

## 7. Budget (chiffre ferme demandé par Jarvis)

Coût d'un tour à échéance longue, estimé sur les 165 tours : 0,133 USD pour un tour complet, environ 0,25 USD pour un
tour qui aurait été coupé et va au bout (prudent), 26 % de tours coupés, soit **0,165 USD par tour en moyenne**. Les
tours de l'éclaireur sont choisis parmi ceux qui réécrivent, donc plus chers : 0,20 USD.

| Étape | Tours | Estimation | Plafond |
|---|---|---|---|
| Éclaireur | 2 × 16 | 6,4 USD | 8 USD |
| Banc vertical | 2 × 79 | 26,1 USD | 30 USD |
| **Total L2** | | **32,5 USD** | **38 USD** |

Le juge tourne sur abonnement (0 USD). Arrêt automatique au plafond, et après le 1er tour si un artefact manque.
