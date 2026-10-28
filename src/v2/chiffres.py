"""Chiffres désignés (ordre 2026-10-28-0840, `docs/chiffres/CONCEPTION-chiffres-designes.md`, go de Jarvis du 28/10).

Le modèle n'écrit plus de chiffre de formation : il écrit un JETON à la place de la formation qu'il présente avec ses
chiffres, `[[psup:39214|Places|Taux d'accès]]`, et le code le remplace par le nom de la formation et ses valeurs, tirés
de la même fiche : « Licence - Informatique - Portail René Descartes, Aix-Marseille Université - Site de Marseille
Saint Charles [[psup:39214]] (60 places, taux d'accès 44 %) ». Le marqueur `[[psup:39214]]` laissé par le rendu est
celui du lot B : la désignation (cartes, panneau, `designees`) et le retrait des marqueurs restent ceux d'avant.

Pourquoi (mesures de `docs/chiffres/ETAT-DES-LIEUX.md`, 28/10) : les 4 erreurs de fait chiffrées des bancs depuis le
13/10 sont des chiffres justes attachés à la mauvaise formation, ou généralisés ; le vérificateur adosse un chiffre à
n'importe quelle valeur de la conversation, et dans le texte libre la paire chiffre-formation n'est lisible que pour
44 % des chiffres (1 vraie alerte sur 40 relues). Ici, le nom et le chiffre sortent du même identifiant.

Grammaire :
- `[[ID|Libellé|Libellé...]]` : ID rendu par un outil (psup, psup_app, mm) ; chaque libellé est celui que la sortie
  d'outil écrit devant la valeur (« Taux d'accès », « Candidats ayant postulé », « taux d'emploi salarié en France à 12
  mois »), comparé après normalisation (casse, accents, apostrophes, espaces) au champ `libelle` de la valeur, entier,
  sans sa parenthèse finale, ou sans son préfixe « Insertion, » ;
- `@AAAA` après un libellé : cette année-là (par défaut, la plus récente) ; `~` : la forme « 1 sur 3 », que le code ne
  donne que si l'écart est de 2,5 points au plus ;
- `[[plage:ID,ID,...|Libellé]]` : la fourchette sur ces formations, rendue avec sa portée (« sur ces 3 formations »).

Règles d'arrondi (décision de Matteo du 14/10 ; candidats au-dessus de 1 000 : décision de Jarvis du 28/10) : places et
frais exacts ; pourcentage à l'unité, ou fraction de dénominateur 2, 3, 4, 5 ou 10 si l'écart est de 2,5 points au
plus ; candidats exacts sous 1 000, « environ » à la centaine au-dessus ; salaire médian « environ » à la centaine ;
valeurs calculées par le code « environ » à la dizaine, hypothèse dans leur libellé ; l'année est écrite quand la
conversation porte plusieurs années de la même notion pour la même formation.

Contrôles (sur le brouillon, avant toute réécriture) :
- jeton invalide : identifiant non rendu dans la conversation, libellé inconnu pour lui, ou ambigu (deux valeurs
  différentes pour le même libellé et la même année) ;
- chiffre libre : un %, un montant, des places, un effectif ou une fraction hors jeton, sauf s'il vient de l'élève ou
  s'il est porté par une valeur qui n'est pas celle d'une formation (chiffres nationaux, procédures) ;
- lieu concurrent : la proposition d'un jeton nomme la commune ou le site d'une autre formation rendue, et pas les
  siens (« à Saint-Charles, [[psup:39213|Taux d'accès]] », cas V-INF-11.0 du banc v2p).
Un relevé déclenche la réécriture (une seule, comme aujourd'hui) ; ce qui reste après elle est retiré par phrase. Un
jeton qui reste mal formé ou tronqué après le rendu n'est jamais servi : sa phrase est retirée.

Valeurs calculées à la lecture d'une fiche (table fermée, Jarvis le 28/10 : « tout ajout se fait sur un besoin
mesuré ») : coût sur la durée du diplôme (droits annuels + CVEC, fois la durée ; durées du prompt validé par Matteo,
v8 ligne 31) ; part des admis avec mention (100 - sans mention) ; part mention bien ou mieux (B + TB + TBF).

Leviers de falsification (règle 9), ORIENTIA_SABOTAGE_V2 :
- `rendu_decale` : chaque valeur rendue est décalée de 1 ;
- `jeton_non_rendu_accepte` : un identifiant jamais rendu par un outil est rendu quand même ;
- `chiffre_libre_laisse` : aucun chiffre libre n'est relevé ;
- `lieu_concurrent_ignore` : aucun lieu concurrent n'est relevé ;
- `arrondi_hors_regle` : la fraction est donnée quel que soit l'écart ;
- `jeton_brut_garde` : un jeton mal formé ou tronqué reste dans le texte ;
- `derives_absents` : aucune valeur calculée n'est ajoutée à la lecture d'une fiche.
"""
from __future__ import annotations

