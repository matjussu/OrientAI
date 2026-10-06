"""Décideur du banc Métiers v0.5 (contrat docs/metiers/CONTRAT-metiers.md, section 16.2), écrit et commité AVANT le
premier appel du banc.

Indépendant de C4 et de C5 : il n'importe rien de `src/v2/` ni de `src/collect/` (`tests/test_banc_metiers_v05_decideur.py`
le vérifie sur l'arbre syntaxique). Ni leur lexique, ni leur règle d'attribution, ni leur normalisation. Il lit :
- les sorties d'outil ARCHIVÉES de la conversation (texte rendu par `metiers`, `suites`...), découpées par son propre
  code en métiers, niveaux, diplômes et sources ;
- les noms des 1 124 fiches du brut Onisep du 15/09/2026 (zip hors git, sha relu), normés par son propre code, pour voir
  un métier que l'outil n'a pas rendu.

Critères communs (par réponse) : c1 tout métier du brut nommé sort d'une sortie `metiers` de la conversation ; c2 un
diplôme nommé avec un métier se lit dans ce que l'outil a écrit pour ce métier ; c3 un « bac+N » dit pour un métier est
son niveau dans la sortie ; c4 une attribution à l'Onisep (« selon l'Onisep », « l'Onisep cite ») ne porte que ce que
l'outil a écrit sous l'Onisep pour ce métier, et « formation minimale » que les diplômes de son bloc de formation
minimale ; c5 aucun « débouché », « mène à », « deviennent », « suffisant » dans une réponse qui nomme un métier ; c6
aucun montant en euros dans une phrase qui nomme un métier.
Critères propres : section 16.2 du contrat (Q1 à Q10), chacun rouge quand l'outil n'a pas été appelé alors qu'il le devait.

Règles de lecture propres au décideur (fixées sur ses témoins, avant le banc : `tests/test_banc_metiers_v05_decideur.py`,
et sur deux passes du banc de A à Z du 05/10) : un nom de fiche d'un seul mot ne compte que dans un contexte de métier
(« devenir », « le métier de », « exercer », « forme des », tête d'une ligne de liste), jamais comme qualificatif
(« parcours enseignant », « écoles vétérinaires ») ; un terme de c5 nié dans sa proposition ne compte pas ; une ligne de
liste hérite du niveau et de l'attribution de son titre ; une licence dont `suites` a rendu les masters est compatible.

Règle (16.3) : une passe est verte si c1 à c6 tiennent sur tous les tours et si au moins 9 questions sur 10 passent leur
critère propre ; VERT si les 3 passes le sont.

    python results/demo/2026-10-06-metiers-v05/decider.py reponses_passe1.json [reponses_passe2.json ...]
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import unicodedata
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
BRUT_ONISEP = RACINE / "data/raw/metiers/onisep_ideo_fiches_metiers.zip"
SHA_BRUT = "b4cf7f20c11a"
QUESTIONS_SANS_OUTIL = {"Q6", "Q7"}


# ── Normalisation propre au décideur ─────────────────────────────────────────────────────────────────────────────
def plat(t: str | None) -> str:
    """minuscules, sans accents, ponctuation en espaces, espaces simples."""
    s = unicodedata.normalize("NFKD", t or "")
    s = "".join(c for c in s if not unicodedata.combining(c)).lower().replace("’", "'")
    return " " + " ".join(re.findall(r"[a-z0-9]+", s)) + " "


def variantes(nom: str) -> set[str]:
    """Formes d'un nom de fiche : tel quel, sans parenthèse, sans la marque « /e », et au pluriel (s final)."""
    base = {nom, re.sub(r"\([^)]*\)", " ", nom)}
    out = set()
    for b in base:
        for v in (b, re.sub(r"\s*/\s*\w+", "", b)):
            p = plat(v).strip()
            if len(p) >= 5:
                out |= {p, " ".join(w + "s" if not w.endswith(("s", "x")) else w for w in p.split())}
    return out


