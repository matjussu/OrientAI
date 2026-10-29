"""Voie (b) des chiffres désignés : la réponse est rédigée en v8, avec ses nombres ; un appel court remplace chaque nombre
de formation par son jeton de valeur ; le code contrôle et rend (`docs/chiffres/CONCEPTION-voie-b.md`, décision de
Matteo 13790 relayée par Jarvis, étapes 1 et 2).

Pourquoi (rejeu du raisonnement du 29/10, `results/multiversion/2026-10-29_rejeu_raisonnement_p2/RAPPORT.md`) : ce qui
allonge la rédaction v9, c'est de désigner en rédigeant (18 à 48 % du raisonnement sur les jetons et les libellés, un
brouillon à jetons dans le raisonnement) ; la règle de même proposition ne coûte rien. Ici la rédaction ne désigne plus.

L'appel ne reçoit pas la conversation : la réponse, la liste des valeurs lues dans le tour, une consigne courte. Il est
agnostique du modèle : `client` est tout objet qui a `chat.complete` (SDK Mistral, chez Mistral ou chez Scaleway), et le
modèle et ses réglages sont des paramètres.

Contrôles, sans modèle, dans `controler` :
- mot pour mot : la sortie, chaque jeton ramené à une zone courte d'une seule ligne, doit s'apparier à toute la réponse
  d'entrée (un blanc de la sortie accepte tout blanc) ; chaque zone contient exactement un nombre, le seul que le code
  remplace. Un mot changé, ajouté ou retiré, et la sortie est rejetée ; l'appelant sert alors la
  réponse v8 sous le contrôle d'aujourd'hui. Le texte rendu est construit depuis l'ENTRÉE, nombres capturés remplacés
  par leurs jetons : la sortie du modèle n'est jamais servie, pas même sa mise en page ;
- concordance : le texte que chaque jeton remplace (« 24 % », « 1 sur 3 », « 108 places ») doit dire la valeur que le
  jeton désigne, dans la tolérance de l'arrondi (`TOLERANCES`). C'est le contrôle que le lot n'avait pas : un chiffre
  juste attaché à la mauvaise formation ressort ici, si la valeur de la formation désignée diffère ;
- un jeton invalide (identifiant non rendu, libellé inconnu, ambigu), ou dont la zone n'a pas exactement un nombre, est
  écarté seul : son nombre v8 reste dans le texte, sous le vérificateur d'aujourd'hui ; un jeton d'une autre forme que
  `[[id#Libellé]]` rejette la sortie.
Les règles de paire et de portée du lot (même proposition, portée nationale) restent celles de `chiffres`, appliquées
ensuite au texte à jetons par l'appelant.

Leviers (`ORIENTIA_SABOTAGE_V2`, règle 9) : `mot_pour_mot_ignore` (toute sortie acceptée), `concordance_ignoree` (le
nombre remplacé n'est plus comparé à la valeur désignée), `modificateur_garde` (un nombre concordant précédé de « plus
de » est remplacé par sa valeur, le défaut « plus d'56 % » revient).
"""
from __future__ import annotations

import re
import time

from src.v2 import chiffres as ch

CONSIGNE = (
    "Tu reçois une réponse déjà écrite pour un élève, et la liste des valeurs lues dans les fiches des formations.\n"
    "Recopie la réponse mot pour mot : n'ajoute, ne retire et ne reformule rien. Garde les marqueurs [[identifiant]], "
    "la ponctuation, la mise en forme et les retours à la ligne.\n"
    "Une seule modification : chaque nombre qui donne une valeur d'une formation de la liste (taux, places, candidats, "
    "effectifs, insertion, salaire, coût) est remplacé, avec son unité (« 24 % », « 108 places », « 1 sur 3 »), par le "
    "jeton de cette valeur : [[identifiant#Libellé]], l'identifiant et le libellé recopiés de la liste. Pour une "
    "valeur d'une autre année que la plus récente, ajoute l'année : [[identifiant#Libellé@2024]]. Pour un nombre dit "
    "en fraction (« 1 sur 3 »), ajoute ~ : [[identifiant#Libellé~]].\n"
    "Si un nombre ne correspond à aucune ligne, ou si tu hésites entre deux formations, laisse-le tel quel.\n"
    "Rends uniquement la réponse."
)

