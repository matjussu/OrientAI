"""Relecture une par une des 121 doubles diplômes « a_relire » (B182), demandée par Matteo en 13655 (relayé par Jarvis).

Écrit `docs/couverture/l4/relecture/doubles_a_relire_13655.csv`, une ligne par fiche, avec sa classe, sa sous-catégorie et
sa raison. Lecture seule ailleurs ; la recopie dans `doubles_licences.csv` est faite par `recopier_relecture_13655.py`.

Critère, écrit avant la liste (13655, point 3) :
- vraie double cachée : l'intitulé nomme DEUX mentions de licence, chacune filière d'une licence Parcoursup 2025 (sinon
  elle n'a pas de rangement) ; elle reçoit ses deux mentions (`double_licence`) ;
- sinon `licence_plus_autre` : un principal, celui de la mention de la fiche (Q6 de 11295). Sous-catégories, pour le compte :
  licence + DU, licence + diplôme étranger, licence + école ou programme d'établissement, parcours de la licence, double
  dont la seconde mention n'est pas nommée (« Sciences »), mention qui nomme déjà les deux disciplines (« Physique,
  chimie » : la filière Parcoursup est elle-même une mention), seconde mention possible mais non établie par l'intitulé.

Les doubles cachées et les cas particuliers sont NOMMÉS par identifiant (relus à la main le 27/10) ; les motifs ne font
que pré-ranger le reste, et chaque ligne garde la raison qui l'a classée.

    python3 -I docs/couverture/l4/classer_doubles_13655.py
"""
import csv
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
TABLE = RACINE / "data/reference/domaines/doubles_licences.csv"
SORTIE = Path(__file__).resolve().parent / "relecture/doubles_a_relire_13655.csv"
PSUP = RACINE / "data/raw/parcoursup_2025.csv"

# id -> (mention_1, mention_2, raison) : l'ordre est celui de l'intitulé.
DOUBLES = {
    "psup:12447": ("Information et communication", "Langues, littératures et civilisations étrangères et régionales",
                   "« Double licence - A / B », deux mentions ; info-com par l'alias 13655"),
    "psup:18080": ("Information et communication", "Langues, littératures et civilisations étrangères et régionales",
                   "« Double licence - A / B », deux mentions ; info-com par l'alias 13655"),
    "psup:18082": ("Information et communication", "Langues, littératures et civilisations étrangères et régionales",
                   "« Double licence - A / B », deux mentions ; info-com par l'alias 13655"),
    "psup:35152": ("Histoire", "Information et communication", "« Double licence - A / B », deux mentions"),
    "psup:44209": ("Lettres", "Sciences de la transition écologique et sociétale",
                   "« Double licence - A / B », deux mentions ; la seconde rangée par mention_decidee.csv (13655)"),
    "psup:23961": ("Etudes théâtrales", "Cinéma et Audiovisuel",
                   "« Double licence - A / B », deux mentions (même secteur SISE 21 : un seul rangement)"),
    "psup:47769": ("Etudes théâtrales", "Lettres", "« Double licence - A / B », deux mentions"),
    "psup:35151": ("Chimie", "Droit",
                   "« Double Licence - Sciences - Droit » sur une fiche de la mention Chimie : la science est nommée par "
                   "la filière de la fiche, le droit par l'intitulé"),
}
SOUS = {
    "psup:30851": ("double_seconde_non_nommee", "« LLCER / Sciences » : la mention de sciences n'est pas nommée"),
    "psup:30859": ("double_seconde_non_nommee", "« Histoire - Sciences » : la mention de sciences n'est pas nommée"),
    "psup:30860": ("double_seconde_non_nommee", "« Sciences - Philosophie » : la mention de sciences n'est pas nommée"),
    "psup:33111": ("double_seconde_non_nommee", "« Droit, Sciences et Innovation » : la mention de sciences n'est pas nommée"),
    "psup:28888": ("mention_double_par_elle_meme", "filière « Physique, chimie », mention qui nomme déjà les deux disciplines"),
    "psup:28972": ("mention_double_par_elle_meme", "filière « STAPS, Sciences pour l'ingénieur », graphie de l'annexe 2026"),
    "psup:29253": ("mention_double_par_elle_meme",
                   "filière « Sciences de la Terre et Sciences Physiques », mention InserSup par elle-même"),
    "psup:13724": ("seconde_mention_non_etablie",
                   "« Anglais LLCER Droit et Commerce International » : droit possible, l'intitulé ne dit pas une licence"),
    "psup:18116": ("seconde_mention_non_etablie",
                   "« Anglais LLCER Droit et Relations Internationales » : droit possible, l'intitulé ne dit pas une licence"),
    "psup:32552": ("licence_plus_ecole_ou_programme", "double diplôme avec Sciences Po (programme d'établissement)"),
    "psup:32554": ("licence_plus_ecole_ou_programme", "double diplôme avec Sciences Po (programme d'établissement)"),
    "psup:32557": ("licence_plus_ecole_ou_programme", "double diplôme avec Sciences Po (programme d'établissement)"),
    "psup:32566": ("licence_plus_ecole_ou_programme", "double diplôme avec Sciences Po (programme d'établissement)"),
    "psup:32567": ("licence_plus_ecole_ou_programme", "double diplôme avec Sciences Po (programme d'établissement)"),
    "psup:36050": ("licence_plus_ecole_ou_programme", "« Green Business » : programme d'établissement"),
    "psup:24749": ("licence_plus_diplome_etranger", "double maîtrise en droits français et anglais"),
    "psup:11119": ("parcours_de_la_licence", "parcours « Langues et Civilisations » de la licence de droit"),
    "psup:11120": ("parcours_de_la_licence", "parcours « Langues et Civilisations » de la licence de droit"),
    "psup:16848": ("parcours_de_la_licence", "parcours « Langues et Civilisations » de la licence de droit"),
}
DU = re.compile(r"\bDU\b|Dipl[ôo]me Universitaire|Dipl[ôo]me d.Universit|\bDE Droit")   # casse comprise
ETRANGER = re.compile(r"franco|international|LL\.?B|Bachelor of|Common Law|Laurea|Leipzig|Bielefeld|T[üu]bingen|Sarre|"
                      r"Essex|Bangor|Mannheim|Limerick|irlandais|City University|Freie|Regensburg|Erlangen|Koblenz|"
                      r"Naples|Milan|Trente|Duisburg|BerMüPa|Droits français et|CIFTE|Transfrontali", re.I)
