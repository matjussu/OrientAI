## Coût, latence et réécritures

| Passe / question | Tours | Coût (USD) | Coût par tour | Latence médiane (s) | Latence max (s) | Tours réécrits | dont C4 | dont C5 | Erreurs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| passe 1 | 12 | 1.0383 | 0.0865 | 26.3 | 118.0 | 11 | 1 | 10 | 0 |
|   Q1 | 2 | 0.2496 | 0.1248 | 62.7 | 102.7 | 2 | 1 | 2 | 0 |
|   Q2 | 1 | 0.1592 | 0.1592 | 76.4 | 76.4 | 1 | 0 | 1 | 0 |
|   Q3 | 1 | 0.0468 | 0.0468 | 25.5 | 25.5 | 1 | 0 | 1 | 0 |
|   Q4 | 1 | 0.0860 | 0.0860 | 49.6 | 49.6 | 1 | 0 | 0 | 0 |
|   Q5 | 1 | 0.0547 | 0.0547 | 25.1 | 25.1 | 1 | 0 | 1 | 0 |
|   Q6 | 1 | 0.0486 | 0.0486 | 14.4 | 14.4 | 1 | 0 | 1 | 0 |
|   Q7 | 1 | 0.0598 | 0.0598 | 23.6 | 23.6 | 1 | 0 | 1 | 0 |
|   Q8 | 1 | 0.1352 | 0.1352 | 118.0 | 118.0 | 1 | 0 | 1 | 0 |
|   Q9 | 1 | 0.0311 | 0.0311 | 11.6 | 11.6 | 0 | 0 | 0 | 0 |
|   Q10 | 2 | 0.1673 | 0.0837 | 41.6 | 56.3 | 2 | 0 | 2 | 0 |
| **total** | 12 | 1.0383 | 0.0865 | 26.3 | 118.0 | 11 | 1 | 10 | 0 |

Référence (mesurée sur les réponses finales du 05/10, `docs/metiers/mesures/effet_c5_v05_lecture.md`) : 36 réponses sur 82 déclencheraient une réécriture avec le code de main, 55 sur 82 avec le candidat.
