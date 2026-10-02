# Liens d'insertion à relire (socle débouchés, 02/10/2026)

Généré par `docs/debouches/socle/relecture.py` depuis la base construite. Ces liens sont en statut « propose » : leur insertion n'est plus montrée tant qu'ils ne sont pas relus (Q8 validée : relire avant la migration ; aucune prod avant la relecture). Pour chacun, une décision : **valide** (le chiffre décrit bien cette formation, avec le libellé de la mention) ou **rejete** (motif). Elle s'écrit dans `data/reference/debouches/liens_releves.csv`. Les colonnes « décision » du CSV voisin sont là pour ça.

20 liens : 15 doubles diplômes (règle 10.3 du contrat), 13 avec une discipline non concordante (axe domaine, D5), certains les deux.

## 1. psup:14513 : Licence - Double diplôme - Licence Economie et gestion - Double diplôme Licence Informatique et management et Diplôme universitaire Innovation et cybersécurité

- Établissement : Université Paris- Est-Créteil Val de Marne - UPEC (Paris 12) ; type licence, domaine dans la base « cyber » ; mention de la fiche : mention Economie et gestion
- Ligne InserSup reliée : ECONOMIE ET GESTION (Université Paris-Est Créteil) (discipline « Pluridisciplinaire sciences économiques et gestion »), promotion 2024
- Chiffres qu'elle portait : emploi salarié en France à 12 mois 42.86 % ; 28 sortants, 261 poursuivants
- Pourquoi douteux : intitule_double_diplome : intitulé de double diplôme : la ligne de source ne décrit peut-être qu'une des deux mentions ; discipline_non_concordante : discipline de la source « Pluridisciplinaire sciences économiques et gestion » non concordante avec le domaine « cyber » de la fiche
- Constat : double diplôme licence + diplôme d'université : la ligne InserSup est celle de la mention de licence ; un DU n'est pas une mention nationale et n'a pas de ligne InserSup ; la discipline de la ligne ne recoupe pas le domaine de la fiche dans la base : même relu « valide », le lien reste refusé par l'axe domaine (contrat 6.2, S1 ter) ; il faudrait soit une ligne dans compatibilite_domaine.csv, soit corriger le domaine de la fiche (table A), soit rejeter
- Fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=14513&typeBac=0&originePc=0

## 2. psup:23564 : Double licence - Informatique / Sciences de la vie - Double licence Informatique - Biologie - Campus Grands Moulins

- Établissement : Université Paris Cité ; type licence, domaine dans la base « informatique » ; mention de la fiche : mention Informatique
- Ligne InserSup reliée : INFORMATIQUE (Université Paris Cité) (discipline « Informatique »), promotion 2023,2024
- Chiffres qu'elle portait : emploi salarié en France à 12 mois 27.27 % ; 22 sortants, 329 poursuivants
- Pourquoi douteux : intitule_double_diplome : intitulé de double diplôme : la ligne de source ne décrit peut-être qu'une des deux mentions
- Constat : deux mentions de licence : la ligne InserSup ne décrit que l'une des deux
- Fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=23564&typeBac=0&originePc=0

## 3. psup:24026 : Double licence - Langues, littératures et civilisations étrangères et régionales / Informatique - Double licence Informatique-Japonais - Campus Grands Moulins

- Établissement : Université Paris Cité ; type licence, domaine dans la base « informatique » ; mention de la fiche : mention Langues, littératures et civilisations étrangères et régionales
- Ligne InserSup reliée : LANGUES, LITTERATURES ET CIVILISATIONS ETRANGERES ET REGIONALES (Université Paris Cité) (discipline « Langues et littératures étrangères »), promotion 2024
- Chiffres qu'elle portait : emploi salarié en France à 12 mois 45.83 % ; 72 sortants, 210 poursuivants
- Pourquoi douteux : intitule_double_diplome : intitulé de double diplôme : la ligne de source ne décrit peut-être qu'une des deux mentions ; discipline_non_concordante : discipline de la source « Langues et littératures étrangères » non concordante avec le domaine « informatique » de la fiche
- Constat : deux mentions de licence : la ligne InserSup ne décrit que l'une des deux ; la discipline de la ligne ne recoupe pas le domaine de la fiche dans la base : même relu « valide », le lien reste refusé par l'axe domaine (contrat 6.2, S1 ter) ; il faudrait soit une ligne dans compatibilite_domaine.csv, soit corriger le domaine de la fiche (table A), soit rejeter
- Fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=24026&typeBac=0&originePc=0

