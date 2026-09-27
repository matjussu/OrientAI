# Livraison des sources de l'étape 6 (Jarvis, 27/09/2026)

Contrat : `docs/cerveau/etape6/CONTRAT-etape6.md` v1 (sections 2, 2.1, 3). Relevé du 27/09 entre 00h35 et 02h10 UTC.

## Contenu

- `data/procedures/` : `sources.json` (91 sources), `sections.jsonl` (306 sections), `copies/` (91 copies texte).
  À copier tel quel dans le dépôt, sans rien réécrire.
- `verifie.py` : contrôle de la livraison (extrait mot pour mot dans sa copie, empreinte, licence de la liste autorisée,
  ids, livraison non vide). `python3 verifie.py data/procedures` rend 0 erreur ; `--sabotage texte|empreinte|licence`
  fait échouer chacun des trois contrôles (code 1, vérifié).
- `non_trouvees.jsonl` : 21 questions-types non couvertes, avec la raison et les pages consultées. Elles restent
  renvoyées (section 2) ; à reporter au gate G6 (passage en « hors corpus » par amendement daté, section 6).
- `licences.json` : licence de chaque domaine, lue sur la page (pied de page ou mentions légales).
- `CURATION.md` : ce que j'ai retiré ou requalifié après le relevé, et pourquoi.

## Répartition

| thème | sections | | thème | sections |
|---|---|---|---|---|
| T1 Parcoursup | 33 | | T6 réorientation | 19 |
| T2 MonMaster | 47 | | T7 aides | 39 |
| T3 admission | 27 | | T8 césure | 19 |
| T4 santé | 53 | | T9 droits | 21 |
| T5 diplômes | 48 | | | |

Organismes : Service-public.fr 21 sources, Légifrance 37, Ministère de l'Enseignement supérieur 10, Parcoursup 11,
MonMaster 9, Ministère de l'Éducation nationale 3. Licences : 54 Licence Ouverte Etalab 2.0, 37 textes officiels.
**Exclus pour licence** : Onisep et France compétences (reproduction soumise à autorisation), etudiant.gouv.fr,
messervices.etudiant.gouv.fr, agence Erasmus+ (aucune mention etalab), devenirenseignant.gouv.fr (injoignable).

Statuts : 297 `en_vigueur`, 9 `annonce` (réforme santé rentrée 2027 : 7 ; licence professorat des écoles « dès la
rentrée 2026 », page du 28/03/2025 non confirmée par une page de 2026 ; dispense d'admissibilité CRPE à partir de la
session 2028).

## Ce qu'il faut savoir avant d'écrire les faits du gate G6

1. **Aucune section ne décrit la campagne 2027** : calendriers Parcoursup, MonMaster, DSE, Crous et aide à la mobilité
   2027 non publiés au 27/09 (choix E6-1). Les règles Parcoursup et MonMaster retenues sont celles des pages de la
   session 2026 **sans leurs dates**, appuyées quand c'est possible par le décret (D612-1-10 à -14 en vigueur) ; leur
   reconduction en 2027 est supposée. Toutes ces sections ont `date_reverification` = 2026-12-15, pour être revérifiées
   à la publication du calendrier 2027.
2. **Réforme santé 2027** : statut `annonce`. Au 27/09, aucun texte d'application au Journal officiel (R631-1 en vigueur
   au 27/09, dernière modification décret 2024-747 ; arrêté du 04/11/2019, données du 15/05/2026). Cohérent avec le
   concept `reforme_sante_2027` de la base (section 2.1).
3. **Divergences entre sources, les deux extraits sont livrés, le texte réglementaire fait foi** :
   - césure en première année : service-public F33072 (23/01/2025) « au moment de la saisie et de la confirmation de vos
     vœux » ; Code de l'éducation D611-15 « une fois qu'il a accepté la proposition » ;
   - pharmacie : l'arrêté de 2013 dit « troisième cycle court de deux semestres » ; D633, applicable en 2026-2027, parle
     d'un DES court d'un an ;
   - délais de réponse Parcoursup : service-public F23476 (janvier 2026) dit 1 jour, Parcoursup 2 jours. **Seule la
     liste des publics a été tirée de F23476**, pas les délais.
4. **Pages anciennes gardées** (passages toujours valables seulement) : ESR licence (2018), établissements privés
   (2019), PASS/LAS (2021, parle de « MPOM », sans la kinésithérapie), service-public F2326 (2024), F33072 et F378
   (janvier 2025).
5. **Relevé** : toutes les copies sont dépliées (accordéons et cas « Choisissez votre cas » compris) sauf 9 copies
   Légifrance et circulaires ESR du groupe T7-T9 relevées en mode `windows` avant le correctif : relevé de contrôle
   déplié fait sur les 9, toutes les bornes y sont retrouvées (la différence de longueur est la navigation Légifrance).
   `url_finale` égale à `url` pour les 91 sources.
6. **Contrôle en ligne (Jarvis)** : 6 sections tirées au hasard (graine 20260927), page relevée à nouveau à 02h10Z :
   6/6 extraits retrouvés mot pour mot ; témoin (extrait altéré) 0/6. Ton contrôle manuel de 5 sections (ADR-026) reste
   à faire le jour de l'intégration.
