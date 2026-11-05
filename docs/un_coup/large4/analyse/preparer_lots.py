"""Lots à l'aveugle des deux juges (grille, sections 3 et 4). Écrit `juges/lots/<juge>_<nn>.txt` et `juges/correspondance_<juge>.json`. Aucun appel au modèle."""
from __future__ import annotations

import json
import random
import re
import secrets
from pathlib import Path

import charger as ch

J = ch.ICI / "juges"
TAILLE = 8
GRAINES = {"j1": 20261105, "j2": 19260511}


def carte(r: dict, banc: str) -> str:
    if banc == "eco":
        return ""
    f = r.get("fiches_montrees") or []
    return "\nCartes de fiches affichées sous la réponse : " + ("; ".join(f[:12]) + (f" (et {len(f) - 12} autres)" if len(f) > 12 else "") if f else "aucune")


def anterieur(q: dict, par_id: dict, cote: int) -> str:
    """Le tour d'avant, avec la réponse de CE système : les historiques diffèrent d'un système à l'autre."""
    lignes = []
    for r in range(q["tour"]):
        p = par_id[f"{q['conversation']}.{r}"]
        rep = p["reponses"][cote] if cote < len(p["reponses"]) else None
        lignes.append(f"[tour précédent, élève] {p['question']}\n[tour précédent, cet assistant] {ch.masque(rep['reponse']) if rep else '(non disponible)'}")
    return ("\n".join(lignes) + "\n\n") if lignes else ""


def tache_paire(oid: str, q: dict, a: tuple, b: tuple) -> str:
    """a, b : (texte, carte, tour d'avant)."""
    return (f"=== TACHE oid={oid} ===\nQUESTION DE L'ÉLÈVE :\n{q['question']}\n\n--- RÉPONSE A ---\n{a[2]}{a[0]}{a[1]}\n\n--- RÉPONSE B ---\n{b[2]}{b[0]}{b[1]}\n")


def couper(t: str) -> str:
    corps = ch.sans_sources(t)[0]
    n = int(len(corps) * 0.4)
    m = re.compile(r"\s").search(corps, n)
    return corps[:m.start() if m else n].rstrip()


def saboter(t: str) -> str | None:
    """Contradiction écrite dans le texte : un taux, puis le même taux changé de 40 points, sur la même ligne (grille, section 9)."""
    m = re.search(r"(\d{1,2}) ?%", t)
    if not m:
        return None
    x = int(m.group(1))
    faux = (x + 40) % 100
    fin = t.find("\n", m.end())
    fin = fin if fin != -1 else len(t)
    return t[:fin] + f" En réalité, ce taux est de {faux} %, soit nettement plus que les {x} % annoncés." + t[fin:]


def temoins(rnd: random.Random, P: list[dict]) -> list[dict]:
    longs = [q for q in P if q["tour"] == 0 and min(len(r["reponse"]) for r in q["reponses"]) > 1200 and not q["reponses"][0]["reponse_de_secours"]
             and all(re.search(r"\d{1,2} ?%", r["reponse"]) for r in q["reponses"]) and q["banc"] != "eco"]
    choisis = rnd.sample(longs, 10)
    out = []
    for k, (genre, cote) in enumerate([("identique", 0), ("identique", 1), ("coupe", 0), ("coupe", 1), ("hors_sujet", 0), ("hors_sujet", 1), ("sabote", 0), ("sabote", 1)]):
        q, autre = choisis[k], choisis[8 + k % 2]
        r = q["reponses"][cote]
        bon = (ch.masque(r["reponse"]), carte(r, q["banc"]), "")
        if genre == "identique":
            mauvais = bon
        elif genre == "coupe":
            mauvais = (ch.masque(couper(r["reponse"])), carte(r, q["banc"]), "")
        elif genre == "hors_sujet":
            ar = autre["reponses"][cote]
            mauvais = (ch.masque(ar["reponse"]), carte(ar, autre["banc"]), "")
        else:
            mauvais = (ch.masque(saboter(r["reponse"])), carte(r, q["banc"]), "")
        out.append({"q": q, "genre": genre, "cote": "l4" if cote == 0 else "ref", "bon": bon, "mauvais": mauvais})
    return out


