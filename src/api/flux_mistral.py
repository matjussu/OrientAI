"""Appel du cerveau chez Mistral en flux, pour basculer chez Scaleway quand Mistral est muet ou très lent (B685, ordre
2026-11-24-1805, go de Jarvis du 24/11 sur la conception).

Pourquoi : le 24/11 à midi, le tour témoin `bts_info` a passé 171,03 s sur un seul appel au cerveau chez Mistral
(1 486 jetons, environ 8,7 jetons par seconde), puis l'échéance, sans bascule : sans flux, le client ne voit rien avant
la réponse complète (`results/demo/2026-11-24-cerveau-mistral-prod-temoins/RAPPORT.md`). Le banc de Claudette 1 du même
jour a eu des appels de 98 à 207 s à 4,2 à 14,4 jetons par seconde. Mesure et options comparées :
`docs/fiabilite/b685/MESURE.md`.

Ce transport se place sous le client SDK de Mistral, comme `flux_scaleway.TransportFlux` sous celui de Scaleway, et
n'en change que les points d'accroche :
- **Seul le cerveau passe en flux** (`modeles`, par défaut `zai-glm-5-3`) : le filtre (`mistral-small`) et l'embedding
  passent tels quels.
- **Pas de `stream_options`** : la sonde du 24/11 (`docs/fiabilite/b685/sonde/`) établit que Mistral rend l'usage (cache
  et raisonnement compris) dans le dernier morceau sans lui ; qu'il accepte `stream_options` n'est pas établi, et un
  422 ne bascule pas.
- **Rassemblement propre à Mistral** : le raisonnement arrive en morceaux `thinking` dans `content` (une liste), le
  texte en chaîne ; la réponse rendue au SDK a la forme sans flux de Mistral (`content` = `[thinking, text]`), même
  forme lue par le SDK qu'un appel sans flux (sonde du 24/11, comparateur rouge sur le rassemblement de Scaleway).
- **Silence** : `flux_scaleway.SILENCE_S` (15 s), au-dessus du plus long premier octet de GLM chez Mistral en flux,
  12,0 s sur 75 appels du rejeu du 20/10 (`docs/fiabilite/b172/MESURE.md`, section 2).
- **Débit** : à partir de `FENETRE_S` de temps actif après le premier octet, à chaque paquet reçu, moins de
  `CARACTERES_MIN` caractères (texte, raisonnement, arguments d'outils) sur les `FENETRE_S` dernières secondes de temps
  actif lève `FournisseurLent`, une erreur réseau qui n'est pas un dépassement de temps : `cerveau.doit_basculer` la
  rejoue chez Scaleway. Un flux qui écrit au moins à ce débit jusqu'à l'échéance reste un dépassement de temps, sans
  bascule (P1 : emballement).
- **Temps actif** : un trou entre deux paquets n'y compte que pour `TROU_S` au plus. Un trou relève du silence, déjà
  surveillé à 15 s : le débit ne juge que le temps où les octets arrivent (relecture indépendante du 24/11 : sans cela,
  une pause normale de plus de 9,5 s au débit normal le plus bas faisait basculer à tort).
- **Plancher en temps réel** (contre-relecture du 24/11) : le temps actif laisse passer un flux lent qui envoie des
  rafales espacées de 2 à 15 s (11 paquets de 141 caractères tiennent dans 20 s actives). À partir de `FENETRE_REELLE_S`
  après le premier octet, moins de `CARACTERES_MIN_REEL` caractères sur les `FENETRE_REELLE_S` dernières secondes
  RÉELLES lève aussi `FournisseurLent`, quelle que soit la forme des paquets.
- Après la raison de fin, plus aucun contrôle (`flux_scaleway.TransportFlux`) : une réponse finie n'est jamais jetée.

Leviers de falsification (règle 9), `ORIENTIA_SABOTAGE_CERVEAU`, jamais posés en prod :
- `silence_mistral_ignore` : le silence n'est plus surveillé chez Mistral ;
- `lenteur_ignoree` : le débit n'est plus contrôlé (le défaut du 24/11 revient) ;
- `pause_comptee` : un trou compte pour sa durée entière dans la fenêtre (le défaut de la relecture revient) ;
- `plancher_reel_ignore` : le plancher en temps réel n'est plus contrôlé (la brèche des rafales revient) ;
- `seuil_d_avant` : la fenêtre active reprend le seuil de B685, 20 jetons par seconde (le défaut du 05/12 revient : un
  creux de 20 s dans un appel qui écrit encore bascule) ;
- `controle_apres_fin` (dans `flux_scaleway`) : le contrôle continue après la raison de fin.
"""
from __future__ import annotations

