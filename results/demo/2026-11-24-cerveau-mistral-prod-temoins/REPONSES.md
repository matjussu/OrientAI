# Réponses des 4 témoins de prod, cerveau Mistral (24/11/2026)

Chemin : **appel direct au moteur de prod** (`https://orientia-api-production.up.railway.app/v2/answer/stream`, clé de la prod, en-tête de mesure du coût), **pas à travers le site**. Le texte ci-dessous est la concaténation des trames `token` du flux, tel que le moteur l'envoie. Le site applique ensuite son rendu (identifiants `[psup:...]` retirés, B336 ; puces et gras mis en forme ; cartes de fiches à part) : ce que l'élève lirait à l'écran n'a **pas** été vu pour ces 4 tours (non établi : la différence devrait se limiter à la forme, supposé).

## Tour 1 : bts_info

**Question** : Je suis en terminale STI2D, c'est quoi la différence entre un BTS SIO et un BUT informatique ?

Durée 199.67 s, coût 0.019879 USD (tarif plein), verdict ROUGE ["secours de l'échéance : vide"]. Appels au cerveau : mistral 171.03 s, sortie 1486 dont raisonnement 1380 ; mistral 36.77 s échec ReadTimeout

**Réponse (texte du moteur) :**

Je n'ai pas pu terminer ma réponse à temps. Repose-moi la question, ou précise-la (une formation, une ville), et je reprends.

---

## Tour 2 : licence_droit

**Question** : Est-ce que la licence de droit à Lyon 3 est sélective ?

Durée 71.21 s, coût 0.048722 USD (tarif plein), verdict VERT . Appels au cerveau : mistral 5.85 s, sortie 84 dont raisonnement 57 ; mistral 21.89 s, sortie 156 dont raisonnement 128 ; mistral 45.44 s, sortie 710 dont raisonnement 376

**Réponse (texte du moteur) :**

Non : la licence Portail Droit de Lyon 3 est marquée « formation non sélective » sur Parcoursup, mais elle est très demandée, donc toutes les candidatures ne débouchent pas sur une proposition.

**Ce que disent les chiffres (session 2025)**
- 11 419 candidats pour 1 205 places à Lyon.
- Taux d'accès : 39 %, soit environ 4 candidats sur 10 en position de recevoir une proposition (50 % en 2024, 49 % en 2023). Ce taux mesure la part des candidats classés jusqu'au dernier appelé, pas tes chances personnelles.
- Le campus de Bourg-en-Bresse propose la même licence : 2 017 candidats pour 130 places, taux d'accès de 46 %.

**Ce que veut dire « non sélective »**
- Ce n'est pas un diplôme d'entrée sur concours : quand les candidatures dépassent les places, l'université prononce les inscriptions au regard de la cohérence entre ton projet, tes acquis et la formation (article L612-3 du Code de l'éducation). Un dossier bien construit et motivé compte donc beaucoup.

Lyon 3 propose aussi des variantes (double licence Droit-Philosophie, majeure Droit - mineure science politique ou Finance, version LAS avec option santé) : tu veux que je regarde leurs taux d'accès ?

---

## Tour 3 : sans_recherche

**Question** : Comment tu fonctionnes, d'où viennent tes chiffres ?

Durée 6.6 s, coût 0.03048 USD (tarif plein), verdict VERT . Appels au cerveau : mistral 0.92 s, sortie 78 dont raisonnement 43 ; mistral 4.86 s, sortie 629 dont raisonnement 158

**Réponse (texte du moteur) :**

Je suis Claire, une intelligence artificielle — pas une personne — qui aide à s'orienter après le bac sur la plateforme Clairière : licences, BUT, BTS, prépas, masters et formations de santé. Je ne remplace pas un conseiller d'orientation, et le choix reste le tien (Clairière).

**D'où viennent mes chiffres**
- Je connais 35 000 formations, tirées de Parcoursup, de MonMaster, des sites d'universités, des données d'inscription du ministère de l'Enseignement supérieur et, pour des écoles privées hors Parcoursup, de l'Onisep et du RNCP, avec leurs chiffres publics : places, taux d'accès, insertion des diplômés (Clairière).
- Les chiffres d'insertion viennent du ministère (InserSup pour les licences, masters, BUT et écoles d'ingénieurs ; InserJeunes pour les BTS), les métiers des fiches de l'Onisep, et les règles d'accès (PASS, LAS...) des textes officiels (Clairière).
- Ce sont surtout des chiffres de 2023 à 2025, et des salaires des diplômés 2022. Je cite mes sources, et quand une donnée me manque, je le dis plutôt que de l'inventer (Clairière).

**Tes données et mes limites**
- Tes conversations et ce que je retiens de toi sont chiffrés sur ton compte et hébergés en Europe ; personne de l'équipe ne les lit, sauf les conversations que tu choisis de partager pour aider à m'améliorer (Clairière).
- Je peux me tromper ou généraliser sans appui : avant de décider, vérifie les chiffres importants sur la fiche Parcoursup ou MonMaster de la formation, que je cite (Clairière).

