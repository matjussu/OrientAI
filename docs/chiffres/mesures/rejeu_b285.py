"""Rejeu de B285 (secours sans perte) et du jeton de citation sur les 24 tours de l'éclaireur, avec le code de la branche
(preuve demandée par Jarvis le 28/10). 0 USD, aucune base chargée : seules les fiches citées par les traces sont lues,
en lecture seule.

Pour chaque tour qui a un brouillon, le texte que le nettoyage a reçu (1er brouillon en cas de secours, sinon le
dernier) passe par les fonctions servies, dans l'ordre du pipeline (`_nettoyer` puis `_fin`) :
`chiffres.controler` -> `retirer_phrases_marquees(phrases_a_retirer)` -> `nommer` -> `rendre` -> `retirer_fragments`.
Valeurs, identifiants rendus et textes d'outils cumulés sur la conversation jusqu'au tour, comme `EtatConversation`.
Le code d'avant B285 est rejoué de même, en retirant aussi les valeurs hors proposition et les jetons invalides.

Contrôle des paires, indépendant de `nommer` : pour chaque valeur hors proposition gardée, le premier nom écrit après
elle dans sa proposition doit être celui de SA formation, recalculé ici depuis la fiche (établissement et commune).
Usage : .venv/bin/python docs/chiffres/mesures/rejeu_b285.py
"""
import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import etat_des_lieux as edl  # noqa: E402
from src.v2 import chiffres as ch  # noqa: E402
from src.v2 import verificateur as vf  # noqa: E402

BASE = RACINE / "data/processed/base_etape_c.sqlite"
FICHIERS = ["results/multiversion/2026-10-28_eclaireur_chiffres_cible/v2r9__vertical.jsonl",
            "results/multiversion/2026-10-28_eclaireur_chiffres_cible/v2r9__lot_v2.jsonl",
            "results/multiversion/2026-10-28_eclaireur_chiffres/v2r9__vertical.jsonl",
            "results/multiversion/2026-10-28_eclaireur_chiffres_reprise/v2r9__vertical.jsonl",
            "results/multiversion/2026-10-28_eclaireur_chiffres_reprise/v2r9__lot_v2.jsonl"]


def fiches(ids: set[str]) -> dict:
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    q = ",".join("?" * len(ids))
    communes = {}
    for i, c in con.execute(f"SELECT id, commune FROM lieu WHERE id IN ({q}) ORDER BY id, rang", sorted(ids)):
        communes.setdefault(i, c)
    return {i: {"id": i, "intitule": t, "etablissement": e, "type": ty, "espace": es, "specialite": sp,
                "commune": communes.get(i)}
            for i, t, e, ty, es, sp in con.execute(
                f"SELECT id, intitule, etablissement, type, espace, specialite FROM formation WHERE id IN ({q})",
                sorted(ids))}


def propositions(ligne: str) -> list[str]:
    """Propositions d'une ligne, coupées sur « ; . ! ? » suivis d'une espace HORS des parenthèses (1er run du 29/10 :
    le « ; » de « (dans l'ordre : A ; B) » coupait la proposition, fausse alerte sur V-INF-11 (cible))."""
    plat = re.sub(r"\[\[[^\]]*\]\]", lambda m: "x" * len(m.group(0)), ligne)
    out, debut, prof = [], 0, 0
    for i, c in enumerate(plat):
        prof += {"(": 1, ")": -1}.get(c, 0)
        if c in ";.!?" and prof <= 0 and i + 1 < len(plat) and plat[i + 1].isspace():
            out.append(ligne[debut:i + 1])
            debut = i + 1
    return out + [ligne[debut:]]


def nom_attendu(f: dict) -> str:
    """Recalculé ici, sans `nom_court` : l'établissement, et la commune s'il ne la contient pas."""
    e, c = f.get("etablissement") or "", f.get("commune") or ""
    return e if not c or c.lower() in e.lower() else f"{e}, {c}"


