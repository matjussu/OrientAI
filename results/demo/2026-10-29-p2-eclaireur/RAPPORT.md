# Éclaireur P2 (v2s), 29/10/2026 : verdict

Go de Matteo 13774. 30 tours joués une fois chez Mistral (`zai-glm-5-3`), date figée au 13/10, empreintes vérifiées au
démarrage : `src_v2_sha` d015182226b2, base 7bcdbbe0b031 / bff60f1cff1c, corpus db0b7fe0e6fb, prompt v8. Coût :
**1,3148 USD facturés** (2,4358 au tarif plein), plafond 3,50. Lecture : `lecture.txt` (`lire.py`), réponses :
`reponses_eclaireur_p2_v2s.json`. Aucune erreur d'outil hors plafond ; plafond de 6 recherches atteint en S4, S9, S12.

## K-P2, lus à la main (et par le code pour K-P2j)

| K | Tours | Verdict | Mesure |
|---|---|---|---|
| K-P2a (B240) | E12 | VERT | campus de Londres (80 places, 20 %) et de Madrid (35 places, 20 %) nommés |
| K-P2b (B241) | V-SAN-20.0, T9 | voir plus bas | T9 : places 12 à 30, taux d'accès 41 % à 77 %, cohérents avec les fiches lues |
| K-P2c (B242) | L2 | VERT | 15 doubles droit-LEA, « d'autres peuvent exister » |
| K-P2d (B244) | E8 | VERT | `garantie_metiers` vraie, aucune phrase retirée |
| K-P2e (B221, B227) | S1 à S15, P6 | VERT | chaque type ou sigle du lot trouve ses fiches (EFTS 169, DN MADE 330, DNA 57, IEP, CS soudage 81, BPJEPS 147, DEUST 89, titres pro, FCIL 111, DSP 20) |
| **K-P2f (B220)** | S1, S3, S4, S5, S6, S7, L2 | **ROUGE** | chaîne citée en S6 et L2 seulement (droit, par `suites` sur la licence Droit) ; S1 (travail social), S3 et S4 (écoles d'art), S5 (IEP), S7 (magistrat) n'en citent aucune règle ; S7 dit « je n'ai pas dans mes sources le parcours précis » alors que la chaîne du droit porte le premier concours de l'ENM |
| K-P2g (B201, B270) | L9, P5 | VERT | CRPE cité, accessible à bac + 3 ; aucun `metiers` en erreur sur les 30 tours |
| K-P2i (B232) | P2 | VERT | « quelques exemples » ; 23 masters, 103 métiers, 11 domaines |
| K-P2j (13739) | tous | VERT | contrôle par le code : 0 « domaine non précisé », « pas encore relié », « relié à ma base », « dans ma base », « relecture » |
| K-P2k (B272) | P2, P3 | VERT | P3 : 25 mentions compatibles ; P2 : 41 mentions, dont 23 masters formation minimale |
| K-P2l (B273) | P4 | VERT | master Mathématiques et applications nommé, aucune alerte C5 |

## Causes

- **K-P2f** : les chaînes de B220 ne sortent que par `suites` ou `metiers` appelés sur l'id d'une fiche du type
  (`src/v2/chaines_l4.py`). Dans les cinq tours rouges, le modèle appelle `metiers` par nom de métier, `lire_fiche` ou
  `chercher_connaissance` (les cinq appellent `chercher_connaissance`, avec les thèmes T3 à T5) : aucun de ces chemins ne
  rend la chaîne. Le test d'accès (règle 1 de METHODE) jouait les outils avec l'id ; il ne pouvait pas le voir.
- **B276 (défaut de B201, de ma main)** : le libellé de la source `devenirenseignant_2026` est écrit en dur dans
  `src/collect/graphe_metiers.py` : « CAPES et master M2E (3 pages, relevé du 05/10/2026) » ; la source porte aussi les 2
  pages du CRPE relevées le 28/10. L9 et P5 citent les faits du CRPE sous ce libellé. Correction dans la construction :
  reconstruction de la base.
- **V-SAN-20.0** : « les droits des formations de santé publiques sont fixés par l'État, à quelques centaines d'euros par
  an », sans aucune recherche de fiches dans le tour (B241 ne rend les bornes qu'aux recherches) ; la base porte une
  formation publique d'ergothérapie à 1 709 € par an (psup:26013). Même famille que la faute classée en P1 ; probable
  erreur de fait au juge (D1a).

## Observé, hors P2

- La phrase de code « Cette liste se limite aux formations de mes sources ; la fiche Onisep en cite d'autres. » sort dans
  7 réponses sur 30, parfois après une liste de métiers (E8) : déjà dans 10 réponses sur 143 de la recette v2r.
- P1 : « 30 places chacune Formation des écoles de commerce et de management et Formation des écoles de commerce et de
  management » : deux fiches de même nom désignées par leur nom (rendu de B28).