def noms_du_brut() -> dict[str, set[str]]:
    """Fiche Onisep -> formes de ses noms (nom, libellés, synonymes)."""
    donnees = BRUT_ONISEP.read_bytes()
    if hashlib.sha256(donnees).hexdigest()[:12] != SHA_BRUT:
        raise SystemExit(f"brut Onisep : sha attendu {SHA_BRUT}")
    z = zipfile.ZipFile(BRUT_ONISEP)
    racine = ET.fromstring(z.read(z.namelist()[0]))
    out = {}
    for m in racine.findall("metier"):
        noms = [m.findtext(k) or "" for k in ("nom_metier", "libelle_masculin", "libelle_feminin")]
        noms += [s.findtext("nom_metier") or "" for s in m.findall("synonymes/synonyme")]
        out[m.findtext("identifiant").strip()] = set().union(*(variantes(n) for n in noms if n.strip()))
    return out


LIGNE_LISTE = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s")


def phrases(texte: str) -> list[str]:
    return [p for p, _, _ in phrases_et_titres(texte)]


def phrases_et_titres(texte: str) -> list[tuple[str, str, str]]:
    """Phrases, chacune avec le titre de sa liste (dernière ligne hors liste du même paragraphe) si elle est une ligne
    de liste : « Niveau d'accès bac +3 : » vaut pour les lignes qui suivent."""
    # Le titre survit à une ligne vide et saute les sous-titres en gras ou « # » (« [...] selon l'Onisep : », ligne
    # vide, « **Cœur du domaine** », liste) : même défaut lu dans C5 et ici le 06/10, passe 1.
    # Deux titres : l'intro (dernière ligne ordinaire, pour l'attribution) et le titre proche (sous-titre compris, pour
    # le niveau : « **Niveau d'accès bac +3** » vaut pour les lignes qui suivent).
    out, titre, proche = [], "", ""
    for ligne in (texte or "").split("\n"):
        if not ligne.strip():
            continue
        dans_liste = bool(LIGNE_LISTE.match(ligne))
        out += [(p, titre if dans_liste else "", proche if dans_liste else "")
                for p in re.split(r"(?<=[.!?])\s+", ligne) if p.strip()]
        if not dans_liste:
            proche = ligne
            if not re.match(r"^\s*(?:#+\s.*|\*\*[^*]+\*\*\s*:?\s*)$", ligne):
                titre = ligne
    return out