# Tolérance de concordance, par unité de la valeur désignée : celle de l'arrondi que la v8 a pu faire (`chiffres`,
# règles du 14/10 et du 28/10). Pourcentage à l'unité, fraction à 2,5 points ; effectif au-dessus de 1 000 et salaire
# « environ » à la centaine ; valeur calculée par Clairière à la dizaine ; le reste exact.
TOLERANCES = {"pct": 0.5, "fraction": ch.TOLERANCE_FRACTION, "centaine": 100.0, "dizaine": 10.0, "exact": 0.5}
CAPTURE_MAX = 40          # caractères : au-delà, l'appel a remplacé plus qu'un nombre et son unité
# Un nombre, ses modificateurs et son unité, ou une fraction : ce que le code remplace par le jeton, dans l'ENTRÉE.
# La zone que le modèle a remplacée (`ZONE`) peut être plus large (« 540 candidats », « taux d'accès 51 % », sonde du
# 29/10) : le texte servi venant de l'entrée, seul ce nombre y change ; la zone doit en contenir exactement un, sinon
# rien ne dit lequel le jeton désigne.
_MODIF = r"(?:(?:environ|près de|plus de|moins de|presque)\s+)?"
CAPTURE = (rf"(?:{_MODIF}\d+\s+(?:\w+\s+)?sur\s+\d+"
           rf"|{_MODIF}\d(?:[\d\u00a0\u202f]| (?=\d{{3}}\b))*(?:,\d+)?(?:\s?(?:%|€|euros?\b|places?\b))?)")
NOMBRE_SEUL = re.compile(CAPTURE, re.IGNORECASE)
_ANNEE = re.compile(r"(?:19|20)\d{2}")
_DEBUT_FRACTION = re.compile(r"\d+\s+(?:\w+\s+)?sur\s+$", re.IGNORECASE)
# « plus de », « un peu plus d' », « moins de »... (sonde du 29/10, V-INF-03.0 : « un peu moins d'1 sur 2 » pour 44 %).
_PLUS = re.compile(r"^(?:un peu )?plus d(?:e\b|['’])", re.I)
_MOINS = re.compile(r"^(?:un peu )?moins d(?:e\b|['’])", re.I)
_MODIF_AVANT = re.compile(r"((?:un peu )?(?:plus|moins) d(?:e\s+|['’]\s*))$", re.IGNORECASE)
ZONE = rf"[^\n\[\]]{{1,{CAPTURE_MAX}}}?"
_ENVIRON_AVANT = re.compile(r"\benviron\s+$", re.IGNORECASE)
# Éclaireur du 29/10 (B297, B298) : un modificateur juste avant le nombre, élidé ou non. Avec un nombre concordant, la
# phrase v8 est gardée (le code écrirait une valeur exacte derrière « plus de », « plus d'56 % ») ; avec un nombre
# discordant, le modificateur part avec lui (« Près d'(chiffre à vérifier...) »).
_MODIF_SENS_AVANT = re.compile(r"(?:\b(?:un peu )?(?:plus|moins|près) d(?:e\s+|['’]\s*)|\bpresque\s+)$", re.IGNORECASE)
_FRACTION_NOM = re.compile(r"^\d+\s+(\w+)\s+sur\s+\d+$", re.IGNORECASE)
_DEBUT_PHRASE = re.compile(r"(?:^|[.!?:]\s+|\n\s*(?:[-*•]\s+)?|^\s*[-*•]\s+)$")


def _pluriel(mot: str) -> str:
    return mot if mot.endswith(("s", "x")) else mot + "s"


