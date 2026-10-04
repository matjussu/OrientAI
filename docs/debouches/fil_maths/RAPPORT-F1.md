# Fil des maths, marche F1 : rapport (04/10/2026)

Ordre 2026-10-04-1315 (Jarvis). Plan : `~/projets/_orientai-ref/fil-maths/PLAN-fil-des-maths.md` (hors dépôt), décisions
de Matteo F0-1 à F0-5 (11355). Contrat : `docs/debouches/CONTRAT-donnees-debouches.md` v1.5, section 17.
**Rien en prod, rien de lu par le cerveau** : F1 met les liens dans la base, F2 les fera lire.

## 1. Ce qui est construit

Base F1 : fichier `f9ac61bd1cc8`, empreinte canonique `4355ed79d43b` (avant, la prod : `43bd6039c36d` /
`204770a60d9b`). Comptes écrits par la construction dans `meta.fil_maths` (copie : `mesures/comptes.json`).

| Quoi | Nombre | Statut |
|---|---|---|
| Périmètre : licences et masters rangés « Maths » | 165 licences, 180 masters | |
| Licence vers sa mention nationale | 165 | `exact_code` |
| Master vers sa mention nationale | 180 | `exact_code` |
| Compatibilités licence vers master (annexe 2026) | 768 : 762 recopiées du texte, 6 par l'alias MIASHS | `exact_code` ; alias `propose` |
| Double licence vers sa seconde mention | 42, sur 39 fiches | `propose` (règle à valider) |
| Master vers sa ligne d'insertion InserSup | 172 sur 180 (8 sans ligne), dont 137 avec un taux | `propose` (règle 11.5 à valider) |

Vue `lien_lu` : seuls les liens `exact_code` ou `valide` d'une source ouverte. Aujourd'hui elle rend 762
compatibilités et 345 liens fiche vers mention ; la licence Mathématiques y atteint 24 mentions de master sur 25 (la
25e, MIASHS, attend l'alias).

## 2. Preuves (0 appel payant)

- **Identité** (`mesures/preuve.json`) : ancien code (main) sur l'ancienne base contre nouveau code sur la base F1,
  3 945 fiches, 27 711 sorties (lire_fiche, comparer, trames, `/v2/fiches`, recherches) : **27 711 identiques, 0
  écart**. Témoin positif : un rattachement d'insertion passé `valide` dans une copie fait 4 écarts sur 1 fiche
  (mm:1501103J3WM1). La comparaison voit donc un lien rendu ; elle n'en voit aucun aujourd'hui.
- **Reproduction** : la base de main reconstruite dans une copie jetable redonne `43bd6039c36d` à l'octet (le fichier
  de la prod) ; la base F1 construite deux fois redonne `f9ac61bd1cc8`. Piège mesuré : la table `meta` inscrit le
  chemin absolu du corpus, donc construire depuis un autre dossier change le fichier, pas l'empreinte.
- **Sabotages** (`mesures/sabotages.json`) : la construction complète échoue (code 1) sous chacun des 6 sabotages du
  fil, sur son contrôle cible ; sans sabotage, elle passe (code 0).

| Sabotage | Ce qu'il casse | Contrôle qui arrête |
|---|---|---|
| `fil_statut` (S5 étendu) | la vue rend un lien `propose` | T-FIL-STATUT |
| `fil_licence` (S15 étendu) | source de l'annexe « non établie » rendue | T-FIL-LICENCE |
| `fil_relecteur` (S6 étendu) | compatibilité `valide` sans relecteur | T-RELECTEUR, T-FIL-RELUE |
| `fil_hors_texte` (S18) | licence Mathématiques vers master Droit public, absent du texte | T-FIL-TEXTE |
| `fil_relu_sans_regle` (S19) | rattachement d'insertion `valide` sans que sa règle le soit | T-FIL-RELUE, T-RESUME |
| `fil_niveau` (S20) | un master relié à une mention de licence | T-FIL-NIVEAU |

- Tests : `tests/test_fil_maths.py` et `tests/test_socle_debouches.py`, 46 réussis sur la base F1.

## 3. Ce que Matteo valide

Échantillons tirés par graine (20261004), lisibles sans code : `echantillons/ECHANTILLONS.md` (CSV à côté).

1. **Échantillon 1, licence vers master (30 fiches sur 165)** : la règle « recopier l'annexe » (P6, validation par
   règle).
2. **Échantillon 2, doubles licences (30 liens sur 42)** : la règle de la seconde mention. Cas à part signalé dans la
   page : 3 fiches Paris-Saclay (« Licence Double-Diplôme ») dont la mention est déjà une mention composée de l'annexe
   (« Economie, mathématiques »...). La règle leur ajoute en plus les deux mentions simples (6 liens). Reco : tant que
   personne n'a vérifié qu'elles délivrent les deux licences simples, retirer ces 6 liens (refus plutôt que choix).
3. **Échantillon 3, insertion des masters (30 sur 172, au moins un par mention)** : la règle 11.5.
4. **Table d'alias en entier (2 graphies MIASHS)**.

**Question F1-1 (point 5 de l'ordre : masters et T-DOMAINE).** Si la règle 11.5 est validée, 30 des 172 masters
seraient refusés par T-DOMAINE, et la construction s'arrête (refus fermé, test `test_masters_valides_gardent_t_domaine`).
Raison mesurée : la table de concordance des domaines n'a pas de ligne pour deux disciplines InserSup.

- « Mathématiques appliquées et sciences sociales » (16 masters MIASHS, domaine de la base `sciences_fondamentales`),
  ex. mm:2200124K2NXB, MIASHS, Université Lumière Lyon 2.
- « Mathématique et informatique » (14 masters, domaine `informatique`), ex. mm:1501713XBFX5, Calcul haute performance,
  Université Paris-Saclay ; mm:1502922LQIGV, Traitement du signal et des images, Université du Littoral.

Options :
- **A (reco)** : ajouter ces deux lignes de concordance, écrites et relues. T-DOMAINE reste entier, les 30 masters
  passent, T-COHERENCE vérifie toujours la mention et l'établissement.
- B : passer les masters au grain de la mention et relâcher T-DOMAINE pour eux, T-COHERENCE seul garde. Plus large :
  tout master futur en hériterait sans ligne relue. C'était l'option de mon point 1 (13:18) ; je la retire au profit de A,
  plus étroite.
- C : ne rien ajouter ; valider la règle 11.5 impose alors d'en exclure ces 30 masters.

## 4. Limites et dette

- Rien ne lit encore `lien_lu` ni les mentions nationales : F2 (outil `suites`, filtre `domaines`) sur branche.
- Le sabotage « suite nommée dans la réponse sans résultat d'outil » du plan concerne le vérificateur du cerveau : il
  est reporté à F2.
- Renouvellement annuel de l'annexe (F0-1) : chantier futur, écrit au contrat 17.7.
- Contrôle de la population diplômée des masters (11.5, point 3) : pas faisable avec le brut du dépôt.
- La raison affichée d'un master sans insertion (« non collectée ») n'est plus exacte : à remplacer au lot d'affichage.
- `meta` inscrit le chemin absolu du corpus : l'empreinte de fichier dépend du dossier de construction.
