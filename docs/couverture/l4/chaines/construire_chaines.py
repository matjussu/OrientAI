"""Chaînes de procédure du lot L4 (ordre 2026-10-27-1555) : droit, travail social, écoles d'art, IEP. Données nationales,
écrites d'abord dans `docs/couverture/l4/chaines/` (consigne du lot L4 : rien dans `src/v2`), posées dans `src/v2` par le
train P2 (B220, ordre 2026-10-28-0840 ; lues par `src/v2/chaines_l4.py`), au format de `src/v2/sante_chaine.json`
(sources, règles citées).

Comme `src/collect/sante_chaine.py` : chaque brut est vérifié par son sha256 avant lecture (`BRUTS`) ; chaque citation est
extraite de son texte entre un début et une fin écrits ici, et la construction échoue si le passage n'y est pas. Rien
n'est recopié de mémoire. Bruts hors git, dans `data/raw/couverture_l4/` (relevés le 27/10/2026).

    python3 -I docs/couverture/l4/chaines/construire_chaines.py
"""
from __future__ import annotations

import hashlib
import html
import json
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
RAW = RACINE / "data/raw/couverture_l4"
ICI = Path(__file__).resolve().parent
SORTIE = RACINE / "src/v2"        # B220 (train P2) : à plat dans src/v2, sous src_v2_sha
RELEVE = "2026-10-27"

BRUTS = {
    "code_education": ("code-education-codes-droit-org-lastup-2026-10-16.xml", "f622679ead11"),
    "casf": ("code-action-sociale-codes-droit-org-lastup-2026-10-23.xml", "1386b4bdf75c"),
    "cnb_examen": ("cnb-examen-acces-crfpa-releve-2026-10-27.html", "5bb6263115ea"),
    "cnb_conditions": ("cnb-conditions-acces-profession-releve-2026-10-27.html", "020ca0a9f9a4"),
    "enm_etudiant": ("enm-je-suis-etudiant-releve-2026-10-27.html", "564001d6854e"),
    "justice_enm": ("justice-concours-enm-releve-2026-10-27.html", "3d315e04b3e4"),
}
SOURCES = {
    "code_education": {"organisme": "Légifrance (copie codes.droit.org, à jour au 16/10/2026)",
                       "libelle": "Code de l'éducation",
                       "url": "https://codes.droit.org/payloads/Code%20de%20l%27%C3%A9ducation.xml", "licence": "texte officiel"},
    "casf": {"organisme": "Légifrance (copie codes.droit.org, à jour au 23/10/2026)",
             "libelle": "Code de l'action sociale et des familles",
             "url": "https://codes.droit.org/payloads/Code%20de%20l%27action%20sociale%20et%20des%20familles.xml",
             "licence": "texte officiel"},
    "cnb_examen": {"organisme": "Conseil national des barreaux", "libelle": "L'examen d'accès au CRFPA",
                   "url": "https://www.cnb.avocat.fr/l-examen-d-acces-au-crfpa", "licence": "citation courte, lien"},
    "cnb_conditions": {"organisme": "Conseil national des barreaux", "libelle": "Toutes les conditions d'accès à la profession",
                       "url": "https://www.cnb.avocat.fr/fr/toutes-les-conditions-dacces-la-profession",
                       "licence": "citation courte, lien"},
    "enm_etudiant": {"organisme": "École nationale de la magistrature", "libelle": "Je suis étudiant (conditions d'accès)",
                     "url": "https://www.enm.justice.fr/je-suis-etudiant-", "licence": "citation courte, lien"},
    "justice_enm": {"organisme": "Ministère de la Justice",
                    "libelle": "Magistrat : les inscriptions au concours d'accès à l'ENM sont ouvertes",
                    "url": "https://www.justice.gouv.fr/actualites/actualite/magistrat-inscriptions-au-concours-dacces-lenm-sont-ouvertes",
                    "licence": "etalab-2.0 (site du ministère)"},
}