## 4. psup:24139 : Licence - Sciences du langage - Parcours Sciences du langage mineures au choix (Lettres ou Didactique du français langue étrangère et secondes ou Langues ou Informatique ou Renforcée ou Langues régionales)

- Établissement : Université Sorbonne Nouvelle Paris 3 ; type licence, domaine dans la base « informatique » ; mention de la fiche : mention Sciences du langage
- Ligne InserSup reliée : SCIENCES DU LANGAGE (Université Sorbonne Nouvelle) (discipline « Sciences du langage, linguistique »), promotion 2023,2024
- Chiffres qu'elle portait : emploi salarié en France à 12 mois 55.56 % ; 27 sortants, 140 poursuivants
- Pourquoi douteux : discipline_non_concordante : discipline de la source « Sciences du langage, linguistique » non concordante avec le domaine « informatique » de la fiche
- Constat : la discipline de la ligne ne recoupe pas le domaine de la fiche dans la base : même relu « valide », le lien reste refusé par l'axe domaine (contrat 6.2, S1 ter) ; il faudrait soit une ligne dans compatibilite_domaine.csv, soit corriger le domaine de la fiche (table A), soit rejeter
- Fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=24139&typeBac=0&originePc=0

## 5. psup:24465 : Double licence - Economie et gestion / Mathématiques et informatique appliquées aux sciences humaines et sociales - Double Licence mention Economie et gestion [Economie] - mention MIASHS [Mathématiques]

- Établissement : Université Paris Nanterre ; type licence, domaine dans la base « informatique » ; mention de la fiche : mention Economie et gestion
- Ligne InserSup reliée : ECONOMIE ET GESTION (Université Paris Nanterre) (discipline « Pluridisciplinaire sciences économiques et gestion »), promotion 2024
- Chiffres qu'elle portait : emploi salarié en France à 12 mois 60.34 % ; 58 sortants, 402 poursuivants
- Pourquoi douteux : intitule_double_diplome : intitulé de double diplôme : la ligne de source ne décrit peut-être qu'une des deux mentions ; discipline_non_concordante : discipline de la source « Pluridisciplinaire sciences économiques et gestion » non concordante avec le domaine « informatique » de la fiche
- Constat : deux mentions de licence : la ligne InserSup ne décrit que l'une des deux ; la discipline de la ligne ne recoupe pas le domaine de la fiche dans la base : même relu « valide », le lien reste refusé par l'axe domaine (contrat 6.2, S1 ter) ; il faudrait soit une ligne dans compatibilite_domaine.csv, soit corriger le domaine de la fiche (table A), soit rejeter
- Fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=24465&typeBac=0&originePc=0

## 6. psup:27089 : Licence - Economie et gestion - Parcours Cursus master en ingénierie (CMI) : Data science for social Sciences

- Établissement : Université Paris Nanterre ; type licence, domaine dans la base « data_ia » ; mention de la fiche : mention Economie et gestion
- Ligne InserSup reliée : ECONOMIE ET GESTION (Université Paris Nanterre) (discipline « Pluridisciplinaire sciences économiques et gestion »), promotion 2024
- Chiffres qu'elle portait : emploi salarié en France à 12 mois 60.34 % ; 58 sortants, 402 poursuivants
- Pourquoi douteux : discipline_non_concordante : discipline de la source « Pluridisciplinaire sciences économiques et gestion » non concordante avec le domaine « data_ia » de la fiche
- Constat : la discipline de la ligne ne recoupe pas le domaine de la fiche dans la base : même relu « valide », le lien reste refusé par l'axe domaine (contrat 6.2, S1 ter) ; il faudrait soit une ligne dans compatibilite_domaine.csv, soit corriger le domaine de la fiche (table A), soit rejeter
- Fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=27089&typeBac=0&originePc=0

