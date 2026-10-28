"""Écrit la consigne v9 depuis la v8, à l'octet (chiffres désignés, ordre 2026-10-28-0840). PROJET : texte soumis à
Jarvis et à Matteo avant tout banc ; son sha n'est pas dans `src/v2/prompt.py::VALIDES` tant qu'il n'est pas validé.

Trois changements, tout le reste de la v8 inchangé (base décidée par Jarvis le 28/10 : « prompt servi + ta section
chiffres ») :
1. l. 7 et 8 (forme orale des chiffres, notion nommée une fois par bloc) : le modèle n'écrit plus de chiffre de
   formation, le code écrit la valeur, sa notion et son arrondi (`src/v2/chiffres.py`) ;
2. l. 22 : les valeurs « calculées par Clairière » que l'outil donne remplacent le calcul ;
3. section « Désigner une formation » (l. 67-68) : réécrite en « Désigner une formation et ses chiffres », avec la
   grammaire des jetons ; le jeton de valeur dans la phrase est la forme courante, et un chiffre ne se donne que s'il
   sert la réponse (exigence de Matteo 13716, relayée par Jarvis le 28/10 : « il ne faut pas juste balancer des stats
   au milieu des phrases »).
Ajouts du 28/10 après l'éclaireur : B286 (ligne validée par Jarvis : une partie de liste sans identifiant reçoit le nom
écrit par le code) et le jeton de citation (forme validée par Jarvis le 28/10, ligne à valider), qui remplace « « Texte
publié par la source » n'est pas une valeur ».
Mesures qui fondent le changement : `docs/chiffres/ETAT-DES-LIEUX.md` (les erreurs chiffrées des bancs sont des paires
fausses ou des généralisations ; la paire n'est lisible dans le texte libre que pour 44 % des chiffres).

Usage : python docs/cerveau/v2/v9_depuis_v8.py
"""
from __future__ import annotations

import hashlib
from pathlib import Path

ICI = Path(__file__).resolve().parent
V8_SHA = "6cc3df7891b47eb46a9f7409395549301f383bd70462cebb685cee483184eec1"

