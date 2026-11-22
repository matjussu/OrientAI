"""Témoins réels en PROD du lot A après prépa (ordre 2026-11-21-1235 ; PROCEDURE-prod-lot-a.md, section 6.3).
ÉCRIT le 21/11, NON joué : sur la phrase de Matteo seulement (section 8), après le déploiement.

Copie du lanceur de la V3b couche 1 (`docs/catalogue/v3b/lanceurs/temoins_prod_v3b.py`) : version exigée, empreintes
de `/health` égales à `docs/prod/empreintes_attendues.json`, bloc `memoire` `on`, vérificateur en observation, échéance
de 210 s, arrêt au premier tour rouge, plafond 0,40 USD. Ajout : des chaînes INTERDITES par tour (le témoin hors lot ne
doit donner aucun nombre de places).

ENTREE_MAX (B473) : lu dans `results/multiversion/2026-11-21_apres_prepa_lot_a/entree_max.json` (banc éclaireur du lot :
1er appel au cerveau de 9 290 à 9 351 jetons, seuil 9 501 ; catalogue d'outils inchangé par les retouches d'après le
banc). Un dépassement seul n'est pas un retour arrière.

Discriminance, vérifiée hors ligne le 21/11 (`temoins_discriminants.py`, outils seuls, moteur servi `git archive
f343ce3e` contre la tête, base servie) : voir `TEMOINS-discriminance.md` à côté.

    railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api \
        .venv/bin/python docs/catalogue/apres-prepa/lanceurs/temoins_prod_lot_a.py tours \
        --entree-max results/multiversion/2026-11-21_apres_prepa_lot_a/entree_max.json --sortie <dossier>/tours.json
    railway logs -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api --json > <dossier>/logs.jsonl
    .venv/bin/python docs/catalogue/apres-prepa/lanceurs/temoins_prod_lot_a.py lignes \
        --entree-max results/multiversion/2026-11-21_apres_prepa_lot_a/entree_max.json <dossier>/tours.json <dossier>/logs.jsonl
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import uuid
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(RACINE / "results/demo/2026-10-20-eclaireur-scaleway"))

PLAFOND_USD = 0.40      # plafond des témoins du lot A (go de Jarvis du 21/11, procédure, section 8)
# Mode du vérificateur que la prod doit servir après la mise en prod (ORIENTIA_VERIFICATEUR, posée avant le merge).
MODE_ATTENDU = "observation"
# Limite du tour attendue après la mise en prod (ORIENTIA_ECHEANCE_S, ordre 2026-11-02-1710).
ECHEANCE_ATTENDUE = 210.0
# Le plus cher des premiers tours de la recette v2r (L3, 0,249466 USD), arrondi ; au rejeu court du 28/10 chez Scaleway
# (results/demo/2026-10-28-v2r-rejeu-fusion/tours.json), M10 a coûté 0,195941 USD.
MAJORANT_USD = 0.15     # réserve avant chaque tour (tour d'une question au banc du train : 0,03 à 0,12 USD)
# Entrée du 1er appel au cerveau d'un tour v2l en prod (ligne du 26/10 10:52, déploiement 4b969927,
# docs/prod/mesures/journal_par_appel/temoin_prod_ligne_2026-10-26.txt). Au banc de recette, médiane du 1er appel :
# v2l 10 163, v2p 7 738 (L2 : -2 797 par appel, prompt v8 plus long) ; on exige au moins 2 000 de moins. v2r : 7 726 à
# 7 827 sur 111 premiers tours de la recette, 7 726 à 7 756 au rejeu court du 28/10 chez Scaleway.
ENTREE_V2L_PROD = 10138
BAISSE_MIN = 2000
# v2s (29/10) : 1er appel au cerveau de 8 449 à 8 470 jetons sur les 79 premiers tours de la recette (`releve_appels` des
# bancs L4, neuves, éco ; +700 environ sur la v2r : types et outils du lot L4 au catalogue). Seuil de la v2s : 8 600,
# toujours 1 538 sous la v2l en prod (le témoin distingue encore les versions).
# v2t (30/10) : 1er appel de 8 649 à 8 750 jetons sur les 55 premiers tours du vertical de la recette v2t, 8 651 à 8 858 sur
# les 40 du lot v2 (`appels` des lignes de banc, `../../multiversion/2026-10-30_recette_v2t/`), soit +200 environ sur la
# v2s (prompt v10, sortie des outils sur les fiches du site). Seuil de la v2t : 9 000, encore 1 138 sous la v2l en prod.
ENTREE_MAX = 9000
# v2w (15/11) : 1er appel au cerveau de 9 130 à 9 216 jetons sur les 20 tours A (sans mémoire, comme la prod en `off`) de
# la mesure de fin (`results/multiversion/2026-11-15_mesure_fin/v2w__mesure_fin.jsonl`, champ `appels`, modèle zai-glm-5-3),
# +400 environ sur la v2t (consigne v11 : trois puces de plus). Seuil de la v2w : 9 400, encore 738 sous la v2l en prod.
ENTREE_MAX = 9400
# V3b couche 1 : ENTREE_MAX n'est plus une constante ; il est lu dans `entree_max.json` (`charger_entree_max`).
ENTREE_MAX: int | None = None
VERSION: str | None = "v2w"     # version servie par le lot A : inchangée (code seul), ATTENDU_V2W de src/api/v2.py
TOURS = [
    # (nom, question, chaînes dont une doit figurer dans la réponse). Discriminance hors ligne : TEMOINS-discriminance.md.
    # PCSI par la fiche (lycée du Parc, psup:8183) : la chaîne du lot dit les 2e années du lycée (« PC* ») et les places
    # SCEI 2026 de la PC par regroupement (Mines-Ponts 417, CCINP physique 555, CCINP chimie 638) ; le moteur servi rend
    # « pas encore le détail » sans aucun de ces éléments. Contrôle du 21/11 : un premier critère, « 417 » sur une question
    # qui nommait Mines-Ponts, ne sortait PAS sur la tête (la vue d'un regroupement donne les places école par école,
    # sans total) ; remplacé avant tout tour.
    ("pcsi_fiche", "Je suis en PCSI au lycée du Parc à Lyon : est-ce qu'il y a une PC dans mon lycée, et après une PC, "
                   "quels concours et combien de places ?", ("PC*", "417", "555", "638")),
    # ECG : la chaîne de commerce du lot dit que le document des places ne sépare pas l'ECG de l'ECT ; le moteur servi
    # rend « pas encore le détail » et ne nomme pas l'ECT (au banc du 21/11, Q05 l'a repris deux fois sur deux).
    ("ecg", "En prépa ECG, combien de places à la BCE, et c'est pareil pour les ECT ?", ("ECT",)),
    # B/L, hors lot : témoin de NON-RÉGRESSION, aucun nombre de places (interdits ci-dessous) ; sa partie discriminante est
    # à l'outil (moteur servi : erreur « mention de licence 'B/L' » ; tête : « pas encore le détail »).
    ("bl_hors_lot", "Je fais une hypokhâgne B/L, combien de places en école de commerce après ?", ()),
]
# Lot A : chaînes interdites dans la réponse d'un tour (un détail inventé hors lot).
INTERDITS = {"bl_hors_lot": ("4 880", "4880", "4\u202f880", "4\u00a0880", "535", "1 970", "1970", "1\u202f970")}
SOURCE_ATTENDUE: dict[str, str] = {}


def ecarts_memoire(bloc) -> list[str]:
    """Bloc `memoire` de `/health` : `on`, effective, sans anomalie (allumée le 15/11, inchangée par le train)."""
    attendu = {"etat": "on", "effectif": True, "anomalie": None, "secret": True}
    if not isinstance(bloc, dict) or any(bloc.get(k) != v for k, v in attendu.items()):
        return [f"memoire = {bloc}, attendu {attendu}"]
    return []


def ecarts_mode(bloc) -> list[str]:
    """Bloc `v2.verificateur` de `/health` : le mode attendu, sans anomalie."""
    if not isinstance(bloc, dict) or bloc.get("mode") != MODE_ATTENDU or bloc.get("anomalie"):
        return [f"v2.verificateur = {bloc}, mode attendu {MODE_ATTENDU}"]
    return []


def ecarts_limite(bloc) -> list[str]:
    """Bloc `v2.limite_tour` de `/health` : l'échéance attendue, sans anomalie."""
    if not isinstance(bloc, dict) or bloc.get("echeance_s") != ECHEANCE_ATTENDUE or bloc.get("anomalie"):
        return [f"v2.limite_tour = {bloc}, échéance attendue {ECHEANCE_ATTENDUE}"]
    return []