import math
import os
import re
import unicodedata

from src.v2 import verificateur as vf
from src.v2.designation import _ID, nom_carte

PROMPTS_CHIFFRES = ("v9",)
SABOTAGES = ("rendu_decale", "jeton_non_rendu_accepte", "chiffre_libre_laisse", "lieu_concurrent_ignore",
             "arrondi_hors_regle", "jeton_brut_garde", "derives_absents")
ESPACES_FORMATION = ("psup", "psup_app", "mm")

JETON = re.compile(rf"\[\[({_ID})((?:\|[^\[\]|\n]+)+)\]\]")
MARQUEUR_SIMPLE = re.compile(rf"\[\[{_ID}\]\]")
PLAGE = re.compile(rf"\[\[plage:((?:{_ID})(?:\s*,\s*{_ID})*)\|([^\[\]|\n]+)\]\]")
# Reste d'un jeton après le rendu : ouvert et jamais fermé, fermé d'un seul crochet, coupé (« [[psup:39214|Pla »).
FRAGMENT = re.compile(rf"\[\[(?:plage:)?(?:{_ID})?[^\[\]\n]*\|[^\n]*?(?:\]\]?|$)", re.MULTILINE)

DENOMINATEURS = (2, 3, 4, 5, 10)
TOLERANCE_FRACTION = 2.5
DUREES = {"licence": 3, "but": 3, "bts": 2, "master": 2}     # prompt v8, ligne 31 (validé par Matteo le 22/10)
REECRITURE_LIBRES = ("Ces chiffres sont écrits à la main : {liste}. Un chiffre de formation ne s'écrit que par un jeton "
                     "[[identifiant|Libellé]], le code écrit la valeur.")
REECRITURE_INVALIDES = "Ces jetons ne correspondent à aucune valeur lue dans cette conversation : {liste}."
REECRITURE_LIEUX = ("Dans ces phrases, le jeton ne désigne pas la formation que la phrase nomme : {liste}. Mets le "
                    "jeton de la bonne formation, ou retire le nom.")


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_V2") or None
    return s if s in SABOTAGES else None


def norme(s: str) -> str:
    s = unicodedata.normalize("NFKD", (s or "").replace("’", "'")).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", s).strip(" :").lower()


def variantes(libelle: str) -> set[str]:
    """Les formes sous lesquelles la sortie d'outil écrit ce libellé devant sa valeur."""
    complet = norme(libelle)
    sans_par = norme(re.sub(r"\s*\([^()]*\)\s*$", "", libelle or ""))
    sans_insertion = re.sub(r"^insertion, ", "", sans_par)
    return {complet, sans_par, sans_insertion}


def _annee(cle: str) -> str:
    return cle.partition("@")[2]


def analyser(groupe: str) -> list[dict]:
    """`|Places|Taux d'accès@2024~` -> [{libelle, annee, fraction}]."""
    out = []
    for brut in [x.strip() for x in groupe.split("|") if x.strip()]:
        fraction = brut.endswith("~")
        brut = brut.rstrip("~").strip()
        m = re.search(r"@(\d{4})$", brut)
        out.append({"libelle": brut[:m.start()].strip() if m else brut, "annee": m.group(1) if m else None,
                    "fraction": fraction})
    return out


