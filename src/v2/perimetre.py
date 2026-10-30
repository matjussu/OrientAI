"""Phrase de périmètre calculée depuis la base (lot 1 éco-gestion, ordre 2026-10-22-1450, B119 ; règle de Matteo : par
mécanisme, pas par micro-correctif du prompt).

Une seule source pour trois sorties : la phrase du prompt (emplacement `{{PERIMETRE}}` de la consigne v8, rempli par
`prompt.systeme`), la phrase d'une recherche vide (`PERIMETRE_VIDE` de la v2n) et la note d'une recherche qui nomme un
domaine non couvert. Couvert = un domaine d'affichage relu auquel correspond une raison d'inclusion de la base
(`formation.domaine`, table `inclusion` de `perimetre.json`) ; non couvert = tout autre libellé d'affichage relu de la
base, le droit compris. Mesure du 22/10 (test d'accès, base de prod) : la v7.1 disait « maths, informatique, numérique,
santé » en dur, et une recherche « licence de droit » rendait des doubles licences sans rien dire du droit.

Leviers (`ORIENTIA_SABOTAGE_V2`) : `perimetre_fige` (la phrase de la v7.1, sans l'économie-gestion) ; `perimetre_sans_droit`
(le droit retiré des non couverts).
"""
from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

REGLES = json.loads(Path(__file__).with_name("perimetre.json").read_text(encoding="utf-8"))
EMPLACEMENT = "{{PERIMETRE}}"
# Relecture P1 (Matteo 13687) : phrase fixe sur les écoles spécifiques, ajoutée aux deux phrases ; à retirer en P2 (B235).
FIXE = {k: v for k, v in REGLES.get("fixe_p1", {}).items() if not k.startswith("_")}
NON_PRECISE = "non_precise"        # src/collect/base_etape_c.DOMAINE_NON_PRECISE, raison interne (B263)
# Lot Dauphine (conception B, Jarvis 30/10) : domaine propre des fiches nées d'un site d'université
# (src/collect/sites_universite.DOMAINE). Hors de tout périmètre national : ni phrase, ni rattachement.
SITE_UNIVERSITE = "site_universite"
HORS_PHRASE = (NON_PRECISE, SITE_UNIVERSITE)
# La phrase de la v7.1 (prompt l. 59, PERIMETRE_VIDE de la v2l), rendue par le levier `perimetre_fige`.
FIGEE = "Tes sources couvrent en détail les maths, l'informatique, le numérique et la santé."


def _sabotage() -> str | None:
    from src.v2.verificateur import _sabotage as sabotage_v2   # registre unique des leviers de la v2
    return sabotage_v2()


def _norme(texte: str) -> str:
    s = unicodedata.normalize("NFKD", (texte or "").lower()).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", s)).strip()


def _liste(morceaux: list[str]) -> str:
    """« a, b, c, ainsi que d » : « et » apparaît déjà dans plusieurs libellés (« l'économie et la gestion »)."""
    return morceaux[0] if len(morceaux) == 1 else ", ".join(morceaux[:-1]) + ", ainsi que " + morceaux[-1]


_VIDES = {"de", "des", "du", "la", "le", "les", "et", "l", "d", "en", "aux", "au"}


# Seuils de B132 : un CHOIX (22/10), pas une mesure ; ils retiennent les deux groupes nommés ci-dessus et aucun autre de
# la base du lot (le suivant, les doubles licences E01, compte 47 fiches).
GROUPE_MIN, PART_MIN = 50, 0.5


def _racines(texte: str) -> set[str]:
    """Racines des mots pleins (6 premières lettres des mots de 5 lettres et plus) : « écoles d'ingénieurs » et
    « sciences de l'ingénieur » partagent « ingeni »."""
    return {m[:6] for m in _norme(texte).split() if len(m) >= 5 and m not in _VIDES}