def sans_garanties_en_observation(ev: list[dict]) -> list[dict]:
    """`verdict` du lanceur du 20/10 rougit sur une garantie fausse. En observation, c'est une mesure : elle reste écrite
    dans `tours.json` (`garanties`), elle ne juge pas le tour. En actif, le verdict d'avant."""
    fin = ev[-1] if ev and ev[-1].get("type") == "done" else None
    if fin is None or (fin.get("verificateur") or {}).get("mode") != "observation":
        return ev
    return [*ev[:-1], {**fin, "garanties": {}}]


def charger_entree_max(chemin: Path) -> None:
    """ENTREE_MAX du banc éclaireur du lot (B473 : max mesuré + 150) ; refus sans fichier, sans version nommée."""
    global ENTREE_MAX
    if VERSION is None:
        raise SystemExit("VERSION non nommée (C6, avec Jarvis) : aucun tour joué")
    d = json.loads(chemin.read_text(encoding="utf-8"))
    if d.get("version") != VERSION:
        raise SystemExit(f"entree_max.json mesuré sur {d.get('version')}, version servie attendue {VERSION}")
    ENTREE_MAX = int(d["entree_max"])


def tours(sortie: Path, seulement: list[str] | None = None, deja_usd: float = 0.0) -> int:
    """`seulement` : noms des tours à jouer (les autres sont sautés) ; `deja_usd` : dépense d'un passage précédent, comptée
    dans le plafond (17/11 : 3e tour seul après un faux rouge, plafond total de 0,40 USD, go de Jarvis)."""
    import httpx

    from scripts.prod.fumee_v2 import lire_flux
    from src.api.v2 import empreinte_conversation
    from temoins_prod import URL, ecarts_sante, verdict
    cle = os.environ.get("ORIENTIA_API_KEY")
    if not cle:
        print("ORIENTIA_API_KEY absente de l'environnement")
        return 1
    out = {"url": URL, "debut": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "plafond_usd": PLAFOND_USD,
           "tours": []}
    total, pire = 0.0, "VERT"
    with httpx.Client() as client:
        total = deja_usd
        for nom, question, attendu in TOURS:
            if seulement and nom not in seulement:
                continue
            sante = client.get(f"{URL}/health", timeout=30).json()
            v2 = sante.get("v2")
            ecarts = (ecarts_sante(v2, "scaleway") + ecarts_mode((v2 or {}).get("verificateur"))
                      + ecarts_limite((v2 or {}).get("limite_tour")) + ecarts_memoire(sante.get("memoire")))
            if ecarts or total + MAJORANT_USD > PLAFOND_USD:
                out["arret"] = f"arrêt avant « {nom} » : {ecarts}, total {total:.6f}"
                print(out["arret"])
                pire = "ROUGE"
                break
            cid = f"prod-lot-a-{nom}-{uuid.uuid4().hex[:8]}"
            res = lire_flux(client, URL, cle, question, cid, [])
            ev = res.get("evenements") or []
            fin = ev[-1] if ev and ev[-1].get("type") == "done" else {}
            cout = fin.get("cout_usd") if fin else MAJORANT_USD
            total += cout or 0.0
            v, motifs = verdict(sans_garanties_en_observation(ev), "scaleway")
            texte = "".join(e.get("content") or "" for e in ev if e.get("type") == "token")
            attendus = (attendu,) if isinstance(attendu, str) else (attendu or ())
            if attendus and not any(x in texte for x in attendus):
                v, motifs = "ROUGE", motifs + [f"« {attendu} » absent de la réponse"]
            interdits = [x for x in INTERDITS.get(nom, ()) if x in texte]
            if interdits:
                v, motifs = "ROUGE", motifs + [f"chaînes interdites dans la réponse : {interdits}"]
            if fin.get("version") != VERSION:
                v, motifs = "ROUGE", motifs + [f"version servie {fin.get('version')}"]
            if nom in SOURCE_ATTENDUE:
                ids = [s.get("id") or "" for e in ev if e.get("type") == "sources" for s in e.get("sources") or []]
                if not any(i.startswith(SOURCE_ATTENDUE[nom]) for i in ids):
                    v, motifs = "ROUGE", motifs + [f"aucune source {SOURCE_ATTENDUE[nom]} (sources : {ids[:6]})"]
            pire = max(pire, v, key=("VERT", "ORANGE", "ROUGE").index)
            out["tours"].append({"nom": nom, "question": question, "conversation": empreinte_conversation(cid),
                                 "statut": res.get("statut"), "latence_s": res.get("latence_s"), "cout_usd": cout,
                                 "verdict": v, "motifs": motifs, "fournisseurs_cerveau": fin.get("fournisseurs_cerveau"),
                                 "garanties": fin.get("garanties"), "verificateur": fin.get("verificateur"),
                                 "reponse": texte, "evenements": ev})
            print(f"{nom} : {res.get('statut')} {res.get('latence_s')} s {cout} USD {v} {motifs}")
            if v == "ROUGE":
                out["arret"] = f"arrêt au premier rouge, après « {nom} »"
                print(out["arret"])
                break
        sante = client.get(f"{URL}/health", timeout=30).json()
        out["health_apres"], out["memoire_apres"] = sante.get("v2"), sante.get("memoire")
    h = out["health_apres"] or {}
    apres = (ecarts_sante(h, "scaleway") + ecarts_mode(h.get("verificateur")) + ecarts_limite(h.get("limite_tour"))
             + ecarts_memoire(out["memoire_apres"]))
    out.update(total_usd=round(total, 6), verdict=pire, fin=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    sortie.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"verdict {pire} ; total {total:.6f} USD ; health après : {apres or 'conforme'}")
    return 0 if pire == "VERT" and not apres else 1


