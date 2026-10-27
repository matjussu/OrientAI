"""Relecture P1 (Matteo 13687, 28/10) : textes 01, 02 et 05 de la fiche « Comment je fonctionne » recopiés dans la copie,
le corpus et la fiche source, chaîne exacte par chaîne exacte (refus si une chaîne d'avant n'est pas trouvée une fois).
Source de la phrase sur Scaleway (05) : doc officielle Scaleway Generative APIs, « Understand the Generative APIs Privacy
Policy » (validation 2025-10-03), dépôt officiel
https://raw.githubusercontent.com/scaleway/docs-content/main/pages/generative-apis/reference-content/data-privacy.mdx,
copie lue le 27/10 par Jarvis : « By default we apply a Zero Data Retention Policy » ; « Your data is not used for
training, retraining, or improving the base models » ; en cas d'erreur 500 ou d'abus, contenu des requêtes « stored for
up to two weeks » ; région « Paris, France ».

    python docs/couverture/p1/recopier_fiche_13687.py
"""
import hashlib
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
D = RACINE / "data/procedures"
REMPLACEMENTS = [
    ("J'aide à s'orienter après le bac dans trois domaines : les maths, l'informatique et la santé.",
     "J'aide à s'orienter après le bac : licences, BUT, BTS, prépas, masters et formations de santé, des maths et de "
     "l'informatique à la santé, au droit, aux langues, au commerce ou au tourisme."),
    ("Je connais 3 345 formations de ces trois domaines, tirées de Parcoursup et de MonMaster,",
     "Je connais 29 649 formations, tirées de Parcoursup et de MonMaster,"),
    ("Pour rédiger mes réponses, tes messages sont transmis au modèle par Mistral, une entreprise française, via son point "
     "d'accès européen. Mistral ne les conserve pas et ne s'en sert pas pour entraîner ses modèles.",
     "Pour rédiger mes réponses, tes messages sont transmis au modèle hébergé par Scaleway, une entreprise française, dans "
     "sa région de Paris. Par défaut, Scaleway ne conserve pas leur contenu et ne s'en sert pas pour entraîner des "
     "modèles ; il ne peut le garder, jusqu'à deux semaines, que pour corriger une erreur technique rare ou un abus. Si "
     "Scaleway ne répond pas, ils passent par Mistral, une entreprise française, via son point d'accès européen ; Mistral "
     "sert aussi à vérifier que ta question porte sur l'orientation."),
    ("\"titre\": \"Qui d'autre voit tes messages : Mistral, confidentialité\"",
     "\"titre\": \"Qui d'autre voit tes messages : Scaleway, Mistral, confidentialité\""),
]


def remplacer(chemin: Path, paires) -> None:
    s = chemin.read_text(encoding="utf-8")
    for avant, apres in paires:
        if s.count(avant) != 1:
            raise SystemExit(f"{chemin.name} : « {avant[:60]} » trouvée {s.count(avant)} fois")
        s = s.replace(avant, apres)
    chemin.write_text(s, encoding="utf-8")


def main() -> int:
    copie = D / "copies/clairiere-fonctionnement.txt"
    remplacer(copie, REMPLACEMENTS[:3])
    remplacer(D / "sections.jsonl", REMPLACEMENTS)
    sha = hashlib.sha256(copie.read_bytes()).hexdigest()
    sources = D / "sources.json"
    s = sources.read_text(encoding="utf-8")
    vieux = json.loads(s)
    (f,) = [x for x in vieux if x["source_id"] == "clairiere-fonctionnement"]
    remplacer(sources, [(f'"sha256_copie": "{f["sha256_copie"]}"', f'"sha256_copie": "{sha}"'),
                        ('"date_mise_a_jour": "2026-10-13",\n  "date_releve": "2026-10-13T12:00Z",\n  "releve_par": "Claudette",\n'
                         '  "licence": "document Clairière, relu par Matteo (Matteo 12275 (routeur 3), 12283 (texte relu), '
                         '12324 (salaires 2022))"',
                         '"date_mise_a_jour": "2026-10-28",\n  "date_releve": "2026-10-13T12:00Z",\n  "releve_par": "Claudette",\n'
                         '  "licence": "document Clairière, relu par Matteo (Matteo 12275 (routeur 3), 12283 (texte relu), '
                         '12324 (salaires 2022), 13687 (train P1 : domaines, compte, Scaleway))"')])
    print("copie", sha[:12])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