## 7. psup:27233 : Double licence - Economie et gestion / Mathématiques et informatique appliquées aux sciences humaines et sociales - Double Licence mention Economie et gestion [Gestion] - mention MIASHS [Informatique]

- Établissement : Université Paris Nanterre ; type licence, domaine dans la base « informatique » ; mention de la fiche : mention Economie et gestion
- Ligne InserSup reliée : ECONOMIE ET GESTION (Université Paris Nanterre) (discipline « Pluridisciplinaire sciences économiques et gestion »), promotion 2024
- Chiffres qu'elle portait : emploi salarié en France à 12 mois 60.34 % ; 58 sortants, 402 poursuivants
- Pourquoi douteux : intitule_double_diplome : intitulé de double diplôme : la ligne de source ne décrit peut-être qu'une des deux mentions ; discipline_non_concordante : discipline de la source « Pluridisciplinaire sciences économiques et gestion » non concordante avec le domaine « informatique » de la fiche
- Constat : deux mentions de licence : la ligne InserSup ne décrit que l'une des deux ; la discipline de la ligne ne recoupe pas le domaine de la fiche dans la base : même relu « valide », le lien reste refusé par l'axe domaine (contrat 6.2, S1 ter) ; il faudrait soit une ligne dans compatibilite_domaine.csv, soit corriger le domaine de la fiche (table A), soit rejeter
- Fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=27233&typeBac=0&originePc=0

## 8. psup:28456 : Double licence - LETTRES - INFORMATIQUE

- Établissement : Sorbonne université ; type licence, domaine dans la base « informatique » ; mention de la fiche : mention Lettres
- Ligne InserSup reliée : LETTRES (Sorbonne Université) (discipline « Langues et littératures françaises »), promotion 2024
- Chiffres qu'elle portait : emploi salarié en France à 12 mois 38.75 % ; 80 sortants, 641 poursuivants
- Pourquoi douteux : intitule_double_diplome : intitulé de double diplôme : la ligne de source ne décrit peut-être qu'une des deux mentions ; discipline_non_concordante : discipline de la source « Langues et littératures françaises » non concordante avec le domaine « informatique » de la fiche
- Constat : deux mentions de licence : la ligne InserSup ne décrit que l'une des deux ; la discipline de la ligne ne recoupe pas le domaine de la fiche dans la base : même relu « valide », le lien reste refusé par l'axe domaine (contrat 6.2, S1 ter) ; il faudrait soit une ligne dans compatibilite_domaine.csv, soit corriger le domaine de la fiche (table A), soit rejeter
- Fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=28456&typeBac=0&originePc=0

## 9. psup:35342 : Licence - Economie et gestion

- Établissement : Université Lumière - Lyon 2 ; type licence, domaine dans la base « informatique » ; mention de la fiche : mention Economie et gestion
- Ligne InserSup reliée : ECONOMIE ET GESTION (Université Lumière - Lyon 2) (discipline « Pluridisciplinaire sciences économiques et gestion »), promotion 2024
- Chiffres qu'elle portait : emploi salarié en France à 12 mois 29.73 % ; 37 sortants, 246 poursuivants
- Pourquoi douteux : discipline_non_concordante : discipline de la source « Pluridisciplinaire sciences économiques et gestion » non concordante avec le domaine « informatique » de la fiche
- Constat : la discipline de la ligne ne recoupe pas le domaine de la fiche dans la base : même relu « valide », le lien reste refusé par l'axe domaine (contrat 6.2, S1 ter) ; il faudrait soit une ligne dans compatibilite_domaine.csv, soit corriger le domaine de la fiche (table A), soit rejeter
- Fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=35342&typeBac=0&originePc=0