def _brut(cle: str) -> Path:
    nom, debut_sha = BRUTS[cle]
    p = RAW / nom
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    if not sha.startswith(debut_sha):
        raise ValueError(f"{p} : sha256 {sha[:12]} au lieu de {debut_sha}")
    return p


def _espaces(t: str) -> str:
    return re.sub(r"\s+", " ", t).strip()


def _article(cle: str, num: str) -> str:
    xml = _brut(cle).read_text(encoding="utf-8")
    m = [x for x in re.finditer(r'<article[^>]*?num="%s"[^>]*?etat="VIGUEUR"[^>]*>(.*?)</article>' % re.escape(num),
                                xml, flags=re.S)]
    if len(m) != 1:
        raise ValueError(f"article {num} : {len(m)} versions en vigueur")
    return _espaces(html.unescape(re.sub(r"<[^>]+>", " ", m[0].group(1))))


def _page(cle: str) -> str:
    t = _brut(cle).read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    return _espaces(html.unescape(re.sub(r"<[^>]+>", " ", t)))


def _passage(texte: str, debut: str, fin: str, ou: str) -> str:
    i = texte.find(debut)
    j = texte.find(fin, i)
    if i < 0 or j < 0:
        raise ValueError(f"{ou} : passage « {debut[:60]} ... {fin[-40:]} » introuvable dans le texte")
    return texte[i:j + len(fin)]


def regle(cle: str, phrase: str, source: str, ou: str, debut: str, fin: str) -> dict:
    texte = _article(source, ou) if source in ("code_education", "casf") else _page(source)
    return {"cle": cle, "phrase": phrase, "source": source, "article": ou if source in ("code_education", "casf") else None,
            "citation": _passage(texte, debut, fin, ou)}


