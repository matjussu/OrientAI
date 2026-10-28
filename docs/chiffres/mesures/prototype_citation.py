"""Prototype du jeton de citation [[id#Texte publié par la source]] (réserve de Jarvis sur B285, 28/10), HORS du code
servi, pour montrer le rendu de V-INF-05.1 avant de coder la forme. 0 USD, aucune base chargée.

Le code cherche, dans les sorties d'outils de la conversation (ce que le modèle a lu), le bloc `[fiche <id>]`, sa ligne
« - Texte publié par la source : <texte> (<année>, S<n>). Définition : ... », et le nom de la source S<n> dans la ligne
« Sources : » du même résultat. Il rend « « <texte> » (selon <source>, pour <établissement>) », le texte recopié à
l'octet. Texte trop long (plus de 300 caractères) : coupé à la fin de la phrase qui porte le premier montant, jamais au
milieu d'un nombre (aucun cas dans l'éclaireur : 2 textes, 79 et 104 caractères).
Usage : .venv/bin/python docs/chiffres/mesures/prototype_citation.py
"""
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import prototype_b285 as pb  # noqa: E402
from falsification_paires import par_id_leger  # noqa: E402
from src.v2 import chiffres as ch  # noqa: E402

LIGNE = re.compile(r"^- Texte publié par la source : (?P<texte>.+?) \((?P<annee>\d{4}), (?P<s>S\d+)\)\. Définition :", re.M)


def citation(id_: str, textes_outils: list[str], par_id: dict) -> str | None:
    for t in reversed(textes_outils):
        i = t.find(f"[fiche {id_}]")
        if i < 0:
            continue
        bloc = t[i:t.find("\n[fiche ", i + 1) if t.find("\n[fiche ", i + 1) > 0 else len(t)]
        m = LIGNE.search(bloc)
        if not m:
            continue
        src = re.search(rf"\b{m.group('s')} ([^;,]+)", t)
        source = src.group(1).strip() if src else "sa fiche"
        texte = m.group("texte")
        if len(texte) > 300:
            fin = re.search(r"\d[^.]*\.", texte)
            texte = texte[:fin.end()] if fin else texte
        etab = (par_id.get(id_) or {}).get("etablissement") or id_
        return f"« {texte} » (selon {source}, pour {etab}, {m.group('annee')})"
    return None


def main() -> int:
    par_id = par_id_leger()
    for ligne in (RACINE / "results/multiversion/2026-10-28_eclaireur_chiffres/v2r9__vertical.jsonl").read_text(
            encoding="utf-8").splitlines():
        x = json.loads(ligne)
        if (x["id"], x["turn"]) != ("V-INF-05", 1):
            continue
        # textes d'outils de toute la conversation (tour 0 compris : les fiches y ont été lues)
        convs = [json.loads(z) for z in (RACINE / "results/multiversion/2026-10-28_eclaireur_chiffres/"
                                                  "v2r9__vertical.jsonl").read_text(encoding="utf-8").splitlines()]
        tours = [y for y in convs if y["id"] == "V-INF-05" and y["turn"] <= 1]
        textes = [o.get("texte") or "" for y in tours for o in y["trace"]["outils"]]
        valeurs = [v for y in tours for o in y["trace"]["outils"] for v in (o.get("valeurs") or [])]
        ids = list(dict.fromkeys(v["id"] for v in valeurs))
        b1 = [y for y in x["trace"]["brouillons"] if y][0]
        # Comme le ferait le code : la citation est écrite au rendu, APRÈS les contrôles (qui ne lisent pas ses
        # nombres) ; ici un repère sans chiffre tient sa place pendant les contrôles.
        texte, citations = b1, {}
        for k, m in enumerate(list(ch.VALEUR.finditer(b1))):
            if ch.norme(m.group(2)) == "texte publie par la source":
                cle = f"CITATION_{chr(65 + k)}"
                citations[cle] = citation(m.group(1), textes, par_id) or "(chiffre à vérifier sur sa fiche officielle)"
                texte = texte.replace(m.group(0), cle, 1)
        v = ch.controler(texte, valeurs, None, ids, par_id)
        sauvees, suspectes = pb.sauvables(texte, v["valeurs_hors_phrase"])
        garde = {"chiffres_libres": v["chiffres_libres"], "lieux_concurrents": v["lieux_concurrents"],
                 "valeurs_hors_phrase": suspectes}
        b285 = pb.nommer(texte, sauvees, v["jetons_invalides"], par_id)
        b285 = ch.retirer_phrases_marquees(b285, ch.phrases_a_retirer(garde, valeurs, None))[0]
        rendu = ch.retirer_fragments(ch.rendre(b285, valeurs, ids, par_id)[0])[0]
        rendu = re.sub(r"\s*\[\[[^\]]+\]\]", "", rendu)
        for cle, c in citations.items():
            rendu = rendu.replace(cle, c)
        (Path(__file__).resolve().parent / "prototype_citation.md").write_text(
            "# V-INF-05.1 avec le jeton de citation (prototype)\n\n" + rendu + "\n", encoding="utf-8")
        print(rendu)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
