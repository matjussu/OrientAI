"""Ajouts du lot v2 au corpus de procédures (`data/procedures/`), rejouables et idempotents.

1. Deux sources Clairière, relues par Matteo (fiche « Comment je fonctionne », 12283 ; repères et renvois, à relire) :
   copies `data/procedures/copies/clairiere-*.txt`, une section par intertitre, texte mot pour mot.
   La section « Qui d'autre voit tes messages » porte le gate `mistral_reglage` : elle n'est servie qu'une fois le
   réglage du compte Mistral confirmé par Matteo (variable ORIENTIA_GATES_LEVES, `src/v2/connaissance.py`).
2. Deux sections de plus tirées d'une source déjà au corpus (service-public.gouv.fr, F36520 « cas général », Licence
   Ouverte, copie du 27/09) : les droits d'inscription 2026-2027 à l'université et en santé. etudiant.gouv.fr est écarté :
   ses mentions légales (`/fr/mentions-legales-70`, lues le 13/10) n'autorisent que la réutilisation non commerciale,
   « à titre gratuit ou onéreux » compris.
Usage : python docs/v2/corpus/ajouts_v2.py

N'EST PLUS À REJOUER depuis le 14/11 : la fiche « Comment je fonctionne » a été remplacée par la v2
(`docs/memoire/corpus_b404.py`, B404) et le repère du calendrier retiré (`docs/memoire/corpus_b405.py`, B405). Rejoué,
il remettrait l'ancienne fiche ; `main` refuse donc de tourner.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
D = RACINE / "data/procedures"
RELU = "2026-10-13T12:00Z"
LICENCE_CLAIRIERE = "document Clairière, relu par Matteo"

CLAIRIERE = {
    "clairiere-fonctionnement": {
        "titre_page": "Comment je fonctionne", "decision": "Matteo 12275 (routeur 3), 12283 (texte relu), 12324 (salaires 2022)",
        # (intertitre de la copie, titre de la section, thème, gate). Le titre dit les mots de l'élève : mesure du 13/10,
        # en recherche lexicale, « quelles données as-tu sur moi » et « comment tu fonctionnes » ne trouvaient pas la
        # fiche (docs/v2/mesures/acces_fiche.txt). Le texte, validé par Matteo, ne change pas.
        "sections": [("Qui je suis", "Qui je suis et comment je fonctionne : Claire, l'IA de Clairière", "T0", None),
                     ("D'où viennent mes chiffres", "D'où viennent mes chiffres : mes sources et mes données", "T0", None),
                     ("Ce que je retiens pendant notre conversation",
                      "Ce que je retiens pendant notre conversation : tes données, ton profil, ma mémoire", "T0", None),
                     ("Ce que garde ton navigateur",
                      "Ce que garde ton navigateur : historique et données sur ton appareil", "T0", None),
                     ("Qui d'autre voit tes messages",
                      "Qui d'autre voit tes messages : Mistral, confidentialité", "T0", "mistral_reglage"),
                     ("Mes limites", "Mes limites : erreurs possibles, vérifier les chiffres", "T0", None)]},
    "clairiere-reperes": {
        "titre_page": "Repères et renvois", "decision": "Matteo 12275 (renvois), textes validés en 12324",
        "sections": [("Calendrier de Parcoursup 2027", "Calendrier de Parcoursup 2027", "T1", None),
                     ("Alternance en BUT", "Alternance en BUT", "T9", None),
                     ("Bourses des formations sanitaires et sociales", "Bourses des formations sanitaires et sociales",
                      "T7", None),
                     ("Salaires des diplômés", "Salaires des diplômés", "T5", None)]},
}
# Sections tirées de la copie F36520 (cas général) : (titre, premier mot à garder, dernier mot à garder, thème).
F36520 = "sp-inscription-cas-general-f36520-2"
DROITS = [
    ("Montant des droits d'inscription à l'université (2026-2027)",
     "Tableau - Montant des droits d'inscription à l'université",
     "Vous devez les contacter pour en connaître le montant.", "T7"),
    ("Montant des droits d'inscription pour les études de santé (2026-2027)",
     "Tableau - Montant des droits d'inscription pour les études de santé",
     "Certificat de capacité d'orthophoniste\n\n565 €\n\n376 €", "T7"),
]


def blocs(copie: str) -> dict[str, str]:
    """Intertitre -> paragraphe(s) qui le suivent, jusqu'à la ligne vide suivie d'un autre intertitre."""
    out, titre, lignes = {}, None, []
    for bloc in copie.split("\n\n")[1:]:
        tete, _, corps = bloc.partition("\n")
        out[tete] = corps
    return out


def main() -> int:
    raise SystemExit("remplacé par docs/memoire/corpus_b404.py et corpus_b405.py (14/11) : ne plus rejouer")
    sources = json.loads((D / "sources.json").read_text(encoding="utf-8"))
    sections = [json.loads(x) for x in (D / "sections.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    par_source = {s["source_id"] for s in sources}
    ids = {s["id"] for s in sections}
    for sid, spec in CLAIRIERE.items():
        chemin = D / "copies" / f"{sid}.txt"
        octets = chemin.read_bytes()
        texte = octets.decode("utf-8")
        src = {"source_id": sid, "organisme": "Clairière", "titre_page": spec["titre_page"], "url": "",
               "date_publication": "2026-10-13", "date_mise_a_jour": "2026-10-13", "date_releve": RELU,
               "releve_par": "Claudette", "licence": f"{LICENCE_CLAIRIERE} ({spec['decision']})",
               "copie": f"data/procedures/copies/{sid}.txt", "sha256_copie": hashlib.sha256(octets).hexdigest()}
        sources = [s for s in sources if s["source_id"] != sid] + [src]
        b = blocs(texte)
        sections = [s for s in sections if s["source_id"] != sid]
        for k, (tete, titre, theme, gate) in enumerate(spec["sections"], 1):
            corps = b[tete]
            assert corps in texte
            sec = {"id": f"{sid}-{k:02d}", "source_id": sid, "theme": theme, "titre": titre, "texte": corps,
                   "campagne": "Clairière, version v2", "statut": "en_vigueur", "texte_reglementaire": None,
                   "date_reverification": "2027-01-15"}
            if gate:
                sec["gate"] = gate
            sections.append(sec)
    assert F36520 in par_source
    copie = (D / "copies" / f"{F36520}.txt").read_text(encoding="utf-8")
    deja = sum(1 for s in sections if s["source_id"] == F36520 and s["id"] not in {f"{F36520}-02", f"{F36520}-03"})
    sections = [s for s in sections if s["id"] not in {f"{F36520}-02", f"{F36520}-03"}]
    for k, (titre, debut, fin, theme) in enumerate(DROITS, deja + 1):
        a = copie.index(debut)
        z = copie.index(fin, a) + len(fin)
        sections.append({"id": f"{F36520}-{k:02d}", "source_id": F36520, "theme": theme, "titre": titre,
                         "texte": copie[a:z], "campagne": "année 2026-2027", "statut": "en_vigueur",
                         "texte_reglementaire": None, "date_reverification": "2026-12-15"})
    (D / "sources.json").write_text(json.dumps(sources, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (D / "sections.jsonl").write_text("".join(json.dumps(s, ensure_ascii=False) + "\n" for s in sections),
                                      encoding="utf-8")
    print(f"{len(sources)} sources, {len(sections)} sections")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
