"""Copie d'un tour vers le site (contrat v2, section C et amendements F, G ; ordre 2026-11-12-1319).

Le moteur prépare la copie EN MÉMOIRE, l'envoie signée, puis l'oublie : rien n'est écrit sur disque, aucune reprise
différée (une copie perdue vaut mieux qu'un texte brut écrit). Le site revérifie tout et répond 204 dans les deux cas.

Leviers de falsification (règle 9), `ORIENTIA_SABOTAGE_RELECTURE`, jamais posés en prod :
- `copie_sans_condition` : la copie part même si une condition manque ;
- `copie_brute` : la copie part sans caviardage ;
- `souillure_oubliee` : une santé ou une détresse vue plus tôt dans la conversation n'arrête plus les copies.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import logging
import os
import threading
import time
from collections import OrderedDict

from src.relecture.caviardage import LIEUX_ARGUMENTS, caviarder, empreinte_caviardage, signes_forts, suivre
from src.relecture.comptage import OUTILS, _n, fiches_lues

logger = logging.getLogger("orientia.relecture.copie")

SABOTAGES = ("copie_sans_condition", "copie_brute", "souillure_oubliee")
MAX_OCTETS = 65_536             # vecteur CP-R6 : au-delà, rien ne part
MEMOIRE_S = 7200.0              # la mémoire des conversations du moteur : 2 h (politique, section 4)
ENTETE = "x-clairiere-copie"


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_RELECTURE") or None
    return s if s in SABOTAGES else None


def doit_copier(variable: str, secret: bool, relecture: bool, classe: str, fin: str, court_circuit: bool, sensible: bool,
                sante: bool, souillee_avant: bool, erreur: str | None, avis: int | None) -> bool:
    """La table `envois` des vecteurs du contrat, à la lettre : une seule condition qui manque, et rien ne part."""
    if _sabotage() == "copie_sans_condition":
        return True
    return (variable == "copie" and secret and relecture and classe not in ("sans_compte", "temoin")
            and fin == "normale" and erreur is None and not sensible and not sante and not souillee_avant and avis == 200)


class Memoire:
    """Ce que le moteur retient 2 h, en mémoire seulement (une instance, contrat de prod) : les conversations où une
    santé ou une détresse a été vue (plus aucune copie), et le thème de chaque tour (réponse au signalement, E1)."""

    def __init__(self, duree_s: float = MEMOIRE_S, horloge=time.monotonic, maximum: int = 50_000):
        self.duree_s, self.horloge, self.maximum = duree_s, horloge, maximum
        self._souillees: OrderedDict = OrderedDict()
        self._themes: OrderedDict = OrderedDict()
        self._verrou = threading.Lock()

    def _purger(self, d: OrderedDict, t: float) -> None:
        while d and (t - next(iter(d.values()))[1] > self.duree_s or len(d) > self.maximum):
            d.popitem(last=False)

    def souiller(self, conversation: str) -> None:
        with self._verrou:
            self._souillees.pop(conversation, None)
            self._souillees[conversation] = (True, self.horloge())

    def souillee(self, conversation: str) -> bool:
        if _sabotage() == "souillure_oubliee":
            return False
        with self._verrou:
            self._purger(self._souillees, self.horloge())
            return conversation in self._souillees

    def noter_theme(self, tour_id: str, theme: str | None) -> None:
        if not tour_id or theme is None:
            return
        with self._verrou:
            self._themes.pop(tour_id, None)
            self._themes[tour_id] = (theme, self.horloge())

    def theme(self, tour_id: str) -> str:
        with self._verrou:
            self._purger(self._themes, self.horloge())
            v = self._themes.get(tour_id)
            return v[0] if v else "inconnu"


def _caviarder_valeur(v, connus, eleve, lieu: bool = False):
    """Les arguments d'une étape. Sous une clé de lieu (`communes`, `zone_visee`...), une commune n'est jamais une personne."""
    if isinstance(v, str):
        return suivre(v, connus, lieu, eleve)
    if isinstance(v, list):
        return [_caviarder_valeur(x, connus, eleve, lieu) for x in v]
    if isinstance(v, dict):
        return {k: _caviarder_valeur(x, connus, eleve, lieu or k in LIEUX_ARGUMENTS) for k, x in v.items()}
    return v


def preparer(tour_id: str, question: str, reponse_lue: str, trace: dict, theme: str, rien_trouve: bool,
             reformulation: bool, cout_usd, latence_s, version: str, consigne_classement_sha: str | None = None,
             caviardage_sha: str | None = None, precedents: list[str] | tuple | None = ()) -> str | None:
    """Le corps de la copie, ou None s'il dépasse MAX_OCTETS ou s'il RESTE un signe d'identifiant fort après le
    caviardage (décision de Matteo 15272 : dans le doute, pas de copie). Clés : exactement celles du vecteur CP1.
    `precedents` : les messages de l'élève avant ce tour (même conversation). La réponse ne suit plus que les messages
    de l'élève (ordre 2026-11-13-0921) : None, c'est-à-dire des messages précédents illisibles, et rien ne part, car un
    prénom donné plus tôt et repris par Claire ne serait plus retiré."""
    if precedents is None and _sabotage() != "copie_brute":
        logger.info("copie %s : messages précédents illisibles, non envoyée", tour_id)
        return None
    if _sabotage() == "copie_brute":
        q, r, retraits, connus = question, reponse_lue, {}, []
    else:
        c = caviarder(question, reponse_lue, precedents)
        q, r, retraits, connus = c.question, c.reponse, c.retraits, c.connus
    etapes = []
    for o in (trace or {}).get("outils") or []:
        args = o.get("arguments")
        etapes.append({"outil": o.get("nom") if o.get("nom") in OUTILS else "inconnu",
                       "args": _caviarder_valeur(args if isinstance(args, (dict, list)) else str(args or ""), connus,
                                                 [question] + list(precedents or ())),
                       "n": _n(o)})
    if _sabotage() != "copie_brute":
        reste = signes_forts(q) + signes_forts(r or "") + signes_forts(json.dumps(etapes, ensure_ascii=False))
        if reste:
            logger.info("copie %s : signe fort résiduel (%s), non envoyée", tour_id, ",".join(sorted(set(reste))))
            return None
    corps = json.dumps({"v": 1, "tour_id": tour_id, "question": q, "reponse": r, "retraits": retraits, "theme": theme,
                        "fiches": fiches_lues(trace), "rien_trouve": rien_trouve, "reformulation": reformulation,
                        "etapes": etapes, "cout_usd": cout_usd, "latence_s": latence_s, "version": version,
                        # Amendement H : quelle consigne de classement et quel caviardage ont filtré CETTE copie.
                        "consigne_classement_sha": consigne_classement_sha or _sha_consigne(),
                        "caviardage_sha": caviardage_sha or empreinte_caviardage()},
                       ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    if len(corps.encode("utf-8")) > MAX_OCTETS:
        logger.warning("copie %s : %d octets, non envoyée", tour_id, len(corps.encode("utf-8")))
        return None
    return corps


def _sha_consigne() -> str:
    from src.relecture.classement import CONSIGNE
    return hashlib.sha256(CONSIGNE.encode("utf-8")).hexdigest()[:12]


def signature(corps: str, horodatage: int, secret: str) -> str:
    return "t=%d,v1=%s" % (horodatage, hmac.new(secret.encode(), f"{horodatage}.{corps}".encode("utf-8"), hashlib.sha256).hexdigest())


def _poster(url: str, corps: str, entete: str) -> int:
    import httpx
    return httpx.post(url, content=corps.encode("utf-8"), headers={"content-type": "application/json", ENTETE: entete},
                      timeout=10.0).status_code


def envoyer(corps: str, attendre=time.sleep) -> int | None:
    """Un essai, et un second à 5 s sur erreur réseau ou 5xx ; puis la copie est oubliée. Rend le statut final."""
    site, secret = os.environ.get("CLAIRIERE_SITE_URL"), os.environ.get("CLAIRIERE_COPIE_SECRET")
    if not site or not secret:
        return None
    url = f"{site.rstrip('/')}/api/v1/moteur/copie"
    statut = None
    for pause in (0.0, 5.0):
        attendre(pause)
        try:
            statut = _poster(url, corps, signature(corps, int(time.time()), secret))
        except Exception as exc:  # noqa: BLE001 (réseau : un second essai, puis l'oubli)
            logger.warning("copie : essai en échec (%s)", type(exc).__name__)
            statut = None
            continue
        if statut < 500:
            break
    if statut not in (204,):
        logger.warning("copie : statut %s", statut)
    return statut