def lignes_du_journal(logs: Path) -> list[dict]:
    out = []
    for brut in logs.read_text(encoding="utf-8").splitlines():
        try:
            msg = json.loads(brut).get("message", "")
        except json.JSONDecodeError:
            continue
        i = msg.find("{")
        if i < 0 or '"route"' not in msg:
            continue
        try:
            out.append(json.loads(msg[i:]))
        except json.JSONDecodeError:
            continue
    return out


def juger_ligne(x: dict, nb_appels: int | None) -> list[str]:
    motifs = []
    appels = x.get("appels")
    if not isinstance(appels, list) or not appels or (nb_appels is not None and len(appels) != nb_appels):
        return [f"appels : {None if appels is None else len(appels)} entrées pour {nb_appels} appels"]
    if x.get("version") != VERSION:
        motifs.append(f"version {x.get('version')}")
    if x.get("secours") != "aucun":
        motifs.append(f"secours {x.get('secours')}")
    for i, a in enumerate(appels):
        if a.get("echec") or a.get("secours") or a.get("fournisseur") != "scaleway":
            motifs.append(f"appel {i} : {a.get('fournisseur')} {a.get('echec') or a.get('motif') or ''}")
        if not all(isinstance(a.get(k), int) for k in ("entree", "sortie")):
            motifs.append(f"appel {i} sans jetons")
    v = x.get("verificateur")
    if not isinstance(v, dict) or v.get("mode") != MODE_ATTENDU:
        motifs.append(f"verificateur {v}, mode attendu {MODE_ATTENDU}")
    if x.get("echeance_s") != ECHEANCE_ATTENDUE:
        motifs.append(f"echeance_s {x.get('echeance_s')}, attendu {ECHEANCE_ATTENDUE}")
    e0 = appels[0].get("entree")
    if not isinstance(e0, int) or e0 > ENTREE_MAX:
        motifs.append(f"entrée du 1er appel {e0}, attendu au plus {ENTREE_MAX}")
    return motifs


