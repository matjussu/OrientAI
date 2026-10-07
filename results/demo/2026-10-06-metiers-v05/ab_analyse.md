# Mesure A/B appel par appel : candidat `6d7baa92f6eb` contre prod `1bcaad534375`

- Tour perdu : candidat Q1.2 : plantage du script après la réponse du modèle (TypeError : raisonnement est un entier) ; appel payé, coût non relevé (compté 0.2 USD par la garde)
- Tour perdu : prod Q1.2 : tour arrêté à 14 s (kill du PID) après le plantage du précédent ; appel peut-être parti, coût non relevé (compté 0.2 USD par la garde)
Tours joués : 7 ; coût total : 0.8043 USD.

| Tour | Code | Coût | Durée (s) | Brouillons | Appels GLM | Outil (n, sortie tok) | Réponse (n, sortie tok) | Réécriture (n, sortie tok) | Entrée tok totale | Car. raisonnement | Car. outils | Relevés du 1er brouillon |
|---|---|---:|---:|---|---:|---|---|---|---:|---:|---:|---|
| Q1.2 | candidat | 0.107257 | 32.41 | [3493, 3869] | 4 | 2, 1615 | 1, 3458 | 1, 3441 | 49531 | 21952 | 13352 | adosses, nombres_cites, sans_sens |
| Q1.2 | prod | 0.073428 | 26.32 | [2820, 3060] | 3 | 1, 599 | 1, 3507 | 1, 1474 | 34589 | 13807 | 8900 | adosses, sans_sens |
| Q10.1 | candidat | 0.07322 | 36.51 | [1753] | 3 | 2, 5594 | 1, 2020 | - | 28135 | 27667 | 6230 | - |
| Q2.1 | candidat | 0.102819 | 63.23 | [2971, 3687] | 4 | 2, 3267 | 1, 3094 | 1, 2855 | 44244 | 26088 | 9946 | adosses, sans_sens |
| Q2.1 | prod | 0.112726 | 49.01 | [1646, 1858] | 5 | 3, 8231 | 1, 501 | 1, 1635 | 47701 | 38692 | 10667 | metiers_non_adosses, suites_non_adossees |
| Q8.1 | candidat | 0.166381 | 72.31 | [1740, 2422] | 6 | 4, 1620 | 1, 2830 | 1, 18957 | 45044 | 88895 | 6234 | metiers_non_adosses, sans_attribution, sans_sens, suites_non_adossees |
| Q8.1 | prod | 0.168459 | 70.07 | [1872, 2516] | 7 | 5, 8505 | 1, 3102 | 1, 5710 | 65666 | 60003 | 11301 | metiers_non_adosses, sans_attribution, suites_non_adossees |

## Appel par appel

### Q1.2, candidat
| n | Phase | Motif | Durée (s) | Entrée tok | Sortie tok | Coût sortie (USD) | Car. texte | Car. raisonnement | Raisonnement tok (usage) |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | brouillon 1 | outil | 1.46 | 9260 | 236 | 0.0010 | 0 | 879 | None |
| 2 | brouillon 1 | outil | 6.58 | 12436 | 1379 | 0.0061 | 0 | 5309 | None |
| 3 | brouillon 1 | réponse | 11.33 | 13295 | 3458 | 0.0152 | 3493 | 7911 | None |
| 4 | réécriture | réécriture | 12.02 | 14540 | 3441 | 0.0151 | 3869 | 7853 | None |

Outils : [('metiers', 2845), ('chercher_masters', 7054), ('chercher_connaissance', 3453)]

### Q1.2, prod
| n | Phase | Motif | Durée (s) | Entrée tok | Sortie tok | Coût sortie (USD) | Car. texte | Car. raisonnement | Raisonnement tok (usage) |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | brouillon 1 | outil | 2.99 | 9260 | 599 | 0.0026 | 0 | 2263 | None |
| 2 | brouillon 1 | réponse | 17.38 | 12156 | 3507 | 0.0154 | 2820 | 9476 | None |
| 3 | réécriture | réécriture | 5.04 | 13173 | 1474 | 0.0065 | 3060 | 2068 | None |

Outils : [('metiers', 1236), ('chercher_masters', 7054), ('chercher_connaissance', 610)]

### Q10.1, candidat
| n | Phase | Motif | Durée (s) | Entrée tok | Sortie tok | Coût sortie (USD) | Car. texte | Car. raisonnement | Raisonnement tok (usage) |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | brouillon 1 | outil | 23.46 | 8395 | 5311 | 0.0234 | 0 | 20532 | None |
| 2 | brouillon 1 | outil | 1.78 | 9543 | 283 | 0.0012 | 0 | 1147 | None |
| 3 | brouillon 1 | réponse | 9.97 | 10197 | 2020 | 0.0089 | 1753 | 5988 | None |

Outils : [('mettre_a_jour_profil', 173), ('chercher_connaissance', 656), ('suites', 2663), ('metiers', 342), ('metiers', 2396)]