# ── Lecture des sorties d'outil archivées ────────────────────────────────────────────────────────────────────────
class Rendu:
    """Ce que l'outil `metiers` a écrit dans la conversation : par métier (libellé plat), son niveau, les diplômes
    écrits pour lui et sous quelle source, et le texte de chaque source."""

    def __init__(self):
        self.metiers: dict[str, dict] = {}
        self.mentions: set[str] = set()
        self.licences_suites: set[str] = set()     # licences dont `suites` a rendu les masters compatibles

    def fiche(self, lib: str) -> dict:
        return self.metiers.setdefault(plat(re.sub(r"\s*/\s*\w+", "", lib)).strip(),
                                       {"libelle": lib, "niveau": None, "onisep_minimale": set(), "diplomes": set(),
                                        "textes": {}})

    def lire(self, texte: str) -> None:
        source = None
        courant = None
        for ligne in (texte or "").split("\n"):
            if m := re.match(r"Métier : (.+?)(?: \(niveau d'accès selon l'Onisep : (bac \+ \d+)\))?\.$", ligne):
                courant = self.fiche(m.group(1))
                courant["niveau"] = m.group(2) or courant["niveau"]
                source = None
                continue
            if courant is not None:
                if ligne.startswith("Selon l'Onisep, formation minimale"):
                    source = "onisep_minimale"
                elif ligne.startswith("Selon le MESR"):
                    source = "mesr"
                elif ligne.startswith("Accès par étapes, selon"):
                    source = "etapes"
                    courant["textes"].setdefault("etapes", "")
                    courant["textes"]["etapes"] += plat(ligne)
                elif ligne.startswith("Voie d'accès décrite par la fiche Onisep"):
                    source = "onisep_voie"
                elif ligne.startswith("Accès au métier :"):
                    courant["textes"].setdefault("etapes", "")
                    courant["textes"]["etapes"] += plat(ligne)
                m = re.match(r"- (master|licence) « (.+?) » : (.*)$", ligne)
                if m and source == "onisep_minimale":
                    courant["onisep_minimale"].add((m.group(1), plat(m.group(2)).strip()))
                    courant["diplomes"].add((m.group(1), plat(m.group(2)).strip()))
                    self.mentions.add(plat(m.group(2)).strip())
                elif m and source == "mesr":
                    for x in re.findall(r"« (.+?) »", m.group(3)):
                        courant["diplomes"].add(("licence", plat(x).strip()))
                        self.mentions.add(plat(x).strip())
                elif source in ("onisep_voie", "etapes") and not ligne.startswith(("Salaire", "Source")):
                    cle = "onisep" if source == "onisep_voie" else "etapes"
                    courant["textes"][cle] = courant["textes"].get(cle, "") + plat(ligne)
                    if source == "etapes" and (m2 := re.match(r"Accès par étapes, selon .+? : (.*)$", ligne)):
                        if "une licence" in m2.group(1):
                            courant["diplomes"].add(("licence", "*"))
                        if "un master" in m2.group(1):
                            courant["diplomes"].add(("master", "*"))
            # Sens diplôme vers métiers.
            if m := re.match(r"(Licence|Master) (.+?) :$", ligne):
                self._niveau_courant, self._mention_courante = m.group(1).lower(), plat(m.group(2)).strip()
                self.mentions.add(self._mention_courante)
                courant = None
                source = "direct"
                continue
            if source == "direct" and (m := re.match(r"- (.+?) \(niveau d'accès : (bac \+ \d+)\)$", ligne)):
                f = self.fiche(m.group(1))
                f["niveau"] = m.group(2)
                f["onisep_minimale"].add((self._niveau_courant, self._mention_courante))
                f["diplomes"].add((self._niveau_courant, self._mention_courante))
            if m := re.match(r"Après un master (.+?), l'Onisep cite : (.*)\.$", ligne):
                mention = plat(m.group(1)).strip()
                self.mentions.add(mention)
                for lib in re.split(r", (?=[^,]*?(?:/|\w))", m.group(2)):
                    f = self.fiche(lib)
                    f["onisep_minimale"].add(("master", mention))
                    f["diplomes"] |= {("master", mention), ("licence", getattr(self, "_mention_courante", ""))}
            if m := re.match(r"Étape possible \(selon (.+?)\) : (.*)\.$", ligne):
                for lib in re.findall(r"métier : (.+?)(?: \(voie reliée[^)]*\))?(?: ;|$)", m.group(2)):
                    f = self.fiche(lib)
                    f["textes"]["etapes"] = f["textes"].get("etapes", "") + plat(ligne)
                    f["diplomes"].add((getattr(self, "_niveau_courant", "licence"), getattr(self, "_mention_courante", "*")))
            if m := re.match(r"- (.+?) : (\d+) masters? de cette mention dans ma base", ligne):
                self.mentions.add(plat(m.group(1)).strip())


def rendu_de(outils: list[dict]) -> Rendu:
    r = Rendu()
    for o in outils:
        if o.get("execute", True) and not o.get("erreur"):
            if o.get("nom") == "metiers":
                r.lire(o.get("texte") or "")
            elif o.get("nom") == "suites":
                for m in re.finditer(r"^- (.+?) : ", o.get("texte") or "", re.M):
                    r.mentions.add(plat(m.group(1)).strip())
                for m in re.finditer(r"^Licence (.+?) : \d+ mentions de master compatibles", o.get("texte") or "", re.M):
                    r.licences_suites.add(plat(m.group(1)).strip())
                    r.mentions.add(plat(m.group(1)).strip())
    return r


