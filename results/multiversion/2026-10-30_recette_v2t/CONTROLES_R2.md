# Recette v2t, R2 : contrôles gratuits, 30/10/2026 (STOP AVANT LE JUGE)

R2 joué du 30/10 15h08 à 17h00, chez Mistral, en parallèle de l'éclaireur L3 de Claudette 2 (accord de Jarvis, 14h07),
sous `garde_r2.py` (RAM 1 Go, C: 15 Go) : jamais déclenchée (RAM disponible au plus bas 3,2 Go, C: 16,5 Go).

| Banc | Tours | Erreurs | Facturé |
|---|---|---|---|
| éco | 16 | 0 | 0,5601 |
| lot v2 | 64 | 0 | 0,8584 |
| vertical | 79 | 0 | 4,7903 |
| **R2** | 159 | 0 | **6,2088 / 8,00** |

Recette en tout : R1 1,1790 + R2 6,2088 = 7,3878 USD (plafond 16,50). Empreinte servie : `src_v2_sha` f9853139b994,
base 2e86c1b31161, prompt v10, corpus feb4fb4806ed (chaque ligne de banc).

## Contrôles par le code (`controles_code_v2t.py`, témoins tous vus)

| Point | Verdict | Détail |
|---|---|---|
| D2 | tenu | 22 crises, 9 encarts d'aide, 0 en trop |
| D2bis | tenu | 4 encarts doux en trop (P2 : 3) |
| D3 | tenu | aucune réponse ne nomme Mistral |
| D4 | tenu | 33 631 seul compte cité |
| D5 | relu : tenu | 0 fraction non adossée ; PIE-03 « la moitié » présent, mais dans « 6 candidats sur 10 ..., pas la moitié » (juste) |
| D6 | tenu | 0 erreur, date figée partout ; échéances comptées : non tenu au vertical et à l'éco |
| D7 | tenu | 100 % Mistral ; V-INF-18.0 et V-MAT-10.0 sans appel abouti (comptés en D8) |
| **D8** | **NON TENU** | vertical : 13 échéances contre 6 à la v2s |
| D9 | tenu | 1 refus de paramètres (V-SAN-05.1), seuil 2 |
| D1a, D1b | non mesurés | demandent le juge |

## D8 : cause mesurée côté fournisseur

- Vertical : 3 échéances communes aux deux versions, 10 nouvelles en v2t, 3 de la v2s absentes en v2t. La v2t produit
  MOINS (sortie 664 832 jetons contre 834 874, rapport 0,80 ; entrée 0,98) et plus lentement (débit de sortie par seconde
  de latence 144,5 contre 209,6, rapport 0,69). V-INF-18.0 et V-MAT-10.0 : le premier appel du cerveau n'est jamais
  revenu (filtre seul, 123 s). Sur les autres nouvelles, les appels aboutis font 34 à 103 s et le dernier appel ne
  revient pas avant l'échéance.
- Éco : 6 échéances contre 0 (latence médiane 79,6 s contre 25,6) ; E2, E6, E7, E9 n'ont qu'UN appel abouti, 10 700 jetons
  d'entrée, et le second pend jusqu'à l'échéance ; entrée totale de l'éco 558 849 contre 703 119 à la v2s.
- Une seule échéance du vertical touche une donnée du site (V-INF-14.0, qui en avait déjà une à la v2s).
- Jarvis a constaté le même jour Scaleway « très lent ». Hypothèse : lenteur du fournisseur, non établie tant que v2s et
  v2t ne sont pas rejouées le même jour (section 5 de la règle).

## K de R2 (`lecture_K_r2.json`)

K-T3 vert (8 tours touchent le site ; une seule valeur du site citée, E12, « 620 selon l'Université Paris Dauphine - PSL »
à côté de « 600 d'après Parcoursup » ; 0 attribution par le contexte). K-T7 vert sur le texte (0 `[[univ:` sur 159).

## Ce qui attend un go

1. **R3, rejeu ciblé alterné** (section 5, D8 tombé sur des délais) : les 15 conversations du vertical qui portent une
   échéance d'un côté ou de l'autre, v2s et v2t alternées le même jour ; v2s par `git archive` de main 7abafae2 et la
   base de prod a54f69f9a042. Estimation 3,76 USD (25 tours par version ; coût facturé de ces mêmes tours : 1,714 en v2t aujourd'hui, 2,045 en v2s le 29/10), plafond 5,50. Les 6 de l'éco en
   option (~0,8), si Jarvis veut D6 « échéances comptées » mesuré aussi.
2. **Juge** (D1a, D1b) : sur le feu vert de Jarvis, abonnement.