## 10. psup:39937 : Double licence - Gestion / Mathématiques et informatique appliquées aux sciences humaines et sociales - Numérique et Management

- Établissement : Université Toulouse Capitole ; type licence, domaine dans la base « informatique » ; mention de la fiche : mention Gestion
- Ligne InserSup reliée : GESTION (Université Toulouse Capitole) (discipline « Sciences de gestion »), promotion 2024
- Chiffres qu'elle portait : emploi salarié en France à 12 mois 48.72 % ; 39 sortants, 523 poursuivants
- Pourquoi douteux : intitule_double_diplome : intitulé de double diplôme : la ligne de source ne décrit peut-être qu'une des deux mentions ; discipline_non_concordante : discipline de la source « Sciences de gestion » non concordante avec le domaine « informatique » de la fiche
- Constat : deux mentions de licence : la ligne InserSup ne décrit que l'une des deux ; la discipline de la ligne ne recoupe pas le domaine de la fiche dans la base : même relu « valide », le lien reste refusé par l'axe domaine (contrat 6.2, S1 ter) ; il faudrait soit une ligne dans compatibilite_domaine.csv, soit corriger le domaine de la fiche (table A), soit rejeter
- Fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=39937&typeBac=0&originePc=0

## 11. psup:43498 : Licence - Double diplôme - Licence Sciences de la vie - Biologie Mathématiques Intelligence Artificielle (BioMIA) et DU Applications de l'IA à la Biologie

- Établissement : Université de Rennes (EPE) ; type licence, domaine dans la base « data_ia » ; mention de la fiche : mention Sciences de la vie
- Ligne InserSup reliée : SCIENCES DE LA VIE (Université de Rennes) (discipline « Sciences de la vie, biologie, santé »), promotion 2024
- Chiffres qu'elle portait : emploi salarié en France à 12 mois 46.81 % ; 47 sortants, 295 poursuivants
- Pourquoi douteux : intitule_double_diplome : intitulé de double diplôme : la ligne de source ne décrit peut-être qu'une des deux mentions ; discipline_non_concordante : discipline de la source « Sciences de la vie, biologie, santé » non concordante avec le domaine « data_ia » de la fiche
- Constat : double diplôme licence + diplôme d'université : la ligne InserSup est celle de la mention de licence ; un DU n'est pas une mention nationale et n'a pas de ligne InserSup ; la discipline de la ligne ne recoupe pas le domaine de la fiche dans la base : même relu « valide », le lien reste refusé par l'axe domaine (contrat 6.2, S1 ter) ; il faudrait soit une ligne dans compatibilite_domaine.csv, soit corriger le domaine de la fiche (table A), soit rejeter
- Fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=43498&typeBac=0&originePc=0

## 12. psup:44534 : Licence - Double diplôme - Licence Sciences de la vie - Diplôme d'Université Biologie Modélisation et analyse données (Roscoff)

- Établissement : Observatoire océanologique de Roscoff - Sorbonne Université ; type licence, domaine dans la base « data_ia » ; mention de la fiche : mention Sciences de la vie
- Ligne InserSup reliée : SCIENCES DE LA VIE (Sorbonne Université) (discipline « Sciences de la vie, biologie, santé »), promotion 2024
- Chiffres qu'elle portait : emploi salarié en France à 12 mois 40.62 % ; 32 sortants, 387 poursuivants
- Pourquoi douteux : intitule_double_diplome : intitulé de double diplôme : la ligne de source ne décrit peut-être qu'une des deux mentions ; discipline_non_concordante : discipline de la source « Sciences de la vie, biologie, santé » non concordante avec le domaine « data_ia » de la fiche
- Constat : double diplôme licence + diplôme d'université : la ligne InserSup est celle de la mention de licence ; un DU n'est pas une mention nationale et n'a pas de ligne InserSup ; la discipline de la ligne ne recoupe pas le domaine de la fiche dans la base : même relu « valide », le lien reste refusé par l'axe domaine (contrat 6.2, S1 ter) ; il faudrait soit une ligne dans compatibilite_domaine.csv, soit corriger le domaine de la fiche (table A), soit rejeter
- Fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=44534&typeBac=0&originePc=0