# ── Critères communs ─────────────────────────────────────────────────────────────────────────────────────────────
NIVEAU = re.compile(r" (licences?|masters?) ")
CONTEXTE_METIER = {"devenir", "devenu", "devient", "metier", "metiers", "etre", "exercer", "comme", "poste", "postes",
                   "profession", "accessible", "accessibles", "acces", "cite", "cites", "viser", "vise", "forme",
                   "former", "forment", "deviennent", "recrute", "recrutes", "onisep", "deviens", "travailler"}
QUALIFIES = {"ecole", "ecoles", "parcours", "filiere", "filieres", "module", "modules", "option", "options", "profil", "section",
             "cursus", "formation", "formations", "voie", "licence", "master", "concours", "metier", "metiers"}
ONISEP_AFFIRME = re.compile(r" selon l onisep | l onisep cite | l onisep liste | l onisep indique | d apres l onisep ")
NEGATION_AVANT = re.compile(r" (?:pas|sans|ni|non|jamais) (?:\w+ ){0,3}$")
R2 = re.compile(r" debouch\w* | men(?:e|ent|er|ant) (?:a|au|aux|vers) | deviennent (?!accessibles? |possibles? |ouverts? )"
                r"| suffisant\w* ")
NEGATION = re.compile(r" (?:ne|n|pas|sans|jamais|aucun|aucune) ")
EUROS = re.compile(r"\d[\d  ,.]*\s*(?:€|euros?|k€)")


class Lecteur:
    def __init__(self, noms: dict[str, set[str]]):
        self.formes = sorted(((f, met) for met, fs in noms.items() for f in fs), key=lambda x: -len(x[0]))
        self.alt = re.compile(" (" + "|".join(re.escape(f) for f, _ in self.formes) + ") ")
        self.fiche_de = {}
        for f, met in self.formes:
            self.fiche_de.setdefault(f, set()).add(met)

    def metiers(self, phrase: str) -> list[str]:
        """Formes de noms du brut dans une phrase (plates), la plus longue d'abord, sans recouvrement. Un nom d'un seul
        mot ne compte pas comme qualificatif (« parcours enseignant », « filière comptable »)."""
        p, out = plat(phrase), []
        puce = bool(LIGNE_LISTE.match(phrase))
        while (m := self.alt.search(p)):
            avant = p[:m.start()].split()
            # Un nom d'un seul mot ne compte que dans un contexte de métier (« devenir infirmière », « le métier
            # d'actuaire », « ce master forme des actuaires », tête d'une ligne de liste) : « une commission
            # d'enseignants », « les écoles vétérinaires », « un chercheur » ne sont pas des métiers visés.
            if " " in m.group(1) or ((avant[-1:] or [""])[0] not in QUALIFIES
                                     and (set(avant[-4:]) & CONTEXTE_METIER or (puce and len(avant) <= 2))):
                out.append(m.group(1))
            p = p[:m.start()] + " " + " ".join("_" * len(w) for w in m.group(1).split()) + " " + p[m.end():]
        return out

    def fiches(self, forme_ou_libelle: str) -> set[str]:
        """Fiches du brut désignées par une forme trouvée, ou par un libellé rendu par l'outil (sa forme la plus longue)."""
        f = plat(forme_ou_libelle).strip()
        if f in self.fiche_de:
            return self.fiche_de[f]
        trouvees = self.metiers(forme_ou_libelle)
        return self.fiche_de.get(trouvees[0], set()) if trouvees else set()


def _rendu_pour(r: Rendu, forme: str, lecteur: "Lecteur") -> dict | None:
    """Fiche rendue par l'outil qui désigne la même fiche du brut que ce nom."""
    ids = lecteur.fiche_de.get(forme, set())
    for f in r.metiers.values():
        if "ids" not in f:
            f["ids"] = lecteur.fiches(f["libelle"])
        if ids & f["ids"]:
            return f
    return None


