"""Fiche d'école, variante B (ordre 2026-11-21-1625 ; docs/catalogue/v3b/CONCEPTION-fiche-ecole-b.md et
docs/catalogue/v3b/fiche_ecole_b/CONTRACT.md) : bloc additif `ecole` de `GET /v2/fiches`, structuré pour le site.

Les champs viennent de la base servie (`ecole_*`, ceux que `src/v2/ecoles.lignes_ecole` met en phrases pour Claire) et,
pour trois d'entre eux absents de la base, d'un fichier de référence à plat, `fiche_ecole_ref.json` (à côté de ce module,
donc dans l'image : `COPY src/`). Ce fichier est écrit par `python -m src.collect.fiche_ecole_ref` depuis
`data/reference/v3b_actions.json` et la base servie : intitulé de l'Onisep, niveau d'entrée et de sortie, durée, type de
diplôme et sa source. Il rentre dans la base au train du catalogue 2027 (backlog), puis disparaît.

Gardes (chacune a son levier `ORIENTIA_SABOTAGE_PROD`, et son test, tests/api/test_fiche_ecole_b.py) :
- le fichier porte l'empreinte de la base dont il est tiré ; si la base servie en a une autre, aucune entrée n'est lue
  et le bloc passe en mode `base_seule` (levier `fiche_ecole_sans_garde` : l'entrée est lue quand même) ;
- une entrée n'est lue que si sa clé d'école est celle de la fiche dans la base servie (levier `fiche_ecole_cle_ignoree`) ;
- fichier absent ou illisible : mode `base_seule`, jamais d'erreur (levier `fiche_ecole_absent_plante`) ;
- aucun « (RNCPnnnnn) » dans `valeur` (levier `ecole_rncp_dans_valeur`) ; une valeur absente vaut null, jamais 0 (levier
  `ecole_absent_en_zero`).
Hors de `src/v2` : `src_v2_sha` ne bouge pas. `rendu_v3b.parts_devenir` est importé, jamais modifié.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
from functools import lru_cache
from pathlib import Path

REF = Path(__file__).with_name("fiche_ecole_ref.json")
SABOTAGES = ("fiche_ecole_sans_garde", "fiche_ecole_cle_ignoree", "fiche_ecole_absent_plante", "ecole_rncp_dans_valeur",
             "ecole_absent_en_zero")
# Mots de diplôme cherchés, dans cet ordre (conception, section 3). « BBA » n'est écrit dans aucun champ de la base du
# 20/11 (mesure du 21/11) : il n'est jamais affiché, faute de source.
TYPES = (("Bachelor", r"\bbachelor\b"), ("BBA", r"\bbba\b"), ("Programme grande école", r"programme grande [ée]cole"),
         ("MSc", r"\bmsc\b"), ("MBA", r"\bmba\b"), ("Master", r"\bmaster\b"), ("Diplôme d'ingénieur", r"ing[ée]nieur"))
REPLI_TITRE = "Diplôme visé par l'État"
PORTES_PRINCIPALES = ("principale", "prepa")


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_PROD") or None
    return s if s in SABOTAGES else None


def type_lisible(*textes: tuple[str, str | None]) -> tuple[str | None, str | None]:
    """Premier mot de diplôme trouvé dans les textes donnés, avec la source de celui qui le porte."""
    for source, t in textes:
        for lab, rx in TYPES:
            if t and re.search(rx, t, re.I):
                return lab, source
    return None, None


def sha_fichier(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:12]


@lru_cache(maxsize=1)
def _charger(chemin: str) -> dict | None:
    p = Path(chemin)
    if _sabotage() == "fiche_ecole_absent_plante":
        return json.loads(p.with_suffix(".absent").read_text(encoding="utf-8"))
    try:
        return {**json.loads(p.read_text(encoding="utf-8")), "_sha": sha_fichier(p)}
    except (OSError, ValueError):
        return None


def reference() -> dict | None:
    return _charger(str(REF))


def sante(base_sha_servie: str | None) -> dict:
    """Témoin de déploiement pour /health : empreinte du fichier lu, base dont il est tiré, et s'il est actif."""
    r = reference()
    if r is None:
        return {"fichier": None, "actif": False}
    attendue = (r.get("_origine") or {}).get("base_sha_fichier")
    return {"fichier": r["_sha"], "base_attendue": attendue, "actif": bool(base_sha_servie) and attendue == base_sha_servie}


