"""Phrases d'attente : ce que l'élève lit pendant qu'un tour travaille (ordre 2026-12-02-1030, B810).

Inventaire de départ : docs/forme/phrases-attente/INVENTAIRE-2026-12-02.md (branche docs/inventaire-phrases-attente,
515b3580). Mécanisme validé par Matteo (Telegram 16277) : une table FERMÉE de phrases par outil et par cas, aucune
variable écrite par le modèle, le cas lu dans le résultat de l'outil.

Trois règles portées par ce module :
- une phrase n'est faite que de textes de `TEXTES` ; ses seules variables sont un compte rendu par l'outil (`n`), un
  libellé de type (`TYPES_DES`), un sujet de procédure (`SUJETS`) et un nom de commune lu dans la base (`commune`) ;
- une erreur d'outil n'affiche rien (principe 1, Matteo 16277) ;
- la phrase de début part APRÈS l'outil, avec sa fin : le cas réel (prépa, licence, santé) est dans le résultat.
  Mesure qui le permet (traces de novembre et décembre dans results/, 728 appels d'outils exécutés, lue le 02/12) :
  médiane 0,08 s, p90 0,41 s, p99 1,76 s, maximum 11 s (un `chercher_formations`).

`conforme()` dit si un texte sort de cette table : la garde des tests le rejoue sur des appels réels.
"""
from __future__ import annotations

import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass

from src.v2.outils import Resultat, sabotage

