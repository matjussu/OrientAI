"""Caviardage, piste 1 : question fermée sur des candidats (ordre 2026-11-12-1319, demande de Jarvis du 12/11).

Le diagnostic du 12/11 (`results/relecture/2026-11-12_caviardage_modele_diagnostic/`) a montré qu'un modèle à qui l'on
demande une LISTE libre ne fait pas la tâche. Ici le code propose des passages exacts, repérés après les règles, et le
modèle répond oui ou non pour chacun, avec une étiquette. Le modèle ne peut retirer que ce que le code lui propose : jamais
une phrase entière, jamais un passage inventé.

Candidats (sur le texte déjà passé aux règles) :
- un mot du lexique des prénoms (INSEE), ambigus et prénoms-communes compris, et le mot qui le suit ;
- une suite de mots à majuscule qui ne commence pas une phrase ;
- les mots qui suivent une marque de « là où je suis » ou « là où je travaille » (« je suis au », « mon lycée », « je
  travaille chez », « en alternance chez »), et une marque de naissance.

Levier (règle 9), `ORIENTIA_SABOTAGE_RELECTURE` : `candidats_ignores` (les oui du modèle ne sont pas appliqués).
"""
from __future__ import annotations

import json
import os
import re

from pathlib import Path

from src.relecture.caviardage import (ARRETS, CLASSES, COMMUNES_TOUTES, EPONYMES, EXCLUS, PRENOMS, Caviardage, Passage,
                                      _remplacer, _sans_recouvrement, _suivre, caviarder, plier)

MAX_TOKENS = 400
TIMEOUT_MS = 10000
MAX_CANDIDATS = 40
ETIQUETTES_CANDIDATS = ("prenom", "nom", "etablissement", "employeur", "date_naissance", "adresse", "lien")

MARQUES = re.compile(
    r"\b(?:je suis (?:au|a la|a l'|a|en \S+ (?:au|a la|a l'|a))|jsuis (?:au|a)|chui (?:au|a)|mon (?:lycee|lyc|bahut|college|"
    r"ecole|etablissement|iut|cfa|universite|univ|fac|campus)|ma (?:fac|prepa|classe de)|dans mon (?:lycee|college|ecole)|"
    r"je (?:travaille|bosse|taffe) (?:chez|a|pour|dans)|en (?:alternance|apprentissage|stage|contrat pro\w*) (?:chez|a|au|o|"
    r"dans|avec)|(?:mon|ma|son|sa) (?:patron|patronne|employeur|maitre d'apprentissage|tuteur|tutrice|entreprise|alternance|"
    r"apprentissage|stage)|nee? (?:le|en)|date de naissance)\b\s*[:,]?\s*")
MOT = re.compile(r"[^\W\d_][\w'’-]*", re.UNICODE)

# Ce qui n'est jamais un identifiant, retiré des candidats SAUF s'il suit une marque de contexte (« je suis au »...).
# Mesure qui l'a imposé (mise au point sur le banc n°2, 12/11) : sans ce filtre, le modèle dit oui à presque tout, et
# 15/198 formations, 10/36 villes, 4/5 personnes publiques sont perdues.
_ICI = Path(__file__).parent
LIEUX = COMMUNES_TOUTES | frozenset(json.loads((_ICI / "communes.json").read_text(encoding="utf-8"))["lieux"])
SIGLES = frozenset(k for f in ("sigles.json", "sigles_base.json")
                   for k in (lambda d: d.get("sigles", d))(json.loads((_ICI.parent / "v2" / f).read_text(encoding="utf-8")))
                   if not k.startswith("_"))
