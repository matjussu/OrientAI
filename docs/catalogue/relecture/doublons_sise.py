"""Relecture du risque de doublon des fiches neuves nées de SISE (L3 et M2 sans ancre), décision de Matteo du 16/11
(15573, relayée par Jarvis) : un doublon est une erreur en base.

Tirage : random.Random(20261116) sur les fiches L3 puis M2 de la règle sise_fiches_neuves, triées par id, 30 par famille.
Pour chacune, les fiches de la base (hors univ) du même type, dans le même établissement (UAI ou Paysage) ou la même
commune, avec toutes leurs mentions (nœuds dn:), marquées si elles partagent un mot de 5 lettres ou plus avec la fiche neuve. Le verdict est donné
à la main dans RELECTURE-doublons-sise.md, pas par ce script.
Usage : doublons_sise.py <base.sqlite>
"""
import json
import random
import re
import sqlite3
import sys
import unicodedata


def mots(t):
    t = unicodedata.normalize("NFKD", (t or "").lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return {m for m in re.findall(r"[a-z]{5,}", t)} - {"licence", "master", "annee", "parcours", "sciences", "mention"}


def main():
    con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
    neuves = con.execute("""SELECT f.id, f.type, f.intitule, f.etablissement, f.uai, l.commune,
        (SELECT valeur FROM identifiant WHERE noeud_id = f.id AND systeme = 'paysage') FROM formation f
        JOIN lieu l ON l.id = f.id AND l.rang = 1 JOIN noeud n ON n.noeud_id = f.id
        WHERE n.cree_par_regle = 'sise_fiches_neuves' AND f.type IN ('licence', 'master') ORDER BY f.id""").fetchall()
    base = con.execute("""SELECT f.id, f.type, f.intitule, f.filiere, f.etablissement, f.uai, l.commune,
        (SELECT group_concat(valeur) FROM identifiant WHERE noeud_id = f.id AND systeme = 'paysage'),
        (SELECT group_concat(vers) FROM lien WHERE de = f.id AND nature = 'releve_de' AND vers LIKE 'dn:%') FROM formation f
        JOIN lieu l ON l.id = f.id AND l.rang = 1 WHERE f.espace <> 'univ' AND f.type IN ('licence', 'master')""").fetchall()
    rng = random.Random(20261116)
    sortie = []
    for typ in ("licence", "master"):
        groupe = [x for x in neuves if x[1] == typ]
        for fid, _, intitule, etab, uai, commune, paysage in rng.sample(groupe, 30):
            m = mots(intitule)
            meme_lieu = [b for b in base if b[1] == typ and (b[5] == uai or (paysage and paysage in (b[7] or "")) or b[6] == commune)]
            # Toutes les mentions servies au même lieu (pas seulement celles qui partagent un mot) : le doublon peut venir
            # d'un portail (« Portail STAPS ») ou d'une mention renommée, qu'un filtre par mots ne verrait pas.
            mentions = {}
            for b in meme_lieu:
                for mt in (b[8] or "").split(","):
                    if mt:
                        e = mentions.setdefault(mt, {"mention": mt, "fiches": 0, "exemple": b[0], "etablissement": b[4],
                                                     "paysage_meme": bool(paysage and paysage in (b[7] or "")),
                                                     "mot_commun": bool(m & mots(f"{b[2]} {b[3]} {mt}"))})
                        e["fiches"] += 1
            sortie.append({"id": fid, "type": typ, "intitule": intitule, "etablissement": etab, "commune": commune,
                           "paysage": paysage, "mentions_au_meme_lieu": sorted(mentions.values(), key=lambda e: e["mention"])})
    json.dump(sortie, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