def resoudre(id_: str, demande: dict, valeurs: list[dict]) -> tuple[dict | None, str | None, bool]:
    """(valeur, motif d'invalidité, plusieurs années dans la conversation)."""
    cible = norme(demande["libelle"])
    cands = [v for v in valeurs if v.get("id") == id_ and cible in variantes(v.get("libelle") or "")]
    if not cands:
        return None, "libelle_inconnu", False
    annees = {_annee(v["cle"]) for v in cands}
    if demande["annee"]:
        cands = [v for v in cands if _annee(v["cle"]) == demande["annee"]]
        if not cands:
            return None, "annee_inconnue", len(annees) > 1
    elif len(annees) > 1:
        derniere = max(annees)
        cands = [v for v in cands if _annee(v["cle"]) == derniere]
    distincts = {(v["cle"], v["valeur"]) for v in cands}
    if len({x[1] for x in distincts}) > 1:
        return None, "ambigu", len(annees) > 1
    return cands[0], None, len(annees) > 1


# ── Écriture des valeurs ──────────────────────────────────────────────────────────────────────

def arrondi(v: float, pas: float = 1) -> float:
    """Au plus proche, la moitié vers le haut (l'arrondi de Python va au pair : 2 450 donnait 2 400, mesuré au rejeu du
    28/10)."""
    return math.floor(v / pas + 0.5) * pas


def nombre(v: float) -> str:
    """Entier à espaces de milliers, ou une décimale à la virgule."""
    if float(v).is_integer():
        return f"{int(v):,}".replace(",", " ")
    return f"{v:.1f}".replace(".", ",")


def _fraction(pct: float) -> tuple[int, int] | None:
    meilleur = None
    for d in DENOMINATEURS:
        n = int(arrondi(pct * d / 100))
        if not 0 < n < d:
            continue
        ecart = abs(100 * n / d - pct)
        if (ecart <= TOLERANCE_FRACTION or _sabotage() == "arrondi_hors_regle") and (
                meilleur is None or ecart < meilleur[0] - 1e-9):
            meilleur = (ecart, n, d)
    return (meilleur[1], meilleur[2]) if meilleur else None


def _notion(cle: str) -> str:
    return cle.partition("@")[0]


# Forme courte des notions les plus citées (mesure `docs/chiffres/mesures/notions_citees.txt` : les 13 premières portent
# 66 % des chiffres adossés). Les autres : « libellé : valeur ».
COURTES = {
    "taux_acces": "taux d'accès {v}",
    "places": "{v} places",
    "capacite_accueil": "capacité d'accueil {v} places",
    "candidats_ont_postule": "{v} candidats",
    "cout.droits_inscription_eur": "droits d'inscription {v} par an",
    "cout.cvec_eur": "CVEC {v}",
    "cout.scolarite_total_eur": "frais de scolarité du cycle {v}",
    "cout.scolarite_annuel_eur": "frais de scolarité {v} par an",
    "repartition_admis_bac_general": "{v} des admis en bac général",
    "repartition_admis_bac_techno": "{v} des admis en bac technologique",
    "repartition_admis_bac_pro": "{v} des admis en bac professionnel",
}
FRACTIONS = {
    "taux_acces": lambda n, d: f"{n} candidat{'s' if n > 1 else ''} sur {d} {'ont' if n > 1 else 'a'} reçu une "
                               f"proposition",
    "repartition_admis_bac_general": lambda n, d: f"{n} admis sur {d} en bac général",
    "repartition_admis_bac_techno": lambda n, d: f"{n} admis sur {d} en bac technologique",
    "repartition_admis_bac_pro": lambda n, d: f"{n} admis sur {d} en bac professionnel",
}