def _a_la_place(texte: str, a: int, capture: str) -> str:
    """Le texte écrit à la place d'un nombre discordant : « une part des candidats (chiffre à vérifier ...) » pour une
    fraction à nom, `chiffres.FICHE` sinon ; une majuscule en début de phrase."""
    f = _FRACTION_NOM.match(capture.strip())
    t = f"une part des {_pluriel(f.group(1))} {ch.FICHE}" if f else ch.FICHE
    return t[:1].upper() + t[1:] if f and _DEBUT_PHRASE.search(texte[:a]) else t

_NOMBRE = re.compile(r"\d[\d\s  ]*(?:,\d+)?")
_FRACTION = re.compile(r"(\d+)\s+(?:\w+\s+)?sur\s+(\d+)", re.IGNORECASE)


def _formation(v: dict) -> bool:
    return (v.get("id") or "").partition(":")[0] in ch.ESPACES_FORMATION and v.get("valeur") is not None


def liste_valeurs(valeurs: list[dict]) -> str:
    """Une ligne par valeur de formation : identifiant | libellé | année | valeur (arrondie à l'unité)."""
    lignes, vues = [], set()
    formations = [v for v in valeurs if _formation(v)]
    # Deux notions au même nom court (« Accès des terminales (générale) » et « (technologique) ») : le nom court les
    # confond et le jeton devient ambigu (sonde du 29/10, V-INF-02.1) ; on garde alors le libellé complet.
    notions: dict[tuple, set] = {}
    for v in formations:
        court = ch.norme(ch.sans_parenthese_finale(v.get("libelle") or ch._notion(v["cle"])))
        notions.setdefault((v["id"], court, ch._annee(v["cle"])), set()).add(ch._notion(v["cle"]))
    for v in formations:
        complet = v.get("libelle") or ch._notion(v["cle"])
        court = ch.sans_parenthese_finale(complet)
        annee = ch._annee(v["cle"])
        libelle = complet if len(notions[(v["id"], ch.norme(court), annee)]) > 1 else court
        cle = (v["id"], ch.norme(libelle), annee)
        if cle in vues:
            continue
        vues.add(cle)
        lignes.append(f"{v['id']} | {libelle} | {annee or '-'} | {ch.ecrire_valeur(v, {}, False)}")
    return "\n".join(lignes)


def messages(reponse: str, valeurs: list[dict]) -> list[dict]:
    return [{"role": "system", "content": CONSIGNE},
            {"role": "user", "content": f"Valeurs lues (identifiant | libellé | année | valeur) :\n"
                                        f"{liste_valeurs(valeurs)}\n\nRéponse à recopier :\n{reponse}"}]


def poser(client, modele: str, reponse: str, valeurs: list[dict], timeout_ms: int = 30_000,
          horloge=time.monotonic, **reglages) -> dict:
    """L'appel qui pose les jetons. Rend {sortie, secondes, reponse_sdk} ; `reglages` passe tel quel au SDK
    (`max_tokens`, `temperature`, et un réglage propre au modèle comme `reasoning_effort`)."""
    t0 = horloge()
    r = client.chat.complete(model=modele, messages=messages(reponse, valeurs), timeout_ms=timeout_ms, **reglages)
    texte = r.choices[0].message.content
    if isinstance(texte, list):           # SDK : contenu en morceaux
        texte = "".join(getattr(x, "text", "") or "" for x in texte)
    return {"sortie": (texte or "").strip(), "secondes": round(horloge() - t0, 3), "reponse_sdk": r}


def _espaces(t: str) -> str:
    return re.sub(r"\s+", " ", (t or "").replace(" ", " ").replace(" ", " ")).strip()


def _lire(capture: str) -> tuple[float, bool] | None:
    """(valeur dite, en fraction ?) du texte qu'un jeton remplace ; None s'il n'y a pas de nombre."""
    f = _FRACTION.search(capture)
    if f and int(f.group(2)) > 0:
        return 100 * int(f.group(1)) / int(f.group(2)), True
    m = _NOMBRE.search(capture)
    if not m:
        return None
    return float(re.sub(r"[\s  ]", "", m.group(0)).replace(",", ".")), False


