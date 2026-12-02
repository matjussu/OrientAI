"""Range chaque ligne d'attente vue (journal.jsonl des 9 seances du 01/12) dans un gabarit du moteur ou du site.
Usage : python3 -I compter_gabarits.py <dossier sortie>. Lecture seule."""
import collections
import glob
import json
import re
import sys

SEANCES = ["emma", "hugo", "ines", "karim", "lea", "manon", "sarah", "theo", "yanis"]
E = r"(?:encore )?"
# (id, regex) ; la premiere lettre est mise en majuscule par le site (reponse.ts:210), d'ou [Jj].
GABARITS = [
    ("S1 site: Claire lit votre question", r"^Claire lit votre question$"),
    ("S2 site: silence 20 s", r"^Claire travaille encore\. Cela peut prendre une minute\.$"),
    ("S3 site: silence 60 s", r"^Cette question lui demande plus de temps"),
    ("S4 site: reprise", r"^Claire termine votre question précédente$"),
    ("E1 chercher_formations", rf"^Je cherche {E}les formations"),
    ("E2 chercher_masters", rf"^Je cherche {E}les masters"),
    ("E3a suites, mention", rf"^Je cherche {E}les suites officielles de la licence "),
    ("E3b suites, sans mention", rf"^Je cherche {E}les suites officielles de cette licence$"),
    ("E4a metiers, metier", rf"^Je cherche {E}le chemin vers le métier "),
    ("E4b metiers, mention", rf"^Je cherche {E}les métiers du "),
    ("E4c metiers, id", rf"^Je cherche {E}les métiers de cette formation$"),
    ("E5 trouver_formation", rf"^Je retrouve {E}« "),
    ("E6a lire_fiche, ids", rf"^Je lis {E}\d+ fiches$"),
    ("E6b lire_fiche, id connu", rf"^Je lis {E}la fiche "),
    ("E6c lire_fiche, id inconnu", rf"^Je lis {E}une fiche$"),
    ("E7 comparer", rf"^Je compare {E}\d+ formations$"),
    ("E8 trouver_commune", rf"^Je cherche {E}la commune "),
    ("E9 lister_valeurs", rf"^Je regarde {E}"),
    ("E10 mettre_a_jour_profil", rf"^Je note {E}ce que tu m'as dit$"),
    ("E11b chercher_connaissance, question", rf"^Je cherche {E}dans les procédures officielles : « "),
    ("E11a chercher_connaissance, theme", rf"^Je cherche {E}dans les procédures officielles : "),
    ("E12 defaut j'utilise {nom}", rf"^J'utilise {E}"),
    ("F0 erreur", r"^recherche refusée, je la reformule$"),
    ("F1 recherche 0", r"^aucune formation ne passe ces filtres$"),
    ("F2 recherche n", r"^\d+ formations? trouvées?$"),
    ("F3 trouver_formation 0", r"^aucune formation ne correspond$"),
    ("F4 trouver_formation n", r"^\d+ formations? proches?$"),
    ("F5 fiches lues", r"^\d+ fiches? lues?$"),
    ("F6 connaissance 0", r"^aucune page officielle ne couvre la question$"),
    ("F7 connaissance 0 + concours", r"^\d+ fiches? de concours trouvées?$"),
    ("F8 connaissance n", r"^\d+ extraits? trouvés? dans les pages officielles"),
    ("F9 suites prepa servie", r"^suite déclarée par l'établissement$"),
    ("F10 suites Onisep", r"^\d+ poursuites? citées? par l'Onisep$"),
    ("F11 suites 0", r"^aucune suite connue dans mes sources$"),
    ("F12 suites n", r"^\d+ mentions? de master$"),
    ("F13 metiers a preciser", r"^nom de métier à préciser$"),
    ("F14 metiers sante", r"^voie d'accès au métier trouvée$"),
    ("F15 metiers 0", r"^aucun métier relié dans mes sources$"),
    ("F16 metiers n", r"^\d+ métiers? trouvés?$"),
]


def classer(t):
    for gid, rx in GABARITS:
        if re.search(rx, t):
            return gid
    return None


def main(sortie):
    occ = collections.Counter()          # gabarit -> occurrences (une par tour et par texte, le pont deduplique)
    distinctes = collections.defaultdict(collections.Counter)
    seances = collections.defaultdict(set)
    hors = collections.Counter()
    tours = 0
    for p in SEANCES:
        for ligne in open(f"{sortie}/{p}/journal.jsonl", encoding="utf-8"):
            r = json.loads(ligne).get("resultat")
            if not r or r.get("geste") != "question":
                continue
            tours += 1
            for e in r.get("attente") or []:
                t = e["texte"] if isinstance(e, dict) else e
                g = classer(t)
                if g is None:
                    hors[t] += 1
                    continue
                occ[g] += 1
                distinctes[g][t] += 1
                seances[g].add(p)
    moteur = [g for g in occ if not g.startswith("S")]
    print(f"tours (gestes question) : {tours}")
    print(f"phrases distinctes du moteur : {sum(len(distinctes[g]) for g in moteur)} ; occurrences : {sum(occ[g] for g in moteur)}")
    print(f"lignes hors gabarit : {sum(hors.values())} occurrences, {len(hors)} distinctes")
    for gid, _ in GABARITS:
        print(f"{occ[gid]:4d} occ. {len(distinctes[gid]):3d} dist. {len(seances[gid])} seances  {gid}")
    print("JAMAIS VUS :", [g for g, _ in GABARITS if occ[g] == 0])
    print("HORS GABARIT (20 premieres) :")
    for t, n in hors.most_common(20):
        print(f"  {n} {t[:90]!r}")


if __name__ == "__main__":
    main(sys.argv[1])