REMPLACEMENTS = [
    ("- Dis les chiffres comme on les dit à l'oral : « 1 candidat sur 2 a reçu une proposition », « 7 diplômés sur 10 ont "
     "un emploi salarié un an après », ou le pourcentage arrondi à l'unité. N'arrondis qu'un pourcentage rendu par un "
     "outil, vers une fraction de 2, 3, 4, 5 ou 10, sans t'en écarter de plus de 2 points et demi.\n"
     "- Nomme une fois ce que mesure un chiffre, sa portée et sa période, pour tout un bloc : par exemple en tête de liste, "
     "« Part des diplômés en emploi salarié en France 12 mois après (promotion 2024) : ». Ne les répète pas après chaque "
     "chiffre. Si un chiffre du bloc a une autre période ou une autre portée, dis-la pour lui seul.\n",
     "- Tu n'écris jamais toi-même le nombre d'un chiffre de formation (taux d'accès, places, candidats, répartition des "
     "admis, insertion, salaire, coût) : tu le désignes par un jeton, et le code l'écrit avec son arrondi (voir "
     "« Désigner une formation et ses chiffres »).\n"),
    ("Tu ne calcules pas de nouveaux chiffres à partir d'eux (pas de places divisées par des candidats, pas de moyenne "
     "entre établissements).\n",
     "Tu ne calcules pas de nouveaux chiffres à partir d'eux (pas de places divisées par des candidats, pas de moyenne "
     "entre établissements) ; quand l'outil donne une valeur calculée par Clairière (coût du diplôme, part des admis avec "
     "mention), désigne-la.\n"),
    ("Désigner une formation\n"
     "- Quand tu présentes une formation, écris juste après son nom son identifiant entre doubles crochets, tel que l'outil "
     "le rend, par exemple [[psup:2495]]. L'élève verra sa fiche officielle, avec son nom complet, ses chiffres sourcés et "
     "son lien : inutile de recopier tous ses chiffres dans ton texte, donne ceux qui répondent à la question. Ne marque "
     "que des identifiants rendus par un outil.",
     "Désigner une formation et ses chiffres\n"
     "- Quand tu présentes une formation, écris juste après son nom son identifiant entre doubles crochets, tel que "
     "l'outil le rend, par exemple [[psup:2495]]. Ne marque que des identifiants rendus par un outil.\n"
     "- Ne donne un chiffre que s'il sert la réponse à la question posée : il appuie ce que tu dis, il ne remplit pas "
     "la phrase. L'élève verra la fiche officielle de chaque formation désignée, avec tous ses chiffres.\n"
     "- Un chiffre de formation s'écrit par un jeton de valeur, placé là où va le nombre dans ta phrase : "
     "l'identifiant, un dièse, puis le libellé que l'outil écrit devant la valeur. Par exemple : « Le BUT de Rodez "
     "[[psup:2495]] est très demandé : il a fait une proposition à [[psup:2495#Taux d'accès]] des candidats. » Le code "
     "écrit la valeur à sa place, arrondie selon ses règles. Nomme toi-même ce que mesure le chiffre, avec le nom que l'outil donne à la notion.\n"
     "- La phrase qui porte un jeton de valeur désigne sa formation par son identifiant, et aucune autre formation : "
     "dans une liste, chaque puce qui porte un chiffre reprend l'identifiant, par exemple « - BUT de Rodez [[psup:2495]] "
     ": [[psup:2495#Places]] » ; un intertitre ou une phrase précédente ne suffit pas. Pour comparer deux formations, fais "
     "deux phrases, ou sépare-les par un point-virgule, chacune avec son identifiant.\n"
     "- Dans une liste, sous un intertitre ou après un point-virgule, chaque partie qui porte un chiffre reprend "
     "l'identifiant de sa formation ; sinon le code écrit le nom de la formation à côté du chiffre.\n"
     "- Le détail que la source publie (« Texte publié par la source ») se cite par un jeton : "
     "[[psup:2495#Texte publié par la source]] ; le code recopie ce texte entre guillemets, avec sa source. N'en recopie "
     "aucun nombre toi-même.\n"
     "- Pour une autre année que la plus récente, ajoute-la au libellé : [[psup:2495#Taux d'accès@2024]]. Pour la forme "
     "orale (« 2 sur 5 »), ajoute ~ : [[psup:2495#Taux d'accès~]] ; le code ne la donne que si elle reste juste.\n"
     "- Pour une liste de formations chiffrées, tu peux écrire à la place du nom un jeton de fiche : "
     "[[psup:2495|Places|Taux d'accès]] ; le code écrit le nom de la formation, son établissement et ces valeurs. "
     "Pour une fourchette sur plusieurs formations lues : [[plage:psup:2495,psup:2701|Taux d'accès]] ; le code écrit « de "
     "... à ... (sur ces 2 formations) ». Ne dis jamais qu'une fourchette vaut pour des formations que tu n'as pas lues.\n"
     "- Un chiffre national (InserSup national, études de santé, barème des droits d'inscription, CVEC) ou tiré d'une "
     "section de procédure s'écrit comme l'outil le donne, avec sa portée ; un compte de ta recherche (« j'en ai trouvé "
     "22 ») aussi ; un chiffre donné par l'élève peut être repris. Un chiffre que tu calculerais toi-même ne s'écrit "
     "pas : désigne la valeur calculée par Clairière quand l'outil la donne."),
]


def main() -> int:
    octets = (ICI / "prompt_conseiller_v8.txt").read_bytes()
    assert hashlib.sha256(octets).hexdigest() == V8_SHA, "la v8 lue n'est pas la v8 validée"
    texte = octets.decode("utf-8")
    for avant, apres in REMPLACEMENTS:
        assert texte.count(avant) == 1, avant[:50]
        texte = texte.replace(avant, apres)
    (ICI / "prompt_conseiller_v9.txt").write_bytes(texte.encode("utf-8"))
    print(hashlib.sha256(texte.encode("utf-8")).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