def _tolerance(v: dict, fraction: bool, capture: str) -> float:
    notion, unite = ch._notion(v["cle"]), v["unite"]
    if unite == "pct":
        return TOLERANCES["fraction" if fraction else "pct"]
    if notion.startswith("derive."):
        return TOLERANCES["dizaine"]
    if "salaire" in notion or (unite == "effectif" and (v["valeur"] >= 1000 or "environ" in capture.lower())):
        return TOLERANCES["centaine"]
    return TOLERANCES["exact"]


def controler(entree: str, sortie: str, valeurs: list[dict], ids_rendus) -> dict:
    """{ok, motif, paires} ; `paires` : par jeton posé, le texte remplacé, la valeur désignée et la concordance."""
    leviers = ch._leviers()
    if "mot_pour_mot_ignore" in leviers:
        return {"ok": True, "motif": None, "paires": []}
    sortie_n, entree_n = _espaces(sortie), (entree or "").strip()
    if ch.JETON.search(sortie_n) or ch.PLAGE.search(sortie_n):
        return {"ok": False, "motif": "jeton d'une autre forme que [[id#Libellé]]", "paires": []}
    morceaux, jetons = [], []
    debut = 0
    for m in ch.VALEUR.finditer(sortie_n):
        morceaux.append(sortie_n[debut:m.start()])
        jetons.append(m)
        debut = m.end()
    morceaux.append(sortie_n[debut:])
    if not jetons:
        return ({"ok": True, "motif": None, "paires": []} if sortie_n == _espaces(entree_n)
                else {"ok": False, "motif": "texte changé (aucun jeton posé)", "paires": []})
    if any(x == "" for x in morceaux[1:-1]):
        return {"ok": False, "motif": "jetons accolés", "paires": []}
    motif = "".join(re.escape(x).replace(r"\ ", r"\s+") + (f"({ZONE})" if i < len(jetons) else "")
                    for i, x in enumerate(morceaux))
    a = re.fullmatch(motif, entree_n, re.DOTALL)
    if a is None:
        return {"ok": False, "motif": "texte changé", "paires": []}
    paires, fautes = [], []
    for k, m in enumerate(jetons):
        zone, debut_zone = a.group(k + 1), a.start(k + 1)
        id_, d = m.group(1), ch.analyser(m.group(2))[0]
        nombres = list(NOMBRE_SEUL.finditer(zone))
        if len(nombres) > 1:
            # Une année nue (« en 2025 ») n'est pas une valeur : elle ne compte que s'il ne reste rien d'autre.
            sans_annees = [n for n in nombres if not _ANNEE.fullmatch(n.group(0).strip())]
            nombres = sans_annees or nombres
        if len(nombres) != 1:
            fautes.append(f"{m.group(0)} remplace « {zone} » ({len(nombres)} nombres)")
            continue
        capture = nombres[0].group(0)
        position = (debut_zone + nombres[0].start(), debut_zone + nombres[0].end())
        # « 3 candidats sur [[...]] » : le modèle n'a remplacé que le dénominateur ; la valeur dite est la fraction.
        debut = _DEBUT_FRACTION.search(entree_n[:position[0]])
        if debut and re.fullmatch(r"\d+", capture.strip()):
            position = (debut.start(), position[1])
            capture = entree_n[position[0]:position[1]]
        if id_ not in set(ids_rendus or []):
            fautes.append(f"{m.group(0)} : identifiant non rendu")
            continue
        v, invalide, _ = ch.resoudre(id_, d, valeurs)
        if invalide:
            fautes.append(f"{m.group(0)} : {invalide}")
            continue
        lu = _lire(capture)
        if lu is None:
            fautes.append(f"{m.group(0)} remplace « {capture} », sans nombre")
            continue
        dit, fraction = lu
        tol = _tolerance(v, fraction, capture)
        # « plus de [[...]] » : le modificateur laissé hors du jeton se lit dans l'entrée, juste avant le nombre.
        avant = _MODIF_AVANT.search(entree_n[:position[0]])
        if avant and not (_PLUS.match(capture) or _MOINS.match(capture)):
            capture_sens = f"{avant.group(1)}{capture}"
        else:
            capture_sens = capture
        if fraction and v["unite"] != "pct":
            concorde, ecart = False, None
        elif _PLUS.match(capture_sens.strip()):
            ecart = round(v["valeur"] - dit, 3)             # « plus de 8 sur 10 » pour 87 % : juste
            concorde = ecart > -tol
        elif _MOINS.match(capture_sens.strip()):
            ecart = round(dit - v["valeur"], 3)
            concorde = ecart > -tol
        else:
            ecart = round(abs(dit - v["valeur"]), 3)
            concorde = ecart <= tol
        concorde = concorde or "concordance_ignoree" in leviers
        # « plus de », « moins de », « près de » portent un sens : ils restent dans le texte, seul le nombre change.
        modif = re.match(r"(?:plus de|moins de|près de|presque)\s+", capture, re.IGNORECASE)
        if modif:
            position = (position[0] + modif.end(), position[1])
        paires.append({"jeton": m.group(0), "ecrit": capture, "zone": zone, "position": position, "dit": dit,
                       "valeur": v["valeur"], "ecart": ecart, "concorde": concorde,
                       "ecrit_par_le_code": ch.ecrire_valeur(v, d, False)})
    # Un jeton fautif ne rejette pas la sortie : le texte venant de l'entrée, son nombre v8 y reste, sous le
    # vérificateur d'aujourd'hui (sonde du 29/10 : un seul jeton ambigu rejetait 17 jetons justes).
    return {"ok": True, "motif": "; ".join(fautes) or None, "paires": paires, "jetons_ecartes": fautes}


