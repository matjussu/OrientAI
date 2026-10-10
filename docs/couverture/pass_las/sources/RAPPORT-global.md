# Accès aux études de santé (PASS / LAS / MMOPK) : cadre réglementaire au 10/10/2026 et réforme 2027

Relevé du 10/10/2026. Dossier : `~/projets/_orientai-ref/sources-pass-las-2026-10-10/global/`.
Règle de lecture : ce qui est entre guillemets a été lu dans la source citée. Ce qui n'a pas été lu est marqué « non vérifié ».

Méthode d'accès, mesurée le 10/10/2026 :
- `curl` sur legifrance.gouv.fr (pages et PDF JORF `/download/pdf?id=...`) : HTTP 403 ; `fetch` lancé depuis la page dans Chrome : 403 aussi. Les textes Légifrance ont donc été lus dans Chrome (rendu de page) et recopiés dans des `.txt` marqués « COPIE NON BRUTE ». Neuf phrases de l'arrêté consolidé ont été revérifiées mot pour mot sur la page en direct (9/9 trouvées) ; une phrase volontairement fausse a servi de témoin négatif (non trouvée).
- Code de l'éducation : fichier XML brut téléchargé avec `curl` sur codes.droit.org (généré depuis l'API Légifrance, `lastup="2026-10-01"`). Les articles ont été extraits par script, pas recopiés à la main. Deux articles (R631-1 et R631-1-1) ont été recoupés sur Légifrance : « VERSION EN VIGUEUR DEPUIS LE 08 JUILLET 2024 », aucune version à venir affichée.
- PDF ministériels (CNESER, dossier de presse) : téléchargés avec `curl` (HTTP 200).

## (a) Tableau des sources