# ── Textes ─────────────────────────────────────────────────────────────────────────────────────────────────────────
# Une entrée par phrase. Une paire (singulier, pluriel) quand la phrase compte : l'accord se choisit sur `n` (`_dire`).
# Trois groupes, pour que chaque texte dise d'où vient son accord. Changer un texte, c'est changer une ligne ici.
#
# VALIDEES : validées par Matteo mot pour mot. Telegram 16278 (« Pour les phrases c'est parfait », 16290), puis 16294
# sur la page de Jarvis 16292 (« Tout me va ») : les propositions de la conception de Claudette du 02/12, `ma_liste`
# compris, et la recherche vide « Rien de ce côté-là, je regarde autrement », choisie à la place de « J'élargis un peu
# ma recherche » (une promesse que la dernière recherche d'un tour ne tient pas).
VALIDEES: dict[str, str | tuple[str, str]] = {
    "redaction": "Je mets tout ça au clair pour toi",
    "formations": "Je cherche les formations qui peuvent te correspondre",
    "formations.type_lieu": "Je cherche des {type} près de {commune}",
    "formations.type": "Je cherche des {type} qui peuvent te correspondre",
    "formations.lieu": "Je cherche des formations près de {commune}",
    "masters": "Je cherche les masters qui peuvent t'aller",
    "masters.lieu": "Je cherche des masters près de {commune}",
    "suites.licence": "Je regarde ce que tu peux faire après cette licence",
    "suites.prepa": "Je regarde les écoles ouvertes après ta prépa",
    "suites.sante": "Je regarde les voies possibles après cette année de santé",
    "suites.diplome": "Je regarde ce que tu peux faire après ce diplôme",
    "metiers.formation": "Je regarde vers quels métiers ça mène",
    "metiers.metier": "Je regarde comment on arrive à ce métier",
    "trouver": "Je retrouve la formation dont tu parles",
    "lire": ("Je regarde cette formation de près", "Je regarde {n} formations de près"),
    "lire.autres": ("J'en regarde une autre", "J'en regarde {n} autres"),
    "comparer": "Je les compare point par point",
    "commune": "Je situe le lieu dont tu parles",
    "valeurs": "Je fais le tour des possibilités",
    "profil": "Je retiens ce que tu m'as dit",
    "regles": "Je vérifie dans les règles officielles",
    "regles.sujet": "Je vérifie dans les règles officielles {sujet}",
    "regles.claire": "Je vérifie comment je fonctionne",
    "R.possibilites": "Je regarde d'autres possibilités",
    "R.regles": "Je vérifie un autre point des règles",
    "R.piste": "Je regarde une autre piste",
    "fin.formations": ("{n} formation trouvée", "{n} formations trouvées"),
    "fin.masters": ("{n} master trouvé", "{n} masters trouvés"),
    "fin.vide": "Rien de ce côté-là, je regarde autrement",
    "fin.trouver": ("Je l'ai retrouvée", "{n} formations possibles, je prends la bonne"),
    "fin.trouver.rien": "Je cherche sous un autre nom",
    "fin.lu": "C'est lu, je continue",
    "fin.regles": "J'ai trouvé la règle officielle",
    "fin.regles.rien": "Rien d'officiel là-dessus, je te le dirai",
    "fin.regles.concours": "J'ai trouvé les règles du concours",
    "fin.suites.masters": ("{n} master possible", "{n} masters possibles"),
    "fin.suites.prepa": ("{n} voie possible en deuxième année", "{n} voies possibles en deuxième année"),
    "fin.suites.concours": "J'ai trouvé les concours ouverts après ta prépa",
    "fin.suites.sante": "J'ai trouvé les voies vers les études de santé",
    "fin.suites.poursuites": ("{n} poursuite d'études possible", "{n} poursuites d'études possibles"),
    "fin.suites.rien": "Rien d'officiel sur la suite, je te le dirai",
    "fin.metiers": ("{n} métier trouvé", "{n} métiers trouvés"),
    "fin.metiers.chemin": "J'ai trouvé le chemin vers ce métier",
    "fin.metiers.candidats": "Plusieurs métiers proches, je choisis le bon",
    "fin.metiers.rien": "Rien de sûr sur ce métier dans mes sources, je te le dirai",
    "liste.ajouter": ("Je la garde dans ta liste", "Je les garde dans ta liste"),
    "liste.retirer": ("Je la retire de ta liste", "Je les retire de ta liste"),
}
# PAR_ANALOGIE : écrites dans la conception, absentes de la page montrée à Matteo (16292) ; validées par analogie par
# Jarvis (02/12), à lui montrer sur le rendu.
PAR_ANALOGIE: dict[str, str | tuple[str, str]] = {
    "repli": "Je vérifie un point",
    "fin.suites.etablissement": "J'ai trouvé la suite prévue par l'établissement",
    "fin.metiers.sante": "J'ai trouvé la voie d'accès à ce métier",
}
# A_VALIDER : ajoutées en codant, pour des cas que la conception n'avait pas nommés ; Matteo ne les a pas vues.
A_VALIDER: dict[str, str | tuple[str, str]] = {
    "suites.formation": "Je regarde ce que tu peux faire après cette formation",      # suites sans suite connue
    "fin.suites.parcours": "J'ai trouvé la suite de ce parcours",                    # chaîne de procédure du lot L4
    "fin.metiers.formation.rien": "Rien de sûr sur les métiers après cette formation, je te le dirai",
}
TEXTES: dict[str, str | tuple[str, str]] = {**VALIDEES, **PAR_ANALOGIE, **A_VALIDER}

# Libellé d'un type de formation après « des » (une seule valeur de `types` dans la recherche). « BUT » est l'exemple
# de Matteo (16278) ; les autres, validés par analogie (Jarvis, 02/12). Table à part de `outils.TYPES_PHRASE`, que lit
# aussi `perimetre.py:125` pour un autre usage.
TYPES_DES = {"pass": "PASS", "las": "LAS", "licence": "licences", "but": "BUT", "bts": "BTS", "cpge": "prépas",
             "cupge": "prépas universitaires", "ifsi": "formations en soins infirmiers",
             "diplome_sante": "formations paramédicales", "ecole_ingenieur": "écoles d'ingénieurs",
             "titre_pro": "formations professionnelles", "cs": "certificats de spécialisation", "dcg": "DCG",
             "efts": "formations du travail social", "deust": "DEUST", "dn_made": "DN MADE",
             "dna": "écoles d'art", "ecole_art": "écoles d'art", "bpjeps": "BPJEPS", "dejeps": "DEJEPS",
             "iep": "Sciences Po", "fcil": "FCIL", "dsp": "DSP", "licence_pro": "licences professionnelles"}