def appliquer(entree: str, sortie: str, valeurs: list[dict], ids_rendus) -> dict:
    """Le texte à jetons à rendre, ou la réponse v8 telle quelle si la sortie est rejetée. Un jeton dont le nombre ne
    concorde pas est remplacé par `chiffres.FICHE` (« chiffre à vérifier sur sa fiche officielle »), jamais par un
    nombre : la paire écrite par la rédaction est suspecte ; le modificateur qui le précède part avec lui (B297). Un
    nombre concordant précédé d'un modificateur de sens (« plus de », « près de ») garde le texte v8 (B298)."""
    c = controler(entree, sortie, valeurs, ids_rendus)
    if not c["ok"] or not c["paires"]:
        return {"texte": entree, "repli": not c["ok"], **c}
    texte = (entree or "").strip()
    for p in sorted(c["paires"], key=lambda x: -x["position"][0]):
        a, b = p["position"]
        sens = _MODIF_SENS_AVANT.search(texte[:a])
        if p["concorde"] and sens and "modificateur_garde" not in ch._leviers():
            p["garde_v8"] = True
            continue
        if not p["concorde"]:
            if sens:
                a = sens.start()
            remplace = _a_la_place(texte, a, p["ecrit"])
            # B303 (éclaireur 2, 29/10, V-INF-06.0 : « ((chiffre à vérifier ...)) ») : un nombre seul entre parenthèses
            # perd ses parenthèses, celles de FICHE les remplacent.
            if (remplace == ch.FICHE and texte[a - 1:a] == "(" and texte[b:b + 1] == ")"
                    and "parenthese_doublee" not in ch._leviers()):
                a, b = a - 1, b + 1
            texte = texte[:a] + remplace + texte[b:]
            continue
        # « environ [[...]] » : le code écrit lui-même « environ » quand son arrondi le demande ; jamais deux fois.
        avant = _ENVIRON_AVANT.search(texte[:a])
        if avant and p["ecrit_par_le_code"].startswith("environ"):
            a = avant.start()
        texte = texte[:a] + p["jeton"] + texte[b:]
    return {"texte": texte, "repli": False, **c}