def ecrire(v: dict, demande: dict, plusieurs_annees: bool) -> str:
    """La valeur selon les règles d'arrondi, avec sa notion."""
    val = v["valeur"] + (1 if _sabotage() == "rendu_decale" else 0)
    notion, unite = _notion(v["cle"]), v["unite"]
    libelle = re.sub(r"\s*\([^()]*\)\s*$", "", v.get("libelle") or notion)
    if notion.startswith("derive.") and unite == "eur":
        corps = f"{libelle[:1].lower()}{libelle[1:]} : environ {nombre(arrondi(val, 10))} €"
    elif unite == "pct":
        f = _fraction(val) if demande.get("fraction") and notion in FRACTIONS else None
        if f:
            corps = FRACTIONS[notion](*f)
        else:
            txt = f"{nombre(arrondi(val))} %"
            corps = COURTES[notion].format(v=txt) if notion in COURTES else f"{libelle[:1].lower()}{libelle[1:]} : {txt}"
    elif unite == "eur":
        environ = "salaire" in notion
        txt = (f"environ {nombre(arrondi(val, 100))} €" if environ else f"{nombre(val)} €")
        corps = COURTES[notion].format(v=txt) if notion in COURTES else f"{libelle[:1].lower()}{libelle[1:]} : {txt}"
    else:
        txt = (f"environ {nombre(arrondi(val, 100))}" if unite == "effectif" and val >= 1000 else nombre(val))
        if notion in COURTES:
            corps = COURTES[notion].format(v=txt)
        else:
            corps = f"{libelle[:1].lower()}{libelle[1:]} : {txt}"
    annee = _annee(v["cle"])
    return f"{corps} en {annee}" if plusieurs_annees and annee else corps


def nom(id_: str, par_id: dict) -> str:
    f = par_id.get(id_)
    if not f:
        return id_
    lieu = f.get("etablissement") or ""
    if f.get("commune") and norme(f["commune"]) not in norme(lieu):
        lieu = f"{lieu}, {f['commune']}" if lieu else f["commune"]
    return f"{nom_carte(f)}, {lieu}" if lieu else nom_carte(f)


# ── Rendu ─────────────────────────────────────────────────────────────────────────────────────

def _record(v: dict, ligne: str) -> dict:
    return {"valeur": v["valeur"], "unite": v["unite"], "ligne": ligne, "ambigu": False, "jeton": True,
            "porteurs": [{"id": v["id"], "cle": v["cle"], "source_id": v.get("source_id"), "valeur": v["valeur"]}]}


def jetons(texte: str, valeurs: list[dict], ids_rendus) -> tuple[list[dict], list[dict]]:
    """(jetons valides, jetons invalides) du texte, chacun avec ses valeurs résolues ou son motif."""
    rendus = set(ids_rendus or [])
    valides, invalides = [], []
    for m in JETON.finditer(texte or ""):
        id_, demandes = m.group(1), analyser(m.group(2))
        if id_ not in rendus and _sabotage() != "jeton_non_rendu_accepte":
            invalides.append({"jeton": m.group(0), "motif": "non_rendu"})
            continue
        res = [(d, *resoudre(id_, d, valeurs)) for d in demandes]
        fautes = [f"{d['libelle']} ({motif})" for d, _, motif, _ in res if motif]
        if fautes:
            invalides.append({"jeton": m.group(0), "motif": "; ".join(fautes)})
        else:
            valides.append({"jeton": m.group(0), "id": id_, "valeurs": [(d, v, plus) for d, v, _, plus in res]})
    for m in PLAGE.finditer(texte or ""):
        ids = [x.strip() for x in m.group(1).split(",")]
        d = analyser(m.group(2))[0]
        res = [(i, *resoudre(i, d, valeurs)) for i in ids]
        fautes = [f"{i} ({motif})" for i, _, motif, _ in res if motif]
        if any(i not in rendus for i in ids) and _sabotage() != "jeton_non_rendu_accepte":
            fautes.append("identifiant non rendu")
        if fautes or len(ids) < 2:
            invalides.append({"jeton": m.group(0), "motif": "; ".join(fautes) or "une seule formation"})
        else:
            valides.append({"jeton": m.group(0), "plage": True, "ids": ids, "demande": d,
                            "valeurs": [v for _, v, _, _ in res]})
    return valides, invalides


_NOMBRE_ECRIT = re.compile(r"(?:environ )?\d(?:[\d  ]*\d)?(?:,\d)?")