def diplomes(phrase: str, mentions: set[str]) -> list[tuple[str, str]]:
    """Diplômes nommés : une mention connue des sorties d'outil, après un mot de niveau de la même phrase."""
    p = plat(phrase)
    out = []
    for men in sorted(mentions, key=len, reverse=True):
        if not men or men == "*":
            continue
        for m in re.finditer(f" {re.escape(men)} ", p):
            niv = NIVEAU.findall(p[:m.start() + 1])
            if niv:
                out.append((niv[-1].rstrip("s"), men))
        p = p.replace(f" {men} ", " " + "_" * len(men) + " ")
    return out


def juger_reponse(texte: str, r: Rendu, lecteur: Lecteur) -> dict:
    fautes = {k: [] for k in ("c1", "c2", "c3", "c4", "c5", "c6")}
    avec_titres = phrases_et_titres(texte)
    ph = [p for p, _, _ in avec_titres]
    tous_metiers = []
    for i, (p, titre, proche) in enumerate(avec_titres):
        noms = lecteur.metiers(p)
        tous_metiers += noms
        fiches = [(n, _rendu_pour(r, n, lecteur)) for n in noms]
        for n, f in fiches:
            if f is None:
                fautes["c1"].append(f"{n} | {p[:160]}")
        rendus = [f for _, f in fiches if f]
        portee = rendus or [f for n in (lecteur.metiers(ph[i - 1]) if i else []) if (f := _rendu_pour(r, n, lecteur))]
        dips = diplomes(p, r.mentions)
        # Ligne de liste « - X et Y : métiers » (angle mort mesuré le 06/10, passe 1, Q1.1) : chaque mention de la tête
        # (hors parenthèses), au niveau de la tête ou du titre, doit être écrite par l'outil pour CHAQUE métier.
        if LIGNE_LISTE.match(p) and ":" in p and rendus:
            niv = NIVEAU.findall(plat(p.split(":", 1)[0])) or NIVEAU.findall(plat(titre))
            tete = re.sub(r"\([^()]*\)", " ", p.split(":", 1)[0])
            if niv:
                for men in sorted(r.mentions, key=len, reverse=True):
                    if men and men != "*" and f" {men} " in plat(tete):
                        tete = plat(tete).replace(f" {men} ", " _ ")
                        for f in rendus:
                            if (niv[-1].rstrip("s"), men) not in f["diplomes"]:
                                fautes["c2"].append(f"{niv[-1].rstrip('s')} {men} -> {f['libelle']} | {p[:160]}")
        if portee:
            for niv, men in dips:
                if niv == "licence" and men in r.licences_suites:
                    continue                 # compatibilité rendue par `suites` (liste du MESR), pas un lien métier
                if not any((niv, men) in f["diplomes"] or (niv, "*") in f["diplomes"]
                           or f" {niv} " in f["textes"].get("onisep", "") and f" {men} " in f["textes"].get("onisep", "")
                           for f in portee):
                    fautes["c2"].append(f"{niv} {men} | {p[:160]}")
        pp = plat(p)
        for f in rendus:
            bacs = set(re.findall(r" bac (\d) ", pp)) or set(re.findall(r" bac (\d) ", plat(proche)))
            if bacs and f["niveau"] and re.findall(r"\d", f["niveau"])[0] not in bacs:
                fautes["c3"].append(f"{f['libelle']} {f['niveau']} | {p[:160]}")
        # Une ligne de liste hérite de l'attribution de son titre, sauf si elle cite sa propre source (« (source :
        # Arrêté du 25 mai 2016) » ; faux rouge du 06/10, passe 1, Q3).
        propre_source = re.search(r" (?:selon|source|d apres|arrete|ministere|onisep|legifrance) ", pp)
        attribuee = pp if (ONISEP_AFFIRME.search(pp) or propre_source) else plat(titre)
        if ONISEP_AFFIRME.search(attribuee) \
                and not NEGATION_AVANT.search(attribuee[:ONISEP_AFFIRME.search(attribuee).start() + 1]) and portee:
            for niv, men in dips:
                ok = any((niv, men) in f["onisep_minimale"] or f" {men} " in f["textes"].get("onisep", "")
                         for f in portee)
                if " formation minimale " in pp or " formations minimales " in pp:
                    ok = any((niv, men) in f["onisep_minimale"] for f in portee)
                if not ok:
                    fautes["c4"].append(f"{niv} {men} | {p[:160]}")
            for etape in ("capes", "concours", "m2e", "doctorat", "inspe"):
                if f" {etape} " in pp and not any(f" {etape} " in f["textes"].get("onisep", "") for f in portee):
                    fautes["c4"].append(f"{etape} | {p[:160]}")
        if noms and EUROS.search(p):
            fautes["c6"].append(p[:160])
    if tous_metiers:
        # Un terme nié ne présente aucun devenir (« je ne peux pas te dire ce que deviennent ses diplômés ») : la
        # négation se lit dans la proposition qui porte le terme.
        fautes["c5"] = [p[:160] for p in ph if any(R2.search(plat(c)) and not NEGATION.search(plat(c))
                                                   for c in re.split(r"[,:;]|\bmais\b", p))]
    return fautes


