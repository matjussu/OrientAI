"""Chantier vitesse, L3 marche M2 : noms résolus par l'outil, mesuré sur la base v2t. 0 USD, tour de Jarvis (base lue).

Les appels d'outils des 165 tours de la phase 0 qui ont échoué (erreur) ou rendu 0 formation (vide) sont rejoués :
1. tels quels, sur le code de cette branche (v2u = v2t + vitesse, `outils.py` de Dauphine figé à ec328913) et la base v2t ;
2. pour une filière inconnue : résolution candidate par MOTS, chaque mot de la demande (normalisé, 3 lettres et plus,
   hors mots vides) doit commencer un mot de la filière admise ; 1 candidate = résolue, plusieurs = ambiguë (on rejoue
   avec toutes, et on dit si elles sont toutes des options d'une même filière), 0 = introuvable ;
3. pour une commune homonyme : la recherche rejouée avec chaque homonyme ; « tranchable » si un seul a des formations.
Les tours viennent des traces de la branche `feat/verificateur-chiffres` (chemins ci-dessous, lecture seule).
Usage : ORIENTIA_BASE_C_PATH=<copie de la base v2t> python docs/vitesse/lot3/mesures/rejeu_noms.py
Sortie : `rejeu_noms.txt`.
"""
from __future__ import annotations

import json
import os
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
sys.path.insert(0, str(DEPOT))
from src.v2.outils import Outils  # noqa: E402
from src.v2.pipeline import EtatConversation  # noqa: E402

TRACES = Path("/home/matteo_linux/projets/OrientIA-wt-vitesse2/results/multiversion")
JEUX = ["2026-10-27_banc_v2q/v2p__vertical.jsonl", "2026-10-27_eclaireur_v2q/v2p__vertical.jsonl",
        "2026-10-29_capture_reflexion/v2r__vertical.jsonl", "2026-10-29_eclaireur_voie_b/v2r__vertical.jsonl",
        "2026-10-29_recette_lot_chiffres/v2r__vertical.jsonl", "2026-10-29_eclaireur_voie_b_2/v2s__vertical.jsonl"]
FORMATIONS = {"trouver_formation", "chercher_formations", "chercher_masters"}
VIDES = {"de", "des", "du", "la", "le", "les", "et", "en", "aux", "au", "d", "l", "a"}