| id | Titre | URL | Date doc | Relevé | Licence (phrase recopiée) | sha256 | Fichier local |
|---|---|---|---|---|---|---|---|
| ARR2019 | Arrêté du 4 novembre 2019 relatif à l'accès aux formations de médecine, de pharmacie, d'odontologie et de maïeutique (consolidé) ; NOR ESRS1930498A ; JORF n°0257 du 5/11/2019 | https://www.legifrance.gouv.fr/loda/id/JORFTEXT000039309386 | 04/11/2019, version consolidée affichée au 10/10/2026 | 10/10/2026 | Légifrance : « Sauf mention contraire, tous les contenus de ce site sont sous licence etalab-2.0 » | 09106c256e13bc5cd6c708cf5fceb2b5a2d97312767e74f28858dd2aad1bb2ac | legifrance-arrete-2019-11-04-consolide-releve-2026-10-10.txt (copie non brute) |
| DEC2019 | Décret n° 2019-1125 du 4 novembre 2019 (version initiale JORF, art. 6 et 7) ; NOR ESRS1930492D ; JORF n°0257 du 5/11/2019 | https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000039309275 | 04/11/2019 | 10/10/2026 | idem Légifrance | c9c65b8fc3f860d02cbd16b0f45437292cbc7eb73d2c14c3352d1c130d0f70c0 | legifrance-decret-2019-1125-jorf-art6-releve-2026-10-10.txt (copie non brute) |
| DEC2024 | Décret n° 2024-747 du 5 juillet 2024 relatif aux conditions et modalités d'admission... ; NOR ESRS2412468D ; JORF n°0160 du 7/07/2024 | https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000049894205 | 05/07/2024 | 10/10/2026 | idem Légifrance | 4ccffb944c1e445698acf52e4d3d786da5a9a6bf88227ab65a50f9df9fe3f291 | legifrance-decret-2024-747-jorf-releve-2026-10-10.txt (copie non brute) |
| DEC2025 | Décret n° 2025-575 du 25 juin 2025 (adaptation pour 2024-2025 et 2025-2026) ; NOR MENS2507978D ; JORF n°0148 du 27/06/2025 | https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000051800476 | 25/06/2025 | 10/10/2026 | idem Légifrance | 7d7f0167bf644be74fe01c30ffd6e5dd28f1212e59dedeae6286d59d15f0c940 | legifrance-decret-2025-575-jorf-releve-2026-10-10.txt (copie non brute) |
| CODE | Code de l'éducation, art. L631-1 et R631-1 à R631-1-12, en vigueur | XML : https://codes.droit.org/payloads/Code%20de%20l%27%C3%A9ducation.xml ; recoupement : https://www.legifrance.gouv.fr/codes/article_lc/LEGIARTI000049907046 et .../LEGIARTI000049907057 | lastup 01/10/2026 (HTTP Last-Modified : 01/10/2026 05:01:39 GMT) | 10/10/2026 | codes.droit.org : « Traitements effectués à partir des données issues de l'API Legifrance » ; « Codes proposés tels quels par l'association droit.org ». Données sources : Légifrance etalab-2.0 | XML : 822d91cd210e273911df0272f44f2c6209185a78e1f6ded9c56736d952c69341 ; extrait : 95b1037a09fa6f77332b6de8b35e3b74892851706c31a31d4ec35a2fd329b54d | code-education-codes-droit-org-lastup-2026-10-01.xml (brut) ; code-education-L631-1-R631-1-extrait-2026-10-01.txt (extrait par script : extract_code_articles.py, sha 82731aa5...) |
| ARR2026MAI | Arrêté du 7 mai 2026 portant modification des modalités de détermination des objectifs... ; NOR SFHH2612939A ; JO du 14/05/2026, texte 18 sur 110 | copie FHF : https://www.fhf.fr/sites/default/files/2026-05/Arr%C3%AAt%C3%A9%20du%207%20mai%202026.pdf ; Légifrance JORFTEXT000054100954 | 07/05/2026 | 10/10/2026 | texte officiel (fac-similé JO), Légifrance etalab-2.0 ; mentions légales FHF non relevées | 126f4bcb303cad571ae28a20de36c59b88837cf92b2b1fb720ae6b9d3bdbda9a | arrete-2026-05-07-objectifs-copie-fhf.pdf (brut) |
| KINE | Arrêté du 17 janvier 2020 relatif à l'admission dans les instituts préparant au DE de masseur-kinésithérapeute (consolidé), NOR SSAH1934314A ; et arrêté modificatif du 11 décembre 2025, NOR SFHH2531817A, JORF n°0297 du 19/12/2025 | https://www.legifrance.gouv.fr/loda/id/JORFTEXT000041429244 ; https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000053051390 | 17/01/2020 ; 11/12/2025 | 10/10/2026 | idem Légifrance | ac8be363c5dbb91bcf3bd19bc0117aea332261ea02df6141208fe6453bd2cbc0 | legifrance-arretes-kine-2020-01-17-consolide-et-2025-12-11-releve-2026-10-10.txt (copie non brute) |
| ONP+REPORT | Arrêté du 13 septembre 2021 (ONP 2021-2025), NOR SSAH2127835A, JORF n°0217 du 17/09/2021 ; Arrêté du 27 juillet 2026 (report de places 2025-2026), NOR ESRS2620358A, JORF n°0182 du 6/08/2026 | https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000044053576 ; https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000054621889 | 13/09/2021 ; 27/07/2026 | 10/10/2026 | idem Légifrance | 10d023d798ee0b7455ca82e8bbe30f2c8b8c30d5a152c956f602817fd03e1afe | legifrance-arrete-onp-2021-09-13-et-arrete-2026-07-27-releve-2026-10-10.txt (copie non brute) |
| CNESER0707 | CNESER, ordre du jour rectificatif et relevé des votes, séance plénière du 7 juillet 2026 | https://www.enseignementsup-recherche.gouv.fr/sites/default/files/2026-07/ODJ_rectificatif_CNESER_7_juillet_2026_V2.pdf ; https://www.enseignementsup-recherche.gouv.fr/sites/default/files/2026-07/RdV_CNESER_du_7_juillet_2026.pdf | 07/07/2026 | 10/10/2026 | MESR (pied de page) : « Sauf mention explicite de propriété intellectuelle détenue par des tiers, les contenus de ce site sont proposés sous [lien] etalab-2.0 » (le texte du lien s'affiche « Science » dans le rendu) | ODJ : 2053186a95b211b513c1ef7dedc94d784bba70f4acbc7c3535cd34eb063cccab ; RdV : b0c77fce03905d899cb2acafa4281ba4b3cb0ef6831da8bccd2932a2539132f1 | cneser-2026-07-07-ordre-du-jour-rectificatif.pdf ; cneser-2026-07-07-releve-des-votes.pdf (PDF scanné, lu en image) |
| CNESER0915 | CNESER, ordre du jour et relevé des votes, séance plénière du 15 septembre 2026 | https://www.enseignementsup-recherche.gouv.fr/sites/default/files/2026-10/Ordre%20du%20Jour%20du%20CNESER%2015%20septembre%202026.pdf ; .../2026-10/Releve%CC%81%20des%20Votes%20du%20CNESER%20du%2015%20septembre%202026.pdf | 15/09/2026 | 10/10/2026 | idem MESR | ODJ : 5c28ae22bccea370261ecb5bbf0f9a4647805e7760e6063fab521336e3879ee4 ; RdV : b8b011e134c7cd304e174513e356cb90cb06af9e25222eb41720a72fccbb7654 | cneser-2026-09-15-ordre-du-jour.pdf ; cneser-2026-09-15-releve-des-votes.pdf |
| DPRENTREE | MESR, Dossier de presse « Rentrée universitaire 2026 », section « Simplifier l'accès aux études de santé » (p. 34-35) | https://www.enseignementsup-recherche.gouv.fr/sites/default/files/2026-09/rentree26_dp_A4_220926_DIGITAL_BD_0.pdf | PDF créé le 22/09/2026 | 10/10/2026 | idem MESR | 217000602b2a4302c54f8fd27a887fdb0b1660e18e12d0ac288fc0e164d816d0 | mesr-dp-rentree-universitaire-2026-sept.pdf (brut) |
| DP0417 | MESR/Santé, Dossier de presse « La réforme de la première année : vers une simplification de l'accès aux études de santé » | page : https://www.enseignementsup-recherche.gouv.fr/fr/la-reforme-de-la-premiere-annee-vers-une-simplification-de-l-acces-aux-etudes-de-sante-101337 (publiée le 20/04/2026) ; URL du PDF non relevée | 17/04/2026 | relevé antérieur (07/10/2026), contexte | idem MESR | 87e80215efae9c4f22460f2a5e170c08f6f5aa1521d00bd16d08e2a1429f4b47 | ../../sources-info-sante-2026-10-07/dp_sante_2027.pdf (non recopié ici) |
| JOURNAL | Journal des recherches (Légifrance, Parcoursup, espace presse MESR, Sénat) avec témoins positifs | voir fichier | 10/10/2026 | 10/10/2026 | production propre | voir `sha256sum` en fin de rapport | journal-recherches-jorf-et-officielles-2026-10-10.txt |
| PRESSE | Presse et sites tiers, cités pour situer, non réutilisés : AEF 753755 (7/07/2026, payant, chapô seul) ; Le Moniteur des pharmacies (29/07/2026) ; Médecin d'Occitanie / APM (2/08/2026) ; Le Quotidien du médecin (30/09/2026, payant, chapô seul) ; Thotis (non daté) ; Sénat, dossier ppl24-868 | URL au § c | divers | 10/10/2026 (WebFetch) | non réutilisés : citations courtes seulement | non téléchargés | aucun |

