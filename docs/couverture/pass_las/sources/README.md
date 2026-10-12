# Sources du lot PASS/LAS : ce qui n'est pas une copie brute

Les empreintes de toutes les sources sont dans `SHA256SUMS` (copie de `data/raw/pass_las/SHA256SUMS`, chemins
relatifs à `data/raw/pass_las/`). Le format de `SHA256SUMS` ne dit pas comment un fichier a été obtenu : la liste
ci-dessous le dit pour les fichiers qui ne sont PAS des copies brutes.

**Transcriptions du rendu navigateur, curl = 403.** Légifrance refuse `curl` (HTTP 403, mesuré le 10/10/2026 ; le PDF
JORF aussi, en curl et en fetch depuis la page). Ces textes ont été lus dans Chrome et recopiés dans un `.txt` dont la
première ligne dit « COPIE NON BRUTE » (méthode et revérification mot à mot : `RAPPORT-global.md`, « Méthode
d'accès »). Le sha256 est celui de la transcription, pas d'un document officiel.

Liste extraite le 12/10/2026, depuis `data/raw/pass_las/`, par :
`grep -rl --include=*.txt "COPIE NON BRUTE" . | sort`, puis `sha256sum` de chaque fichier, puis contrôle de la ligne
correspondante dans les deux `SHA256SUMS` (présente et identique pour les 6).

| sha256 (12 premiers) | fichier | obtention |
|---|---|---|
| 09106c256e13 | `global/legifrance-arrete-2019-11-04-consolide-releve-2026-10-10.txt` | transcription du rendu navigateur, curl = 403 |
| 10d023d798ee | `global/legifrance-arrete-onp-2021-09-13-et-arrete-2026-07-27-releve-2026-10-10.txt` | transcription du rendu navigateur, curl = 403 |
| ac8be363c5db | `global/legifrance-arretes-kine-2020-01-17-consolide-et-2025-12-11-releve-2026-10-10.txt` | transcription du rendu navigateur, curl = 403 |
| c9c65b8fc3f8 | `global/legifrance-decret-2019-1125-jorf-art6-releve-2026-10-10.txt` | transcription du rendu navigateur, curl = 403 |
| 4ccffb944c1e | `global/legifrance-decret-2024-747-jorf-releve-2026-10-10.txt` | transcription du rendu navigateur, curl = 403 |
| 7d7f0167bf64 | `global/legifrance-decret-2025-575-jorf-releve-2026-10-10.txt` | transcription du rendu navigateur, curl = 403 |

Le texte de l'arrêté kiné (`ac8be363c5db`) porte les règles `kine_pass_50`, `kine_sans_credits` et
`kine_parcours_publies` de `src/v2/sante_chaine.json` (extraites par `_passage` dans `src/collect/sante_chaine.py`,
correctif D-2 du 12/10).
