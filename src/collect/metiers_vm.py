"""Vague métiers (VM), ordre 2026-11-16-2350 : textes de l'Onisep cités exactement sur chaque noeud métier.

Conception : `docs/metiers/vm/CONCEPTION-VM.md` ; choix C1 à C3 tranchés par Jarvis le 16/11 (délégation de Matteo 15558).

Trois indicateurs texte, famille `contexte`, source `onisep_ideo_fiches_metiers` (brut du 15/09/2026, sha verrouillé) :
- `salaire_debutant_onisep` : le paragraphe « Salaire du débutant » de la fiche, tel quel (espaces normalisés, retours à
  la ligne gardés). Aucun `valeur_num`, aucun chiffre calculé, et le qualificatif ne se sépare jamais du montant (« dans
  la fonction publique »). Mesure du 16/11 (`_orientai-ref/vague-metiers-2026-11-17/`) : 889 fiches sur 1 124 ont la
  section, toujours en un paragraphe ; 40 extractions relues sur 40 exactes (graine 20261117).
- `marche_travail_onisep` : la section « Intégrer le marché du travail », sous-titres et paragraphes, tels quels. Les
  chiffres datés qu'elle contient (postes ouverts à une session) restent dans la citation, jamais extraits en fait.
- `formations_min_non_reliees_onisep` : les formations que l'Onisep cite comme minimales pour le métier et qu'aucun
  lien `accessible_avec` validé ou rejeté ne relie à CE métier par un diplôme qui porte la formation
  (identifiant `onisep_for`). Ce n'est PAS « absente de la base » : une formation non reliée peut y être sans lien
  (mesure du 16/11 : 58 métiers dits à tort « hors du supérieur » par l'absence d'une formation du fichier des actions,
  dont des DEUST et des DES ; mesure du 17/11 : les 122 licences pro de la vague 2 portent leur FOR sans aucun lien
  vers un métier). Une formation dont le lien est validé (rendue par le bloc des formations minimales) ou rejeté n'y
  entre jamais : un lien rejeté par Matteo n'est pas réexposé par ce bloc (règle demandée par Jarvis le 16/11, contrôle
  T-METIER-REJET-CACHE). Un lien proposé n'a été ni lu ni refusé : sa formation reste citée comme non reliée (sinon les
  liens L3 nés `propose` la retireraient des deux blocs à la fois).

Textes exclus : `data/reference/metiers/salaires_relus.csv`. Un texte que le détecteur `suspect` désigne (deux montants
pour un même statut, ou plusieurs montants hors « Entre X et Y ») n'entre que s'il a une ligne relue `garde` ; `exclu`
retire le fait (4 textes du brut du 15/09, décision de Jarvis du 16/11 : dans le doute, pas de chiffre).

Les contrôles relisent le brut par un second lecteur (`html.parser`), indépendant de l'extraction par motifs : une
faute de l'extracteur que les deux partageraient ne serait vue par aucun des deux (« la doublure porte la garantie »).
"""
from __future__ import annotations

import csv
import html
import json
import re
import sqlite3
import xml.etree.ElementTree as ET
import zipfile
from html.parser import HTMLParser
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
RELUS = RACINE / "data/reference/metiers/salaires_relus.csv"
SOURCE_FICHES = "onisep_ideo_fiches_metiers"
IND_SALAIRE = "salaire_debutant_onisep"
IND_MARCHE = "marche_travail_onisep"
IND_NON_RELIEES = "formations_min_non_reliees_onisep"
INDICATEURS_VM = (IND_SALAIRE, IND_MARCHE, IND_NON_RELIEES)
TITRE_SALAIRE = "Salaire du débutant"
TITRE_MARCHE = "Intégrer le marché du travail"
VERDICTS = ("garde", "exclu")


# ── Extraction (lecteur 1 : motifs sur le HTML de la fiche) ───────────────────────────────────
BLANCS = r"[ \t\r\n ]+"


def _propre(s: str) -> str:
    """HTML d'un paragraphe -> texte. Règle (commune aux deux lecteurs) : les blancs de mise en page (espace,
    tabulation, retours du fichier, insécable U+00A0) valent un espace ; `<br>` vaut un retour à la ligne ; balises
    retirées, entités décodées. L'espace fine insécable U+202F (« 1 479 euros », MET.178) est gardée telle que la
    source l'écrit."""
    s = re.sub(r"<br\s*/?>", "\x00", s)
    s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    return "\n".join(y for y in (re.sub(BLANCS, " ", x).strip() for x in s.split("\x00")) if y)