### Q2.1, candidat
| n | Phase | Motif | Durée (s) | Entrée tok | Sortie tok | Coût sortie (USD) | Car. texte | Car. raisonnement | Raisonnement tok (usage) |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | brouillon 1 | outil | 1.59 | 8387 | 248 | 0.0011 | 0 | 975 | None |
| 2 | brouillon 1 | outil | 31.88 | 11563 | 3019 | 0.0133 | 0 | 11106 | None |
| 3 | brouillon 1 | réponse | 13.23 | 11603 | 3094 | 0.0136 | 2971 | 7460 | None |
| 4 | réécriture | réécriture | 15.93 | 12691 | 2855 | 0.0126 | 3687 | 6547 | None |

Outils : [('metiers', 2845), ('chercher_masters', 7054), ('mettre_a_jour_profil', 47)]

### Q2.1, prod
| n | Phase | Motif | Durée (s) | Entrée tok | Sortie tok | Coût sortie (USD) | Car. texte | Car. raisonnement | Raisonnement tok (usage) |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | brouillon 1 | outil | 2.58 | 8387 | 345 | 0.0015 | 0 | 1332 | None |
| 2 | brouillon 1 | outil | 5.08 | 8982 | 717 | 0.0032 | 0 | 2828 | None |
| 3 | brouillon 1 | réponse | 3.76 | 9022 | 501 | 0.0022 | 1646 | 292 | None |
| 4 | réécriture | outil | 30.75 | 9610 | 7169 | 0.0315 | 0 | 29603 | None |
| 5 | réécriture | réécriture | 6.0 | 11700 | 1635 | 0.0072 | 1858 | 4637 | None |

Outils : [('metiers', 1236), ('chercher_connaissance', 618), ('mettre_a_jour_profil', 47), ('suites', 2663), ('suites', 6103)]

### Q8.1, candidat
| n | Phase | Motif | Durée (s) | Entrée tok | Sortie tok | Coût sortie (USD) | Car. texte | Car. raisonnement | Raisonnement tok (usage) |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | brouillon 1 | outil | 1.62 | 8385 | 332 | 0.0015 | 0 | 1258 | None |
| 2 | brouillon 1 | outil | 1.05 | 9018 | 91 | 0.0004 | 0 | 331 | None |
| 3 | brouillon 1 | outil | 1.59 | 9078 | 224 | 0.0010 | 0 | 781 | None |
| 4 | brouillon 1 | outil | 5.07 | 9278 | 973 | 0.0043 | 0 | 3731 | None |
| 5 | brouillon 1 | réponse | 9.03 | 4241 | 2830 | 0.0125 | 1740 | 9531 | None |
| 6 | réécriture | réécriture | 53.39 | 5044 | 18957 | 0.0834 | 2422 | 73263 | None |

Outils : [('trouver_formation', 1633), ('metiers', 129), ('metiers', 474), ('metiers', 95), ('metiers', 1787), ('metiers', 2116), ('metiers', 0)]

### Q8.1, prod
| n | Phase | Motif | Durée (s) | Entrée tok | Sortie tok | Coût sortie (USD) | Car. texte | Car. raisonnement | Raisonnement tok (usage) |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | brouillon 1 | outil | 1.66 | 8385 | 359 | 0.0016 | 0 | 1389 | None |
| 2 | brouillon 1 | outil | 0.79 | 9018 | 82 | 0.0004 | 0 | 315 | None |
| 3 | brouillon 1 | outil | 1.52 | 9078 | 267 | 0.0012 | 0 | 963 | None |
| 4 | brouillon 1 | outil | 3.57 | 9606 | 868 | 0.0038 | 0 | 3300 | None |
| 5 | brouillon 1 | réponse | 10.46 | 11105 | 3102 | 0.0136 | 1872 | 9734 | None |
| 6 | réécriture | outil | 26.65 | 11872 | 6929 | 0.0305 | 0 | 26265 | None |
| 7 | réécriture | réécriture | 23.54 | 6602 | 5710 | 0.0251 | 2516 | 18037 | None |

Outils : [('trouver_formation', 1633), ('metiers', 129), ('metiers', 1138), ('metiers', 474), ('chercher_connaissance', 5264), ('suites', 2663), ('metiers', 0), ('metiers', 0), ('metiers', 0), ('metiers', 0), ('metiers', 0)]

## Champs de `usage` rendus par l'API (premier appel)

```
[
 {
  "prompt_tokens": 2875,
  "completion_tokens": 31,
  "total_tokens": 2906,
  "prompt_tokens_details": {
   "cached_tokens": 0
  },
  "service_tier": "standard"
 },
 {
  "prompt_tokens": 9260,
  "completion_tokens": 236,
  "total_tokens": 9496,
  "prompt_tokens_details": {
   "cached_tokens": 9152
  }
 }
]
```
