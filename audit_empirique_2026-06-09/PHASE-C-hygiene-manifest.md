# Phase C - Hygiène repo : manifeste (diff pour review AVANT merge)

Ordre : 2026-06-09-1125-claudette-orientai-plan-action-j7
Branche : `dev/j7-phase-c-hygiene` (sur base Phase B)
Principe : ciblé, non destructif sans review. Une seule suppression effective (prouvée-inutilisée), le reste PROPOSÉ pour validation. Aucun merge sans approbation relayée.

---

## A. FAIT sur la branche (à reviewer dans le diff)

### A1. Suppression du code mort prouvé-inutilisé
- `_archive_rewrite_phase3v2_pre_pivot/` (31 fichiers, 232 Ko) - SUPPRIMÉ.
- Preuve d'innocuité (grep avant suppression) : 0 import des modules archivés (`async_rewriter`, `finalize_rewrite`, `prepare_rewrite_chunks`, etc.) dans tout le code tracké hors le dossier lui-même. 0 référence au nom du dossier dans src/scripts/tests.
- Réversible : présent dans l'historique git, restaurable si besoin. Rien d'autre ne le référence.
- C'était déjà flaggé comme dead code dans l'audit (ordre 1030, L2 A.6).

Aucune autre suppression destructive n'est faite sur cette branche.

---

## B. PROPOSÉ pour validation (non exécuté - touche des docs actifs/historiques)

### B1. Docs obsolètes portant le faux chiffre 41,5 % (qui a produit le faux diagnostic)
La mesure réelle est 45,9 % (cf audit empirique L3). Fichiers concernés :
- `docs/AUDIT_PHASE_0_V5_2026-05-07.md:29`
- `docs/AUDIT_PHASE_0_V5_2026-05-08.md:29`
- `docs/AUDIT_PHASE_0_V7_2026-05-08.md:29` (la source citée par le 1er audit)
- `docs/SESSION_HANDOFF_2026-05-08_VERROUILLAGE.md:49`
- `docs/LIMITATIONS.md:105` (doc ACTIVE, pas datée)

Action proposée : estampiller les 4 docs DATÉS d'un bandeau « PÉRIMÉ au 2026-06-09 - chiffres superseded par audit_empirique_2026-06-09/ (région manquante réelle 45,9 %, pas 41,5 %) » en tête. Pour `LIMITATIONS.md` (doc vivante) : corriger 41,5 -> 45,9 plutôt qu'estampiller.

### B2. CLAUDE.md - chiffre corpus périmé
- `CLAUDE.md:174,176` : « 443 fiches (343 Parcoursup + 102 ONISEP) » alors que le corpus réel = 47 220 fiches.
- Action proposée : corriger 443 -> 47 220 dans le commentaire d'architecture (doc ACTIVE, correction factuelle, pas estampillage).

### B3. Vieux benchmarks/résultats à ARCHIVER (pas hard-delete)
- `results/bench_*`, `results/run_F*`, `results/observability_*` etc. (~59 Mo, en grande partie UNTRACKED donc hors git).
- Action proposée : `git mv` (ou simple déplacement pour les untracked) vers `results/_archive_pre_2026-06/` pour désencombrer la racine results/, en PRÉSERVANT les fichiers (pas de suppression). Run F+G et archives pré-pivot inclus.

### B4. Docs datés historiques (triage léger, optionnel)
- Nombreux `docs/SPOT_CHECK_V5_*.md`, `docs/SPRINT*_VERDICT.md`, `docs/AUDIT_*` datés : ce sont des snapshots de sprints passés. Non urgents.
- Action proposée : les regrouper sous `docs/_archive/` (déplacement, pas suppression) si Matteo veut un docs/ plus lisible. Sinon laisser.

---

## C. NON touché (volontairement)
- Le harnais d'éval (Phase B) et les artefacts d'audit (ordre 1030) : intacts (consigne).
- Tout fichier load-bearing (src/prompt/system.py, src/eval/judge.py, etc.) : intact.
- Aucune migration, aucun changement de comportement.

---

## Workflow de validation
1. Review du diff de cette branche (la suppression A1) par Matteo + Jarvis.
2. Si OK sur A1 -> merge approuvé (pattern merge-approval relayé).
3. Matteo arbitre B1-B4 : je les exécute sur une 2e passe si validés. Aucun de B n'est fait sans go explicite.

Le diff effectif de cette branche = suppression du dossier mort A1 + ce manifeste. Rien d'autre.
