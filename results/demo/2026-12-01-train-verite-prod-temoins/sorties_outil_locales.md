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