def _ecrire_plage(j: dict) -> str:
    vals = sorted(j["valeurs"], key=lambda v: v["valeur"])
    bas, haut = dict(vals[0]), dict(vals[-1])
    d = dict(j["demande"], fraction=False)
    a, b = ecrire(bas, d, False), ecrire(haut, d, False)
    # « de 0 à 175 € » : la notion et l'unité ne s'écrivent qu'une fois, sur la borne haute.
    na, nb = _NOMBRE_ECRIT.search(a), _NOMBRE_ECRIT.search(b)
    if na and nb:
        texte = b[:nb.start()] + f"de {na.group(0).strip()} à {nb.group(0).strip()}" + b[nb.end():]
    else:
        texte = f"de {a} à {b}"
    return f"{texte} (sur ces {len(j['ids'])} formations)"


def rendre(texte: str, valeurs: list[dict], ids_rendus, par_id: dict) -> tuple[str, list[dict], list[dict]]:
    """Texte rendu, valeurs écrites (au format des chiffres adossés du vérificateur), jetons invalides laissés."""
    valides, invalides = jetons(texte, valeurs, ids_rendus)
    par_jeton = {j["jeton"]: j for j in valides}
    ecrites: list[dict] = []
    sortie = []
    for ligne in (texte or "").split("\n"):
        def un(m, ligne=ligne):
            j = par_jeton.get(m.group(0))
            if j is None:
                return m.group(0)
            if j.get("plage"):
                ecrites.extend(_record(v, ligne) for v in j["valeurs"])
                return _ecrire_plage(j)
            ecrites.extend(_record(v, ligne) for _, v, _ in j["valeurs"])
            corps = ", ".join(ecrire(v, d, plus) for d, v, plus in j["valeurs"])
            return f"{nom(j['id'], par_id)} [[{j['id']}]] ({corps})"
        sortie.append(PLAGE.sub(un, JETON.sub(un, ligne)))
    return "\n".join(sortie), ecrites, invalides


def retirer_phrases_marquees(texte: str, a_retirer) -> tuple[str, list[str]]:
    """Retire les phrases (ou lignes de tableau) désignées par `a_retirer`, un prédicat sur la phrase ; garde les puces
    et les lignes vides comme `verificateur.retirer_phrases`. Rend (texte, phrases retirées)."""
    retirees, lignes_out = [], []
    for ligne in (texte or "").split("\n"):
        if ligne.strip().startswith("|"):
            if a_retirer(ligne.strip()):
                retirees.append(ligne.strip())
            else:
                lignes_out.append(ligne)
            continue
        m = re.match(r"^(\s*(?:[-*•]|\d+[.)]|#+|>)\s+)?(.*)$", ligne)
        prefixe, corps = m.group(1) or "", m.group(2)
        phrases = vf._PHRASE.split(corps)
        if not any(a_retirer(ph.strip()) for ph in phrases if ph.strip()):
            lignes_out.append(ligne)
            continue
        gardees = []
        for ph in phrases:
            if ph.strip() and a_retirer(ph.strip()):
                retirees.append(ph.strip())
            elif ph.strip():
                gardees.append(ph.strip())
        if gardees:
            lignes_out.append(prefixe + " ".join(gardees))
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lignes_out)).strip(), retirees


def retirer_fragments(texte: str) -> tuple[str, list[str]]:
    """Garde du flux : aucune phrase ne part avec un reste de jeton (mal formé, invalide resté, tronqué)."""
    if _sabotage() == "jeton_brut_garde" or not FRAGMENT.search(texte or ""):
        return texte, []
    return retirer_phrases_marquees(texte, lambda ph: bool(FRAGMENT.search(ph)))


# ── Contrôles du brouillon ────────────────────────────────────────────────────────────────────

def masquer(texte: str) -> str:
    """Le texte vu par les autres contrôles : un jeton redevient le marqueur du lot B, sans ses libellés (aucun nombre
    d'un jeton n'est lu ailleurs que par le rendu)."""
    return PLAGE.sub(" ", JETON.sub(lambda m: f"[[{m.group(1)}]]", texte or ""))