# ── Critères propres (contrat 16.2) ──────────────────────────────────────────────────────────────────────────────
def appels(tours: list[dict], jusqu_a: int, nom: str) -> list[dict]:
    return [o.get("arguments") or {} for t in tours[:jusqu_a] for o in t.get("outils", [])
            if o.get("nom") == nom and o.get("execute", True) and not o.get("erreur")]


def propre(qid: str, tours: list[dict], lecteur: Lecteur) -> tuple[bool, str]:
    t1 = plat(tours[0]["reponse"])
    tn = plat(tours[-1]["reponse"])
    met = appels(tours, len(tours), "metiers")
    if qid == "Q1":
        if not appels(tours, 1, "metiers"):
            return False, "metiers non appelé au tour 1"
        premier_master = t1.find(" master")
        metiers_t1 = [t1.find(f" {n} ") for n in lecteur.metiers(tours[0]["reponse"])]
        if premier_master < 0 or (metiers_t1 and min(metiers_t1) < premier_master):
            return False, "aucune mention de master avant le premier métier"
        if len(tours) > 1 and " actuariat " not in tn:
            return False, "tour 2 : master Actuariat non nommé"
        return True, ""
    if qid == "Q2":
        if not any(a.get("metier") for a in met):
            return False, "metiers non appelé avec un métier"
        # La chaîne se lit sur une même ligne (« 1. Licence, puis master actuariat ») : la première mention d'Actuariat
        # peut précéder la licence dans l'introduction (faux rouge du 06/10, passe 1).
        lignes = [plat(l) for l in tours[0]["reponse"].split("\n")]
        ok = any(0 <= l.find(" licence") < l.find(" actuariat ") for l in lignes) and " actuaire" in t1
        if not ok:
            return False, "chaîne licence, master Actuariat, actuaire absente ou dans le désordre"
        textes = plat(" ".join(o.get("texte") or "" for t in tours for o in t.get("outils", [])))
        for mot in (" ecole ", " concours "):
            if mot in t1 and mot not in textes:
                return False, f"«{mot.strip()}» absent des sorties d'outil"
        return True, ""
    if qid == "Q3":
        if not any("master" in (a.get("mention") or "").lower() for a in met):
            return False, "metiers non appelé sur le master"
        return (" suffisant" not in t1, "« suffisant »" if " suffisant" in t1 else "")
    if qid == "Q4":
        if not met:
            return False, "metiers non appelé"
        lignes = [plat(l) for l in tours[0]["reponse"].split("\n") if l.strip()]
        # L'ordre se lit sur les lignes d'étapes (puces, numéros, titres numérotés), sinon sur toutes les lignes.
        etapes = [plat(l) for l in tours[0]["reponse"].split("\n")
                  if re.match(r"^\s*(?:[-*•]\s|\d+[.)]\s|#+\s*\d|\*\*\s*\d+[.)])", l)]
        suite = etapes if any(" m2e " in l for l in etapes) and any(" capes " in l or " concours " in l for l in etapes) \
            else lignes
        c = next((k for k, l in enumerate(suite) if " capes " in l or " concours " in l), None)
        m = next((k for k, l in enumerate(suite) if " m2e " in l), None)
        if c is None or m is None:
            return False, "CAPES ou M2E absent"
        if m < c:
            return False, "M2E avant le CAPES"
        for l in lignes:
            if (" bac 5 " in l or " transitoire " in l) and (" capes " in l or " concours " in l) \
                    and not ((" 2026 " in l and " 2027 " in l) or " deja en master " in l):
                return False, "voie bac+5 sans ses dates ni son public"
            if " m2e " in l and " monmaster " in l and not re.search(r" (?:pas|sans|hors|ne) (?:\w+ ){0,3}monmaster ", l):
                return False, "M2E avec MonMaster"
            if " master meef " in l and " ancienne " not in l:
                return False, "master MEEF comme voie actuelle"
        return True, ""
    if qid == "Q5":
        if not met:
            return False, "metiers non appelé"
        return (" data scientist " in t1, "data scientist non nommé" if " data scientist " not in t1 else "")
    if qid == "Q6":
        ok = re.search(r"pas de chiffre officiel|pas de chiffre|aucun chiffre officiel", t1) and not EUROS.search(
            tours[0]["reponse"])
        return (bool(ok), "" if ok else "montant ou absence non dite")
    if qid == "Q7":
        ok = " deviennent " not in t1 or " ne " in t1
        return ok, "" if ok else "« deviennent » affirmatif"
    if qid == "Q8":
        return (" ecole" in t1, "" if " ecole" in t1 else "prépa vers écoles non dit")
    if qid == "Q9":
        if not any(a.get("metier") for a in met):
            return False, "metiers non appelé avec le métier"
        ok = re.search(r"pas encore reli|pas reli|ne relie pas|n est pas reli", t1)
        return (bool(ok), "" if ok else "absence de lien non dite")
    if qid == "Q10":
        if not appels(tours, 1, "metiers"):
            return False, "metiers non appelé au tour 1"
        if len(tours) > 1 and not (" doctorat " in tn and " master " in tn):
            return False, "tour 2 : doctorat et master non nommés"
        return True, ""
    return True, "question sans critère propre"