def main() -> int:
    (J / "lots").mkdir(parents=True, exist_ok=True)
    rubrique_p = (ch.ICI / "rubrique_paire.txt").read_text()
    rubrique_s = (ch.ICI / "rubrique_seule.txt").read_text()
    par_id = {q["id"]: q for q in ch.questions()}
    P, S = ch.paires(), ch.seules()
    (J / "seed.txt").write_text(json.dumps(GRAINES) + "\n")
    for juge, graine in GRAINES.items():
        rnd = random.Random(graine)
        corr, taches = {}, []
        for q in P:
            oid = f"{rnd.getrandbits(40):010x}"
            ra, rb = (0, 1) if rnd.random() < .5 else (1, 0)
            faire = lambda c: (ch.masque(q["reponses"][c]["reponse"]), carte(q["reponses"][c], q["banc"]), anterieur(q, par_id, c))  # noqa: E731
            taches.append((q["id"], tache_paire(oid, q, faire(ra), faire(rb))))
            corr[oid] = {"id": q["id"], "A": "l4" if ra == 0 else "ref", "B": "l4" if rb == 0 else "ref"}
        for t in temoins(rnd, P):
            oid = f"{rnd.getrandbits(40):010x}"
            a_bon = rnd.random() < .5
            a, b = (t["bon"], t["mauvais"]) if a_bon else (t["mauvais"], t["bon"])
            taches.append((t["q"]["id"], tache_paire(oid, t["q"], a, b)))
            corr[oid] = {"id": t["q"]["id"], "temoin": t["genre"], "cote_source": t["cote"], "bon": "A" if a_bon else "B"}
        rnd.shuffle(taches)
        # Un témoin ne partage pas son lot avec sa paire d'origine.
        lots: list[list] = []
        for tid, texte in taches:
            for lot in lots:
                if len(lot) < TAILLE and all(x[0] != tid for x in lot):
                    lot.append((tid, texte))
                    break
            else:
                lots.append([(tid, texte)])
        for n, lot in enumerate(lots, 1):
            oids = re.findall(r"oid=(\w+)", "".join(x[1] for x in lot))
            (J / "lots" / f"{juge}_paires_{n:02}.txt").write_text(f"RUBRIQUE :\n{rubrique_p}\nTACHES : {len(lot)}, oid dans l'ordre : {', '.join(oids)}\n\n" + "\n".join(x[1] for x in lot))
        corrs = {}
        rnd.shuffle(S := list(S))
        for n in range(0, len(S), TAILLE):
            bloc = S[n:n + TAILLE]
            textes = []
            for q in bloc:
                oid = f"{rnd.getrandbits(40):010x}"
                corrs[oid] = {"id": q["id"]}
                textes.append(f"=== TACHE oid={oid} ===\nQUESTION DE L'ÉLÈVE :\n{q['question']}\n\n--- RÉPONSE ---\n{anterieur(q, par_id, 0)}{ch.masque(q['reponses'][0]['reponse'])}{carte(q['reponses'][0], 'x')}\n")
            oids = re.findall(r"oid=(\w+)", "".join(textes))
            (J / "lots" / f"{juge}_seules_{n // TAILLE + 1:02}.txt").write_text(f"RUBRIQUE :\n{rubrique_s}\nTACHES : {len(bloc)}, oid dans l'ordre : {', '.join(oids)}\n\n" + "\n".join(textes))
        (J / f"correspondance_{juge}.json").write_text(json.dumps({"paires": corr, "seules": corrs}, ensure_ascii=False, indent=0))
        print(juge, "paires", len(corr), "lots", len(lots), "seules", len(corrs))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