## (b) Réponses

### Question 1 : état de la réforme au 10/10/2026

**1.1 Aucun texte de mise en oeuvre publié au JORF au 10/10/2026.**
- Mesure : recherches JORF sur Légifrance (journal, N1 à N8). L'index couvre le JO du jour : « JORF n°0237 du 10 octobre 2026 » sort en tête d'une recherche triée par date.
- « portail santé », tous champs : « RESULTATS (0) ».
- Titre « accès aux formations de médecine » : le texte le plus récent est le décret 2025-575 du 25/06/2025. Rien de 2026.
- « études de santé », tous champs : le plus récent est le décret 2026-4 du 5/01/2026, qui porte sur le contrat d'engagement de service public.
- Aucun arrêté d'ONP 2026-2030 et aucun arrêté de sortie des expérimentations au JORF.
- Témoins positifs dans le même instrument :
  - décret 2019-1125 (JORFTEXT000039309275) et arrêté du 4/11/2019 (JORFTEXT000039309386) ;
  - arrêté du 7 mai 2026, trouvé par « objectifs nationaux pluriannuels » ;
  - arrêté du 27 juillet 2026, trouvé par « maïeutique » et « R. 631-1 ».

**1.2 Où en est la procédure.**
- **CNESER du 7/07/2026.** L'ordre du jour inscrit à 10h00 « Formations de santé » :
  - « Décret relatif à l'accès aux formations de médecine, de pharmacie, d'odontologie et de maïeutique » ;
  - « Arrêté relatif à l'accès aux formations de médecine, de pharmacie, d'odontologie et de maïeutique ».
  - Relevé des votes [CNESER0707, p. 1-2] :
    - décret « (amendé) » : 3 pour, 0 contre, 14 abstentions, 44 ne prennent pas part au vote, avis « FAVORABLE » ;
    - arrêté « (amendé) » : 4 pour, 0 contre, 14 abstentions, 46 ne prennent pas part au vote, avis « FAVORABLE ».
  - Sur le décret, deux amendements de la FAGE sont marqués « (non retenu par l'administration) » :
    - remplacer « MPOM » par « MMOP » ;
    - ajouter « masso-kinésithérapie » à l'intitulé.
  - Ces projets correspondent à la réforme : le chapô AEF du 7/07/2026 (12h55) annonce qu'« un projet de décret et un projet d'arrêté à cet effet vont être présentés » pour la « Licence portail santé ». Le contenu des projets n'a pas été lu (non publié) : non vérifié.
- **CNESER du 15/09/2026** [CNESER0915] : « Rapport relatif aux expérimentations autorisées par l'article 39 de loi n° 2013-660 [...] et projet d'arrêté organisant la sortie des expérimentations ». Vote : 36 pour, 0 contre, 0 abstention, 2 ne prennent pas part au vote, « FAVORABLE ». Cet arrêté n'est pas trouvé au JORF.
- **Conseil d'État** : aucune source officielle lue. Un passage « prévu en septembre 2026 » est rapporté par des sites tiers : non vérifié.

**1.3 Annonces officielles postérieures au 17/04/2026.**
- **Dossier de presse de rentrée** [DPRENTREE, p. 34-35], seule annonce ministérielle trouvée entre le 21/04 et le 5/10/2026 dans l'espace presse du MESR. Il confirme le nom et le calendrier :
  - « la création d'une première année de « licence portail santé » » ;
  - « Bloc Santé (24 - 30 ECTS) », « Bloc Disciplinaire (24 - 30 ECTS) », « Bloc Transversal (6 - 12 ECTS) » ;
  - « deux candidatures possibles : en fin de première année et en fin de deuxième année de licence » ;
  - « une passerelle élargie pour les titulaires d'une licence complète, un renforcement des passerelles paramédicales, et une expérimentation pour l'accès aux études de pharmacie » ;
  - « Ces nouveautés entreront en vigueur à la rentrée universitaire 2027 et feront l'objet de nouvelles modalités sur Parcoursup, où il faudra indiquer comme vœu principal « réforme de la première année », avec un sous-vœu disciplinaire. »
  - Ce dossier ne mentionne pas explicitement la kinésithérapie dans la section, ni aucun texte publié.
- **Nom officiel** :
  - « licence portail santé » dans le dossier de presse officiel ;
  - côté Parcoursup, le libellé annoncé du vœu est « réforme de la première année ».
  - Aucun texte réglementaire ne fixe encore le nom : non établi.
- **Calendrier Parcoursup 2027 : non publié au 10/10/2026.** La page https://www.parcoursup.gouv.fr/calendrier affiche « Consultez le calendrier Parcoursup 2026 en 3 étapes » et les dates 2026 seulement.
- **Ce qui est confirmé** : rentrée 2027, trois blocs, deux candidatures (fin L1 et fin L2), passerelles, expérimentation pharmacie, vœu Parcoursup.
- **Ce qui est reporté** : rien d'officiel. Les doyens ont demandé un report (presse, mars et juin 2026) : non vérifié dans une source primaire.
- **Ce qui est modifié par rapport au 17/04** :
  - nom « licence portail santé » ;
  - kiné : le dossier de presse d'avril dit « Kinésithérapie (K), désormais pleinement intégrée », mais les projets examinés le 7/07 restent intitulés « médecine, pharmacie, odontologie et maïeutique », et l'amendement FAGE ajoutant la masso-kinésithérapie est « non retenu par l'administration ». Comment la kiné sera intégrée dans les textes n'est pas établi.

**1.4 Terminales 2026-2027.** Selon les annonces officielles, ils relèvent du nouveau système : Parcoursup début 2027, rentrée 2027, vœu « réforme de la première année » [DPRENTREE]. Ce n'est pas encore établi par un texte réglementaire publié. Le calendrier Parcoursup 2027 n'est pas publié non plus.

**1.5 Dispositions transitoires pour les PASS/LAS 2025-2026 et 2026-2027 : NON TROUVÉES dans une source officielle.**
- Ni le dossier de presse du 17/04 ni celui de rentrée n'en parlent : recherche de « transit », « actuel », « LAS », « PASS » dans les deux PDF.
- Elles relèveraient du décret et de l'arrêté non publiés.
- Thotis attribue au « ministère » des « mesures transitoires » qui permettraient aux étudiants actuels de « conserver leurs droits et postuler en troisième année », sans texte cité : non vérifié.
- À défaut de texte, le droit en vigueur au 10/10/2026 pour ces étudiants reste R631-1 à R631-1-2 et l'arrêté de 2019 (Q2).

### Question 2 : textes en vigueur du système PASS/LAS (applicables en 2026-2027)

Corpus et modifications (lus sauf mention) :
- Décret 2019-1125 du 4/11/2019, NOR ESRS1930492D, JORF n°0257 du 5/11/2019. Modifié par :
  - les décrets 2021-934 du 13/07/2021, 2022-1074 du 29/07/2022 et 2023-537 du 29/06/2023 (titres et JO lus dans la recherche, contenu non lu) ;
  - le décret 2024-747 du 5/07/2024 (lu) ;
  - le décret 2025-575 du 25/06/2025 (lu).
- Arrêté du 4/11/2019, NOR ESRS1930498A, même JO. Modifié par :
  - les arrêtés des 9/11/2020, 4/03/2021 et 22/10/2021 ;
  - l'arrêté du 29/06/2023 (NOR ESRS2314572A, cité par la version consolidée) ;
  - l'arrêté du 5/07/2024 (NOR ESRS2416212A, cité par la version consolidée) ;
  - l'arrêté du 7/05/2026 (NOR SFHH2612939A).

Les règles, avec citations exactes :

- **Deux chances.** R631-1-1 I [CODE] : « Tout candidat peut présenter deux fois sa candidature pour une admission dans les formations de médecine, de pharmacie, d'odontologie ou de maïeutique sous réserve d'avoir validé au moins 60 crédits ECTS supplémentaires lors de sa seconde candidature. » Et : « La condition requise de validation des 60 crédits ECTS supplémentaires lors de la seconde candidature ne s'applique pas aux étudiants ayant déjà préalablement validé 180 crédits ECTS. »
  - L'arrêté, art. 3 II [ARR2019] : « Les deux candidatures prévues au I de l'article R. 631-1-1 s'entendent en tout et pour tout et indépendamment du nombre de formations auxquelles l'étudiant souhaite candidater. »
  - Troisième candidature, R631-1-1 : « Une dérogation permettant une troisième candidature justifiée par une situation exceptionnelle de l'étudiant peut être accordée par le président de l'université [...] ».
  - Plafond des dérogations, arrêté art. 6 : « Ces dérogations sont accordées chaque année dans la limite de 8 % du nombre total de places offertes ».
  - Décompte, arrêté art. 6 : « En cas de non validation des crédits ECTS requis, la candidature n'est pas décomptée. »
- **Le PASS épuise une chance.** R631-1-1 : « L'inscription dans un parcours relevant de la catégorie mentionnée au 2° du I de l'article R. 631-1 épuise une des possibilités de candidature, que l'étudiant ait ou non obtenu 60 crédits ECTS et qu'il ait ou non eu la possibilité de déposer sa candidature [...] ».
- **Pas de redoublement en PASS.** R631-1 III (issu du décret 2024-747) : « Les étudiants inscrits dans une formation relevant du 1° ou du 2° du I qui ne valident pas leur première année peuvent se réorienter ou, pour les étudiants inscrits dans une formation relevant du 1° du I, demander un redoublement. »
  - Suite : « Cette réorientation ou ce redoublement ne peut être effectué au sein d'une première année d'un des parcours de formation mentionnés aux 1° et 2° du I. Le redoublement est effectué au sein de la mention de licence correspondante sans possibilité de suivre ni de valider les crédits ECTS relevant du domaine de la santé. »
  - Et : « Ces étudiants ne peuvent pas déposer une candidature [...] à la fin de cette année de réorientation ou de redoublement. »
  - Repère : 1° = licence (LAS), 2° = année spéciale (PASS), 3° = paramédical d'au moins 3 ans.
- **Crédits.** R631-1-1 I : « les étudiants ayant respectivement validé au moins 60 ou 120 crédits [...] au cours d'un des parcours de formation antérieurs définis aux 1°, 2° et 3° ».
  - Date d'appréciation : « Pour les parcours de formation mentionnés aux 1° et 3° du I de l'article R. 631-1, la condition de validation des crédits ECTS requis est appréciée à la date de publication des résultats de l'étudiant en fin d'année universitaire. »
  - Crédits santé : « Les candidats doivent avoir obtenu au moins 10 crédits ECTS dans des unités d'enseignement relevant du domaine de la santé. »
  - 180 ECTS : voir « Deux chances » ci-dessus.
  - Places réservées, arrêté art. 7 : « Au moins 30 % des places sont réservées à des étudiants ayant validé au plus 60 crédits ECTS [...] » ; « Au moins 30 % des places sont réservées à des étudiants ayant validé au moins 120 crédits ECTS. » ; « Au plus 50 % des places sont attribuées à des étudiants inscrits dans une même formation [...] » ; « Au moins 5 % des places sont réservées à des étudiants présentant leur candidature au titre du II de l'article R. 631-1 ».
- **Majeure / mineure.**
  - Arrêté art. 2 I : « L'offre de formation peut notamment être organisée sous la forme de majeures-mineures. »
  - PASS, art. 3 I : « au moins 30 crédits ECTS relevant du domaine de la santé incluant les 10 crédits ECTS [...] ; au moins 10 crédits ECTS dans des unités d'enseignement disciplinaires au choix de l'étudiant [...] ; un module d'anglais ».
  - LAS, art. 1 II : « au moins 10 crédits [...] dans des unités d'enseignement relevant du domaine de la santé ».
- **Épreuves.** R631-1-2 : deux groupes d'épreuves.
  - Second groupe : « Les épreuves du second groupe sont des épreuves orales, dont [...] la nature et le nombre, compris entre deux et quatre, sont arrêtés par chaque université. »
  - Pondération : « Les résultats des épreuves du second groupe correspondent à 30 % de la note globale [...]. Une variation de cette pondération peut être prévue par les universités, dans la limite de 5 %. »
  - Admis directs, arrêté art. 11 II : « Le pourcentage de candidats admis directement à l'issue du premier groupe d'épreuves ne peut excéder 50 % du nombre de places offertes ».
  - Durée, art. 12 I : « Chaque épreuve dure dix minutes, hors temps de préparation. »
  - Seconde chance en PASS, art. 3 III : « Un dispositif de seconde chance [...] est mis en œuvre pour les étudiants inscrits dans les formations relevant du 2° [...]. Ces étudiants ne peuvent pas se présenter aux épreuves d'admission mentionnées aux articles 11 et 12. »
- **Poursuite en LAS 2 après un PASS validé sans admission.** R631-1 I : « Les universités proposent aux candidats ayant validé le parcours de formation mentionné au 2°, mais ne poursuivant pas en deuxième année d'une formation de médecine, de pharmacie, d'odontologie ou de maïeutique, une poursuite d'études dans un ou plusieurs parcours de formation relevant du 1°. Cette poursuite d'études est proposée dans la mention suivie lors du parcours de formation antérieur, sous réserve des capacités d'accueil de l'université. »
  - PASS non validé : « Les candidats n'ayant pas validé ou n'ayant validé que partiellement le parcours de formation mentionné au 2° participent à la procédure nationale de préinscription [...] ».
- **Condition de validation** : validation de l'année avec 60 ou 120 ECTS (R631-1-1, ci-dessus) et réussite aux épreuves (L631-1, Q3). Aucune note plancher n'est fixée par le décret ou l'arrêté : le jury « fixe les notes minimales » (R631-1-2 1°).
- **Report des places non pourvues** (2024-2025 et 2025-2026) : décret 2025-575 art. 1, qui remplace les années aux V et VI de l'art. 6 du décret 2019-1125. Application : arrêté du 27/07/2026 (9 universités pour le V, 2 pour le VI).
  - Les V et VI de l'art. 6 dans leur rédaction consolidée n'ont pas été lus.
  - Aucun décret d'adaptation pour 2026-2027 n'a été trouvé au JORF.
- **Kinésithérapie.** Arrêté du 17/01/2020 consolidé (en vigueur depuis le 20/12/2025), art. 1 I : « Peuvent être admis en deuxième année d'études en vue de l'obtention du diplôme d'Etat de masseur-kinésithérapeute, dans la limite des places autorisées : 1° Les étudiants ayant validé une première année universitaire d'une formation du premier cycle [...] telle que définie au 1° de l'article R. 631-1 [...] ; 2° Les étudiants ayant validé une année de formation [...] telle que définie au 2° de l'article R. 631-1 ».
  - Art. 2 : « la possibilité pour des étudiants ayant validé 60 crédits ECTS supplémentaires de pouvoir présenter une seconde candidature » ; « Le nombre total d'étudiants admis au titre du I-2° de l'article 1er ne peut excéder 50 % du nombre de places autorisé par institut de formation. »
  - Le passage de « première année » à « deuxième année » vient de l'arrêté du 11/12/2025, NOR SFHH2531817A.
  - La kiné n'entre pas dans L631-1 (MMOP) ; la passerelle paramédicale de R631-1 est faite « à l'exception de la profession de masseur-kinésithérapeute ».
- **Objectifs nationaux pluriannuels (ONP).**
  - Arrêté du 13/09/2021, NOR SSAH2127835A, art. 1 : « pour la période 2021-2025, sont définis à 81 055 » ; art. 2 : médecine 51 505, pharmacie 17 065, odontologie 7 265, maïeutique 5 220.
  - L'arrêté du 7/05/2026 modifie la méthode (art. 14 de l'arrêté de 2019) : « Cette proposition, qui constitue un seuil minimal, » et ONP « constituant des seuils minimaux ».
  - **ONP 2026-2030 : aucun arrêté trouvé au JORF au 10/10/2026.**