def sections(vie: str | None) -> dict[str, str]:
    """Textes cités d'une fiche, depuis son champ `vie_professionnelle` brut."""
    out: dict[str, str] = {}
    vie = vie or ""
    m = re.search(r"<h3>\s*Salaire\s*</h3>(.*?)(?=<h3>|$)", vie, re.S)
    if m:
        s = re.search(rf"<h5>\s*{TITRE_SALAIRE}\s*</h5>(.*?)(?=<h5>|$)", m.group(1), re.S)
        paragraphes = [y for y in (_propre(x) for x in re.findall(r"<p>(.*?)</p>", s.group(1), re.S)) if y] if s else []
        if paragraphes:
            out[IND_SALAIRE] = "\n".join(paragraphes)
    m = re.search(rf"<h3>\s*{TITRE_MARCHE}\s*</h3>(.*?)(?=<h3>|$)", vie, re.S)
    if m:
        # Un paragraphe par ligne ; le sous-titre précède le premier paragraphe de son bloc.
        # Paragraphes avant le premier sous-titre (MET.88, fiche malformée) : gardés, sans préfixe.
        avant = m.group(1).split("<h5>", 1)[0]
        lignes = [y for y in (_propre(x) for x in re.findall(r"<p>(.*?)</p>", avant, re.S)) if y]
        for t, corps in re.findall(r"<h5>(.*?)</h5>(.*?)(?=<h5>|$)", m.group(1), re.S):
            paragraphes = [y for y in (_propre(x) for x in re.findall(r"<p>(.*?)</p>", corps, re.S)) if y]
            lignes += [f"{_propre(t)} : {x}" if i == 0 else x for i, x in enumerate(paragraphes)]
        if lignes:
            out[IND_MARCHE] = "\n".join(lignes)
    return out


def lire_sections(chemin_zip: Path) -> dict[str, dict[str, str]]:
    """MET.n -> textes cités, lus dans le brut verrouillé (le sha est contrôlé par `chemin_verifie`)."""
    with zipfile.ZipFile(chemin_zip) as z:
        (nom,) = [n for n in z.namelist() if n.endswith(".xml")]
        with z.open(nom) as fh:
            racine = ET.parse(fh).getroot()
    return {m.findtext("identifiant"): sections(m.findtext("vie_professionnelle")) for m in racine.findall("metier")}


# ── Détecteur des textes à relire ─────────────────────────────────────────────────────────────
_MONTANT = re.compile(r"\d[\d   .]*\d|\d")
_ENTRE = re.compile(r"^\s*Entre\s+\d[\d   .]*\s+et\s+\d[\d   .]*\s*euros\b[^\d]*$")


def suspect(texte: str) -> list[str]:
    """Motifs qui demandent une relecture humaine avant qu'un salaire entre en base (demande de Jarvis du 16/11 :
    attraper les suivants au brut du 06/11). Mesure du 16/11 sur 889 textes : 14 désignés, dont les 4 incohérents."""
    motifs = []
    lignes = texte.split("\n")
    gabarits = [_MONTANT.sub("#", li) for li in lignes]
    if len(set(gabarits)) < len(gabarits):
        motifs.append("deux montants pour un même statut")
    for li in lignes:
        if len(re.findall(r"\d[\d   .]*\s*euros", li)) >= 2 and not _ENTRE.match(li):
            motifs.append("plusieurs montants hors « Entre X et Y »")
            break
    return motifs


def lire_relus(chemin: Path = RELUS) -> dict[str, dict]:
    with chemin.open(encoding="utf-8", newline="") as fh:
        lignes = list(csv.DictReader(fh, delimiter=";"))
    out: dict[str, dict] = {}
    for x in lignes:
        if None in x or None in x.values():           # un « ; » dans un champ décale les colonnes sans erreur
            raise ValueError(f"salaires_relus.csv : ligne de largeur différente de l'en-tête {x}")
        if x["metier"] in out:
            raise ValueError(f"salaires_relus.csv : métier en double {x['metier']}")
        if x["verdict"] not in VERDICTS or not x["motif"] or not x["relu_par"] or not x["relu_le"]:
            raise ValueError(f"salaires_relus.csv : ligne incomplète {x}")
        out[x["metier"]] = x
    return out


def salaire_retenu(met: str, texte: str | None, relus: dict[str, dict]) -> str | None:
    """Le texte de salaire qui entre en base, ou None (pas de section, exclu, ou suspect non relu : la construction
    pose alors le fait, et T-METIER-SALAIRE-RELU rougit ; on ne masque jamais un suspect en silence)."""
    if not texte:
        return None
    if met in relus and relus[met]["verdict"] == "exclu":
        return None
    return texte