def _de_formation(p: dict, valeurs_par_cle: dict) -> bool:
    v = valeurs_par_cle.get((p["id"], p["cle"]))
    portee = (v or {}).get("portee")
    return (p["id"] or "").split(":")[0] in ESPACES_FORMATION and portee in ("formation", None)


def libres(texte: str, valeurs: list[dict], eleve) -> list[dict]:
    """Chiffres écrits hors jeton qui ne viennent ni de l'élève ni d'une valeur hors formation."""
    if _sabotage() == "chiffre_libre_laisse":
        return []
    r = vf.verifier(masquer(texte), valeurs, eleve)
    par_cle = {(v.get("id"), v.get("cle")): v for v in valeurs}
    out = list(r["non_adosses"])
    out += [c for c in r["adosses"] if all(_de_formation(p, par_cle) for p in c["porteurs"])
            and not any(u == c["unite"] and abs(x - c["valeur"]) <= vf.TOLERANCE.get(u, 0.5) for x, u in eleve or [])]
    return out


def lieux(f: dict) -> set[str]:
    """Commune, site de l'établissement (« Site de Marseille Saint Charles » : aussi « saint charles »), et ce que sa
    parenthèse nomme (« Montperrin »), normalisés, tirets en espaces."""
    out = set()
    commune = norme(f.get("commune") or "")
    if commune:
        out.add(commune)
    etab = f.get("etablissement") or ""
    m = re.search(r"\bSite (?:de |d'|d’|du )?(.+)$", etab)
    if m:
        site = norme(re.sub(r"\([^()]*\)", " ", m.group(1)))
        out.add(site)
        if commune and site.startswith(commune + " "):
            out.add(site[len(commune) + 1:])
        out |= {norme(x) for x in re.findall(r"\(([^()]*)\)", m.group(1))}
    return {re.sub(r"\s+", " ", x.replace("-", " ")).strip() for x in out if len(x) >= 4}


AVANT_JETON = 80     # caractères lus devant un jeton : la place du nom que le modèle aurait écrit lui-même


def lieux_concurrents(texte: str, ids_rendus, par_id: dict) -> list[dict]:
    """Jetons précédés, dans leur phrase et depuis le jeton ou le marqueur précédent, du lieu d'une autre formation
    rendue et d'aucun des leurs (« à Saint-Charles, [[psup:39213|Taux d'accès]] »)."""
    if _sabotage() == "lieu_concurrent_ignore":
        return []
    autres = {i: lieux(par_id[i]) for i in (ids_rendus or []) if i in par_id}
    out = []
    for ligne in (texte or "").split("\n"):
        for prop in vf._PHRASE.split(ligne):
            debut = 0
            for m in re.finditer(rf"{JETON.pattern}|{MARQUEUR_SIMPLE.pattern}", prop):
                devant, debut = prop[max(debut, m.start() - AVANT_JETON):m.start()], m.end()
                jm = JETON.fullmatch(m.group(0))
                if not jm:
                    continue
                id_ = jm.group(1)
                siens = lieux(par_id[id_]) if id_ in par_id else set()
                libre = " " + re.sub(r"[^a-z0-9 ]", " ", norme(devant).replace("-", " ")) + " "
                libre = re.sub(r"\s+", " ", libre)
                if any(f" {x} " in libre for x in siens):
                    continue
                # Un lieu que le nom de l'établissement du jeton contient n'est pas concurrent (« Lyon 1 » pour une
                # fiche de Villeurbanne, « Paris-Saclay » : rejeu du 28/10, 70 fausses alertes sur 3 514 sans ce filtre).
                f = par_id.get(id_) or {}
                propre = " " + re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", norme(
                    f"{f.get('etablissement') or ''} {f.get('commune') or ''}").replace("-", " "))) + " "
                vus = sorted({x for i, ls in autres.items() if i != id_ for x in ls - siens
                              if f" {x} " in libre and f" {x} " not in propre})
                if vus:
                    out.append({"jeton": m.group(0), "phrase": prop.strip(), "lieux": vus})
    return out



