# Mesure A/B appel par appel : conclusion (06/10/2026)

Données : `ab_appels.jsonl` (journal), `ab_analyse.md` (tableau et appel par appel), préparation et incident :
`AB-preparation.md`. 7 tours mesurés, 0,8043 USD relevés ; 2 tours perdus dans l'incident, comptés 0,20 USD chacun
(coût réel non relevé) ; le dernier tour (prod Q10.1) refusé par la garde (1,2043 comptés, plafond 1,40). Total du go de
Matteo 11597 : passe 1 1,0383 + A/B 0,8043 + perdus au plus 0,40 = **au plus 2,24 USD sur 3,50**.

## Ce qui est mesuré (n = 1 par code et par question : à lire comme un ordre de grandeur)

| Question | Candidat : coût, durée, appels, brouillons | Prod : coût, durée, appels, brouillons | Passe 1 (candidat) | 05/10 (v0.3, v0.4) médiane / max |
|---|---|---|---|---|
| Q1.2 | 0,107 USD, 32 s, 4, 2 | 0,073 USD, 26 s, 3, 2 | 0,186 USD, 103 s | 0,069 / 0,116 USD |
| Q2.1 | 0,103 USD, 63 s, 4, 2 | 0,113 USD, 49 s, 5, 2 | 0,159 USD, 76 s | 0,075 / 0,149 USD |
| Q8.1 | 0,166 USD, 72 s, 6, 2 | 0,168 USD, 70 s, 7, 2 | 0,135 USD, 118 s | 0,103 / 0,106 USD |
| Q10.1 | 0,073 USD, 37 s, 3, 1 | non joué (garde) | 0,105 USD, 56 s | 0,045 / 0,093 USD |

- **La prod réécrit aussi** : sur les 3 questions jouées des deux côtés, les deux codes font un 2e brouillon. Relevés du
  1er brouillon en prod : `sans_sens` (Q1.2), `metiers_non_adosses` et `suites_non_adossees` (Q2.1, Q8.1).
- **Les grosses sorties existent dans les deux codes, sur des appels différents** : prod, appels d'outil 8 231 tokens
  (Q2.1, 3 appels) et 8 505 (Q8.1, 5 appels) ; candidat, une réécriture à 18 957 tokens (Q8.1, 73 263 caractères de
  raisonnement pour 2 422 caractères de texte). Le raisonnement de GLM varie fortement d'un appel à l'autre : le même
  tour candidat Q1.2 a coûté 0,186 USD en passe 1 et 0,107 ici.
- **Coût moyen sur les 3 paires** : candidat 0,125 USD, prod 0,118 USD (+6 %, dans la variance observée).
- **Sortie de l'outil plus longue** : `metiers(metier="actuaire")` rend 2 845 caractères au candidat contre 1 236 en
  prod ; l'entrée GLM du candidat Q1.2 est 49 531 tokens contre 34 589 (dont un appel d'outil de plus,
  `chercher_masters`, 7 054 caractères, choix du modèle).
- **Cache** : 83 % des tokens d'entrée GLM sont servis en cache (`prompt_tokens_details.cached_tokens`, 262 592 sur
  314 910). `cout_usd` les compte au prix plein ; si le cache est facturé moins cher, nos coûts surestiment l'entrée
  (plus de la moitié de la facture estimée). Prix du cache chez Mistral : **non vérifié**.

## Ce que cela tranche, et ce que cela ne tranche pas

- Établi sur ces mesures : les sorties de 15 000 à 26 000 tokens de la passe 1 ne sont **pas propres au lot**. Le code
  de prod produit des appels du même ordre (8 000 et plus) et coûte autant sur Q2.1 et Q8.1. Le facteur dominant
  observé est la variance du raisonnement de GLM, appel par appel, présente dans les deux codes.
- Établi : la prod d'aujourd'hui (`1bcaad534375`) coûte déjà plus que les bancs du 05/10 sur ces questions (Q8.1 :
  0,168 contre un max de 0,106). Ces bancs tournaient sur v0.3 et v0.4 ; ce que la v0.4 ter (prod) a ajouté au coût
  n'est pas mesuré ici.
- Non établi : un écart de coût dû au lot. Avec n = 1 par code et la variance mesurée (0,107 contre 0,186 sur le même
  tour candidat), 3 paires ne permettent pas d'en dire plus que « du même ordre ».
