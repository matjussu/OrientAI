# Éclaireur court P2 (v2s), 29/10/2026 : K-P2f sur (a) B277 + (b) B278 + B276

Décision de Matteo 13784 (option a et b), dans l'enveloppe du go 13774. 5 tours (S1, S3, S4, S5, S7, les rouges de K-P2f
à l'éclaireur du matin) joués une fois chez Mistral, empreintes vérifiées au démarrage : `src_v2_sha` 6bc4f7b1fc4a, base
a54f69f9a042 / 2384ae0c4182, corpus a553acf4db99, prompt v8. **0,1944 USD facturés** (plafond 0,70 validé par Jarvis).
Contrôle d'artefacts (13779) : déclenché après le 1er tour, « complet ». Lecture : `lecture.txt`.

| Tour | K-P2f | Règle de chaîne citée, avec sa source | Chemin |
|---|---|---|---|
| S1 éducateur spécialisé | VERT | DEES en 6 semestres et 180 crédits, grade de licence, formation initiale, apprentissage, continue, VAE (CASF, Code de l'éducation) | `metiers` par nom (B278) |
| S3 DN MADE graphisme | VERT | grade de licence, 180 crédits ; admission sur dossier après avis de la commission (Code de l'éducation) | `chercher_connaissance` (B277) |
| S4 beaux-arts ou DN MADE | VERT | écoles supérieures d'art : DNA en premier cycle, DNSEP en second, options art, design, communication (Légifrance) | `chercher_connaissance` (B277) |
| S5 Sciences Po | VERT | Sciences Po Paris fixe lui-même ses conditions ; chaque IEP recrute selon son règlement (Légifrance) | `chercher_connaissance` (B277) |
| S7 magistrat | VERT | diplôme de niveau bac + 4 minimum, premier concours pour l'étudiant, 31 mois de formation rémunérée (ministère de la Justice) | `chercher_connaissance` (B277) |

À lire par le juge : S3 écrit une fois « Diplôme d'État » pour le DN MADE (diplôme national) et cite le DSAA à bac + 5 sans
source. S3 appelle 5 fois `metiers` avec la mention « DN MADE » (filtre invalide) avant de passer par le nom du métier.
S4 atteint de nouveau le plafond de 6 recherches.

Coût du train P2 à ce jour : 1,3148 (éclaireur) + 0,1944 (éclaireur court) = 1,5092 USD facturés.