# Complément du thème de `chercher_connaissance`. T1, T2, T6 et T7 montrés à Matteo (16292, validés 16294) ; T3, T4,
# T5 et T8 de même forme, validés par analogie (Jarvis, 02/12). T9 (handicap, apprentissage, mobilité) et l'absence
# de thème : aucun complément, jamais trois sujets.
SUJETS = {"T1": "de Parcoursup", "T2": "de Mon Master", "T3": "sur l'admission", "T4": "des études de santé",
          "T5": "sur les diplômes et les concours", "T6": "sur la réorientation", "T7": "sur les bourses et les aides",
          "T8": "sur la césure"}

# Phrase de répétition (règle R) : quand le début est identique à celui de l'étape montrée juste avant.
REPETITION = {"formations": "R.possibilites", "masters": "R.possibilites", "regles": "R.regles",
              "suites": "R.piste", "metiers": "R.piste", "trouver": "fin.trouver.rien", "lire": "lire.autres"}

# Outils du catalogue et la famille de leur phrase. Un outil du catalogue absent d'ici rougit la garde
# (tests/test_phrases_attente.py) ; en prod, il dirait `repli`.
FAMILLES = {"chercher_formations": "formations", "chercher_masters": "masters", "suites": "suites",
            "metiers": "metiers", "trouver_formation": "trouver", "lire_fiche": "lire", "comparer": "comparer",
            "trouver_commune": "commune", "lister_valeurs": "valeurs", "mettre_a_jour_profil": "profil",
            "chercher_connaissance": "regles", "ma_liste": "liste"}


def _dire(cle: str, n: int | None = None, **v: str) -> str:
    t = TEXTES[cle]
    if isinstance(t, tuple):
        t = t[0] if n == 1 else t[1]
    return t.format(n=n, **v)


# ── État d'affichage d'un tour ─────────────────────────────────────────────────────────────────────────────────────
@dataclass
class Affichage:
    """Ce qui a été montré pendant le tour : numéro de la dernière étape, début de la dernière étape d'outil (avant la
    règle R), profil déjà dit, dernière trame = rédaction."""
    n: int = 0
    precedente: str | None = None
    famille: str | None = None
    profil_dit: bool = False
    redaction: bool = False


@dataclass
class Etape:
    n: int
    outil: str
    texte: str
    fin: str


def redaction(aff: Affichage) -> Etape | None:
    """Phrase posée au début d'un appel au modèle qui suit au moins un outil (principe 3, Matteo 16277) ; jamais deux
    de suite. Le site la remplace par l'étape suivante (contrat docs/forme/phrases-attente/CONTRAT-trames.md)."""
    if aff.redaction:
        return None
    aff.n += 1
    aff.redaction = True
    return Etape(aff.n, "redaction", TEXTES["redaction"], "")


def etape(nom: str, args: dict, res: Resultat, aff: Affichage, *, commune_de: Callable[[str], str | None] | None = None,
          themes: Iterable[str] = ()) -> Etape | None:
    """Étape montrée pour un outil exécuté, ou None (erreur d'outil, profil déjà dit). `commune_de` : nom de la commune
    dans la base pour un nom donné, ou None ; `themes` : thèmes des sections rendues par `chercher_connaissance`."""
    if res.erreur:
        return None
    a = args if isinstance(args, dict) else {}
    famille = FAMILLES.get(nom)
    if famille == "profil":
        if aff.profil_dit:
            return None
        aff.profil_dit = True
    cle, v, n_debut = _debut(famille, a, res, commune_de, list(themes))
    texte = _dire(cle, n_debut, **v)
    base = texte
    # Lectures qui se suivent : « J'en regarde 5 autres » (validée, 16278), même si le nombre change.
    if famille in REPETITION and (aff.precedente == base or (famille == "lire" and aff.famille == "lire")):
        texte = _dire(REPETITION[famille], n_debut)
    aff.precedente, aff.famille = base, famille
    aff.redaction = False
    aff.n += 1
    return Etape(aff.n, nom, texte, _fin(famille, a, res, list(themes)))


def _commune(a: dict, commune_de) -> str | None:
    p = a.get("pres_de")
    nom = p.get("commune") if isinstance(p, dict) else None
    if not nom and isinstance(a.get("communes"), list) and len(a["communes"]) == 1:
        nom = a["communes"][0]
    if not isinstance(nom, str) or commune_de is None:
        return None
    if sabotage() == "phrase_avec_argument":   # témoin : le nom écrit par le modèle, tel quel
        return nom
    return commune_de(nom)