EPONYMES_SET = frozenset(EPONYMES)
# Liste de rédaction, non exhaustive : mots de formation et plateformes publiques (pas des identifiants).
FORMATION = re.compile(r"^(?:bts|but|dut|cpge|prepa|licence|master|bachelor|mba|cap|bac|bp|bm|pass|las|ifsi|ifmk|iut|insa|ens|"
                       r"parcoursup|monmaster|sciences po|staps|mpsi|pcsi|ptsi|mp2i|bcpst|ecg|hypokhagne|khagne|crous|caf|onisep|"
                       r"france travail|linkedin|youtube|instagram|tiktok|snapchat|discord|whatsapp|google|terminale|premiere|"
                       r"seconde|tle|universite|ecole|lycee|college|institut|campus|cfa|apec|pole emploi|erasmus|europe|france)\b")

CONSIGNE = """Tu aides à retirer les identifiants d'un échange entre un élève et Claire, l'assistante d'orientation de
Clairière, avant qu'il soit gardé pour améliorer Claire. Des identifiants sont déjà remplacés par des étiquettes entre
crochets. Le code te propose des CANDIDATS numérotés, chacun avec son contexte. Pour CHAQUE candidat, tu dis s'il faut le
retirer, et si oui avec quelle étiquette :
- prenom : le prénom de l'élève ou d'un proche (parent, frère, sœur, ami, prof nommé) ;
- nom : son nom de famille ;
- etablissement : l'établissement OÙ L'ÉLÈVE EST ACTUELLEMENT (son lycée, collège, fac, école, CFA) ;
- employeur : l'entreprise où l'élève est ou sera apprenti, alternant ou stagiaire ;
- date_naissance ; adresse ; lien (pseudo de réseau social).
NE retire PAS : une formation ou une école que l'élève VISE ou compare (même au nom d'une personne), une ville, une
région, un pays, une classe, une spécialité, un sigle, une personne publique, un mot courant, Claire ou Clairière.

Rends UNIQUEMENT ce JSON, un objet par candidat, dans l'ordre :
{"decisions": [{"id": 1, "retirer": true, "etiquette": "prenom"}, {"id": 2, "retirer": false}]}
"""


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_RELECTURE") or None
    return s if s == "candidats_ignores" else None


def _jamais(plie_candidat: str) -> bool:
    c = plie_candidat.strip(" '’,.").replace("-", " ")
    return (c in LIEUX or c in SIGLES or c in EPONYMES_SET or any(c in e for e in EPONYMES_SET if " " in c)
            or bool(FORMATION.match(c)) or bool(re.match(CLASSES + r"\b", c)))


def candidats(texte: str) -> list[tuple[int, int]]:
    """Passages candidats (début, fin) dans un texte déjà caviardé par les règles, sans étiquette déjà posée."""
    if not texte:
        return []
    plie = plier(texte)
    vus: list[tuple[int, int]] = []

    def ajouter(a: int, b: int, contexte: bool = False) -> None:
        if b > a and "[" not in texte[a:b] and "]" not in texte[a:b] and plie[a:b].strip("'’") not in EXCLUS \
                and (contexte or not _jamais(plie[a:b])):
            vus.append((a, b))

    mots = list(MOT.finditer(texte))
    for i, m in enumerate(mots):
        f = plier(m.group()).rstrip("'’")
        if f in PRENOMS:
            ajouter(m.start(), m.end())
            if i + 1 < len(mots) and plier(mots[i + 1].group()) not in ARRETS and not texte[m.end():mots[i + 1].start()].strip(" "):
                ajouter(mots[i + 1].start(), mots[i + 1].end())
    # Suites de mots à majuscule hors début de phrase.
    for m in re.finditer(r"\b[A-ZÀ-Ý][\w'’-]*(?:\s+(?:de|du|des|d'|la|le|et|&)?\s*[A-ZÀ-Ý][\w'’-]*){0,3}", texte):
        debut_phrase = m.start() == 0 or re.search(r"[.!?\n]\s*$", texte[:m.start()])
        # En tête de phrase, seulement un mot tout en majuscules (« LEROY ») : sinon chaque phrase donnerait un candidat.
        if not debut_phrase or (len(m.group()) >= 3 and m.group().split()[0].isupper()):
            ajouter(m.start(), m.end())
    for m in MARQUES.finditer(plie):
        suite = list(MOT.finditer(texte, m.end()))[:5]
        fin = m.end()
        for w in suite:
            if texte[fin:w.start()].strip(" ") or plier(w.group()) in ("et", "mais", "car", "je", "j'", "pour", "en", "a"):
                break
            fin = w.end()
        ajouter(m.end(), fin, contexte=True)
    uniques = sorted(set(vus))
    return uniques[:MAX_CANDIDATS]