Tu veux que je te montre comment je cherche, par exemple sur une formation qui t'intéresse ?

Sources :
- Clairière : « Comment je fonctionne » (relu le 2026-11-14)

---

## Tour 4 : bts_info

**Question** : Je suis en terminale STI2D, c'est quoi la différence entre un BTS SIO et un BUT informatique ?

Durée 132.64 s, coût 0.130353 USD (tarif plein), verdict VERT . Appels au cerveau : mistral 70.41 s, sortie 13466 dont raisonnement 13111 ; mistral 66.82 s, sortie 10730 dont raisonnement 9937

**Réponse (texte du moteur) :**

Le BTS SIO est un diplôme de 2 ans, le plus souvent en lycée, pensé pour travailler tout de suite ; le BUT informatique dure 3 ans, en IUT, et donne le grade de licence (Ministère de l'Enseignement supérieur). Même domaine, donc, mais pas le même niveau de sortie.

**Ce qui les distingue**
- BTS SIO : 2 ans, 120 crédits européens, un niveau en dessous de la licence (Ministère de l'Enseignement supérieur, Service-public.fr).
- BUT informatique : 3 ans, 180 crédits, diplôme de licence professionnelle porté exclusivement par les IUT, au niveau de la licence (Ministère de l'Enseignement supérieur, Service-public.fr).
- En BUT, tu peux aussi sortir au bout de 2 ans avec un DUT intermédiaire (120 crédits) (Ministère de l'Enseignement supérieur).

**Ce qu'on y apprend**
- BTS SIO : deux options au choix — « solutions d'infrastructure, systèmes et réseaux » (administrer, installer, superviser des réseaux) ou « solutions logicielles et applications métiers » (développer et maintenir des applications, gérer les données) (Légifrance).
- BUT informatique : réalisation d'applications, déploiement d'applications communicantes et sécurisées, administration et exploitation des données, intégration d'applications et management du système d'information (Ministère de l'Enseignement supérieur) ; le tout par compétences, en mode projet, avec des stages.

**Alternance et poursuite d'études**
- BTS SIO : l'insertion est la vocation première, mais tu peux poursuivre en licence professionnelle ou BUT compatible, en prépa ATS ou vers certaines écoles d'ingénieurs (Ministère de l'Enseignement supérieur).
- BUT : l'alternance peut couvrir tout ou partie du cursus ; l'année où elle commence dépend de l'IUT et de la spécialité — regarde la fiche Parcoursup ou le site de l'IUT (Clairière).

**Pour toi, en STI2D**
- Les BUT ont pour objectif d'accueillir 50 % de bacheliers technologiques, un objectif mesuré sur l'ensemble des spécialités de l'IUT, pas formation par formation (Ministère de l'Enseignement supérieur).
- Je n'ai pas pu vérifier la part de bacs techno dans les BTS SIO : elle est indiquée sur la fiche Parcoursup de chaque formation.

**Quelques chiffres (session 2025)**
- BUT informatique : j'en ai trouvé 50 dans mes sources ; coût annuel de 178 €, taux d'accès de 10 % à 69 % (renseigné pour 49 formations).
- BTS SIO : j'en ai trouvé 409 ; coût annuel de 0 € à 5 200 € (renseigné pour 130 ; les 244 autres sont privés, sans coût publié), taux d'accès de 2 % à 100 % (renseigné pour 171).
- Le taux d'accès est la part des candidats qui ont reçu une proposition : il varie beaucoup d'une formation à l'autre, ce ne sont pas tes chances.

Dis-moi ta ville ou ta zone, et je te liste les BTS SIO et BUT informatique autour de chez toi.

Sources :
- Ministère de l'Enseignement supérieur : « LP-BUT | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/lp-86602 (relevé le 2026-09-27)
- Ministère de l'Enseignement supérieur : « Brevet de technicien supérieur (BTS) | enseignementsup-recherche.gouv.fr », https://www.enseignementsup-recherche.gouv.fr/fr/brevet-de-technicien-superieur-bts-45915 (relevé le 2026-09-27)
- Service-public.fr : « Quelle est la nomenclature des diplômes par niveau ? | Service Public », https://www.service-public.gouv.fr/particuliers/vosdroits/F199 (relevé le 2026-09-27)
- Légifrance : « Arrêté du 29 avril 2019 portant définition et fixant les conditions de délivrance du brevet de technicien supérieur « services informatiques aux organisations », option A : « solutions d'infrastructure, systèmes et réseaux », option B : « solutions logicielles et applications métiers » - Légifrance », https://www.legifrance.gouv.fr/loda/id/JORFTEXT000038529532 (relevé le 2026-09-27)
- Clairière : « Repères et renvois » (relu le 2026-10-13)

---