## 13. psup:47242 : Double licence - Informatique / Mathématiques - Mathématiques et informatique fondamentales - Campus Grands Moulins

- Établissement : Université Paris Cité ; type licence, domaine dans la base « informatique » ; mention de la fiche : mention Informatique
- Ligne InserSup reliée : INFORMATIQUE (Université Paris Cité) (discipline « Informatique »), promotion 2023,2024
- Chiffres qu'elle portait : emploi salarié en France à 12 mois 27.27 % ; 22 sortants, 329 poursuivants
- Pourquoi douteux : intitule_double_diplome : intitulé de double diplôme : la ligne de source ne décrit peut-être qu'une des deux mentions
- Constat : deux mentions de licence : la ligne InserSup ne décrit que l'une des deux
- Fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=47242&typeBac=0&originePc=0

## 14. psup:47244 : Double licence - Informatique / Droit - Informatique / Droit

- Établissement : Université Paris Cité ; type licence, domaine dans la base « informatique » ; mention de la fiche : mention Informatique
- Ligne InserSup reliée : INFORMATIQUE (Université Paris Cité) (discipline « Informatique »), promotion 2023,2024
- Chiffres qu'elle portait : emploi salarié en France à 12 mois 27.27 % ; 22 sortants, 329 poursuivants
- Pourquoi douteux : intitule_double_diplome : intitulé de double diplôme : la ligne de source ne décrit peut-être qu'une des deux mentions
- Constat : deux mentions de licence : la ligne InserSup ne décrit que l'une des deux
- Fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=47244&typeBac=0&originePc=0

## 15. psup:47245 : Double licence - Sciences biomédicales / Mathématiques - Sciences biomédicales / Mathématiques