### Question 3 : code de l'éducation en vigueur

Source : extrait par script [CODE]. Articles R recoupés sur Légifrance.

- **L631-1** (modifié par la loi n° 2025-580 du 27 juin 2025, art. 1 ; attribut de date du XML : 2026-01-24, date de vigueur non vérifiée sur Légifrance) :
  - « L'admission en deuxième ou en troisième année du premier cycle des formations de médecine, de pharmacie, d'odontologie et de maïeutique est subordonnée à la validation d'un parcours de formation antérieur dans l'enseignement supérieur et à la réussite à des épreuves, qui sont déterminées par décret en Conseil d'Etat. »
  - « Ces modalités d'admission garantissent la diversité des parcours des étudiants. »
  - « Les objectifs pluriannuels d'admission en première année du deuxième cycle sont définis au regard d'objectifs nationaux pluriannuels relatifs au nombre de professionnels à former établis par l'Etat [...] ».
  - Le II renvoie à un décret en Conseil d'État pour « 1° La nature des parcours de formation [...] ; 2° Les conditions et modalités d'admission ou de réorientation [...] ».
  - Conséquence : une réforme du parcours d'accès passe par un décret en Conseil d'État, ce qui explique le décret examiné au CNESER le 7/07/2026.
- **R631-1** (version du décret 2024-747, en vigueur depuis le 08/07/2024) :
  - catégories 1° (licence), 2° (année spéciale = PASS), 3° (paramédical) ;
  - « Chaque université dispensant des formations de médecine, de pharmacie, d'odontologie ou de maïeutique doit proposer pour chacune d'elles un accès par au moins deux formations, dont au moins une formation mentionnée au 1°. » ;
  - poursuite PASS vers LAS 2 et III (redoublement, réorientation) : cités en Q2.