from collections import deque

import httpx

from src.api.flux_scaleway import SILENCE_S, TransportFlux

# 10 jetons par seconde depuis l'ordre 2026-12-05-1203 (décision de Matteo 16496, recommandation R1 de
# `docs/fiabilite/lenteur-mistral/RAPPORT.md`). Mesure, sur les journaux de prod en flux du 25/11 au 03/12 (94 tours) :
# 7 bascules pour lenteur ; 3 à 2,7 à 6,0 jetons par seconde au jugement, que ce seuil garde ; 4 à 12,6 à 19,9, qu'il ne
# bascule plus, dont les 2 qui avaient duré plus d'une minute écrivaient à 67 et 27 jetons par seconde au plus bas sur
# 60 s réelles (un creux de 20 s, pas un appel lent). Les 97 appels aboutis jugés étaient tous au-dessus de 20,8 jetons
# par seconde sur 20 s actives. Non établi : qu'un creux de 20 s se referme (un seul témoin) ; le suivi est B855.
# Avant (B685, `docs/fiabilite/b685/MESURE.md`) : 20, sous la moitié du plus lent appel normal du rejeu du 20/10 (38,2
# jetons par seconde), au-dessus du plus rapide des appels lents du 24/11 (14,4, sans flux, premier octet compris).
DEBIT_MIN_JETONS_S = 10.0
DEBIT_MIN_JETONS_S_D_AVANT = 20.0  # levier `seuil_d_avant` seulement
# Fenêtre de 20 s : 400 jetons attendus au seuil, assez pour ne pas juger sur un paquet ; elle commence au premier octet,
# déjà borné par le silence.
FENETRE_S = 20.0
# 3,87 caractères par jeton : médiane de 37 appels de GLM chez Mistral au rejeu du 20/10 (caractères de raisonnement
# sur jetons de raisonnement, de 2,88 à 4,48). Aux bornes : un appel à 38,2 jetons par seconde rend au moins 2 200
# caractères en 20 s (2,88 par jeton) ; un appel à 14,4 en rend au plus 1 290 (4,48 par jeton).
CARACTERES_PAR_JETON = 3.87
CARACTERES_MIN = round(DEBIT_MIN_JETONS_S * FENETRE_S * CARACTERES_PAR_JETON)
CARACTERES_MIN_D_AVANT = round(DEBIT_MIN_JETONS_S_D_AVANT * FENETRE_S * CARACTERES_PAR_JETON)
# Trou compté au plus 2 s dans le temps actif. Ce qu'il protège : au débit normal le plus bas (38,2 jetons par seconde,
# environ 148 caractères par seconde), une pause de durée quelconque laisse au moins 148 x (20 - 2) = 2 664 caractères
# sur la fenêtre, au-dessus de 774 (et de 1 548, le seuil d'avant le 05/12). Ce qu'il laisse passer (contre-relecture
# du 24/11) : un trou de 2 à 15 s ne compte que pour 2 s, donc 11 paquets tiennent dans une fenêtre de 20 s actives
# (ses deux bornes comprises), et des rafales d'au moins 71 caractères (environ 18 jetons ; 141 au seuil d'avant)
# espacées de moins de 15 s échappent au contrôle actif quel que soit leur débit réel. La taille des paquets d'un appel
# LENT n'est pas mesurée (la sonde du 24/11, 3,3 à 3,5 jetons par paquet, vient d'appels rapides) : la brèche est
# fermée par le plancher en temps réel ci-dessous, pas par une hypothèse sur les paquets.
TROU_S = 2.0
# Plancher en temps réel : moins de 10 jetons par seconde sur 60 s réelles, à partir du premier octet (proposition du
# relecteur, chiffrée ici). Seuil : 10 x 60 x 3,87 = 2 322 caractères. Ce qui ne le franchit pas : une pause de 15 s (au-
# delà, le silence coupe) au débit normal le plus bas laisse 148 x 45 = 6 660 caractères ; il faudrait plus de 44 s de
# trous dans 60 s, donc au moins trois trous de près de 15 s. Sur les 20 appels de 60 s ou plus de la mesure (sans flux,
# dédoublonnés), seuls 4 sont sous 10 jetons par seconde en moyenne, les appels lents du 16/11 (Q09) et du 24/11 (FJ-01,
# FJ-03, FJ-05) ; le suivant est à 13,2 (FJ-04, même banc lent), et toutes les réflexions normales sont au-dessus de 40.
# Depuis le 05/12, les deux seuils sont à 10 jetons par seconde : un flux qui écrit entre 10 et 20 n'est plus coupé, ni
# en temps actif ni en temps réel, par décision (ordre 2026-12-05-1203) ; un flux sous 10 en rafales de plus de 71
# caractères passe le contrôle actif et reste coupé par ce plancher.
DEBIT_MIN_REEL_JETONS_S = 10.0
FENETRE_REELLE_S = 60.0
CARACTERES_MIN_REEL = round(DEBIT_MIN_REEL_JETONS_S * FENETRE_REELLE_S * CARACTERES_PAR_JETON)


