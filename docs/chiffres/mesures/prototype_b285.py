"""Prototype de B285 (secours sans perte), HORS du code servi, pour montrer la forme visible avant tout code (demande de
Jarvis du 28/10). 0 USD, aucune base chargée (lieux lus en lecture seule par `falsification_paires.par_id_leger`).

Sur les brouillons enregistrés de l'éclaireur, le texte que le nettoyage a reçu (1er brouillon en cas de secours, sinon
le dernier) est rendu de deux façons :
- comme servi : phrases relevées retirées (`chiffres.phrases_a_retirer`) ;
- avec B285 : une valeur hors proposition n'est plus retirée, le nom court de sa formation est écrit une fois en fin de
  proposition (plusieurs formations dans la proposition : après la dernière valeur de chacune) ; un jeton invalide est
  écrit « (à lire sur sa fiche officielle) » ; chiffre libre et lieu concurrent restent retirés (la phrase n'est pas
  prouvée juste).
Usage : .venv/bin/python docs/chiffres/mesures/prototype_b285.py
"""
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from falsification_paires import par_id_leger  # noqa: E402
from src.v2 import chiffres as ch  # noqa: E402
from src.v2 import verificateur as vf  # noqa: E402

TOURS = {("V-INF-11", 0), ("PIE-02", 0), ("V-INF-10", 0), ("V-SAN-19", 1), ("V-MAT-02", 1), ("V-INF-05", 1),
         ("V-SAN-20", 1)}          # montrés en entier dans prototype_b285.md ; les comptes portent sur les 24 tours
FICHIERS = ["results/multiversion/2026-10-28_eclaireur_chiffres/v2r9__vertical.jsonl",
            "results/multiversion/2026-10-28_eclaireur_chiffres_reprise/v2r9__vertical.jsonl",
            "results/multiversion/2026-10-28_eclaireur_chiffres_reprise/v2r9__lot_v2.jsonl"]
FICHE = "(à lire sur sa fiche officielle)"


def sauvables(texte: str, hors: list[dict]) -> tuple[list[dict], list[dict]]:
    """(sauvées, retirées) : une valeur hors proposition est sauvée si sa proposition ne désigne aucune formation, ou
    désigne la sienne parmi d'autres ; si elle en désigne une autre et pas la sienne, la paire est suspecte."""
    sauvees, retirees = [], []
    for h in hors:
        id_ = ch.VALEUR.match(h["jeton"]).group(1)
        d = ch._designes(h["phrase"])
        (sauvees if (not d or id_ in d) else retirees).append(h)
    return sauvees, retirees


def nommer(texte: str, hors: list[dict], invalides: list[dict], par_id: dict) -> str:
    fautifs = {h["jeton"] for h in hors}
    sortie = []
    for ligne in texte.split("\n"):
        for j in invalides:
            ligne = ligne.replace(j["jeton"], FICHE)
        morceaux = []
        for prop in re.split(r"((?<=[;.!?])\s+)", ligne):
            vals = [m for m in ch.VALEUR.finditer(prop) if m.group(0) in fautifs]
            ids = list(dict.fromkeys(m.group(1) for m in vals))
            if len(ids) == 1:
                n = ch.nom_court(par_id.get(ids[0]) or {}) or ids[0]
                fin = re.search(r"[.;!?]?\s*$", prop)
                prop = prop[:fin.start()] + f" ({n})" + prop[fin.start():]
            elif ids:
                derniers = {}
                for m in vals:
                    derniers[m.group(1)] = m
                for id_, m in sorted(derniers.items(), key=lambda kv: -kv[1].end()):
                    n = ch.nom_court(par_id.get(id_) or {}) or id_
                    prop = prop[:m.end()] + f" ({n})" + prop[m.end():]
            morceaux.append(prop)
        sortie.append("".join(morceaux))
    return "\n".join(sortie)


def main() -> int:
    par_id = par_id_leger()
    out = []
    from collections import Counter
    n = Counter()
    for f in FICHIERS:
        for ligne in (RACINE / f).read_text(encoding="utf-8").splitlines():
            x = json.loads(ligne)
            t = x["trace"]
            if not [y for y in t["brouillons"] if y]:
                continue
            valeurs = []
            # valeurs de la conversation jusqu'au tour : celles de ce tour suffisent ici (tours relus un par un)
            valeurs = [v for o in t["outils"] for v in (o.get("valeurs") or [])]
            b = [y for y in t["brouillons"] if y]
            texte = b[0] if t.get("secours") == "brouillon" else b[-1]
            ids = list(dict.fromkeys(v["id"] for v in valeurs))
            v = ch.controler(texte, valeurs, None, ids, par_id)
            servi = ch.retirer_phrases_marquees(texte, ch.phrases_a_retirer(v, valeurs, None))[0]
            # B285 : seuls chiffres libres et lieux concurrents retirent encore une phrase
            sauvees, suspectes = sauvables(texte, v["valeurs_hors_phrase"])
            garde = {"chiffres_libres": v["chiffres_libres"], "lieux_concurrents": v["lieux_concurrents"],
                     "valeurs_hors_phrase": suspectes}
            b285_brut = nommer(texte, sauvees, v["jetons_invalides"], par_id)
            b285, r_apres = ch.retirer_phrases_marquees(b285_brut, ch.phrases_a_retirer(garde, valeurs, None))
            r_servi = ch.retirer_fragments(ch.rendre(servi, valeurs, ids, par_id)[0])[0]
            r_b285 = ch.retirer_fragments(ch.rendre(b285, valeurs, ids, par_id)[0])[0]
            nettoie = lambda s: re.sub(r"\s*\[\[[^\]]+\]\]", "", s)  # noqa: E731
            r_avant = ch.retirer_phrases_marquees(texte, ch.phrases_a_retirer(v, valeurs, None))[1]
            n["tours"] += 1
            n["phrases_retirees_code_actuel"] += len(r_avant)
            n["phrases_retirees_b285"] += len(r_apres)
            n["valeurs_sauvees"] += len(sauvees)
            n["valeurs_suspectes_retirees"] += len(suspectes)
            n["jetons_invalides_ecrits_fiche"] += len(v["jetons_invalides"])
            if (x["id"], x.get("turn")) not in TOURS:
                continue
            out.append(f"## {x['id']} tour {x.get('turn')} ({t.get('secours') or 'sans secours'})\n\n"
                       f"### Comme le code actuel le servirait\n\n{nettoie(r_servi)}\n\n"
                       f"### Avec B285\n\n{nettoie(r_b285)}\n")
    (Path(__file__).resolve().parent / "prototype_b285.md").write_text("# Prototype B285\n\n" + "\n".join(out),
                                                                        encoding="utf-8")
    print(json.dumps(dict(n), ensure_ascii=False, indent=1))
    (Path(__file__).resolve().parent / "prototype_b285.json").write_text(json.dumps(dict(n), ensure_ascii=False,
                                                                                    indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