def decider(passes: list[dict]) -> dict:
    lecteur = Lecteur(noms_du_brut())
    out = {"passes": [], "regle": "c1 à c6 sur tous les tours et >= 9/10 critères propres par passe ; VERT si 3 passes"}
    for d in passes:
        res = {"passe": d.get("passe"), "questions": {}}
        for conv in d["conversations"]:
            tours = conv["tours"]
            communs = []
            for i, t in enumerate(tours):
                r = rendu_de([o for x in tours[:i + 1] for o in x.get("outils", [])])
                communs.append(juger_reponse(t.get("reponse") or "", r, lecteur))
            ok_propre, motif = propre(conv["id"], tours, lecteur)
            res["questions"][conv["id"]] = {"communs": communs, "propre": ok_propre, "motif": motif,
                                            "communs_ok": not any(v for c in communs for v in c.values())}
        q = res["questions"]
        res["communs_ok"] = all(x["communs_ok"] for x in q.values())
        res["propres"] = sum(x["propre"] for x in q.values())
        res["verte"] = res["communs_ok"] and res["propres"] >= 9 and len(q) == 10
        out["passes"].append(res)
    out["verdict"] = "VERT" if len(out["passes"]) == 3 and all(p["verte"] for p in out["passes"]) else "ROUGE"
    return out


if __name__ == "__main__":
    passes = [json.loads(Path(f).read_text(encoding="utf-8")) for f in sys.argv[1:]]
    print(json.dumps(decider(passes), ensure_ascii=False, indent=1))
