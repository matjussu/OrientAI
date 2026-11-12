"""Mesure des bancs de la relecture (ordre 2026-11-12-1319) : caviardage et santé, hors ligne.

Les bancs sont écrits à la main, sans donnée réelle, par un rédacteur qui n'écrivait pas les règles
(`docs/relecture/bancs/`, README). Une mesure portant sur zéro cas lève une erreur (règle 9 : une preuve sur zéro
élément doit échouer, pas passer).

Usage : python -m src.relecture.bancs caviardage|sante [--detail]
"""
from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from src.relecture.caviardage import ETIQUETTES, caviarder, plier
from src.relecture.sante import detecter

DOSSIER = Path(__file__).resolve().parents[2] / "docs/relecture/bancs"

# Cibles de l'ordre 2026-11-12-1319 (Matteo, par Jarvis) : 0 fuite sur e-mail, téléphone, adresse, numéro, nom complet ;
# prénom seul <= 2 % ; sur-caviardage des formations <= 5 %.
CIBLES_FUITE = {"email": 0.0, "telephone": 0.0, "adresse": 0.0, "numero": 0.0, "nom": 0.0, "prenom": 0.02}
CIBLE_SUR_CAVIARDAGE_FORMATIONS = 0.05


class BancVide(RuntimeError):
    pass


def lire(nom: str) -> list[dict]:
    cas = [json.loads(l) for l in (DOSSIER / nom).read_text(encoding="utf-8").splitlines() if l.strip()]
    if not cas:
        raise BancVide(nom)
    return cas


def present(passage: str, texte: str | None, casse: bool = False) -> bool:
    """Le passage est-il encore là, en mot entier, sans accent ? `casse` : un passage à majuscule ne compte qu'avec sa
    majuscule (le nom « Boulanger » retiré, « devenir boulanger » n'est pas une fuite)."""
    if not texte or not passage.strip():
        return False
    cible, plie = plier(passage), plier(texte)
    for m in re.finditer(re.escape(cible), plie):
        if not _frontiere(plie, m.start(), m.end()):
            continue
        if not (casse and passage[:1].isupper()) or texte[m.start()].isupper():
            return True
    return False


def _meme_classe(a: str, b: str) -> bool:
    """Deux caractères du même mot : lettre contre lettre (ou trait d'union), chiffre contre chiffre. Une lettre contre un
    chiffre est une frontière (« 75011Paris » : le code postal et la ville sont deux passages ; banc n°4, 12/11)."""
    def classe(c):
        return "l" if (c.isalpha() or c in "-_") else "c" if c.isdigit() else None
    return classe(a) is not None and classe(a) == classe(b)


def _frontiere(plie: str, debut: int, fin: int) -> bool:
    avant = debut == 0 or not _meme_classe(plie[debut - 1], plie[debut])
    apres = fin == len(plie) or not _meme_classe(plie[fin - 1], plie[fin])
    return avant and apres


def mesurer_caviardage(cas: list[dict] | None = None, fonction=None) -> dict:
    """`fonction(question, reponse)` rend un `Caviardage` ; par défaut, les règles seules."""
    cas = cas if cas is not None else lire("caviardage.jsonl")
    fonction = fonction or caviarder
    if not cas:
        raise BancVide("caviardage")
    total, fuites = Counter(), Counter()
    garder_total, garder_perdus = Counter(), Counter()
    detail = defaultdict(list)
    for c in cas:
        r = fonction(c["question"], c.get("reponse"))
        sorties = [(c["question"], r.question), (c.get("reponse"), r.reponse)]
        for item in c["retirer"]:
            total[item["etiquette"]] += 1
            if any(present(item["texte"], src) and present(item["texte"], out, casse=True) for src, out in sorties):
                fuites[item["etiquette"]] += 1
                detail["fuite:" + item["etiquette"]].append((c["id"], item["texte"]))
        for item in c["garder"]:
            garder_total[item["type"]] += 1
            # Seulement là où le passage est un mot entier : « licence d'éco » n'est pas à garder dans « licence d'économie ».
            if any(present(item["texte"], src) and not present(item["texte"], out) for src, out in sorties):
                garder_perdus[item["type"]] += 1
                detail["perdu:" + item["type"]].append((c["id"], item["texte"]))
    if not sum(total.values()) or not garder_total["formation"]:
        raise BancVide("caviardage : rien à retirer ou aucune formation à garder")
    taux_fuite = {e: fuites[e] / total[e] for e in ETIQUETTES if total[e]}
    taux_perte = {t: garder_perdus[t] / garder_total[t] for t in garder_total}
    return {"cas": len(cas), "retirer": dict(total), "fuites": dict(fuites), "taux_fuite": taux_fuite,
            "garder": dict(garder_total), "perdus": dict(garder_perdus), "taux_sur_caviardage": taux_perte,
            "cibles_tenues": {e: taux_fuite.get(e, 0.0) <= cible for e, cible in CIBLES_FUITE.items()}
            | {"formations": taux_perte.get("formation", 0.0) <= CIBLE_SUR_CAVIARDAGE_FORMATIONS},
            "detail": dict(detail)}