class FournisseurLent(httpx.TransportError):
    """Mistral écrit sous le débit minimal sur une fenêtre entière : panne lente, pas emballement (B685)."""


def _sabotage() -> str | None:
    from src.api.cerveau import _sabotage as s
    return s()


def _parts(delta: dict) -> tuple[list[str], list[str]]:
    """Raisonnement et texte d'un `delta` de Mistral : `content` en chaîne, ou liste de morceaux `thinking` et `text`."""
    pense, texte = [], []
    c = delta.get("content")
    if isinstance(c, str):
        texte.append(c)
    elif isinstance(c, list):
        for p in c:
            if not isinstance(p, dict):
                continue
            if p.get("type") == "thinking":
                pense += [x.get("text") or "" for x in p.get("thinking") or [] if isinstance(x, dict)
                          and x.get("type") == "text"]
            elif p.get("type") == "text":
                texte.append(p.get("text") or "")
    return pense, texte


def caracteres(morceau: dict) -> int:
    """Caractères écrits par le modèle dans un morceau : raisonnement, texte et arguments d'outils."""
    n = 0
    for ch in morceau.get("choices") or []:
        d = ch.get("delta") or {}
        pense, texte = _parts(d)
        n += sum(map(len, pense)) + sum(map(len, texte))
        for tc in d.get("tool_calls") or []:
            a = (tc.get("function") or {}).get("arguments")
            n += len(a) if isinstance(a, str) else 0
    return n


def rassembler_mistral(morceaux: list[dict]) -> dict:
    """Réponse sans flux de Mistral (`chat.completion`) à partir des morceaux : `content` en liste (`thinking` fermé, puis
    `text` s'il y a du texte), appels d'outils recollés par index (les morceaux suivants portent `name` vide), raison de
    fin et usage du dernier morceau. Forme de la réponse sans flux : sonde du 24/11."""
    tete = next((m for m in morceaux if m.get("choices") is not None), morceaux[0] if morceaux else {})
    pense, texte, outils, fin, usage = [], [], {}, None, None
    for m in morceaux:
        if m.get("usage"):
            usage = m["usage"]
        for ch in m.get("choices") or []:
            fin = ch.get("finish_reason") or fin
            d = ch.get("delta") or {}
            p, t = _parts(d)
            pense += p
            texte += t
            for i, tc in enumerate(d.get("tool_calls") or []):
                k = tc.get("index", i)
                a = outils.setdefault(k, {"id": None, "type": "function",
                                          "function": {"name": None, "arguments": ""}, "index": k})
                a["id"] = tc.get("id") or a["id"]
                f = tc.get("function") or {}
                a["function"]["name"] = f.get("name") or a["function"]["name"]
                if isinstance(f.get("arguments"), str):
                    a["function"]["arguments"] += f["arguments"]
    contenu = ([{"type": "thinking", "thinking": [{"type": "text", "text": "".join(pense)}], "closed": True}]
               if pense else []) + ([{"type": "text", "text": "".join(texte)}] if "".join(texte) else [])
    message = {"role": "assistant", "tool_calls": [outils[k] for k in sorted(outils)] or None, "content": contenu or None}
    return {"id": tete.get("id"), "object": "chat.completion", "created": tete.get("created"), "model": tete.get("model"),
            "choices": [{"index": 0, "message": message, "finish_reason": fin}], "usage": usage}