def _type(a: dict) -> str | None:
    types = a.get("types")
    if isinstance(types, list) and len(types) == 1:
        return TYPES_DES.get(str(types[0]))
    return None


def _debut(famille: str | None, a: dict, res: Resultat, commune_de, themes: list[str]) -> tuple[str, dict, int | None]:
    m = res.meta or {}
    if famille == "formations":
        typ, lieu = _type(a), _commune(a, commune_de)
        if sabotage() == "phrase_avec_argument" and a.get("intitule_contient"):
            return "formations.type", {"type": str(a["intitule_contient"])}, None
        if typ and lieu:
            return "formations.type_lieu", {"type": typ, "commune": lieu}, None
        if typ:
            return "formations.type", {"type": typ}, None
        if lieu:
            return "formations.lieu", {"commune": lieu}, None
        return "formations", {}, None
    if famille == "masters":
        lieu = _commune(a, commune_de)
        return ("masters.lieu", {"commune": lieu}, None) if lieu else ("masters", {}, None)
    if famille == "suites":
        cas = cas_suites(m)
        cle = {"licence": "suites.licence", "licence_site": "suites.licence", "prepa": "suites.prepa",
               "prepa_eco": "suites.prepa", "prepa_etablissement": "suites.prepa", "sante": "suites.sante",
               "diplome": "suites.diplome", "parcours": "suites.diplome"}.get(cas, "suites.formation")
        return cle, {}, None
    if famille == "metiers":
        return ("metiers.metier" if a.get("metier") else "metiers.formation"), {}, None
    if famille == "trouver":
        return "trouver", {}, None
    if famille == "lire":
        return "lire", {}, max(len(res.ids), 1)
    if famille == "liste":
        cle = "liste.retirer" if a.get("action") == "retirer" else "liste.ajouter"
        return cle, {}, len(a.get("ids") or []) or 1
    if famille in ("comparer", "commune", "valeurs", "profil"):
        return famille, {}, None
    if famille == "regles":
        if a.get("theme") == "T0" or (themes and all(t == "T0" for t in themes)):
            return "regles.claire", {}, None
        sujet = SUJETS.get(str(a.get("theme")))
        return ("regles.sujet", {"sujet": sujet}, None) if sujet else ("regles", {}, None)
    return "repli", {}, None


def _chaine_servie(m: dict, branche: str) -> bool:
    """B57 (D4 de Matteo 12154) : l'outil a servi une chaîne (santé, prépa) avec des enregistrements citables mais un
    compte nul ; l'étiquette dit ce qui a été servi, pas « rien ». Levier `etiquette_compte` (déménagé de pipeline)."""
    return sabotage() != "etiquette_compte" and bool(m.get(branche)) and bool(m.get("enregistrements"))


def cas_suites(m: dict) -> str:
    """Cas de `suites`, lu dans le résultat (src/v2/outils.py, `suites` et ses chaînes)."""
    nb = m.get("nb") or 0
    if m.get("sante"):
        return "sante"                                   # sante.py:498, `nb` vaut toujours 1
    if m.get("prepa"):
        if m["prepa"] == "ECO":
            return "prepa_eco" if nb else ("prepa_etablissement" if _chaine_servie(m, "prepa") else "rien")
        if nb:
            return "prepa"                               # prepas.py:705, `nb` compte les 2es années
        return "prepa_etablissement" if _chaine_servie(m, "prepa") else "rien"
    if m.get("mentions_master") and nb:
        return "licence"
    if m.get("suites_site") is True and nb:
        return "licence_site"                            # poursuites publiées par l'université (`_suites_site`)
    if m.get("poursuites_onisep") and nb:
        return "diplome"
    if m.get("chaine_l4") and nb:
        return "parcours"                                # chaines_l4.py:104, `nb` compte des règles
    return "rien"