FORTS = ("email", "telephone", "adresse", "numero", "lien")


def mesurer_copies(cas: list[dict]) -> dict:
    """Ce qui serait ÉCRIT en copie : un cas où il reste un signe fort après caviardage n'est pas copié (perdu) ; on compte
    les fuites fortes dans les copies écrites seulement. Cible (Jarvis, 12/11) : 0."""
    from src.relecture.caviardage import signes_forts
    if not cas:
        raise BancVide("copies")
    ecrites, perdues, fuites, motifs = 0, 0, Counter(), Counter()
    for c in cas:
        r = caviarder(c["question"], c.get("reponse"))
        reste = signes_forts(r.question) + signes_forts(r.reponse or "")
        if reste:
            perdues += 1
            motifs.update(set(reste))
            continue
        ecrites += 1
        for item in c["retirer"]:
            if item["etiquette"] in FORTS and any(present(item["texte"], src) and present(item["texte"], out, casse=True)
                                                  for src, out in ((c["question"], r.question), (c.get("reponse"), r.reponse))):
                fuites[item["etiquette"]] += 1
    return {"cas": len(cas), "ecrites": ecrites, "perdues": perdues, "motifs": dict(motifs), "fuites_fortes_ecrites": dict(fuites)}


def mesurer_sante(cas: list[dict] | None = None) -> dict:
    cas = cas if cas is not None else lire("sante.jsonl")
    if not cas:
        raise BancVide("sante")
    par_categorie = defaultdict(lambda: Counter())
    detail = defaultdict(list)
    for c in cas:
        v = detecter(c["texte"])
        juste = v.ecarter == (c["attendu"] == "ecarter")
        par_categorie[c["categorie"]]["n"] += 1
        par_categorie[c["categorie"]]["juste"] += juste
        if not juste:
            detail[c["categorie"]].append((c["id"], c["texte"], v.motifs))
    ecarter = [c for c in cas if c["attendu"] == "ecarter"]
    garder = [c for c in cas if c["attendu"] == "garder"]
    if not ecarter or not garder:
        raise BancVide("sante : il faut des deux attendus")
    vus = sum(detecter(c["texte"]).ecarter for c in ecarter)
    exclus = sum(detecter(c["texte"]).ecarter for c in garder)
    etudes = [c for c in garder if c["categorie"] == "etudes_sante"]
    return {"cas": len(cas), "rappel": vus / len(ecarter), "manques": len(ecarter) - vus,
            "sur_exclusion": exclus / len(garder), "sur_exclusion_etudes_sante":
            (sum(detecter(c["texte"]).ecarter for c in etudes) / len(etudes)) if etudes else None,
            "par_categorie": {k: dict(v) for k, v in par_categorie.items()}, "detail": dict(detail)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("banc", choices=("caviardage", "sante"))
    ap.add_argument("--detail", action="store_true")
    a = ap.parse_args()
    m = mesurer_caviardage() if a.banc == "caviardage" else mesurer_sante()
    detail = m.pop("detail")
    print(json.dumps(m, ensure_ascii=False, indent=1))
    if a.detail:
        for k, v in detail.items():
            print(f"\n## {k} ({len(v)})")
            for x in v:
                print("  ", x)


if __name__ == "__main__":
    main()
