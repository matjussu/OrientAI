# v2s chez Scaleway : rejeu court avant la prod, 29/10/2026

Ordre 2026-10-29-1707 (Jarvis, go de Matteo 13803), procédure `docs/prod/PROCEDURE-prod-v2s.md`, section 3.2. Scaleway
libéré par Jarvis (éclaireur de Claudette 2 en pause depuis 17h14). Aucun geste de prod.

## Montage

- Lanceur et critères commités avant tout appel (cb3266ae, `rejeu.py`), copie de celui de la v2r
  (`results/demo/2026-10-28-v2r-rejeu-fusion/rejeu.py`).
- Serveur : image `orientia-v2s:842cf6a2`. Le code n'a pas bougé jusqu'à la tête (`git diff --name-only 842cf6a2 c51b11bb
  -- src/ data/ docs/cerveau/ Dockerfile .dockerignore requirements.lock` vide, 29/10). Réseau ouvert, cerveau Scaleway
  avec secours Mistral comme en prod, base P2 a54f69f9a042 et son manifeste 958987d98378 montés en lecture seule au futur
  chemin `base_c_20261029_v2s/`. Date figée au 13/10, comme la recette. Clés passées par nom depuis `railway run`.
- `/health` du conteneur : 9 clés sur 9 contre `docs/prod/empreintes_attendues.json` (v2s, 6bc4f7b1fc4a, 6cc3df7891b4,
  a54f69f9a042 / 2384ae0c4182, a553acf4db99), cerveau Scaleway, secours Mistral, `silence_s` 15.0, avant chaque tour et
  après. Mémoire du conteneur : 260 Mo au démarrage, 295 Mo après les 5 tours.

## Résultat : 0,481840 USD sur 1,00

| tour | latence | coût USD | verdict `tours` | fiches de la recette retrouvées | `lignes` |
|---|---|---|---|---|---|
| S1, éducateur spécialisé (chaîne, B278) | 17,4 s | 0,069752 | VERT, 3 appels Scaleway | aucune fiche des deux côtés | VERT |
| T9, BTS électrotechnique à Marseille | 29,0 s | 0,066454 | **ORANGE** (bascule) | 4 sur 4 | ROUGE (appel muet, voir plus bas) |
| E12, Dauphine (campus à l'étranger, B240) | 24,2 s | 0,155208 | VERT, 6 appels | 6 sur 6 | VERT |
| P3, masters après une licence de maths | 7,7 s | 0,045097 | VERT, 2 appels | aucune fiche des deux côtés | VERT |
| V-SAN-13.0, IFSI depuis un bac pro ASSP | 46,0 s | 0,145329 | VERT, 4 appels | 13 sur 13 (14 rendues) | VERT |

Sur les 5 lignes : `garde_rendu` présent et null, secours du tour « aucun », version v2s. 1er appel au cerveau : 8 450
à 8 465 jetons d'entrée, sous le seuil de 8 600 du témoin de prod. Premiers octets des appels Scaleway aboutis : 0,47 à
4,58 s.

### T9 : le filet B172 a servi

Le 1er appel chez Scaleway est resté muet 15,05 s (`FournisseurMuet`, aucun octet reçu). Le filet a basculé **cet
appel** sur Mistral (`zai-glm-5-3`, 1,36 s, motif `FournisseurMuet`), puis les deux appels suivants sont repartis chez
Scaleway (premiers octets 1,74 et 0,81 s). Le tour a abouti, avec les 4 fiches de la recette et ses chiffres. Le critère
2 classe une bascule en ORANGE et le critère 4 rougit sur un appel sans premier octet. Les deux sont rapportés tels quels,
non corrigés. C'est le comportement prévu du filet (B172) : il est observé ici sur un tour réel, ce que les témoins du
27/10 et du 28/10 n'avaient pas montré. Cause du silence de Scaleway : non établie (aucun autre appel chez lui au même
moment selon Jarvis).

### Réponses relues en entier contre la recette (jouée chez Mistral)