- **R631-1-1** (version du décret 2024-747) : deux candidatures, 60/120/180 ECTS, 10 ECTS santé, épuisement par le PASS, dérogation de 3e chance, plafond de 50 % par parcours. Cités en Q2.
- **R631-1-2** (version du décret 2024-747) : premier groupe d'épreuves (au choix des universités, admis directs plafonnés par arrêté) ; second groupe oral de 2 à 4 épreuves, 30 % ± 5 % ; liste principale et liste complémentaire. Cités en Q2.
- **R631-1-3** (décret 2019-1125) : la passerelle (II de R631-1) a ses propres deux candidatures : « Tout étudiant peut présenter à deux reprises sa candidature [...] » ; « Les candidatures déposées dans le cadre de cette procédure ne s'imputent pas sur le nombre de candidatures défini au I de l'article R. 631-1-1. »
- **R631-1-4 à R631-1-12** : extraits dans le fichier, non analysés ici. R631-1-6 porte sur les objectifs et les capacités d'accueil, les suivants sur le service de santé des armées et les diplômes étrangers.

## (c) Non trouvé / non vérifié

Où j'ai cherché : voir `journal-recherches-jorf-et-officielles-2026-10-10.txt`.
- Légifrance JORF : 8 requêtes négatives et 4 témoins positifs ; index frais au JO du 10/10/2026.
- Parcoursup : accueil et calendrier.
- Espace presse du MESR : pages 0 à 5, avec un témoin positif (le dossier de presse du 20/04/2026 est bien retrouvé par le même filtre).
- CNESER : séances 2026.
- Sénat : dossier ppl24-868.
- Web : recherches générales et presse.