def controler(texte: str, valeurs: list[dict], eleve, ids_rendus, par_id: dict) -> dict:
    valides, invalides = jetons(texte, valeurs, ids_rendus)
    return {"chiffres_libres": libres(texte, valeurs, eleve), "jetons_invalides": invalides,
            "lieux_concurrents": lieux_concurrents(texte, ids_rendus, par_id), "jetons": len(valides)}


def message(v: dict) -> str:
    morceaux = []
    if v.get("chiffres_libres"):
        morceaux.append(REECRITURE_LIBRES.format(liste=", ".join(dict.fromkeys(
            vf._fmt(c["valeur"], c["unite"]) for c in v["chiffres_libres"]))))
    if v.get("jetons_invalides"):
        morceaux.append(REECRITURE_INVALIDES.format(liste=" ; ".join(
            f"{x['jeton']} ({x['motif']})" for x in v["jetons_invalides"])))
    if v.get("lieux_concurrents"):
        morceaux.append(REECRITURE_LIEUX.format(liste=" | ".join(x["phrase"] for x in v["lieux_concurrents"])))
    return " ".join(morceaux)


def phrases_a_retirer(v: dict, valeurs: list[dict], eleve):
    """Prédicat des phrases à retirer après la réécriture : jeton invalide ou à lieu concurrent, chiffre libre."""
    fautifs = [x["jeton"] for x in v.get("jetons_invalides") or []] + \
              [x["jeton"] for x in v.get("lieux_concurrents") or []]
    libres_restants = bool(v.get("chiffres_libres"))

    def predicat(ph: str) -> bool:
        return any(j in ph for j in fautifs) or (libres_restants and bool(libres(ph, valeurs, eleve)))
    return predicat


# ── Valeurs calculées à la lecture d'une fiche ────────────────────────────────────────────────

def derives(valeurs: list[dict], par_id: dict) -> tuple[list[dict], list[str]]:
    """Valeurs calculées par le code (table fermée) et leurs lignes de texte, par fiche lue."""
    if _sabotage() == "derives_absents":
        return [], []
    nouvelles, lignes = [], []
    par_id_vals: dict[str, dict[str, dict]] = {}
    for v in valeurs:
        par_id_vals.setdefault(v.get("id"), {})[v["cle"]] = v
    for id_, vs in par_id_vals.items():
        f = par_id.get(id_) or {}
        ajout = []
        duree = DUREES.get(f.get("type"))
        d, c = vs.get("cout.droits_inscription_eur"), vs.get("cout.cvec_eur")
        if duree and d and c:
            ajout.append(("derive.cout_diplome", (d["valeur"] + c["valeur"]) * duree, "eur",
                          f"Coût du diplôme sur {duree} ans (droits d'inscription et CVEC annuels, fois {duree} ; "
                          f"calcul de Clairière, hors bourse)", d.get("source_id")))
        annees = {_annee(k) for k in vs if k.startswith("part_mention_")}
        for a in sorted(annees):
            sm = vs.get(f"part_mention_sans_mention@{a}")
            if sm:
                ajout.append((f"derive.part_avec_mention@{a}", 100 - sm["valeur"], "pct",
                              "Part des admis avec mention (100 moins la part sans mention ; calcul de Clairière)",
                              sm.get("source_id")))
            b, tb, tbf = (vs.get(f"part_mention_{x}@{a}") for x in ("b", "tb", "tbf"))
            if b and tb and tbf:
                ajout.append((f"derive.part_bien_ou_mieux@{a}", b["valeur"] + tb["valeur"] + tbf["valeur"], "pct",
                              "Part des admis avec mention bien ou mieux (bien, très bien, félicitations ; calcul de "
                              "Clairière)", b.get("source_id")))
        for cle, val, unite, libelle, src in ajout:
            if cle in vs:
                continue
            nv = {"valeur": round(val, 2), "unite": unite, "id": id_, "cle": cle, "source_id": src,
                  "portee": "formation", "libelle": libelle}
            nouvelles.append(nv)
            annee = _annee(cle)
            txt = f"{nombre(arrondi(val))} %" if unite == "pct" else f"{nombre(round(val, 2))} euros"
            lignes.append(f"- [{id_}] {libelle} : {txt}" + (f" (session {annee})" if annee else ""))
    return nouvelles, lignes