# ── Lecteur 2 (contrôles) : html.parser, indépendant des motifs ────────────────────────────────
class _Lecteur(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.blocs: list[tuple[str, str, str]] = []      # (h3 courant, h5 courant, texte du paragraphe)
        self.h3 = self.h5 = ""
        self.balise: str | None = None
        self.tampon: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag in ("h3", "h5", "p"):
            self.balise, self.tampon = tag, []
        elif tag == "br" and self.balise == "p":
            self.tampon.append("\x00")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag != self.balise:
            return
        texte = "".join(self.tampon)
        if tag == "h3":
            self.h3, self.h5 = _lignes(texte), ""
        elif tag == "h5":
            self.h5 = _lignes(texte)
        else:
            self.blocs.append((self.h3, self.h5, texte))
        self.balise = None

    def handle_data(self, data):
        if self.balise:
            self.tampon.append(data)


def _lignes(texte: str) -> str:
    """Le tampon porte U+0000 pour chaque `<br>`. Écrit sans réutiliser `_propre` ni `BLANCS` : seule la règle est
    commune, pas le code."""
    out = []
    for morceau in texte.split("\x00"):
        mots, courant = [], []
        for c in morceau:
            if c in " \t\r\n ":
                if courant:
                    mots.append("".join(courant))
                    courant = []
            else:
                courant.append(c)
        if courant:
            mots.append("".join(courant))
        if mots:
            out.append(" ".join(mots))
    return "\n".join(out)


def attendus(vie: str | None) -> dict[str, str]:
    """Ce que la fiche dit, relu par le second lecteur."""
    lu = _Lecteur()
    lu.feed(vie or "")
    out: dict[str, str] = {}
    sal = [_lignes(t) for h3, h5, t in lu.blocs if h3 == "Salaire" and h5 == TITRE_SALAIRE]
    if sal and sal[0]:
        out[IND_SALAIRE] = "\n".join(sal)
    mar, precedent = [], None
    for h3, h5, t in lu.blocs:
        if h3 == TITRE_MARCHE and _lignes(t):
            mar.append(_lignes(t) if h5 == precedent or not h5 else f"{h5} : {_lignes(t)}")
            precedent = h5
    if mar:
        out[IND_MARCHE] = "\n".join(mar)
    return out


def brut_par_metier(chemin_zip: Path) -> dict[str, ET.Element]:
    with zipfile.ZipFile(chemin_zip) as z:
        (nom,) = [n for n in z.namelist() if n.endswith(".xml")]
        with z.open(nom) as fh:
            return {m.findtext("identifiant"): m for m in ET.parse(fh).getroot().findall("metier")}


def controler(con: sqlite3.Connection, chemin_zip: Path, relus: dict[str, dict] | None = None) -> dict[str, list]:
    """Contrôles bloquants de la vague métiers (conception, section 3)."""
    relus = lire_relus() if relus is None else relus
    brut = brut_par_metier(chemin_zip)
    q = lambda sql, *a: [tuple(r) for r in con.execute(sql, a).fetchall()]  # noqa: E731
    metiers = [n[4:] for (n,) in q("SELECT noeud_id FROM noeud WHERE type_noeud = 'metier' ORDER BY noeud_id")]
    faits: dict[tuple[str, str], tuple] = {}
    for portee, ind, num, txt, stat, src in q(
            f"SELECT portee, indicateur, valeur_num, valeur_texte, statistique, source_id FROM fait "
            f"WHERE indicateur IN ({', '.join('?' * len(INDICATEURS_VM))})", *INDICATEURS_VM):
        faits[(portee[4:] if portee.startswith("met:") else portee, ind)] = (num, txt, stat, src)
    exact, compte, relu, exclu, calcul, completude = [], [], [], [], [], []
    attendus_sal = 0
    for met in metiers:
        if met not in brut:
            exact.append((met, "fiche absente du brut"))
            continue
        att = attendus(brut[met].findtext("vie_professionnelle"))
        for ind in (IND_SALAIRE, IND_MARCHE):
            f = faits.get((met, ind))
            veut = att.get(ind)
            if ind == IND_SALAIRE and veut and relus.get(met, {}).get("verdict") == "exclu":
                if f:
                    exclu.append((met, "salaire posé sur une fiche exclue"))
                continue
            if ind == IND_SALAIRE and veut:
                attendus_sal += 1
            if f and f[1] != veut:
                exact.append((met, ind, (f[1] or "")[:60], (veut or "")[:60]))
            elif veut and not f:
                completude.append((met, ind, "texte de la fiche absent de la base"))
            if f and (f[0] is not None or f[2] != "texte" or f[3] != SOURCE_FICHES):
                calcul.append((met, ind, f[0], f[2], f[3]))
        f = faits.get((met, IND_SALAIRE))
        if f and suspect(f[1]) and relus.get(met, {}).get("verdict") != "garde":
            relu.append((met, "; ".join(suspect(f[1])), "aucune ligne relue « garde » dans salaires_relus.csv"))
    n_sal = sum(1 for (m, i) in faits if i == IND_SALAIRE)
    if attendus_sal == 0 or n_sal != attendus_sal:
        compte.append((f"{n_sal} faits de salaire pour {attendus_sal} textes attendus (une preuve sur zéro échoue)",))
    for met in relus:
        if met not in brut:
            relu.append((met, "ligne relue sur une fiche absente du brut"))
    return {k: v[:5] for k, v in {
        "T-METIER-SALAIRE-EXACT": exact, "T-METIER-SALAIRE-COMPTE": compte + completude,
        "T-METIER-SALAIRE-RELU": relu, "T-METIER-SALAIRE-EXCLU": exclu, "T-METIER-SANS-CALCUL": calcul,
        **controler_non_reliees(con, brut)}.items() if v}


def controler_non_reliees(con: sqlite3.Connection, brut: dict[str, ET.Element]) -> dict[str, list]:
    """T-METIER-CITEES : la liste est exactement, dans l'ordre de la fiche, les formations minimales qu'aucun lien
    `accessible_avec` validé ou rejeté ne relie à ce métier. T-METIER-REJET-CACHE : aucune formation de la liste ne mène,
    par un diplôme qui la porte, à un lien validé ou rejeté vers ce métier (un lien rejeté par Matteo n'est pas
    réexposé). Les deux se lisent sur la base écrite, après toutes les étapes de la construction."""
    q = lambda sql, *a: [tuple(r) for r in con.execute(sql, a).fetchall()]  # noqa: E731
    dn_for: dict[str, set[str]] = {}
    for noeud, fo in q("SELECT i.noeud_id, i.valeur FROM identifiant i JOIN noeud n USING (noeud_id) "
                       "WHERE i.systeme = 'onisep_for' AND n.type_noeud = 'diplome_national'"):
        dn_for.setdefault(fo, set()).add(noeud)
    liens = {(de, vers) for de, vers in q("SELECT de, vers FROM lien WHERE nature = 'accessible_avec' AND statut IN "
                                          "('valide', 'rejete')")}
    poses = {p: txt for p, txt in q("SELECT portee, valeur_texte FROM fait WHERE indicateur = ?", IND_NON_RELIEES)}
    citees, cache = [], []
    for (noeud,) in q("SELECT noeud_id FROM noeud WHERE type_noeud = 'metier' ORDER BY noeud_id"):
        m = brut.get(noeud[4:])
        if m is None:
            continue
        fiche = [(f.findtext("id"), " ".join((f.findtext("libelle") or "").split()))
                 for f in m.findall("formations_min_requise/formation_min_requise")]
        reliees = {fo for fo, _ in fiche if any((dn, noeud) in liens for dn in dn_for.get(fo, ()))}
        veut = [{"for": fo, "libelle": lib} for fo, lib in fiche if fo not in reliees]
        lu = json.loads(poses[noeud]) if noeud in poses else []
        if lu != veut:
            citees.append((noeud, json.dumps(lu, ensure_ascii=False)[:80], json.dumps(veut, ensure_ascii=False)[:80]))
        for x in lu:
            for dn in dn_for.get(x.get("for"), ()):
                if (dn, noeud) in liens:
                    cache.append((noeud, x.get("for"), dn))
    return {"T-METIER-CITEES": citees, "T-METIER-REJET-CACHE": cache}


def fait_non_reliees(fiche: dict, reliees: set[str]) -> str | None:
    """Valeur du fait `formations_min_non_reliees_onisep` (JSON, ordre de la fiche), ou None si toutes sont reliées.
    `reliees` : les FOR qu'un lien accessible_avec validé ou rejeté relie à ce métier."""
    veut = [{"for": f["id"], "libelle": " ".join((f.get("libelle") or "").split())}
            for f in fiche.get("formations_min_requise") or [] if f["id"] not in reliees]
    return json.dumps(veut, ensure_ascii=False) if veut else None