Ce qui n'a pas été trouvé :
1. Décret et arrêté de la « licence portail santé » au JORF : NON PUBLIÉS au 10/10/2026, d'après les témoins positifs ci-dessus. Contenu des projets du 7/07/2026 : non lu.
2. Avis du Conseil d'État sur le projet de décret : non trouvé.
3. Calendrier Parcoursup 2027 : non publié. La page officielle affiche encore 2026.
4. Dispositions transitoires pour les PASS/LAS 2025-2026 et 2026-2027 : aucune source officielle. Seule mention : Thotis, sans texte cité, non vérifié.
5. ONP 2026-2030 : aucun arrêté au JORF. Des avis régionaux de CRSA (Bretagne, Grand Est) apparaissent en recherche web, non téléchargés.
6. Arrêté de sortie des expérimentations (vote CNESER du 15/09/2026) : non trouvé au JORF.
7. Proposition de loi « relative aux formations en santé » (Sénat ppl24-868) :
   - la page Sénat la donne adoptée au Sénat le 20/10/2025 et transmise à l'AN le 21/10/2025 (« Texte n° 1981 transmis à l'Assemblée nationale le 21 octobre 2025 ») ;
   - sa fiche « loi en clair » indique que « la voie d'accès unique aux études de santé doit entrer en vigueur au plus tard le 1er septembre 2027 » ;
   - aucune loi correspondante au JORF (« études de santé » : rien après le 5/01/2026) ;
   - état côté AN : non vérifié sur le site de l'AN.