- Établissement : Université Paris Cité ; type licence, domaine dans la base « sciences_fondamentales » ; mention de la fiche : mention Sciences biomédicales
- Ligne InserSup reliée : SCIENCES BIOMEDICALES (Université Paris Cité) (discipline « Pluridisciplinaire sciences de la vie, de la santé, de la Terre et de l'univers »), promotion 2023,2024
- Chiffres qu'elle portait : emploi salarié en France à 12 mois 16 % ; 25 sortants, 247 poursuivants
- Pourquoi douteux : intitule_double_diplome : intitulé de double diplôme : la ligne de source ne décrit peut-être qu'une des deux mentions
- Constat : deux mentions de licence : la ligne InserSup ne décrit que l'une des deux
- Fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=47245&typeBac=0&originePc=0

## 16. psup:47246 : Double licence - Sciences biomédicales / Droit - Sciences biomédicales / Droit

- Établissement : Université Paris Cité ; type licence, domaine dans la base « sante » ; mention de la fiche : mention Sciences biomédicales
- Ligne InserSup reliée : SCIENCES BIOMEDICALES (Université Paris Cité) (discipline « Pluridisciplinaire sciences de la vie, de la santé, de la Terre et de l'univers »), promotion 2023,2024
- Chiffres qu'elle portait : emploi salarié en France à 12 mois 16 % ; 25 sortants, 247 poursuivants
- Pourquoi douteux : intitule_double_diplome : intitulé de double diplôme : la ligne de source ne décrit peut-être qu'une des deux mentions
- Constat : deux mentions de licence : la ligne InserSup ne décrit que l'une des deux
- Fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=47246&typeBac=0&originePc=0

## 17. psup:47247 : Double licence - Sciences biomédicales / Psychologie - Sciences biomédicales / Psychologie parcours Sciences Psychologiques

- Établissement : Université Paris Cité ; type licence, domaine dans la base « sante » ; mention de la fiche : mention Sciences biomédicales
- Ligne InserSup reliée : SCIENCES BIOMEDICALES (Université Paris Cité) (discipline « Pluridisciplinaire sciences de la vie, de la santé, de la Terre et de l'univers »), promotion 2023,2024
- Chiffres qu'elle portait : emploi salarié en France à 12 mois 16 % ; 25 sortants, 247 poursuivants
- Pourquoi douteux : intitule_double_diplome : intitulé de double diplôme : la ligne de source ne décrit peut-être qu'une des deux mentions
- Constat : deux mentions de licence : la ligne InserSup ne décrit que l'une des deux
- Fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=47247&typeBac=0&originePc=0

## 18. psup:47248 : Double licence - Sciences biomédicales / Economie et gestion - Sciences biomédicales / Economie et gestion

- Établissement : Université Paris Cité ; type licence, domaine dans la base « sante » ; mention de la fiche : mention Sciences biomédicales
- Ligne InserSup reliée : SCIENCES BIOMEDICALES (Université Paris Cité) (discipline « Pluridisciplinaire sciences de la vie, de la santé, de la Terre et de l'univers »), promotion 2023,2024
- Chiffres qu'elle portait : emploi salarié en France à 12 mois 16 % ; 25 sortants, 247 poursuivants
- Pourquoi douteux : intitule_double_diplome : intitulé de double diplôme : la ligne de source ne décrit peut-être qu'une des deux mentions
- Constat : deux mentions de licence : la ligne InserSup ne décrit que l'une des deux
- Fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=47248&typeBac=0&originePc=0

## 19. psup:47331 : Licence - Portail Mathématiques, Informatique

- Établissement : Sorbonne université ; type licence, domaine dans la base « informatique » ; mention de la fiche : mention Mathématiques
- Ligne InserSup reliée : MATHEMATIQUES (Sorbonne Université) (discipline « Mathématiques »), promotion 2024
- Chiffres qu'elle portait : emploi salarié en France à 12 mois 15 % ; 20 sortants, 264 poursuivants
- Pourquoi douteux : discipline_non_concordante : discipline de la source « Mathématiques » non concordante avec le domaine « informatique » de la fiche
- Constat : la discipline de la ligne ne recoupe pas le domaine de la fiche dans la base : même relu « valide », le lien reste refusé par l'axe domaine (contrat 6.2, S1 ter) ; il faudrait soit une ligne dans compatibilite_domaine.csv, soit corriger le domaine de la fiche (table A), soit rejeter
- Fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=47331&typeBac=0&originePc=0

## 20. psup:48526 : Licence - Portail Lettres - (Renforcé ou mineures)

- Établissement : Université Sorbonne Nouvelle Paris 3 ; type licence, domaine dans la base « informatique » ; mention de la fiche : mention Lettres
- Ligne InserSup reliée : LETTRES (Université Sorbonne Nouvelle) (discipline « Langues et littératures françaises »), promotion 2024
- Chiffres qu'elle portait : emploi salarié en France à 12 mois 33.33 % ; 36 sortants, 177 poursuivants
- Pourquoi douteux : discipline_non_concordante : discipline de la source « Langues et littératures françaises » non concordante avec le domaine « informatique » de la fiche
- Constat : la discipline de la ligne ne recoupe pas le domaine de la fiche dans la base : même relu « valide », le lien reste refusé par l'axe domaine (contrat 6.2, S1 ter) ; il faudrait soit une ligne dans compatibilite_domaine.csv, soit corriger le domaine de la fiche (table A), soit rejeter
- Fiche officielle : https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=48526&typeBac=0&originePc=0

## Décision de Matteo (11277, 02/10/2026, « ok recos », relayée par Jarvis)

Écrite dans `data/reference/debouches/liens_releves.csv` (extrait ci-dessous, tiré du fichier par script).

| Fiche | Décision | Motif | À l'écran |
|---|---|---|---|
| psup:14513 | rejete | la ligne InserSup ne décrit qu'une des deux formations du double diplôme | pas de chiffre officiel publié pour ce double diplôme |
| psup:23564 | rejete | la ligne InserSup ne décrit qu'une des deux formations du double diplôme | pas de chiffre officiel publié pour ce double diplôme |
| psup:24026 | rejete | la ligne InserSup ne décrit qu'une des deux formations du double diplôme | pas de chiffre officiel publié pour ce double diplôme |
| psup:24465 | rejete | la ligne InserSup ne décrit qu'une des deux formations du double diplôme | pas de chiffre officiel publié pour ce double diplôme |
| psup:27233 | rejete | la ligne InserSup ne décrit qu'une des deux formations du double diplôme | pas de chiffre officiel publié pour ce double diplôme |
| psup:28456 | rejete | la ligne InserSup ne décrit qu'une des deux formations du double diplôme | pas de chiffre officiel publié pour ce double diplôme |
| psup:39937 | rejete | la ligne InserSup ne décrit qu'une des deux formations du double diplôme | pas de chiffre officiel publié pour ce double diplôme |
| psup:43498 | rejete | la ligne InserSup ne décrit qu'une des deux formations du double diplôme | pas de chiffre officiel publié pour ce double diplôme |
| psup:44534 | rejete | la ligne InserSup ne décrit qu'une des deux formations du double diplôme | pas de chiffre officiel publié pour ce double diplôme |
| psup:47242 | rejete | la ligne InserSup ne décrit qu'une des deux formations du double diplôme | pas de chiffre officiel publié pour ce double diplôme |
| psup:47244 | rejete | la ligne InserSup ne décrit qu'une des deux formations du double diplôme | pas de chiffre officiel publié pour ce double diplôme |
| psup:47245 | rejete | la ligne InserSup ne décrit qu'une des deux formations du double diplôme | pas de chiffre officiel publié pour ce double diplôme |
| psup:47246 | rejete | la ligne InserSup ne décrit qu'une des deux formations du double diplôme | pas de chiffre officiel publié pour ce double diplôme |
| psup:47247 | rejete | la ligne InserSup ne décrit qu'une des deux formations du double diplôme | pas de chiffre officiel publié pour ce double diplôme |
| psup:47248 | rejete | la ligne InserSup ne décrit qu'une des deux formations du double diplôme | pas de chiffre officiel publié pour ce double diplôme |
| psup:24139 | valide | chiffre de la mention, tous parcours (Q4) ; le domaine de la fiche décrit son parcours (amendement P1 bis v1.2, à valider par Matteo) | le chiffre de la mention, comme avant |
| psup:27089 | valide | chiffre de la mention, tous parcours (Q4) ; le domaine de la fiche décrit son parcours (amendement P1 bis v1.2, à valider par Matteo) | le chiffre de la mention, comme avant |
| psup:35342 | valide | chiffre de la mention, tous parcours (Q4) ; le domaine de la fiche décrit son parcours (amendement P1 bis v1.2, à valider par Matteo) | le chiffre de la mention, comme avant |
| psup:47331 | valide | chiffre de la mention, tous parcours (Q4) ; le domaine de la fiche décrit son parcours (amendement P1 bis v1.2, à valider par Matteo) | le chiffre de la mention, comme avant |
| psup:48526 | valide | chiffre de la mention, tous parcours (Q4) ; le domaine de la fiche décrit son parcours (amendement P1 bis v1.2, à valider par Matteo) | le chiffre de la mention, comme avant |

Pour les 5 liens valides, la discipline non concordante ne venait pas d'un chiffre faux mais du domaine de la fiche, qui décrit son parcours : amendement P1 bis v1.2 du contrat (section 6.2), à valider par Matteo avant la prod.
