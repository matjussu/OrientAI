# Sorties d'outil locales, sans modèle (01/12, avant tout geste de prod)

Avant = export 71c8bdff (code servi) + base 9956b97769a3 (clairiere/bases/train20261201_9956b97769a3.sqlite). Après = branche train/verite-2026-12-01-final + base 06178b961537 (`lire_fiche` joué sur 0f883dcc, `suites` sur f14ff948 ; entre les deux, src/v2 ne change que par prompt.py, que les outils ne lisent pas). Appels : `lire_fiche` psup:35520, psup:8182, psup:11817, psup:130 + psup:167 (detail) ; `suites` id psup:8182. Script : outil_local.py. Lignes extraites par grep, telles quelles.

## avant

```
- Coût : non disponible (aucune formation Onisep de ce lieu ne correspond à cet intitulé)
- Coût : non disponible (aucune formation Onisep de ce lieu ne correspond à cet intitulé). Définition : Ce que coûte la formation : droits, CVEC ou frais publiés, avec la source de chaque montant. Ne dit pas : Le logement et le matériel
- Taux d'accès : 100 % (session 2025, S2) ; 78 % (session 2024, S5) ; 93 % (session 2023, S6). Définition : pour une formation Parcoursup, la part des candidats classés jusqu'au rang du dernier appelé, donc en position de recevoir une proposition, et non la part de ceux qui en ont reçu une. Pour un master, le rang du dernier appelé rapporté au nombre de candidatures. Ne dit pas : La chance 
ECOLE POLYTECHNIQUE Info. 89 (1,9 %)
```

## apres

```
- Ces parts portent sur 5 admis en 2025 : sur un si petit nombre, une part ne décrit pas la formation.
- Coût : non disponible (aucune formation Onisep de ce lieu ne correspond à cet intitulé ; ce n'est pas la preuve que l'établissement ne publie pas son coût)
- Coût : non disponible (aucune formation Onisep de ce lieu ne correspond à cet intitulé ; ce n'est pas la preuve que l'établissement ne publie pas son coût). Définition : Ce que coûte la formation : droits, CVEC ou frais publiés, avec la source de chaque montant. Ne dit pas : Le logement et le matériel
- Définition, formation sélective : la commission d'examen des vœux ou le jury examine et classe les candidatures, et la décision de l'établissement peut être négative ; un taux d'accès, même élevé, ne veut pas dire que la formation prend sans sélection. Parcoursup, « Comment les formations examinent les candidatures ? » : « Pour les autres formations, dites sélectives : la commiss
- Taux d'accès : 100 % (session 2025, S2) ; 78 % (session 2024, S5) ; 93 % (session 2023, S6). Définition : Sur tous les candidats qui ont postulé à cette formation, 100 % ont reçu une proposition d'admission, ou en auraient reçu une s'ils n'étaient pas déjà partis ailleurs. Certains l'ont acceptée, d'autres l'ont refusée. Ne dit pas : La chance d'un candidat en particulier, ni les plac
ECOLE POLYTECHNIQUE, voie Info. : 89 (1,9 %)
```

## Définition de « formation sélective » (B780) et coût non disponible (B772)

Lignes « Définition, formation sélective » dans les sorties ci-dessus : 0 avant, 4 après (grep -c ; une par appel, avec la première fiche sélective à taux d'accès). Début de la sortie de `lire_fiche` psup:130 + psup:167 (EPITA Paris, EFREI Paris, detail) après, recopié tel quel :

```
===== lire_fiche {"ids": ["psup:130", "psup:167"], "detail": true}
Définitions données une fois par notion, avec la première fiche qui la porte.

[fiche psup:130] Formation d'ingénieur Bac + 5 - Bac Série générale | EPITA Paris | Le Kremlin-Bicêtre (Val-de-Marne) | Privé | formation sélective | fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=130&typeBac=0&originePc=0
Nom sur Parcoursup : EPITA Paris (Le Kremlin-Bicêtre - 94) ; Formation d'ingénieur Bac + 5 - Bac Série générale
- Définition, formation sélective : la commission d'examen des vœux ou le jury examine et classe les candidatures, et la décision de l'établissement peut être négative ; un taux d'accès, même élevé, ne veut pas dire que la formation prend sans sélection. Parcoursup, « Comment les formations examinent les candidatures ? » : « Pour les autres formations, dites sélectives : la commission d’examen des vœux ou jury examine et classe les candidatures à partir des critères préalablement définis et affichés aux candidats. » Code de l'éducation, art. D612-1-14, I : « Lorsque la formation demandée est sélective, la décision du chef d'établissement dispensant cette formation peut être négative. » Sources : psup-examen-candidatures (copie du 27/09/2026, sha256 7274f1fadf43) ; legi-d612-1-phase-principale (copie du 27/09/2026, sha256 7bda981fb01d).
- Existe en alternance : aucune entrée en apprentissage n'est rattachée à cette formation dans les données Parcoursup de l'apprentissage ; ce n'est pas la preuve qu'elle n'existe pas en alternance, y compris dans sa commune (session 2025, S1). Définition : Pour une formation Parcoursup : une entrée en apprentissage en 1re année du même diplôme, rattachée à cette formation par son établissement ou par sa commune dans les données Parcoursup de l'apprentissage ; leur absence ne prouve pas qu'aucune alternance n'existe. Ne dit pas : Qu'un employeur est garanti
- Candidats classés par la formation : 2400 candidats (session 2025, données ouvertes 2025, S2). Définition : Chiffre affiché sur la fiche publique Parcoursup (arrêté à la fin de la phase principale, mi-juillet, d'après la page). Ne dit pas : Le nombre de propositions faites
```

Coût de ces deux fiches : « non disponible » des deux côtés ; après, la réserve « ce n'est pas la preuve que l'établissement ne publie pas son coût » (lignes « Coût » ci-dessus). Témoins de prod T2 et T3 non discriminants (tours_avant.json) : retirés des tours de prod sur décision de Jarvis ; la preuve de B794, B772 et B780 est celle de ces sorties d'outil.