8. Contenu des décrets 2021-934, 2022-1074 et 2023-537 et des arrêtés modificatifs 2020-2021 : non lus (titres et JO seulement).
9. Version consolidée des V et VI de l'art. 6 du décret 2019-1125 : non lue.
10. Date JORF de la version initiale de l'arrêté kiné du 17/01/2020 : non relevée.
11. Mentions légales du site de la FHF (copie de l'arrêté du 7/05/2026) : non relevées. Le texte lui-même est un fac-similé du JO.

Témoin positif principal, même type de recherche que la négative : titre « accès aux formations de médecine » sur le JORF. La même requête rend bien le décret n° 2019-1125 (JORFTEXT000039309275, NOR ESRS1930492D) et l'arrêté du 4/11/2019 (NOR ESRS1930498A).

Piège observé : le décret 2024-747 porte un titre différent et échappe à cette requête. Les requêtes N1, N3, N4, N5 et N6 couvrent ce cas pour un futur décret au titre différent.

## Empreintes finales (sha256sum, 10/10/2026)

Le journal des recherches a reçu un ajout après le premier calcul (journal MESR espace presse) ; empreinte à jour :

- journal-recherches-jorf-et-officielles-2026-10-10.txt : 924eff08f8ebd58accdba8d192c8a8160bad317dce2f7f4c112b31e9ed494c39
- extract_code_articles.py : 82731aa5488092e15f62248ee0050bd5f697bc3c64b47a31d219071e61430bb5