ECOLE = re.compile(r"Bachelor|Coll[èe]ge de [Dd]roit|Cursus [ÉE]toile|pr[ée]pa aux|BPJEPS|Law and Advisory|"
                   r"Juriste International|SPRINT|Parcours Sp[ée]ciaux")


def main() -> int:
    with TABLE.open(encoding="utf-8", newline="") as fh:
        lignes = [x for x in csv.DictReader(fh, delimiter=";") if x["classe"] == "a_relire"]
    with PSUP.open(encoding="utf-8-sig", newline="") as fh:
        filieres = {x["fil_lib_voe_acc"] for x in csv.DictReader(fh, delimiter=";") if x["fili"] == "Licence"}
    nommes = set(DOUBLES) | set(SOUS)
    if not nommes <= {x["id"] for x in lignes}:
        raise SystemExit(f"identifiants nommés hors de la liste a_relire : {sorted(nommes - {x['id'] for x in lignes})}")
    out = []
    for x in lignes:
        t = x["intitule"]
        if x["id"] in DOUBLES:
            m1, m2, raison = DOUBLES[x["id"]]
            for m in (m1, m2):
                if m not in filieres:
                    raise SystemExit(f"{x['id']} : {m!r} n'est la filière d'aucune licence Parcoursup 2025")
            out.append({"id": x["id"], "intitule": t, "classe": "double_licence", "sous_categorie": "double_cachee",
                        "mention_1": m1, "mention_2": m2, "raison": raison})
            continue
        if x["id"] in SOUS:
            sous, raison = SOUS[x["id"]]
        elif DU.search(t):
            sous, raison = "licence_plus_du", "intitulé : licence plus un diplôme d'université"
        elif ETRANGER.search(t):
            sous, raison = "licence_plus_diplome_etranger", "intitulé : cursus intégré ou double diplôme avec une université étrangère"
        elif ECOLE.search(t):
            sous, raison = "licence_plus_ecole_ou_programme", "intitulé : licence plus un bachelor, une école ou un programme d'établissement"
        else:
            sous, raison = "parcours_de_la_licence", "intitulé : un parcours de la licence de la fiche"
        out.append({"id": x["id"], "intitule": t, "classe": "licence_plus_autre", "sous_categorie": sous,
                    "mention_1": "", "mention_2": "", "raison": raison})
    SORTIE.parent.mkdir(exist_ok=True)
    with SORTIE.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]), delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    from collections import Counter
    print(len(out), dict(Counter(x["classe"] for x in out)), dict(Counter(x["sous_categorie"] for x in out)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