def main() -> int:
    lignes = [json.loads(x) for f in FICHIERS for x in (RACINE / f).read_text(encoding="utf-8").splitlines()]
    ids = {v["id"] for x in lignes for o in x["trace"]["outils"] for v in (o.get("valeurs") or [])}
    ids |= {i for x in lignes for o in x["trace"]["outils"] for i in (o.get("ids_rendus") or [])}
    par_id = fiches({i for i in ids if not ch.est_ensemble(i)})
    par_conv = defaultdict(list)
    for f, x in ((f, json.loads(l)) for f in FICHIERS for l in (RACINE / f).read_text(encoding="utf-8").splitlines()):
        par_conv[(f.split("/")[2], x["id"])].append(x)
    # les 24 tours du 28/10 et les 10 de l'éclaireur ciblé du 29/10 (lot du vérificateur, demande de Jarvis)
    n, retirees, details = Counter(), [], []
    for (dossier, cid), xs in par_conv.items():
        cid = f"{cid} (cible)" if dossier.endswith("_cible") else cid
        valeurs, rendus, textes = [], [], []
        for x in sorted(xs, key=lambda y: y["turn"]):
            t = x["trace"]
            for o in t["outils"]:
                valeurs += o.get("valeurs") or []
                rendus += [i for i in (o.get("ids_rendus") or []) if i not in rendus]
                if o.get("texte") and not o.get("erreur"):
                    textes.append(o["texte"])
            b = [y for y in t["brouillons"] if y]
            if not b:
                continue
            texte = b[0] if t.get("secours") == "brouillon" else b[-1]
            # les chiffres de l'élève, comme le pipeline (1er run du 29/10 : sans eux, B283 n'exemptait rien)
            eleve = vf.chiffres_eleve(edl.messages_eleve(x))
            v = ch.controler(texte, valeurs, eleve, rendus, par_id, textes)
            n["tours"] += 1
            # code d'avant B285 : tout relevé retire sa phrase
            avant = dict(v, valeurs_hors_phrase=v["valeurs_hors_phrase"] + v["valeurs_a_nommer"])
            fautifs = [x["jeton"] for x in v["jetons_invalides"]]
            p_avant = ch.phrases_a_retirer(avant, valeurs, eleve)
            n["phrases_retirees_avant"] += len(ch.retirer_phrases_marquees(
                texte, lambda ph: p_avant(ph) or any(j in ph for j in fautifs))[1])
            # B285
            net, r = ch.retirer_phrases_marquees(texte, ch.phrases_a_retirer(v, valeurs, eleve))
            nomme, noms = ch.nommer(net, valeurs, rendus, par_id)
            servi, ecrites, invalides = ch.rendre(nomme, valeurs, rendus, par_id, textes)
            servi, fragments = ch.retirer_fragments(servi)
            n["phrases_retirees_b285"] += len(r) + len(fragments)
            n["noms_ecrits"] += len(noms)
            n["jetons_invalides_fiche"] += sum(1 for j in invalides if not ch._non_rendu(j))
            n["citations"] += servi.count("» (selon ")
            n["paires_suspectes_retirees"] += len(v["valeurs_hors_phrase"])
            for ph in r + fragments:
                motif = ("chiffre libre" if ch.libres(ph, valeurs, eleve) else
                         "lieu concurrent" if any(x["jeton"] in ph for x in v["lieux_concurrents"]) else
                         "paire suspecte" if any(x["jeton"] in ph for x in v["valeurs_hors_phrase"]) else "fragment")
                retirees.append({"tour": f"{cid}.{x['turn']}", "motif": motif, "phrase": ph})
            # contrôle des paires, indépendant de `nommer` : il lit la PORTÉE de chaque valeur dans les sorties
            # d'outils (lot du 29/10 : le contrôle d'avant ne vérifiait que le nom contre l'identifiant, et n'a pas vu
            # le nom d'une formation accolé à un chiffre national), et suit la formation dont parle chaque bloc
            antecedent = None
            for ligne in nomme.split("\n"):
                if not ligne.strip() or re.match(r"^\s*(?:#|\*\*[^*]+\*\*\s*:?\s*$)", ligne):
                    antecedent = None
                for prop in propositions(ligne):
                    designe = set(ch.MARQUEUR_SIMPLE_ID.findall(prop)) | {m.group(1) for m in ch.JETON.finditer(prop)}
                    ajout = re.search(r"\(dans l'ordre : ([^()]*(?:\([^()]*\)[^()]*)*)\)[.;:!?]?\s*$", prop)
                    noms_ici = ajout.group(1).split(" ; ") if ajout else []
                    if not ajout:
                        noms_ici = [nn["nom"] for nn in noms if prop.rstrip(" .;:!?").endswith(f"({nn['nom']})")][:1]
                    libres_formation, sans_nom = [], []      # sans_nom : prédécesseur et autres, jamais nommés
                    for m in ch.VALEUR.finditer(prop):
                        if ch.est_ensemble(m.group(1)) or ch.est_citation(m.group(2)):
                            continue
                        val = ch.resoudre(m.group(1), ch.analyser(m.group(2))[0], valeurs)[0]
                        if val is None or m.group(1) in designe:
                            continue
                        portee = val.get("portee")
                        if portee in ("nationale", "national", "universite"):
                            n["valeurs_hors_formation"] += 1
                            if any(nom_attendu(par_id.get(m.group(1)) or {}) == nn or nn in ch.nom(m.group(1), par_id)
                                   for nn in noms_ici):
                                n["paires_fausses"] += 1
                                details.append({"tour": f"{cid}.{x['turn']}", "defaut": "nom sur un chiffre "
                                                f"de portée {portee}", "prop": prop})
                        elif portee == "formation" or (portee is None and val["cle"].startswith("insertion.")):
                            libres_formation.append(m.group(1))
                        else:
                            sans_nom.append((m.group(1), portee))
                    for id_, portee in sans_nom:
                        n["paires_controlees_sans_nom"] += 1
                        nomme_ici = any(nn == nom_attendu(par_id.get(id_) or {}) or nn in ch.nom(id_, par_id)
                                        for nn in noms_ici)
                        if nomme_ici or antecedent != id_:
                            n["paires_fausses"] += 1
                            details.append({"tour": f"{cid}.{x['turn']}", "defaut": f"valeur de portée {portee} "
                                            + ("nommée" if nomme_ici else "dans un bloc qui parle d'une autre "
                                                                           "formation"), "prop": prop,
                                            "bloc": antecedent})
                    ids = list(dict.fromkeys(libres_formation))
                    if ids and noms_ici:
                        n["paires_controlees_nom"] += len(ids)
                        for id_, nn in zip(ids, noms_ici):
                            if nn != nom_attendu(par_id[id_]) and nn not in ch.nom(id_, par_id):
                                n["paires_fausses"] += 1
                                details.append({"tour": f"{cid}.{x['turn']}", "defaut": "nom d'une autre formation",
                                                "prop": prop, "nom": nn})
                        if len(ids) != len(noms_ici):
                            n["paires_fausses"] += 1
                            details.append({"tour": f"{cid}.{x['turn']}", "defaut": "noms et formations en nombre "
                                            "différent", "prop": prop})
                    elif ids:
                        n["paires_controlees_bloc"] += len(ids)
                        if ids != [antecedent]:
                            n["paires_fausses"] += 1
                            details.append({"tour": f"{cid}.{x['turn']}", "defaut": "sans nom, et le bloc parle d'une "
                                            "autre formation", "prop": prop, "bloc": antecedent})
                    # formation dont parle désormais le bloc
                    if len(designe) == 1 and not ids:
                        antecedent = next(iter(designe))
                    elif len(set(ids) | {i for i, _ in sans_nom}) == 1 and not designe:
                        antecedent = (ids or [sans_nom[0][0]])[0]
                    elif designe or ids:
                        antecedent = None
    sortie = {"comptes": dict(n), "phrases_retirees": retirees, "defauts_paires": details}
    (Path(__file__).resolve().parent / "rejeu_b285.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1),
                                                                      encoding="utf-8")
    print(json.dumps(dict(n), ensure_ascii=False, indent=1))
    for r in retirees:
        print(r["tour"], r["motif"], "|", r["phrase"][:150])
    for d in details:
        print(d)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