def lignes(fichier: Path, logs: Path) -> int:
    t = json.loads(fichier.read_text(encoding="utf-8"))
    journal = lignes_du_journal(logs)
    pire = 0
    for tour in t["tours"]:
        trouvees = [x for x in journal if x.get("conversation") == tour["conversation"] and "latence_s" in x]
        if len(trouvees) != 1:
            print(f"{tour['nom']} : ROUGE, {len(trouvees)} ligne(s) pour la conversation {tour['conversation']}")
            pire = 1
            continue
        x = trouvees[0]
        motifs = juger_ligne(x, len(tour.get("fournisseurs_cerveau") or []) or None)
        print(f"== {tour['nom']} (conversation {tour['conversation']})")
        print(json.dumps(x, ensure_ascii=False))
        print("VERT" if not motifs else f"ROUGE : {motifs}")
        pire = pire or bool(motifs)
    return pire


def main() -> int:
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    a1 = sp.add_parser("tours")
    a1.add_argument("--sortie", required=True, type=Path)
    a1.add_argument("--entree-max", required=True, type=Path)
    a1.add_argument("--seulement", nargs="*")
    a1.add_argument("--deja-usd", type=float, default=0.0)
    a2 = sp.add_parser("lignes")
    a2.add_argument("--entree-max", required=True, type=Path)
    a2.add_argument("tours", type=Path)
    a2.add_argument("logs", type=Path)
    a = ap.parse_args()
    charger_entree_max(a.entree_max)
    return tours(a.sortie, a.seulement, a.deja_usd) if a.cmd == "tours" else lignes(a.tours, a.logs)


if __name__ == "__main__":
    sys.exit(main())