- **Chiffres des fiches communes identiques** : S1 (169 formations, 6 semestres, 180 crédits, grade de licence) ; T9
  (places 24, 30, 30, 15 et 18, 12, 15 ; emploi 72/67, 54/58, 52/67, 73/73 ; poursuites 37, 24, 16, 24, 56 %) ; E12
  (600, 30, 30, 35, 80 et 45 places, 15, 12, 16, 20, 20 et 12 %, 3 380 candidats, 18/16/15 % de 2023 à 2025) ; P3 (25
  mentions, mêmes 16 comptes, mêmes 9 mentions sans master) ; V-SAN-13.0 (les 14 parts d'admis en bac pro, de 20 % à 0).
- **Chiffre du rejeu absent de la réponse de la recette, vérifié dans la base** : V-SAN-13.0 cite un taux d'accès de
  48 % à Armentières, 50 % à Tourcoing et 58 % à Saint-Venant. `valeur_lue` de la base a54f69f9a042, `taux_acces` 2025 :
  48 (psup:23133), 50 (psup:23131), 58 (psup:23151). Exact.
- **Écarts de choix, sans erreur relevée** : T9 ne donne pas les taux d'accès que donnait la recette. E12 ne donne pas
  les mentions des admis de la double licence. V-SAN-13.0 donne la liste complète des 14 IFSI là où la recette en donnait
  5 et regroupait les autres. Il attribue aussi à Légifrance « dès cette année, en terminale » et la commission
  d'admission propre à chaque IFSI, là où la recette citait Service-public pour Parcoursup. Ces deux attributions n'ont
  pas été vérifiées contre le texte de l'arrêté : à lire.
- **Forme** : deux tirets longs dans le texte du modèle (E12 et V-SAN-13.0), absents des réponses de la recette. Style
  du modèle, sans lien avec le code servi.

## Deux défauts de MON lanceur, corrigés avant de rejouer

1. **Faux rouge du contrôle d'artefacts** : il exigeait une liste `fiches` non vide. S1 n'en a aucune, ni ici ni dans la
   recette. Le banc s'est arrêté à tort après S1 (`tours_arret_faux_rouge.json`). Le contrôle demande maintenant que la
   clé existe, comme `outils` dans `src/eval/multiversion/artefacts.py` (837f045e). Son témoin (`rejeu.py temoin`) a été
   rejoué sur les deux versions jouées : sur un vrai tour v2s (S1, `temoin_controle_artefacts_v2s.txt`) et sur un tour
   v2r (`temoin_controle_artefacts.txt`). Il reste VERT sur le tour complet et ROUGE sur une réponse vidée, sur une ligne
   de journal absente et sur un fichier absent. Le premier témoin n'avait pas vu ce défaut parce que le tour v2r qu'il
   lisait avait des fiches. Reprise sans rejouer S1 (`--reprendre`).
2. **Identifiant de conversation refusé** : le nom « V-SAN-13.0 » mettait un point dans l'identifiant, et le schéma
   (`src/api/schemas.py`, `^[A-Za-z0-9_-]{8,64}$`) l'a refusé avec un 422, avant tout appel. Il n'y a aucune ligne de
   tour au journal, donc 0 USD dépensé, mais le lanceur avait compté son majorant de 0,30. Ligne archivée à part
   (`tours_422_archive.json`), point remplacé par « _ » (7d2a62a3), tour rejoué seul.

## Ce qui n'est pas établi

- Cinq tours ne mesurent pas la qualité : la recette du 29/10 reste la mesure de la v2s. Ce rejeu montre que la
  combinaison servie (v2s, filets, Scaleway, base P2 au futur chemin) rend des réponses de même fond, avec les mêmes
  chiffres, sur les mêmes fiches.
- S1 et P3 n'ont aucune fiche dans les deux réponses : pour eux, le critère 3 (fiches communes) ne mesure rien. Leurs
  chiffres ont été relus à la main.
- La cause du silence de Scaleway en T9.
