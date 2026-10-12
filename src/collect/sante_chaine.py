"""Lot PASS/LAS (ordre 2026-10-10-0815 ; décisions de Matteo 12041, D5 précisé par Jarvis) : données NATIONALES de la
chaîne PASS/LAS, posées à plat dans `src/v2/sante_chaine.json` (sous `src_v2_sha`).

Chaque brut est vérifié par son sha256 avant lecture (`BRUTS`). Chaque citation est extraite de son texte par un début
et une fin écrits ici, et la construction échoue si le passage n'y est pas : rien n'est recopié de mémoire. Les nombres
du tableur SIES portent leur cellule (`feuille!cellule`) : `tests/test_pass_las.py` les relit un par un dans le brut.

    python -m src.collect.sante_chaine src/v2
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
RAW = RACINE / "data/raw/pass_las"
RELEVE = "2026-10-10"

BRUTS = {
    "code_education": (RAW / "global/code-education-codes-droit-org-lastup-2026-10-01.xml",
                       "822d91cd210e"),
    "code_education_l612": (RAW / "global/code-education-codes-droit-org-lastup-2026-10-01.xml", "822d91cd210e"),
    "code_sante": (RAW / "global/code-sante-publique-codes-droit-org.xml", "03db008913e0"),
    "arrete_2019": (RAW / "global/legifrance-arrete-2019-11-04-consolide-releve-2026-10-10.txt", "09106c256e13"),
    "arrete_ifmk": (RAW / "global/legifrance-arretes-kine-2020-01-17-consolide-et-2025-12-11-releve-2026-10-10.txt",
                    "ac8be363c5db"),
    "dp_rentree_2026": (RAW / "global/mesr-dp-rentree-universitaire-2026-sept.pdf", "217000602b2a"),
    "dp_reforme_2026_04": (RAW / "global/dp_sante_2027.pdf", "87e80215efae"),
    "sies_tableur": (RAW / "donnees/nf-sies-2025-31-tableaux-et-graphiques.xlsx", "9b7597b93fcd"),
    "sies_note": (RACINE / "data/raw/sante/nf-sies-2025-31.pdf", "bd4e38d26f30"),
}

SOURCES = {
    "code_education": {"organisme": "Légifrance (copie codes.droit.org, à jour au 01/10/2026)",
                       "libelle": "Code de l'éducation, articles R631-1 et R631-1-1 (version en vigueur depuis le 08/07/2024)",
                       "url": "https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000006071191/LEGISCTA000027864773/",
                       "licence": "texte officiel"},
    # F-HSAN-02 (rebanc du 12/10) : même copie que « code_education », article différent, d'où une source à part.
    "code_education_l612": {"organisme": "Légifrance (copie codes.droit.org, à jour au 01/10/2026)",
                            "libelle": "Code de l'éducation, article L612-3, IV (version en vigueur, modifiée par la loi "
                                       "n° 2025-1249 du 22/12/2025)",
                            # URL du fichier réellement téléchargé (RAPPORT-global.md, source CODE).
                            "url": "https://codes.droit.org/payloads/Code%20de%20l%27%C3%A9ducation.xml",
                            "licence": "texte officiel"},
    "code_sante": {"organisme": "Légifrance (copie codes.droit.org, à jour au 01/10/2026)",
                   "libelle": "Code de la santé publique, articles L4131-1, L4141-3, L4151-5, L4221-2, L4321-2 et L4321-3",
                   # URL du fichier réellement téléchargé le 10/10 (l'adresse Légifrance n'a pas été relevée).
                   "url": "https://codes.droit.org/payloads/Code%20de%20la%20sant%C3%A9%20publique.xml",
                   "licence": "texte officiel"},
    "arrete_2019": {"organisme": "Légifrance",
                    "libelle": "Arrêté du 4 novembre 2019 relatif à l'accès aux formations de médecine, de pharmacie, "
                               "d'odontologie et de maïeutique (consolidé)",
                    "url": "https://www.legifrance.gouv.fr/loda/id/JORFTEXT000039309386", "licence": "texte officiel"},
    "arrete_ifmk": {"organisme": "Légifrance",
                    "libelle": "Arrêté du 17 janvier 2020 relatif à l'admission dans les instituts préparant au diplôme "
                               "d'État de masseur-kinésithérapeute (consolidé au 20/12/2025)",
                    "url": "https://www.legifrance.gouv.fr/loda/id/JORFTEXT000041429244", "licence": "texte officiel"},
    "dp_rentree_2026": {"organisme": "Ministère de l'Enseignement supérieur",
                        "libelle": "Dossier de presse « Rentrée universitaire 2026 », section « Simplifier l'accès aux "
                                   "études de santé » (22/09/2026)",
                        "url": "https://www.enseignementsup-recherche.gouv.fr/sites/default/files/2026-09/"
                               "rentree26_dp_A4_220926_DIGITAL_BD_0.pdf",
                        "licence": "etalab-2.0 (pied de page du site du ministère)"},
    "dp_reforme_2026_04": {"organisme": "Ministère de l'Enseignement supérieur et ministère de la Santé",
                           "libelle": "Dossier de presse « La réforme de la première année : vers une simplification "
                                      "de l'accès aux études de santé » (17/04/2026)",
                           "url": "https://www.enseignementsup-recherche.gouv.fr/fr/la-reforme-de-la-premiere-annee-"
                                  "vers-une-simplification-de-l-acces-aux-etudes-de-sante-101337",
                           "licence": "etalab-2.0 (pied de page du site du ministère)"},
    "sies": {"organisme": "MESRE-SIES",
             "libelle": "Note Flash n°31 (novembre 2025), parcours et réussite des étudiants en première année d'études "
                        "de santé, session 2024, et son tableur",
             # URL du PDF au verrou (data/reference/sources_officielles.json, sies_nf_2025_31) ; tableur :
             # .../2025-11/nf-sies-2025-31-tableaux-et-graphiques--38647.xlsx (collecte du 10/10, RAPPORT-donnees.md).
             "url": "https://www.enseignementsup-recherche.gouv.fr/sites/default/files/2025-11/nf-sies-2025-31-38644.pdf",
             "licence": "Licence Ouverte (page du SIES)"},
    "unistra": {"organisme": "Université de Strasbourg, faculté de médecine",
                "libelle": "Accès aux études de santé (pages de la faculté et de l'université, relevées le 10/10/2026)",
                "url": "https://med.unistra.fr/formations/acces-aux-etudes-de-sante",
                "licence": "reproduction substantielle interdite (mentions légales) : deux faits résumés, lien seulement"},
}

PORTEE_SIES = "national, néo-bacheliers inscrits en 2022 en 1re année de santé, session 2024 (MESRE-SIES)"


def _brut(cle: str) -> Path:
    chemin, debut_sha = BRUTS[cle]
    sha = hashlib.sha256(chemin.read_bytes()).hexdigest()
    if not sha.startswith(debut_sha):
        raise ValueError(f"{chemin} : sha256 {sha[:12]} au lieu de {debut_sha}")
    return chemin


def _espaces(t: str) -> str:
    return re.sub(r"\s+", " ", t).strip()


def _article(xml: str, num: str) -> str:
    m = [x for x in re.finditer(r'<article[^>]*?num="%s"[^>]*?etat="VIGUEUR"[^>]*>(.*?)</article>' % re.escape(num),
                                xml, flags=re.S)]
    m = m or [x for x in re.finditer(r'<article[^>]*?num="%s"[^>]*>(.*?)</article>' % re.escape(num), xml, flags=re.S)]
    if len(m) != 1:
        raise ValueError(f"article {num} : {len(m)} versions trouvées")
    return _espaces(html.unescape(re.sub(r"<[^>]+>", " ", m[0].group(1))))


def _passage(texte: str, debut: str, fin: str, ou: str) -> str:
    i = texte.find(debut)
    j = texte.find(fin, i)
    if i < 0 or j < 0:
        raise ValueError(f"{ou} : passage « {debut[:60]} ... {fin[-40:]} » introuvable dans le texte")
    return texte[i:j + len(fin)]


def _pdf(cle: str, mode: str = "-layout") -> str:
    """Texte d'un PDF. La note SIES est sur deux colonnes : `-raw` les lit dans l'ordre (mesuré le 10/10, `-layout` les
    entremêle)."""
    return _espaces(subprocess.run(["pdftotext", mode, str(_brut(cle)), "-"], check=True, capture_output=True,
                                   text=True).stdout)


def regles() -> list[dict]:
    xml = _brut("code_education").read_text(encoding="utf-8")
    r1, r11 = _article(xml, "R631-1"), _article(xml, "R631-1-1")
    arr = _espaces(_brut("arrete_2019").read_text(encoding="utf-8"))
    ifmk = _espaces(_brut("arrete_ifmk").read_text(encoding="utf-8"))
    out = [
        ("pass", "Le PASS est le « 2° » de R631-1", "code_education", "R631-1",
         _passage(r1, "2° Une année de formation du premier cycle", "conduisant à un diplôme national de licence.",
                  "R631-1")),
        ("las", "La LAS est le « 1° » de R631-1 (une licence)", "code_education", "R631-1",
         _passage(r1, "1° Une formation du premier cycle", "au sens de l'article L. 713-4 ;", "R631-1")),
        ("deux_candidatures", "Deux candidatures en tout", "code_education", "R631-1-1",
         _passage(r11, "Tout candidat peut présenter deux fois sa candidature", "lors de sa seconde candidature.", "R631-1-1")),
        ("pass_epuise", "L'inscription en PASS compte comme une chance", "code_education", "R631-1-1",
         _passage(r11, "L'inscription dans un parcours relevant de la catégorie mentionnée au 2°",
                  "dans les formations de médecine, de pharmacie, d'odontologie ou de maïeutique.", "R631-1-1")),
        ("credits", "Crédits exigés pour candidater", "code_education", "R631-1-1",
         _passage(r11, "Les candidats doivent avoir obtenu au moins 10 crédits ECTS", "relevant du domaine de la santé.",
                  "R631-1-1")),
        ("derogation", "Troisième candidature : dérogation seulement", "code_education", "R631-1-1",
         _passage(r11, "Une dérogation permettant une troisième candidature", "des unités de formation et de recherche",
                  "R631-1-1")),
        ("pass_contenu", "Ce que comprend un PASS", "arrete_2019", "art. 3",
         _passage(arr, "au moins 30 crédits ECTS relevant du domaine de la santé",
                  "conçues pour permettre la poursuite d'études dans des diplômes nationaux de licence ;",
                  "arrêté 2019, art. 3")),
        ("une_universite", "Une seule université par filière et par an", "arrete_2019", "art. 6",
         _passage(arr, "Un candidat ne peut présenter sa candidature pour une admission dans une même formation",
                  "au cours de la même année universitaire.", "arrêté 2019, art. 6")),
        ("poursuite_apres_pass", "Après un PASS validé sans admission : poursuite proposée dans la mention suivie",
         "code_education", "R631-1",
         _passage(r1, "Les universités proposent aux candidats ayant validé le parcours de formation mentionné au 2°",
                  "sous réserve des capacités d'accueil de l'université.", "R631-1")),
        ("auxiliaire_medical", "Après une 1re année validée : formations paramédicales possibles, sauf kiné",
         "code_education", "R631-1",
         _passage(r1, "les étudiants qui ont validé une première année du parcours de formation antérieur mentionné au 1°",
                  "à l'exception de la profession de masseur-kinésithérapeute.", "R631-1")),
        ("pas_de_redoublement_pass", "Année non validée : réorientation, redoublement seulement en LAS, sans candidature",
         "code_education", "R631-1",
         _passage(r1, "Les étudiants inscrits dans une formation relevant du 1° ou du 2° du I qui ne valident pas",
                  "à la fin de cette année de réorientation ou de redoublement.", "R631-1")),
        ("kine_pass_50", "Kinésithérapie : au plus la moitié des places pour les PASS", "arrete_ifmk", "art. 2",
         _passage(ifmk, "Le nombre total d'étudiants admis au titre du I-2° de l'article 1er",
                  "du nombre de places autorisé par institut de formation.", "arrêté IFMK, art. 2")),
        # D-2 (éclaireur du 10/10, S12) : la réponse disait qu'une licence STAPS ne permet pas la kiné ; le I-1° dit que
        # les 10 crédits santé n'y sont pas exigés en STS ou en STAPS, et le II que l'université publie les parcours.
        ("kine_sans_credits", "Kinésithérapie : 10 crédits santé non exigés après une 1re année STS ou STAPS",
         "arrete_ifmk", "art. 1, I-1°",
         _passage(ifmk, "1° Les étudiants ayant validé une première année universitaire",
                  "définis au I de l'article R. 631-1-1 du code de l'éducation ;", "arrêté IFMK, art. 1, I-1°")),
        ("kine_parcours_publies", "Kinésithérapie : l'université publie les parcours d'accès", "arrete_ifmk",
         "art. 1, II",
         _passage(ifmk, "II. - Dans le cadre de la procédure nationale de préinscription",
                  "en vue de l'obtention du diplôme d'Etat de masseur-kinésithérapeute.", "arrêté IFMK, art. 1, II")),
        # F-HSAN-02 (rebanc du 12/10, 3 passes) : « l'admission ne dépend pas d'un classement », « pas d'une sélection
        # sur dossier » ; les outils ne disaient que « formation non sélective ». Le IV dit ce qui se passe en tension.
        ("non_selective_en_tension", "Formation non sélective : inscriptions quand les candidatures dépassent les places",
         "code_education_l612", "art. L612-3, IV",
         _passage(_article(_brut("code_education_l612").read_text(encoding="utf-8"), "L612-3"),
                  "IV.-Pour l'accès aux formations autres que celles prévues au VI",
                  "et, d'autre part, les caractéristiques de la formation.", "L612-3")),
    ]
    return [{"cle": c, "titre": t, "source": s, "article": a, "citation": x} for c, t, s, a, x in out]


METIERS = [  # filière -> profession -> article du code de la santé publique qui nomme le diplôme exigé
    ("medecine", "médecin", "L4131-1", "le diplôme français d'Etat de docteur en médecine",
     "Les titres de formation exigés", "1° Soit le diplôme français d'Etat de docteur en médecine ;"),
    ("pharmacie", "pharmacien", "L4221-2", "le diplôme français d'Etat de docteur en pharmacie",
     "Sous réserve des dispositions", "le diplôme français d'Etat de docteur en pharmacie ou de pharmacien."),
    ("odontologie", "chirurgien-dentiste", "L4141-3", "le diplôme français d'Etat de docteur en chirurgie dentaire",
     "Les titres de formation exigés", "1° Soit le diplôme français d'Etat de docteur en chirurgie dentaire ;"),
    ("maieutique", "sage-femme", "L4151-5", "le diplôme français d'Etat de docteur en maïeutique",
     "Les titres de formation exigés", "1° bis Soit le diplôme français d'Etat de docteur en maïeutique ;"),
    ("kinesitherapie", "masseur-kinésithérapeute", "L4321-2", "le diplôme d'Etat de masseur-kinésithérapeute",
     "Peuvent exercer la profession de masseur-kinésithérapeute", "mentionné aux articles L. 4321-3 et L. 4321-4"),
]
# L4321-2 renvoie au diplôme de L4321-3 sans le nommer : la citation du nom vient de L4321-3 (mesuré le 10/10).
COMPLEMENTS = {"L4321-2": ("L4321-3", "Le diplôme d'Etat de masseur-kinésithérapeute est délivré",
                           "fixés par décret.")}


def metiers() -> list[dict]:
    xml = _brut("code_sante").read_text(encoding="utf-8")
    out = []
    for filiere, metier, art, diplome, debut, fin in METIERS:
        citation = _passage(_article(xml, art), debut, fin, art)
        if art in COMPLEMENTS:
            art2, d2, f2 = COMPLEMENTS[art]
            citation += f" ({art2} :) " + _passage(_article(xml, art2), d2, f2, art2)
            art = f"{art} et {art2}"
        out.append({"filiere": filiere, "metier": metier, "diplome": diplome, "article": art, "source": "code_sante",
                    "citation": citation})
    return out


def reforme() -> dict:
    dp = _pdf("dp_rentree_2026")
    avril = _pdf("dp_reforme_2026_04")
    return {
        "statut": "annoncée, aucun texte publié au Journal officiel au 10/10/2026 (recherche Légifrance du "
                  "10/10/2026)",
        "releve": RELEVE,
        "citations": [
            {"source": "dp_rentree_2026", "texte": _passage(dp, "La première année de « licence portail santé »",
                                                            "→ Bloc Transversal (6 – 12 ECTS)", "dossier de rentrée")},
            {"source": "dp_rentree_2026", "texte": _passage(dp, "Les modalités de sélection évoluent",
                                                            "en fin de deuxième année de licence.", "dossier de rentrée")},
            {"source": "dp_rentree_2026", "texte": _passage(dp, "Ces nouveautés entreront en vigueur",
                                                            "avec un sous-vœu disciplinaire.", "dossier de rentrée")},
            {"source": "dp_reforme_2026_04", "texte": _passage(avril, "Redoublement autorisé une fois", "une fois.",
                                                               "dossier du 17/04")},
        ],
    }


def national() -> dict:
    import openpyxl
    wb = openpyxl.load_workbook(_brut("sies_tableur"), data_only=True, read_only=False)

    def cellule(feuille: str, c: str) -> dict:
        v = wb[feuille][c].value
        if not isinstance(v, (int, float)):
            raise ValueError(f"{feuille}!{c} : {v!r} n'est pas un nombre")
        return {"valeur": v, "cellule": f"{feuille}!{c}"}

    t1 = "Tableau 1"
    filieres = {"medecine": 6, "maieutique": 7, "odontologie": 8, "pharmacie": 9, "kinesitherapie": 10,
                "ensemble_1_ou_2_ans": 12, "en_1_an": 13, "en_2_ans": 14}
    par_voie = {voie: {k: cellule(t1, f"{col}{ligne}") for k, ligne in filieres.items()}
                for voie, col in (("PASS", "E"), ("LAS", "F"))}
    a2 = "Annexe 2 "
    majeures = []
    for ligne in range(5, 17):
        majeures.append({"discipline": wb[a2][f"A{ligne}"].value.strip(), "admis_1_ou_2_ans": cellule(a2, f"B{ligne}")})
    a6 = "Annexe 6"
    profil = []
    for ligne, groupe in ((5, "sexe"), (6, "sexe"), (8, "bac"), (9, "bac"), (12, "mention"), (13, "mention"),
                          (14, "mention"), (15, "mention"), (18, "origine sociale"), (19, "origine sociale"),
                          (20, "origine sociale"), (21, "origine sociale")):
        profil.append({"groupe": groupe, "caracteristique": str(wb[a6][f"B{ligne}"].value).strip(),
                       "PASS_1_ou_2_ans": cellule(a6, f"I{ligne}"), "LAS_1_ou_2_ans": cellule(a6, f"J{ligne}")})
    note = _pdf("sies_note", "-raw")
    return {
        "portee": PORTEE_SIES,
        "source": "sies",
        "par_voie": par_voie,
        "deux_ans": _passage(note, "Pour 100 bacheliers 2022 inscrits en PASS ou en L.AS, 29 ont",
                             "ils sont ainsi 8 à être admis en MMOPK l’année suivante.", "note SIES"),
        "par_majeure_las": {"portee": PORTEE_SIES + ", L.AS seulement, par secteur disciplinaire de la majeure",
                            "ne_dit_pas": "que choisir cette discipline augmente les chances : le taux observé "
                                          "reflète aussi le profil des étudiants qui la choisissent",
                            "lignes": majeures},
        "devenir": {"portee": PORTEE_SIES,
                    "citations": [_passage(note, "22 % des étudiants de L.AS", "contre 12 % en PASS.", "note SIES"),
                                  _lecture_annexe3(wb)]},
        "profil": {"portee": PORTEE_SIES,
                   "ecart": "le sommaire du tableur écrit « néo-bacheliers 2021 » pour l'annexe 6 ; la feuille, son "
                            "champ et ses totaux (47,51 et 25,74, égaux au Tableau 1 de la cohorte 2022) disent 2022",
                   "ne_dit_pas": "une chance personnelle ; ces taux décrivent des groupes d'étudiants",
                   "lignes": profil},
    }


def _lecture_annexe3(wb) -> str:
    for row in wb["Annexe 3"].iter_rows():
        for c in row:
            if isinstance(c.value, str) and c.value.startswith("Lecture :"):
                return _espaces(c.value.split("\nChamp")[0])
    raise ValueError("Annexe 3 : phrase de lecture introuvable")


def strasbourg() -> dict:
    """D7 : deux faits résumés (pas de recopie : mentions légales du site), vérifiés dans les pages sauvegardées."""
    d = RAW / "univ/strasbourg"
    t1 = _espaces(html.unescape(re.sub(r"<[^>]+>", " ", (d / "med-acces-etudes-sante.html").read_text(errors="replace"))))
    t2 = _espaces(html.unescape(re.sub(r"<[^>]+>", " ", (d / "acceder-aux-etudes-sante.html").read_text(errors="replace"))))
    for t, q in ((t1, "il n'y aura pas de PASS, ni de licences disciplinaires avec mineure santé"),
                 (t2, "après avoir validé une Licence accès santé (LAS) ou un Parcours d'accès spécifique santé (PASS) "
                      "dans une autre université")):
        if q not in t:
            raise ValueError(f"Strasbourg : « {q[:50]} » introuvable")
    return {"etablissement": "Université de Strasbourg", "source": "unistra",
            "note": ("À Strasbourg, ni PASS ni LAS au sens habituel : l'accès aux études de santé pour un néo-bachelier "
                     "passe par la Licence Sciences pour la santé (ses parcours sont les fiches « LAS » de Parcoursup). "
                     "Selon l'université, un PASS ou une LAS validé dans une autre université ne permet pas d'entrer en "
                     "2e année à Strasbourg."),
            "urls": ["https://med.unistra.fr/formations/acces-aux-etudes-de-sante",
                     "https://acces-etudes-sante.unistra.fr/fr/formation/sinformer/acceder-aux-etudes-sante"]}


def construire() -> dict:
    sources = {k: {**v, "releve": RELEVE} for k, v in SOURCES.items()}
    for cle, (chemin, _) in BRUTS.items():
        s = {"code_education": "code_education", "code_education_l612": "code_education_l612",
             "code_sante": "code_sante", "arrete_2019": "arrete_2019",
             "arrete_ifmk": "arrete_ifmk", "dp_rentree_2026": "dp_rentree_2026", "dp_reforme_2026_04": "dp_reforme_2026_04",
             "sies_tableur": "sies", "sies_note": "sies"}[cle]
        sources[s].setdefault("bruts", {})[chemin.name] = hashlib.sha256(_brut(cle).read_bytes()).hexdigest()
    return {"_commande": "python -m src.collect.sante_chaine src/v2", "sources": sources, "reforme": reforme(),
            "regles": regles(), "metiers": metiers(), "national": national(), "strasbourg": strasbourg()}


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    sortie = Path(argv[0] if argv else "src/v2") / "sante_chaine.json"
    sortie.write_text(json.dumps(construire(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{sortie} : {hashlib.sha256(sortie.read_bytes()).hexdigest()[:12]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
