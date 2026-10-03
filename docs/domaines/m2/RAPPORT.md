# Domaines, marche M2 : affichage (ordre 2026-10-03-1255)

Plan : `PLAN-M2.md`. Décisions de Matteo : 11295, 11298, 11302 et 11307, relayées par Jarvis. Contrats : débouchés
v1.4 (section 16), panneau section 17, interface v1.3. Branches :
- OrientIA `feat/domaines-m2`, tête 37252ab6 et ce rapport ;
- OrientAI_Platform `feat/domaines-m2`, tête 0e3c2d4.

## 1. Ce qui change pour l'élève

- La frise « Mes possibilités » range chaque formation par son domaine principal, sous les 12 libellés relus par
  Matteo. Une double licence est dans ses deux couloirs, et n'est comptée qu'une fois dans « Tous ».
- Le panneau de fiche porte le badge du domaine à sa couleur, « Double licence : A et B » et « Avec aussi : » pour les
  secondaires.
- Les poursuites (licence vers master) ne relient que des formations qui partagent un domaine principal.
- Une formation sans rangement relu garde l'affichage d'aujourd'hui (les 3 couloirs d'avant). Au 03/10, les 3 945
  fiches de la base ont un rangement relu.
- Le cerveau ne change pas : `src/v2/` est intact, `src_v2_sha` vaut 54c2ee199c5c, aucun tour réel n'a été joué.

## 2. Données (base 2a80b99a9137, empreinte b322d40e7599)

- Validation par règle (contrat 16.5) : chaque ligne de référence porte son relecteur (Matteo et son message). La
  construction le recopie sur ses liens, gardée par T-REGLE-RELUE et son sabotage.
- Rangements : 3 998 `valide`, 1 404 `exact_code`, 0 `propose`.
- Liste des règles avec leurs décisions : `regles_a_valider.csv` (138 lignes, 92 règles de rangement), avis par règle
  dans `avis_regles.csv`. Doubles licences en détail : `doubles_licences_detail.csv` (58 fiches).
- Rattachements d'affichage non relus : 28, dont aucun ne porte de principal. Un seul porte des secondaires
  (discipline SISE 33, « Pluridisciplinaire sciences ») ; ces secondaires ne s'affichent donc pas. Liste : NSF groupes
  110, 115, 116, 117, 118, 122, 125, 128, 330, 332, 333, 335, 411 ; NSF sous-domaines 12, 13, 22, 23, 24, 25, 32 ;
  SISE disciplines 11, 13, 20, 31, 33 ; SISE secteurs 12, 13, 16.

## 3. Preuves

| Mesure | Résultat |
|---|---|
| Sorties des outils, ancien (main b51087c6, base de prod 76d1a9dd51df) contre nouveau (37252ab6, base 2a80b99a9137), bloc `domaines` retiré du nouveau | 27 711 sorties, 0 écart ; bloc dans 79 lots de `/v2/fiches`, 3 945 trames, 3 944 trames de paires ; 0 sortie du cerveau ne le porte (`mesures/preuve_back.json`) |
| Témoin positif (établissement de psup:35342 modifié) | 11 écarts, exit 1 (`mesures/temoin_back.json`) |
| Image du Dockerfile, sans réseau | `/health` v2 ok, base 2a80b99a9137, empreinte b322d40e7599 (manifeste monté), cerveau 54c2ee199c5c ; ancienne base refusée ; 27 711 sorties identiques au dump local (`mesures/image_back.json`) |
| T-REJEU (git archive 37252ab6, pipeline complet) | empreinte b322d40e7599, égale à la base livrée |
| Audit indépendant | 25/25 |
| Tests back | 3 984 réussis, 44 ignorés, 0 échec, dont : P5 (un rattachement, un libellé ou un principal non relu fait disparaître le bloc, avec témoin positif) ; V17 rejoué octet pour octet par la route, avec témoin V16 |
| Front, gate statique (`verify-web.sh`) | typecheck, lint, 351 tests, build : vert |
| Front, V17 contre le client de prod du panneau | lu jusqu'à `done` ; levier `.strict()` qui rougit |
| Front, harness (`verify/domaines.verif.mjs`), avant (build de main) et après | couloirs, double licence dans ses deux couloirs, « Tous » compté une fois, panneaux, fiche sans bloc ; axe Chromium 0 violation ; 0 erreur console ; témoin axe |
| Front, régression visuelle | 2 baselines neuves (`domaines-frise-desktop`, `-mobile`), rouges contre main. Les 6 baselines plus anciennes (crise, forme) rougissent aussi sur main : périmées depuis le lot du panneau (icônes « Enregistrer », décalage), hors de cette marche, non régénérées |

## 4. Oracle vision (captures `OrientAI_Platform/verify/captures/domaines/{avant,apres}/`)

```json
{
  "captures": ["apres/desktop-frise-cas.png", "apres/mobile-frise-cas.png", "apres/desktop-panneau-eco.png",
               "apres/desktop-panneau-double.png", "apres/desktop-panneau-las.png",
               "apres/desktop-panneau-sans-bloc.png"],
  "reference": "avant/ (front de main, mêmes données) et décisions de Matteo 11302",
  "score": 0.9,
  "verdict": "pass",
  "differences": [
    {"zone": "couloirs Maths et « Maths et sciences »", "attendu": "deux couloirs distincts",
     "constate": "même vert (Maths reprend la teinte de l'ancien couloir) ; le second n'existe que pour une fiche sans bloc", "gravite": "mineur"},
    {"zone": "badge de double licence", "attendu": "ordre de l'intitulé (Mathématiques / Informatique)",
     "constate": "ordre des libellés : « Informatique et Maths »", "gravite": "mineur"},
    {"zone": "teintes Économie et gestion et Maths", "attendu": "bien distinctes",
     "constate": "bleu-canard et vert proches ; le libellé du couloir lève l'ambiguïté", "gravite": "mineur"}
  ]
}
```

## 5. Mise en prod (go de Matteo)

1. **Back d'abord** : base 2a80b99a9137 et son manifeste dans un dossier neuf du volume ; variable
   `ORIENTIA_BASE_C_PATH` posée sans déploiement ; merge de la PR back, tête vérifiée ; témoins : `/health`, canary,
   `/v2/fiches` avec son bloc. Le front de prod l'ignore (V17, et la vérification « avant »).
2. **Puis le front**, sur sa PR : déploiement Vercel ; témoins : la page « Mes possibilités » en prod sur des fiches
   réelles.

Retour arrière : le revert du front, puis variable remise sur `base_c_20261003_m1` et revert du back.