@dataclass(frozen=True)
class Perimetre:
    couverts: tuple[str, ...]          # clés d'affichage, dans l'ordre d'affichage
    non_couverts: tuple[str, ...]
    libelles: dict[str, str]           # clé -> libellé d'affichage relu (noeud dom:aff de la base)
    # B132 : exemples de formations couvertes rangées hors des domaines couverts, chacun (désignation, clé couverte,
    # toutes ou non) : les groupes d'une même règle d'entrée dont au moins la moitié des fiches (et au moins GROUPE_MIN)
    # sont rangées en principal hors des domaines couverts (mesure du 22/10 : prépas scientifiques M01, 320 sur 444 ;
    # BTS CIEL I06, 458 sur 458), puis les types dont le nom évoque un domaine non couvert (écoles d'ingénieurs, 40 sur 40
    # incluses par l'informatique).
    rattaches: tuple[tuple[str, str, bool], ...] = ()

    @classmethod
    def depuis_base(cls, con) -> "Perimetre":
        aff = {}
        for noeud, libelle, attributs in con.execute(
                "SELECT noeud_id, libelle, attributs_json FROM noeud WHERE noeud_id LIKE 'dom:aff:%'"):
            a = json.loads(attributs or "{}")
            if a.get("statut") == "valide":
                aff[noeud.removeprefix("dom:aff:")] = (libelle, int(a["ordre"]))
        # Train P2 (B263, Matteo 13739) : « non_precise » est la raison INTERNE d'une formation sans domaine sûr ; elle
        # n'entre ni dans la phrase ni dans les rattachements (aucune phrase élève sur le domaine).
        inclusions = {r[0] for r in con.execute("SELECT DISTINCT domaine FROM formation")} - set(HORS_PHRASE)
        inconnues = inclusions - set(REGLES["inclusion"])
        if inconnues:
            raise ValueError(f"perimetre.json : raison d'inclusion sans domaine d'affichage {sorted(inconnues)}")
        sans_phrase = set(aff) - set(REGLES["phrase"])
        if sans_phrase:
            raise ValueError(f"perimetre.json : libellé d'affichage sans forme de phrase {sorted(sans_phrase)}")
        couverts = {REGLES["inclusion"][d] for d in inclusions}
        ordre = sorted(aff, key=lambda k: aff[k][1])
        non_couverts = [k for k in ordre if k not in couverts]
        if _sabotage() == "perimetre_sans_droit":
            non_couverts = [k for k in non_couverts if k != "droit"]
        from src.v2.outils import SIGLES, TYPES_PHRASE, normaliser
        evoques = set().union(*(_racines(aff[k][0]) for k in non_couverts)) if non_couverts else set()
        rattaches = []
        groupes: dict[tuple, list] = {}
        # Train P1 (B195) : la vue récursive lue une fois. Mesure du 27/10 sur la base L3 (30 043 formations) : une
        # requête par formation prenait 175 s à l'ouverture, la vue entière se lit en 0,9 s ; même ensemble par fiche.
        principaux: dict[str, set[str]] = {}
        for fid, cle in con.execute("SELECT id, cle FROM rangement_lu WHERE role = 'principal'"):
            principaux.setdefault(fid, set()).add(cle)
        for fid, dom, regle, typ, fil in con.execute("SELECT id, domaine, domaine_regle, type, filiere FROM formation"):
            if dom in HORS_PHRASE:
                continue
            ps = principaux.get(fid, set())
            g = groupes.setdefault((REGLES["inclusion"][dom], regle), [0, 0, {}, set()])
            g[0] += 1
            g[1] += bool(ps - couverts)
            g[2][typ] = g[2].get(typ, 0) + 1
            g[3].add(fil or "")
        for (cle, regle), (n, hors, types, fils) in sorted(groupes.items(), key=lambda x: -x[1][1]):
            if regle in ("anterieur", "cascade") or n < GROUPE_MIN or hors < PART_MIN * n or _sabotage() == "perimetre_sans_rattaches":
                continue
            typ = max(types, key=types.get)
            # Désignation tirée de la base : filières courtes nommées, sinon le sigle de la table relue qu'elles portent.
            # (un sigle de diplôme se lit en plusieurs mots : « ciel », pas l'abréviation « info »)
            sigles = sorted({s.upper() for f in fils for s, lecs in SIGLES.items()
                             if any(len(l.split()) >= 3 and l in normaliser(f) for l in lecs)})
            noms = sorted(fils) if all(0 < len(f) <= 6 for f in fils) else sigles
            rattaches.append((f"{TYPES_PHRASE.get(typ, typ)} {', '.join(noms)}".strip(), cle, False))
        for typ, nom in sorted(TYPES_PHRASE.items()):
            if not (_racines(nom) & evoques) or _sabotage() == "perimetre_sans_rattaches":
                continue
            par = {}
            for (dom,) in con.execute("SELECT domaine FROM formation WHERE type = ? AND domaine NOT IN (?, ?)",
                                      (typ, *HORS_PHRASE)):
                cle = REGLES["inclusion"][dom]
                par[cle] = par.get(cle, 0) + 1
            if par:
                cle, n = max(par.items(), key=lambda x: (x[1], x[0]))
                rattaches.append((nom, cle, n == sum(par.values())))
        return cls(tuple(k for k in ordre if k in couverts), tuple(non_couverts), {k: v[0] for k, v in aff.items()},
                   tuple(rattaches))

    def phrase(self) -> str:
        """La phrase du prompt (emplacement {{PERIMETRE}} de la v8)."""
        if _sabotage() == "perimetre_fige":
            return FIGEE
        txt = f"Tes sources couvrent en détail {_liste([REGLES['phrase'][k] for k in self.couverts])}."
        if self.non_couverts:
            exemples = " ; ".join(f"les {nom} de tes sources, {'toutes ' if toutes else ''}relevant du domaine "
                                  f"{self.libelles[cle]}" for nom, cle, toutes in self.rattaches)
            txt += (f" D'autres domaines ({', '.join(REGLES['phrase'][k] for k in self.non_couverts)}) n'y apparaissent "
                    "que par des formations rattachées à ceux-là"
                    + (f", par exemple {exemples}" if exemples else "")
                    + ". Pour ces autres domaines, ce n'est jamais la liste complète.")
        return f"{txt} {FIXE['prompt']}" if FIXE else txt

    def phrase_vide(self) -> str:
        """`PERIMETRE_VIDE` de la v2n : la phrase d'une recherche qui ne rend rien."""
        couverts = ("l'informatique, le numérique, la santé et les maths" if _sabotage() == "perimetre_fige"
                    else _liste([REGLES["phrase"][k] for k in self.couverts]))
        fixe = f" {FIXE['vide']}" if FIXE else ""
        return (f"0 dans la base ne veut pas dire 0 en réalité : la base couvre en détail {couverts}, et l'apprentissage "
                f"seulement en partie.{fixe} Élargis ou reformule la recherche ; sinon dis « je n'en trouve pas dans ma "
                "base », jamais « il n'en existe pas ».")

    def nommes(self, texte: str | None) -> list[str]:
        """Domaines non couverts dont la demande écrit le libellé relu en entier (« droit », « sport »)."""
        n = f" {_norme(texte)} "
        return [k for k in self.non_couverts if f" {_norme(self.libelles[k])} " in n]

    def note(self, cles: list[str]) -> str:
        """Note d'une recherche qui nomme un domaine non couvert (R3 du contrat éco-gestion)."""
        noms = _liste([REGLES["phrase"][k] for k in cles])
        return (f"Ma base ne couvre {noms} que par des formations rattachées à un domaine couvert ; celles rendues ici en "
                "font partie. Ce n'est pas la liste complète des formations de ce domaine, et l'absence d'une formation "
                "dans ma base ne dit rien de son existence.")