def _entree(id_: str, cle: str, base_sha_servie: str | None) -> dict | None:
    r = reference()
    if r is None:
        return None
    if (r.get("_origine") or {}).get("base_sha_fichier") != base_sha_servie and _sabotage() != "fiche_ecole_sans_garde":
        return None
    e = (r.get("fiches") or {}).get(id_)
    if e is None or (e.get("cle") != cle and _sabotage() != "fiche_ecole_cle_ignoree"):
        return None
    return e


def _grade(rncp_type: str) -> str | None:
    t = rncp_type.lower()
    return "master" if "grade de master" in t else "licence" if "grade de licence" in t else None


def _int(v) -> int | None:
    if v is None:
        return 0 if _sabotage() == "ecole_absent_en_zero" else None
    return int(v)


def bloc(con: sqlite3.Connection, id_: str, nom: str, etablissement: str | None, base_sha_servie: str | None) -> dict | None:
    """Le bloc `ecole` d'une fiche qui porte `ecole_cle`, ou None. Contrat : fiche_ecole_b/CONTRACT.md, section 2."""
    v = {c: (n, t) for c, n, t in con.execute(
        "SELECT champ, valeur_num, valeur_texte FROM valeur WHERE id = ? AND champ LIKE 'ecole\\_%' ESCAPE '\\'", (id_,))}
    if "ecole_cle" not in v:
        return None
    from src.v2 import rendu_v3b as R
    txt = lambda c: (v.get(c) or (None, None))[1]
    num = lambda c: (v.get(c) or (None, None))[0]
    e = _entree(id_, txt("ecole_cle"), base_sha_servie)
    if e:
        typ, src, intitule = e.get("type"), e.get("type_source"), e.get("intitule")
        niveau = {"entree_bac_plus": e["entree_bac_plus"], "sortie_bac_plus": e["sortie_bac_plus"], "duree_ans": e["duree_ans"]}
    else:
        # Mode « base seule » : le type ne se lit que dans le nom de la fiche (155 fiches sur 379, mesure du 21/11).
        typ, src = type_lisible(("parcoursup", nom))
        intitule, niveau = None, None
    rncp_type = txt("ecole_rncp_type") or ""
    valeur = (txt("ecole_valeur_diplome") or "").split(" Mot officiel")[0]
    if _sabotage() != "ecole_rncp_dans_valeur":
        valeur = re.sub(r"\s*\(RNCP\d+\)", "", valeur)
    prix = None
    if txt("ecole_prix") or num("ecole_prix_total") is not None:
        prix = {"total_eur": _int(num("ecole_prix_total")), "par_an_eur": _int(num("ecole_prix")), "texte": txt("ecole_prix") or None}
    places = None
    if txt("ecole_places_2026"):
        brut = json.loads(txt("ecole_places_2026"))
        places = {"portee": "programme", "session": 2026, "toute_ecole": any(x.get("toute_ecole") for x in brut),
                  "voies": [{"colonne": x["colonne"], "voie": x.get("libelle") or None, "nombre": _int(x.get("nombre")),
                             "debut_programme": x.get("debut_programme", 0), "campus": x.get("campus")} for x in brut]}
    devenir = None
    if txt("ecole_devenir_12m"):
        d = json.loads(txt("ecole_devenir_12m"))
        suivis, parts = R.parts_devenir(d)
        sal = d.get("salaire_median_12")
        devenir = {"portee": "ecole_tous_campus" if d.get("mention") else "diplome", "suivis": suivis,
                   "parts_pct": {"emploi_salarie_fr": parts[0], "poursuite_etudes": parts[1], "autre": parts[2]},
                   "promotion": ", ".join(d.get("promo") or []),
                   "salaire_median_net_eur": int(sal["valeur"]) if sal else None,
                   "salaire_promotion": sal["promo"] if sal else None}
    return {"version": "1", "mode": "reference" if e else "base_seule",
            "titre": {"type": typ, "type_source": src, "libelle": f"{typ or REPLI_TITRE}, {etablissement}" if etablissement
                      else (typ or REPLI_TITRE), "intitule": intitule},
            "reconnaissance": {"vise": "visé" in rncp_type.lower() or "conférant" in rncp_type.lower(),
                               "grade": _grade(rncp_type), "rncp": txt("ecole_rncp"), "rncp_fin": txt("ecole_rncp_fin")},
            "niveau": niveau, "valeur": valeur.strip(), "prix": prix, "places": places, "devenir": devenir}