def lire(brut: str, n: int) -> dict[int, str]:
    """{numéro du candidat: étiquette} pour les oui valides ; tout le reste ignoré."""
    try:
        lu = json.loads(brut) if brut else {}
    except ValueError:
        return {}
    sortie = {}
    for d in (lu.get("decisions") if isinstance(lu, dict) else None) or []:
        if isinstance(d, dict) and d.get("retirer") is True and isinstance(d.get("id"), int) and 1 <= d["id"] <= n \
                and d.get("etiquette") in ETIQUETTES_CANDIDATS:
            sortie[d["id"]] = d["etiquette"]
    return sortie


def caviarder_par_candidats(client, modele: str, question: str, reponse: str | None = None,
                            journal: list | None = None) -> tuple[Caviardage, bool]:
    """Règles, puis question fermée. Rend (caviardage, modele_ok) ; sans candidat, aucun appel."""
    regles = caviarder(question, reponse)
    textes = [("ÉLÈVE", regles.question)] + ([("CLAIRE", regles.reponse)] if regles.reponse else [])
    liste = [(nom, t, a, b) for nom, t in textes for a, b in candidats(t)]
    if not liste:
        return regles, True
    lignes = []
    for i, (nom, t, a, b) in enumerate(liste, 1):
        contexte = t[max(0, a - 50):a] + "«" + t[a:b] + "»" + t[b:b + 50]
        lignes.append(f'{i}. « {t[a:b]} » ({nom}) : …{contexte.replace(chr(10), " ")}…')
    corps = "\n".join(f"{nom} :\n{t}" for nom, t in textes) + "\n\nCANDIDATS :\n" + "\n".join(lignes)
    try:
        r = client.chat.complete(model=modele, max_tokens=MAX_TOKENS, temperature=0.0, timeout_ms=TIMEOUT_MS,
                                 response_format={"type": "json_object"},
                                 messages=[{"role": "system", "content": CONSIGNE}, {"role": "user", "content": corps}])
        brut = r.choices[0].message.content or ""
    except Exception:  # noqa: BLE001
        return regles, False
    oui = lire(brut, len(liste))
    if journal is not None:
        journal.append({"candidats": [t[a:b] for _, t, a, b in liste], "brut": brut, "oui": oui})
    if _sabotage() == "candidats_ignores" or not oui:
        return regles, True
    trouves = [(liste[i - 1][1][liste[i - 1][2]:liste[i - 1][3]], e) for i, e in oui.items()]
    passages = {"ÉLÈVE": [], "CLAIRE": []}
    for i, e in oui.items():
        nom, _, a, b = liste[i - 1]
        passages[nom].append(Passage(a, b, e))
    # Les passages acceptés, plus leurs reprises ailleurs dans l'échange (la réponse suit la question).
    pq = _sans_recouvrement(_suivre(regles.question, trouves, []) + passages["ÉLÈVE"])
    pr = _sans_recouvrement(_suivre(regles.reponse, trouves, []) + passages["CLAIRE"]) if regles.reponse else []
    retraits = dict(regles.retraits)
    for p in pq + pr:
        retraits[p.etiquette] += 1
    return (Caviardage(_remplacer(regles.question, pq), _remplacer(regles.reponse, pr) if regles.reponse else regles.reponse,
                       retraits, regles.passages_question, regles.passages_reponse, regles.connus + trouves), True)