def chaines() -> dict[str, dict]:
    ts = [
        # M10f (relecture de la prod, 17/11) : D612-32-2 7° renvoie à cinq articles du CASF, D451-57-1 est le DECESF.
        regle("grade_licence", "Les cinq diplômes d'État du travail social (assistant de service social, éducateur spécialisé, "
              "éducateur de jeunes enfants, éducateur technique spécialisé, conseiller en économie sociale familiale) "
              "confèrent le grade de licence",
              "code_education", "D612-32-2", "7° Des diplômes du travail social", "du code de l'action sociale et des familles"),
        regle("voies", "Ils se préparent en formation initiale, en apprentissage ou en formation continue, et par la VAE",
              "casf", "D451-28-1", "1° Par la voie de la formation initiale",
              "en tout ou partie, par la voie de la validation des acquis de l'expérience."),
        regle("duree_es", "Éducateur spécialisé : six semestres, 180 crédits européens", "casf", "D451-41",
              "La formation est organisée en six semestres.", "180 crédits européens au-delà du baccalauréat."),
        regle("titre_ass", "Assistant de service social : diplôme d'État exigé pour porter le titre ou occuper l'emploi", "casf",
              "L411-1", "Peuvent porter le titre professionnel", "diplôme d'Etat français d'assistant de service social."),
        regle("duree_variable", "La durée de la formation peut varier selon l'expérience et les diplômes détenus", "casf",
              "D451-28-7", "La durée de la formation et son contenu peuvent varier",
              "des diplômes détenus par les candidats."),
    ]
    art = [
        regle("dnmade_licence", "Le DN MADE confère le grade de licence (180 crédits)", "code_education", "D642-34",
              "Le diplôme national des métiers d'art et du design est un diplôme national",
              "180 crédits européens au-delà du baccalauréat."),
        regle("dnmade_admission", "L'admission en DN MADE est prononcée sur dossier, après avis de la commission d'examen des vœux",
              "code_education", "D642-46", "L'admission dans une formation conduisant au diplôme national des métiers d'art",
              "les éléments figurant dans le dossier de candidature."),
        regle("dna_dnsep", "Les écoles supérieures d'art (ministère de la Culture) : DNA en premier cycle, DNSEP en second cycle, "
              "options art, design, communication", "code_education", "D759-5",
              "L'enseignement supérieur d'arts plastiques", "option art, option “ design ” et option communication."),
        regle("dna_licence", "Le DNA confère le grade de licence", "code_education", "D612-32-2",
              "6° Du diplôme national d'art", "à l'issue de l'année universitaire 2017-2018 ;"),
        regle("dnsep_master", "Le DNSEP confère le grade de master", "code_education", "D612-34",
              "4° D'un diplôme national supérieur d'expression plastique", "à compter de l'année universitaire 2011-2012 ;"),
    ]
    iep = [
        regle("missions", "Les IEP forment les cadres supérieurs des secteurs public, parapublic et privé et délivrent des "
              "diplômes propres", "code_education", "D741-10", "1° De contribuer, tant en formation initiale",
              "ils délivrent des diplômes propres."),
        regle("recrutement", "Chaque IEP recrute après vérification des aptitudes et des connaissances, selon son règlement",
              "code_education", "D741-11", "Le recrutement des étudiants des instituts d'études politiques",
              "dans le règlement pédagogique de chaque institut."),
        regle("sciences_po_paris", "Sciences Po Paris fixe lui-même ses conditions d'admission", "code_education", "L621-3",
              "Le conseil de direction de l'Institut d'études politiques de Paris détermine",
              "les conditions et modalités d'admission aux formations propres à l'institut"),
    ]
    droit = [
        regle("crfpa_m1", "L'examen d'accès au CRFPA (école d'avocats) exige les 60 premiers crédits d'un master en droit (M1)",
              "cnb_examen", "page", "Il doit justifier de l’obtention des 60 premiers crédits d’un master en droit",
              "avant le 1er août de l’année de l’examen."),
        regle("avocat_m2", "La profession d'avocat est réservée aux titulaires d'un master 2 en droit depuis le 1er janvier 2025 "
              "et du CAPA", "cnb_conditions", "page", "La profession d’avocat est en principe réservée aux titulaires",
              "centre régional de formation professionnelle d’avocats (CRFPA)."),
        regle("crfpa_18_mois", "La formation au CRFPA dure 18 mois et se termine par le CAPA", "cnb_conditions", "page",
              "La formation initiale obligatoire se déroule sur une période de 18 mois", "sanctionnée par l'examen du CAPA"),
        regle("enm_bac4", "Le premier concours de l'ENM (magistrat) est ouvert aux titulaires d'un bac + 4", "enm_etudiant", "page",
              "Le 1 er concours est ouvert aux personnes titulaires d’un Bac +4",
              "au 1er janvier de l’année du concours."),
        regle("enm_31_mois", "Les lauréats deviennent auditeurs de justice : formation rémunérée de 31 mois", "justice_enm", "page",
              "Les lauréats aux concours deviennent auditeurs de justice.",
              "d’une durée de 31 mois à l’ École nationale de la magistrature"),
    ]
    out = {}
    for nom, regles in (("travail_social", ts), ("ecoles_art", art), ("iep", iep), ("droit", droit)):
        utilisees = sorted({r["source"] for r in regles})
        out[nom] = {"_commande": "python3 -I docs/couverture/l4/chaines/construire_chaines.py",
                    "sources": {k: {**SOURCES[k], "releve": RELEVE,
                                    "bruts": {BRUTS[k][0]: hashlib.sha256(_brut(k).read_bytes()).hexdigest()}}
                                for k in utilisees},
                    "regles": regles}
    # M10f (relecture de la prod) : la note de lecture sur le 16° et le 7° était du jargon de relecture, servi à l'élève ;
    # retirée. Les règles d'un seul diplôme ne sont servies qu'aux fiches de ce diplôme (`cibles`, intitulé normalisé).
    for r in out["travail_social"]["regles"]:
        if r["cle"] == "duree_es":
            r["cibles"] = ["educateur specialise"]
        if r["cle"] == "titre_ass":
            r["cibles"] = ["assistant de service social"]
    return out


def main() -> int:
    for nom, c in chaines().items():
        (SORTIE / f"{nom}_chaine.json").write_text(json.dumps(c, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(nom, len(c["regles"]), "règles,", len(c["sources"]), "sources")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