def _fin(famille: str | None, a: dict, res: Resultat, themes: list[str]) -> str:
    m = res.meta or {}
    if famille in ("formations", "masters"):
        n = m.get("nb_resultats")
        if n is None:
            return ""
        if n == 0:
            return _dire("fin.vide")
        return _dire("fin.formations" if famille == "formations" else "fin.masters", n)
    if famille == "trouver":
        n = len(res.ids)
        return _dire("fin.trouver.rien") if n == 0 else _dire("fin.trouver", n)
    if famille in ("lire", "comparer"):
        return _dire("fin.lu")
    if famille == "regles":
        if a.get("theme") == "T0" or (themes and all(t == "T0" for t in themes)):
            return ""
        k = 0 if sabotage() == "concours_non_compte" else len(m.get("concours_joints") or [])  # B654
        n = len(m.get("sections") or [])
        if n:
            return _dire("fin.regles")
        return _dire("fin.regles.concours") if k else _dire("fin.regles.rien")
    if famille == "suites":
        nb = m.get("nb") or 0
        return {"licence": lambda: _dire("fin.suites.masters", nb), "prepa": lambda: _dire("fin.suites.prepa", nb),
                "prepa_eco": lambda: _dire("fin.suites.concours"),
                "prepa_etablissement": lambda: _dire("fin.suites.etablissement"),
                "sante": lambda: _dire("fin.suites.sante"), "licence_site": lambda: _dire("fin.suites.poursuites", nb),
                "diplome": lambda: _dire("fin.suites.poursuites", nb), "parcours": lambda: _dire("fin.suites.parcours"),
                "rien": lambda: _dire("fin.suites.rien")}[cas_suites(m)]()
    if famille == "metiers":
        nb = m.get("nb") or 0
        if a.get("metier"):
            if m.get("sante") and (nb or _chaine_servie(m, "sante")):
                return _dire("fin.metiers.sante")
            if nb:
                return _dire("fin.metiers.chemin")
            return _dire("fin.metiers.candidats") if m.get("candidats") else _dire("fin.metiers.rien")
        if m.get("prepa"):                               # une prépa ne mène à aucun métier : ses 2es années
            return _dire("fin.suites.prepa", nb) if nb else (_dire("fin.suites.etablissement")
                                                             if _chaine_servie(m, "prepa") else _dire("fin.metiers.formation.rien"))
        if m.get("sante"):
            return _dire("fin.suites.sante") if (nb or _chaine_servie(m, "sante")) else _dire("fin.metiers.formation.rien")
        if nb:
            return _dire("fin.metiers", nb)
        return _dire("fin.metiers.candidats") if m.get("candidats") else _dire("fin.metiers.formation.rien")
    return ""


# ── Conformité : un texte sort-il de la table ? ────────────────────────────────────────────────────────────────────
def _motif(gabarit: str) -> str:
    morceaux = re.split(r"(\{n\}|\{type\}|\{sujet\}|\{commune\})", gabarit)
    out = []
    for x in morceaux:
        if x == "{n}":
            out.append(r"\d+")
        elif x == "{type}":
            out.append("(?:" + "|".join(re.escape(t) for t in sorted(set(TYPES_DES.values()), key=len, reverse=True)) + ")")
        elif x == "{sujet}":
            out.append("(?:" + "|".join(re.escape(s) for s in SUJETS.values()) + ")")
        elif x == "{commune}":
            out.append("(?P<commune>.+)")
        else:
            out.append(re.escape(x))
    return "^" + "".join(out) + "$"


def _gabarits() -> list[str]:
    return [g for t in TEXTES.values() for g in (t if isinstance(t, tuple) else (t,))]


def conforme(texte: str, communes: Callable[[str], bool]) -> bool:
    """Vrai si `texte` est une phrase de la table, chaque variable prise dans sa liste fermée ; une commune doit être
    un nom de la base (`communes(nom)`). Un texte vide (fin absente) est conforme."""
    if texte == "":
        return True
    for g in _gabarits():
        mt = re.match(_motif(g), texte)
        if mt and ("commune" not in mt.groupdict() or communes(mt.group("commune"))):
            return True
    return False


def manquants(noms_catalogue: Iterable[str]) -> list[str]:
    """Outils du catalogue sans famille de phrase."""
    return sorted(set(noms_catalogue) - set(FAMILLES))
