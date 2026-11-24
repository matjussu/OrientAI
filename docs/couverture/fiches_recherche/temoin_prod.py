"""B589, part réservée (ordre 2026-11-24-1805, option A) : témoin de prod du moteur, gratuit, sur les corps ENTIERS.

- GET /v2/recherche?domaines=arts&types=dn_made,dna,ecole_art,titre_pro&limite=10 (la recherche de V3B-Q08 au banc du
  24/11 ; aucun modèle appelé) : la part réservée est là, 31 fiches d'école, 5 lignes avec leur valeur, « … et 26
  autre(s) » ; la route n'a pas d'état ni de message, donc l'ordre des ids (comportement connu) : Camondo, psup:26163,
  au grade de master ; Strate (psup:26224) dans `meta.ecoles_liste` ; la liste nationale garde son en-tête
  (« 430 formation(s) trouvée(s), liste tronquée aux 10 premières ») ;
- /health : `v2.src_v2_sha` = ce6cfdaf490a, base 6c6761484548, `v2` avant `mistral_cle`.
Pas de critère sur une réponse de Claire : son comportement se mesure au banc ciblé (banc/REGLE-banc.md).
Discriminance : ROUGE sur les corps calculés hors ligne par le code de main 0e86132e, VERT sur la branche (SUITE.md,
section 4).

Usage : python docs/couverture/fiches_recherche/temoin_prod.py <recherche.json> <health.json>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

SRC_V2_SHA = "ce6cfdaf490a"
TETE = "Formations d'école de cette recherche, avec la valeur de leur diplôme et leur prix (à lire avec lire_fiche) : 31"


def verifier(recherche: dict, health: dict) -> list[tuple[bool, str]]:
    texte = recherche.get("texte") or ""
    bloc = texte.split(TETE, 1)[1] if TETE in texte else ""
    ligne = next((x for x in bloc.splitlines() if x.startswith("- [psup:26163]")), "")
    out = [
        ("430 formation(s) trouvée(s), liste tronquée aux 10 premières" in texte, "liste nationale : en-tête inchangé"),
        (TETE in texte, "part réservée : en-tête et total 31"),
        (bloc.count("| diplôme ") == 5 and "... et 26 autre(s)." in bloc, "part réservée : 5 lignes avec leur valeur, et 26 autres"),
        (ligne.endswith("| diplôme au grade de master"), f"psup:26163 (Camondo) : {ligne[-45:]!r}"),
        ("psup:26224" in ((recherche.get("meta") or {}).get("ecoles_liste") or []), "Strate (psup:26224) dans meta.ecoles_liste"),
    ]
    v2, ordre = health.get("v2") or {}, list(health)
    out.append((str(v2.get("src_v2_sha", "")).startswith(SRC_V2_SHA), f"/health : src_v2_sha {v2.get('src_v2_sha')}"))
    out.append((str(v2.get("base_sha_fichier", "")).startswith("6c6761484548"), f"/health : base {v2.get('base_sha_fichier')}"))
    out.append(("v2" in ordre and "mistral_cle" in ordre and ordre.index("v2") < ordre.index("mistral_cle"),
                "/health : `v2` avant `mistral_cle`"))
    return out


def main() -> None:
    recherche = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    health = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    res = verifier(recherche, health)
    for ok, t in res:
        print(("OK    " if ok else "ROUGE ") + t)
    print("VERT" if all(ok for ok, _ in res) else "ROUGE")
    sys.exit(0 if all(ok for ok, _ in res) else 1)


if __name__ == "__main__":
    main()