def norme(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    return re.sub(r"[^a-z0-9 ]+", " ", "".join(c for c in s if not unicodedata.combining(c)))


def resoudre(demande: str, admises: list[str]) -> list[str]:
    mots = [m for m in norme(demande).split() if len(m) >= 3 and m not in VIDES]
    if not mots:
        return []
    return [a for a in admises if all(any(w.startswith(m) for w in norme(a).split()) for m in mots)]


def resoudre_racine(demande: str, admises: list[str], k: int = 7) -> list[str]:
    """Variante par racine : les k premières lettres de chaque mot de 4 lettres et plus (« Ergothérapie » trouve « D.E
    Ergothérapeute », que la règle par mots entiers manque ; mesuré le 30/10, k = 6 confondait orthophonie et orthoptie)."""
    mots = [m[:k] for m in norme(demande).split() if len(m) >= 4 and m not in VIDES]
    if not mots:
        return []
    return [a for a in admises if all(any(w.startswith(m) for w in norme(a).split()) for m in mots)]


def compte(res) -> int | None:
    if res.erreur:
        return None
    m = re.search(r"(\d+) formation\(s\) trouvée", res.texte or "")
    return int(m.group(1)) if m else len(res.ids)


def main() -> None:
    o = Outils(chemin_base=os.environ["ORIENTIA_BASE_C_PATH"], conversation=True, fil=True, l4=True)
    o.activer_metiers(v06=True)
    o.activer_lot_v2()
    o.activer_perimetre()
    admises = sorted(o.filieres_admises)
    appels = []
    for f in JEUX:
        for ligne in map(json.loads, (TRACES / f).open(encoding="utf-8")):
            for x in (ligne.get("trace") or {}).get("outils") or []:
                if not x.get("execute", True) or x.get("par_le_code"):
                    continue
                vide = x["nom"] in FORMATIONS and not x.get("ids_rendus") and not x.get("erreur")
                if x.get("erreur") or vide:
                    appels.append((f"{ligne['id']}.{ligne['turn']}", x["nom"], x.get("arguments"), bool(x.get("erreur")),
                                   (x.get("texte") or "")[:200]))
    out = [f"# Rejeu des noms sur la base v2t ({len(appels)} appels en échec ou vides dans les 165 tours)\n"]
    etat_actuel, resolution, homonymes = Counter(), Counter(), Counter()
    lignes = []
    for tour, nom, args, err, texte in appels:
        a = json.loads(args) if isinstance(args, str) else dict(args or {})
        r = o.executer(nom, json.dumps(a), EtatConversation())
        n = compte(r)
        etat_actuel[(nom, "erreur" if r.erreur else ("vide" if not n else "trouve"))] += 1
        motif = "autre"
        if r.erreur and "filiere" in (r.texte or "") and "inconnu" in (r.texte or ""):
            motif = "filière inconnue"
            res_f = []
            for fil in a.get("filieres") or []:
                if fil in admises:
                    res_f.append(fil)
                    continue
                cand = resoudre(fil, admises)
                rac = resoudre_racine(fil, admises)
                resolution[f"par racine (7 lettres) : {'1 candidate' if len(rac) == 1 else ('aucune' if not rac else 'plusieurs')}"] += 1
                if not cand:
                    resolution["introuvable"] += 1
                    lignes.append(f"  introuvable : « {fil} » ({tour}) ; par racine : {rac[:3]}")
                    res_f = None
                    break
                racine = os.path.commonprefix(cand).rsplit(" - ", 1)[0]
                genre = "résolue" if len(cand) == 1 else ("ambiguë, options d'une même filière"
                                                          if racine and all(c.startswith(racine) for c in cand)
                                                          and len(racine) > 10 else "ambiguë")
                resolution[genre] += 1
                lignes.append(f"  {genre} : « {fil} » -> {cand[:4]}{' ...' if len(cand) > 4 else ''} ({tour})")
                res_f += cand
            if res_f:
                r2 = o.executer(nom, json.dumps({**a, "filieres": res_f}), EtatConversation())
                n2 = compte(r2)
                resolution["rejouée : trouve" if n2 else "rejouée : vide ou erreur"] += 1
        elif r.erreur and "homonyme" in (r.texte or ""):
            motif = "commune homonyme"
            # Les homonymes seuls (pas les communes au nom composé que le message propose ensuite), chacun testé SEUL :
            # une autre commune de la même recherche ferait croire que chaque homonyme a des formations (vu au 1er jet).
            codes = re.findall(r"\((\d\w), (\d{5})\)", r.texte.split("communes au nom composé")[0])
            avec = 0
            for _, insee in codes:
                n3 = compte(o.executer(nom, json.dumps({**a, "communes": [insee]}), EtatConversation()))
                avec += bool(n3)
            homonymes["tranchable (un seul homonyme avec des formations)" if avec == 1 else f"{avec} homonymes avec formations"] += 1
        elif r.erreur:
            motif = "erreur : " + (r.texte or r.erreur).split(" ;")[0][:70]
        elif not n:
            motif = "vide"
        etat_actuel[("motif", motif)] += 1
    out.append("Aujourd'hui (code de la v2u, base v2t), rejoués tels quels :")
    out += [f"  {k[0]} {k[1]} : {v}" for k, v in sorted(etat_actuel.items()) if k[0] != "motif"]
    out.append("Par motif :")
    out += [f"  {k[1]} : {v}" for k, v in etat_actuel.most_common() if k[0] == "motif"]
    out.append("\nFilières inconnues, résolution par mots :")
    out += [f"  {k} : {v}" for k, v in resolution.most_common()] + lignes
    out.append("\nCommunes homonymes :")
    out += [f"  {k} : {v}" for k, v in homonymes.most_common()]
    out += rayon(o)
    (ICI / "rejeu_noms.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


def _pres_de(a: dict) -> dict | None:
    p = a.get("pres_de")
    if isinstance(p, str):
        try:
            p = json.loads(p)
        except ValueError:
            return None
    return p if isinstance(p, dict) else None


def rayon(o) -> list[str]:
    """Rayon : celui que choisit le modèle, ses relances à rayon changé, et ce que donnerait l'élargissement par l'outil
    (rayon doublé puis quadruplé, plafonné à 300 km) sur les recherches à `pres_de` restées vides."""
    choisis, relances, vides, elargis = Counter(), 0, 0, Counter()
    for f in JEUX:
        for ligne in map(json.loads, (TRACES / f).open(encoding="utf-8")):
            prec = None
            for x in (ligne.get("trace") or {}).get("outils") or []:
                if x["nom"] != "chercher_formations" or not x.get("execute", True):
                    continue
                a = x.get("arguments")
                a = json.loads(a) if isinstance(a, str) else dict(a or {})
                p = _pres_de(a)
                if not p:
                    prec = None
                    continue
                r_km = p.get("rayon_km")
                choisis[r_km] += 1
                sans = {k: v for k, v in a.items() if k not in ("pres_de", "limite", "tri")}
                if prec and prec[0] == sans and prec[1] != r_km:
                    relances += 1
                prec = (sans, r_km)
                if not x.get("ids_rendus") and not x.get("erreur"):
                    vides += 1
                    base_r = r_km or 30
                    for facteur in (2, 4):
                        b = {**a, "pres_de": json.dumps({**p, "rayon_km": min(300, base_r * facteur)})}
                        if compte(o.executer("chercher_formations", json.dumps(b), EtatConversation())):
                            elargis[f"trouve à x{facteur}"] += 1
                            break
                    else:
                        elargis["toujours vide à x4"] += 1
    return ["\nRayon (chercher_formations à pres_de, 165 tours) :",
            f"  rayons choisis par le modèle : {sorted(choisis.items(), key=lambda kv: (kv[0] is None, kv[0] or 0))}",
            f"  relances de la même recherche à un autre rayon : {relances}",
            f"  recherches à pres_de vides : {vides} ; élargies par l'outil : {dict(elargis)}"]


if __name__ == "__main__":
    main()