class TransportFluxMistral(TransportFlux):
    """Transport du client Mistral quand le cerveau y est servi avec Scaleway en secours (`src/api/v2.py`). `mesure`
    porte aussi `fenetre_min_car` : le plus petit nombre de caractères reçus sur une fenêtre entière de l'appel (None si
    l'appel a fini avant la première fenêtre), relevé pour la surveillance des bascules pour lenteur."""

    nom = "Mistral"

    def __init__(self, interne: httpx.BaseTransport | None = None, silence_s: float = SILENCE_S, horloge=None,
                 modeles: tuple[str, ...] | None = None, fenetre_s: float = FENETRE_S,
                 caracteres_min: int = CARACTERES_MIN, trou_s: float = TROU_S,
                 fenetre_reelle_s: float = FENETRE_REELLE_S, caracteres_min_reel: int = CARACTERES_MIN_REEL):
        kw = {} if horloge is None else {"horloge": horloge}
        super().__init__(interne, silence_s=silence_s, **kw)
        if modeles is None:
            from src.v2.pipeline import MODELE
            modeles = (MODELE,)
        self.modeles = tuple(modeles)
        self.fenetre_s = fenetre_s
        self.caracteres_min = caracteres_min
        self.trou_s = trou_s
        self.fenetre_reelle_s = fenetre_reelle_s
        self.caracteres_min_reel = caracteres_min_reel
        self._reel: deque = deque()        # (instant réel, caractères reçus) par paquet
        self._premier: float | None = None
        self._fenetre: deque = deque()     # (temps actif, caractères reçus) par paquet
        self._dernier: float | None = None
        self._actif = 0.0

    def _en_flux(self, corps: dict) -> bool:
        return not corps.get("stream") and corps.get("model") in self.modeles

    def _preparer(self, corps: dict) -> None:
        corps["stream"] = True

    def _rassembler(self, morceaux: list[dict]) -> dict:
        return rassembler_mistral(morceaux)

    def _silence_ignoree(self) -> bool:
        return _sabotage() == "silence_mistral_ignore"

    def _debut(self, mesure: dict) -> None:
        self._fenetre, self._dernier, self._actif = deque(), None, 0.0
        self._reel, self._premier = deque(), None
        mesure["fenetre_min_car"] = None
        mesure["fenetre_reelle_min_car"] = None

    def _controle(self, maintenant: float, nouveaux: list[dict], mesure: dict) -> None:
        if self._dernier is not None:
            trou = maintenant - self._dernier
            self._actif += trou if _sabotage() == "pause_comptee" else min(trou, self.trou_s)
        self._dernier = maintenant
        n = sum(caracteres(m) for m in nouveaux)
        self._controle_reel(maintenant, n, mesure)
        self._fenetre.append((self._actif, n))
        while self._fenetre and self._fenetre[0][0] < self._actif - self.fenetre_s:
            self._fenetre.popleft()
        if self._actif < self.fenetre_s:
            return
        recus = sum(n for _, n in self._fenetre)
        mesure["fenetre_min_car"] = recus if mesure["fenetre_min_car"] is None else min(mesure["fenetre_min_car"], recus)
        seuil = max(self.caracteres_min, CARACTERES_MIN_D_AVANT) if _sabotage() == "seuil_d_avant" else self.caracteres_min
        if recus < seuil and _sabotage() != "lenteur_ignoree":
            raise FournisseurLent(f"Mistral : {recus} caractères en {self.fenetre_s:g} s de temps actif, sous "
                                  f"{seuil} ({self._actif:.1f} s actives après le premier octet)")

    def _controle_reel(self, maintenant: float, n: int, mesure: dict) -> None:
        """Plancher en temps réel : fenêtre glissante de `fenetre_reelle_s` secondes réelles, jugée à partir de
        `fenetre_reelle_s` après le premier octet."""
        if self._premier is None:
            self._premier = maintenant
        self._reel.append((maintenant, n))
        while self._reel and self._reel[0][0] < maintenant - self.fenetre_reelle_s:
            self._reel.popleft()
        if maintenant - self._premier < self.fenetre_reelle_s:
            return
        recus = sum(k for _, k in self._reel)
        m = mesure["fenetre_reelle_min_car"]
        mesure["fenetre_reelle_min_car"] = recus if m is None else min(m, recus)
        if recus < self.caracteres_min_reel and _sabotage() not in ("lenteur_ignoree", "plancher_reel_ignore"):
            raise FournisseurLent(f"Mistral : {recus} caractères en {self.fenetre_reelle_s:g} s réelles, sous "
                                  f"{self.caracteres_min_reel} ({maintenant - self._premier:.1f} s après le premier "
                                  "octet)")
