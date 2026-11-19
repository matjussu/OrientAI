"""Lot PASS/LAS (ordre 2026-10-10-0815 ; décisions de Matteo 12041 ; D5 précisé par Jarvis) : la chaîne d'un PASS ou
d'une LAS, produite par UNE seule fonction (`chaine`) et rendue par `suites`, par le refus de `metiers` sur un PASS ou
une LAS, et (maillons courts) par `lire_fiche`.

Chaîne : 0. pour qui (le système PASS/LAS vaut pour les inscrits jusqu'en 2026-2027 ; une entrée à la rentrée 2027 relève
de la réforme annoncée, sans texte au JO au 10/10/2026) -> 1. la voie (R631-1) -> 2. ce que cette fiche ouvre (bloc
« Accès santé » de sa fiche Parcoursup, base) -> 3. règles (R631-1-1, arrêté du 4/11/2019) -> 4. places en 2e année
(université, base) -> 5. observé national (SIES, portée dans la donnée) -> 6. si pas admis (R631-1, SIES) -> 7. après
l'admission : filière, diplôme d'État, profession (code de la santé publique). Un PASS ou une LAS ne mène jamais
directement à un métier ici, et aucune filière n'est dite « destination » : la fiche « permet de candidater en ».

Données nationales : `src/v2/sante_chaine.json`, construit par `python -m src.collect.sante_chaine src/v2` depuis les
bruts de `data/raw/pass_las/` ; posé à plat dans `src/v2`, sous `src_v2_sha`. Données par fiche : la base.
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

from src.v2.metiers import ident

DOSSIER = Path(__file__).parent
DONNEES = json.loads((DOSSIER / "sante_chaine.json").read_text(encoding="utf-8"))

LEVIERS = ("sante_metiers", "sante_filiere_en_trop", "sante_sans_pour_qui", "sante_sans_regles",
           "sante_deux_ans_redoublement", "sante_national_altere", "sante_acces_ignore", "sante_valeurs_partielles",
           "sante_kine_sans_exception", "sante_kine_sans_condition", "sante_regles_connaissance_absentes",
           "sante_kine_jointe_partout", "sante_places_voie_seule",
           "non_selective_sans_definition",
           # M10e (relecture de la prod) : le point 6 de la PASS servi à la LAS.
           "sante_point6_pass_seul",
           # M17d, M17f, M17g (relecture de la prod) : les phrases d'avant (kiné, « non indiqué », note sans réforme).
           "sante_phrases_avant",
           # R6 (contre-relecture de la PR A, 18/11) : l'arrondi flottant de _pct.
           "sante_arrondi_flottant",
           # Relecture d'affichage V3b (18/11, point 4) : le lien Parcoursup présenté comme le document des places.
           "lien_places_sans_reserve")


def sabotage() -> str | None:
    from src.v2.outils import sabotage as s     # registre des leviers des outils (outils.SABOTAGES)
    return s()


PHRASE_VOIE = ("Un PASS ou une LAS ne délivre pas de diplôme de santé et ne mène directement à aucun métier : il "
               "permet de candidater en 2e année des études de santé (médecine, maïeutique, odontologie, pharmacie, "
               "kinésithérapie), avec un nombre de places limité.")
LIBELLE_A_REPRENDRE = ("Libellé à reprendre : « [formation] permet de candidater en [filière] ». Jamais « mène à », "
                       "« débouche sur » ou « permet d'intégrer » une filière ou un métier ; un taux national n'est pas "
                       "une chance personnelle ; aucune université ne publie de taux de réussite dans ma base.")
NOMS_FILIERES = {"medecine": "médecine", "maieutique": "maïeutique", "odontologie": "odontologie",
                 "pharmacie": "pharmacie", "kinesitherapie": "kinésithérapie"}
LYCEENS = {"seconde", "premiere", "terminale"}


def _norme(texte: str | None) -> str:
    """M6a (relecture de la prod) : « œ » et « æ » deviennent « oe » et « ae », comme dans `outils.normaliser` et
    `communes.cle_nom` ; NFKD seul les effaçait (« Schœlcher » -> « schlcher » : 31 PASS et LAS de Schœlcher et de
    Vandœuvre introuvables par une demande santé, mesure du 17/11). Levier `sante_ligatures_perdues`."""
    t = (texte or "").lower()
    if sabotage() != "sante_ligatures_perdues":
        t = t.replace("œ", "oe").replace("æ", "ae")
    s = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", s)).strip()


_PASS = re.compile(r"(?:^| )pass(?: |$)|parcours d acces specifique sante")
_LAS = re.compile(r"(?:^| )l ?as(?: |$)|licence (?:avec option )?(?:d )?acces (?:aux etudes de )?sante")
# La PACES (supprimée par la loi du 24/07/2019, remplacée par le PASS ET la LAS : dossier de presse du 17/04/2026, p. 7),
# « première année de médecine » et « accès santé » seul désignent les deux voies.
_DEUX = re.compile(r"(?:^| )paces(?: |$)|premiere annee (?:commune )?(?:de |des )?(?:etudes de )?(?:medecine|sante)|"
                   r"^(?:l )?acces (?:aux etudes de )?sante$")
# « kiné », « kinésithérapie », « masseur-kinésithérapeute » (normalisés : kine, kinesitherapie, masseur kinesitherapeute).
_KINE = re.compile(r"(?:^| )kine")
_AUTRES_NIVEAUX = re.compile(r"(?:^| )(master|bts|but|doctorat|deust|dut|cpge|mpsi|cs)(?: |$)")


def voie_demandee(texte: str | None) -> str | None:
    """« PASS », « LAS », « PASS ou LAS » (les deux nommés, ou « PACES », « première année de médecine », « accès
    santé » seul), ou None. Un texte qui nomme un autre niveau n'est pas une demande santé."""
    n = _norme(texte)
    if not n or _AUTRES_NIVEAUX.search(n):
        return None
    p, l = bool(_PASS.search(n)) and not re.search(r"(?:^| )pass (culture|sport|navigo|rail)", n), bool(_LAS.search(n))
    if (p and l) or (not p and not l and _DEUX.search(n)):
        return "PASS ou LAS"
    return "PASS" if p else "LAS" if l else None


def est_pass_las(fiche: dict | None) -> bool:
    return bool(fiche) and fiche.get("type") in ("pass", "las")


_METIERS = {_norme(m["metier"]): m for m in DONNEES["metiers"]}
_ALIAS_METIERS = {"medecin": "medecin", "medecin generaliste": "medecin", "docteur en medecine": "medecin",
                  "pharmacien": "pharmacien", "pharmacienne": "pharmacien", "dentiste": "chirurgien dentiste",
                  "chirurgien dentiste": "chirurgien dentiste", "sage femme": "sage femme", "maieuticien": "sage femme",
                  "kine": "masseur kinesitherapeute", "kinesitherapeute": "masseur kinesitherapeute",
                  "masseur kinesitherapeute": "masseur kinesitherapeute"}


def metier_mmopk(texte: str | None) -> dict | None:
    """Une des 5 professions au bout des filières MMOPK (code de la santé publique), ou None."""
    n = _norme(texte)
    cle = _ALIAS_METIERS.get(n) or _ALIAS_METIERS.get(re.sub(r"s$", "", n))
    return _METIERS.get(cle) if cle else None


def _source(cle: str) -> dict:
    s = DONNEES["sources"][cle]
    return {"id": f"sante:{cle}", "organisme": s["organisme"], "url": s["url"], "licence": s["licence"],
            "libelle": f"{s['organisme']} : « {s['libelle']} », {s['url']} (relevé le {s['releve']})"}


def _enr(enrs: dict, cle: str, relation: str, source: str, texte: str) -> str:
    s = _source(source)
    e = {"id": ident("s", cle), "relation": relation, "source": s, "url": s["url"], "titre": None,
         "date_releve": DONNEES["sources"][source]["releve"], "diplome": None, "diplomes": [], "metier": None,
         "niveau": None, "texte": texte, "liste_limitee": False, "voie_reliee": [], "valeurs": []}
    enrs[e["id"]] = e
    return e["id"]


def _enr_base(enrs: dict, con, source_id: str, texte: str) -> str:
    """Enregistrement d'un document d'université (places en 2e année, D4 a) : source lue dans la table `source`."""
    lib, url, licence, collecte = con.execute("SELECT libelle, url, licence, collecte FROM source WHERE source_id = ?",
                                              (source_id,)).fetchone()
    s = {"id": source_id, "organisme": lib.split(",")[0], "url": url, "licence": licence,
         "libelle": f"{lib}, {url} (relevé le {collecte})"}
    e = {"id": ident("s", f"places|{source_id}"), "relation": "places_2e_annee", "source": s, "url": url,
         "titre": None, "date_releve": collecte, "diplome": None, "diplomes": [], "metier": None, "niveau": None,
         "texte": texte, "liste_limitee": False, "voie_reliee": [], "valeurs": []}
    enrs[e["id"]] = e
    return e["id"]


def _val(valeurs: list, valeur: float, unite: str, id_: str, cle: str, libelle: str, source_id: str = "sies_nf_2025_31",
         portee: str | None = "national") -> None:
    """D-1 (éclaireur du 10/10) : chaque nombre affiché par la chaîne est déclaré ici, sinon le vérificateur retire la
    phrase qui le cite (7 phrases justes retirées, dont « 276 places » en S6). Levier `sante_valeurs_partielles` : seuls
    les trois taux d'ensemble par voie restent déclarés, comme avant le correctif."""
    if sabotage() == "sante_valeurs_partielles" and not re.fullmatch(r"sies\.(PASS|LAS)\.(ensemble_1_ou_2_ans|en_1_an|"
                                                                      r"en_2_ans)", cle):
        return
    valeurs.append({"valeur": valeur, "unite": unite, "id": id_, "cle": cle, "source_id": source_id, "portee": portee,
                    "libelle": libelle})


def _val_citation(valeurs: list, citation: str, id_: str, prefixe: str, portee: str) -> None:
    """Les nombres d'une citation verbatim du SIES (« 22 % des étudiants de L.AS... ») : ceux que le vérificateur y lit
    (son propre extracteur), déclarés tels quels. Rien n'est tapé ici. L'année de cohorte (« bacheliers 2022 inscrits »)
    n'en fait plus partie depuis B47 : l'extracteur ne la lit plus comme un effectif."""
    from src.v2 import verificateur as vf
    for k, c in enumerate(vf.chiffres(citation)):
        _val(valeurs, c.value, c.unit, id_, f"{prefixe}.{k}", f"nombre de la citation SIES ({portee}) : « {citation} »")


def _pct(x: float) -> str:
    """R6 (contre-relecture de la PR A, 18/11 ; M17e) : au demi supérieur sur la valeur décimale. La cellule SIES
    `Tableau 1!F8` (odontologie, LAS) vaut 2.15 ; `round(2.15, 1)` rend 2,1 (2.15 vaut 2.1499... en flottant) quand la
    Note Flash, lire_fiche et la base disent 2,2. Mesure du 17/11 (M17_arrondi.py) : 1 écart sur 28 valeurs. Levier
    `sante_arrondi_flottant`."""
    if sabotage() == "sante_arrondi_flottant":
        return f"{round(x, 1):g} %".replace(".", ",")
    from decimal import ROUND_HALF_UP, Decimal
    return f"{float(Decimal(str(x)).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP)):g} %".replace(".", ",")


def _taux(cellule: dict) -> float:
    v = cellule["valeur"]
    return v + 10 if sabotage() == "sante_national_altere" else v


def pour_qui(niveau: str | None, enrs: dict | None) -> str:
    """Maillon 0 (D1, option A) : le système de l'élève, pas celui de la fiche. `enrs` None (lire_fiche, qui ne
    transmet pas d'enregistrements) : la source est dite en clair, sans marqueur à citer."""
    r = DONNEES["reforme"]
    if enrs is None:
        ref, regles = " (ministère, dossier de presse du 22/09/2026)", ""
    else:
        i = _enr(enrs, "reforme2027", "reforme_annoncee", "dp_rentree_2026", " ".join(c["texte"] for c in r["citations"]))
        ref, regles = f" [[{i}]]", " (règles ci-dessous)"
    base = (f"0. Pour qui{ref} : PASS et LAS sont le système en vigueur pour les étudiants inscrits jusqu'en "
            f"2026-2027{regles}. Pour une entrée en 1re année à la rentrée 2027, le ministère annonce une "
            "« licence portail santé » (3 blocs, deux candidatures en fin de L1 et de L2, vœu Parcoursup « réforme de "
            "la première année ») ; " + r["statut"] + " : l'offre et les règles de 2027 ne sont pas connues.")
    if niveau in LYCEENS:
        # Conditionnel porté par la source (remarque de Jarvis du 10/10, 07:42Z) : la réforme est annoncée, sans texte.
        base += (f" L'élève est en {niveau} : il entrera au plus tôt à la rentrée 2027 ; si la réforme annoncée "
                 "s'applique comme prévu, il entrera dans ce nouveau système et non en PASS ou en LAS ; ce qui suit sur "
                 "PASS et LAS est un repère, pas son parcours.")
    return base


def filieres_absentes(raison: str | None) -> str:
    """M17f (relecture de la prod) : « non indiqué sur la fiche Parcoursup » affirmait une absence sur 25 fiches dont la
    page n'a pas été lue (raison « page publique non relevée », mesure du 17/11, relecture-prod/M17.md) ; la raison le dit
    maintenant. Levier `sante_phrases_avant`. M19 (PR B) : la base dit « pas encore repris ici » au lieu de « page
    publique non relevée » ; les deux sont reconnues, pour que le moteur reste juste sur la base d'avant comme sur la
    neuve (un retour arrière ne change qu'une des deux)."""
    if raison and ("non relev" in raison or "pas encore repris" in raison) and sabotage() != "sante_phrases_avant":
        return "page Parcoursup de cette formation pas encore reprise ici : à lire sur sa fiche officielle"
    return f"non indiqué sur la fiche Parcoursup ({raison or 'champ absent'})"


def note_reforme() -> str:
    """M17g (relecture de la prod) : la note des recherches PASS/LAS disait le système au présent, sans la réforme
    annoncée pour 2027 que `lire_fiche` et `suites` disent (pour_qui). Vide sous le levier `sante_phrases_avant`."""
    if sabotage() == "sante_phrases_avant":
        return ""
    return (" Pour une entrée en 1re année à la rentrée 2027, le ministère annonce une « licence portail santé » ; "
            + DONNEES["reforme"]["statut"] + ".")


def _voie_fiche(fiche: dict) -> str:
    return "PASS" if fiche["type"] == "pass" else "LAS"


def _filieres_fiche(con, fid: str) -> tuple[list[str] | None, str | None, str | None]:
    """(filières candidatables, lien des places, raison si absentes), lus dans la base (bloc Parcoursup)."""
    lu = {c: (s, t, r) for c, s, t, r in con.execute(
        "SELECT champ, statut, valeur_texte, raison FROM valeur WHERE id = ? AND champ IN "
        "('sante.filieres_candidatables', 'sante.lien_places_mmopk')", (fid,))}
    f = lu.get("sante.filieres_candidatables")
    l = lu.get("sante.lien_places_mmopk")
    filieres = f[1].split(" ; ") if f and f[0] == "disponible" else None
    if filieres and sabotage() == "sante_filiere_en_trop":
        filieres = filieres + ["Orthophonie"]
    return filieres, (l[1] if l and l[0] == "disponible" else None), (f[2] if f and f[0] != "disponible" else None)


def _places(con, fid: str, voie: str, enrs: dict, valeurs: list) -> list[str]:
    """Places en 2e année de l'université de la fiche (D4 a), chacune citable par l'enregistrement de son document.
    Rebanc du 12/10 (p3 S6) : avec « 276 pour les PASS (sur 560 en tout) » seul, le reste se devinait, et la réponse a dit
    les 276 « partagées » avec les LAS. La part de l'autre voie et les passerelles sont donc dites quand le document les
    donne (Lille : 276 PASS, 244 LAS, 34 passerelles, sur 560). Levier `sante_places_voie_seule` : la voie seule, comme
    avant. M17a (relecture de la prod) : la ligne LAS de 39 filières est une somme de LAS 1 et LAS 2 ou 3 ; quand la base
    porte les deux parts, elles sont dites avec la somme (Lille, médecine : 244 dont 69 en LAS 1). Levier
    `sante_las_somme_seule` : la somme seule, comme avant."""
    lignes = {}
    for ind, v, mill, src in con.execute(
            "SELECT indicateur, valeur_num, millesime, source_id FROM fait_expose WHERE id = ? AND indicateur LIKE "
            "'capacites_mmopk_%' ORDER BY indicateur", (fid,)):
        m = re.fullmatch(r"capacites_mmopk_([a-z]+)_(pass|las|las1|las23|total|passerelles)", ind)
        if m and v is not None:
            lignes.setdefault((mill, src), {}).setdefault(m.group(1), {})[m.group(2)] = int(v)
    out = []
    cle = voie.lower()
    autre = "las" if cle == "pass" else "pass"
    parts = [cle] if sabotage() == "sante_places_voie_seule" else [cle, autre, "passerelles"]
    libelle = {"pass": "pour les PASS", "las": "pour les LAS", "passerelles": "par passerelles", "total": "en tout",
               "las1": "en LAS 1", "las23": "en LAS 2 ou 3"}
    parts_las = [] if sabotage() == "sante_las_somme_seule" else ["las1", "las23"]
    for (mill, src), par in lignes.items():
        par = {f: d for f, d in par.items() if cle in d}
        if not par:
            continue
        i = _enr_base(enrs, con, src, f"Places en 2e année, {mill}")
        for f, d in par.items():
            for k in parts + ["total"] + (parts_las if "las" in parts else []):
                if k in d:
                    _val(valeurs, float(d[k]), "places", i, f"places.{src}.{f}.{k}",
                         f"places en 2e année de {NOMS_FILIERES.get(f, f)}, {libelle[k]}, {mill}",
                         source_id=src, portee=None)
        def dit(d: dict, k: str) -> str:
            if k == "las" and all(x in d for x in parts_las) and parts_las:
                return f"{d[k]} {libelle[k]} (dont {d['las1']} {libelle['las1']} et {d['las23']} {libelle['las23']})"
            return f"{d[k]} {libelle[k]}"
        def sur(d: dict) -> str:
            if "total" not in d:
                return ""
            # M17b (G3-13, relecture de la prod ; arbitrage de Jarvis du 18/11 : « réglé ou dit ») : les parts publiées
            # ne font pas toujours le total (Lille 2027-2028 : 554 sur 560 en médecine, 215 sur 235 en pharmacie ; le
            # reste va aux candidats de l'UE et hors UE et à l'Institut catholique). L'élève ne doit pas pouvoir les
            # additionner en croyant obtenir le total. Le chiffre du reste n'est pas en base (B545) : on le dit sans
            # l'inventer. Levier `sante_parts_sans_ecart`.
            montrees = [d[k] for k in ("pass", "las", "passerelles") if k in d]
            ecart = len(parts) > 1 and sum(montrees) != d["total"] and sabotage() != "sante_parts_sans_ecart"
            return (f" (sur {d['total']} en tout ; ces parts ne font pas le total : le document compte aussi des places "
                    "pour d'autres publics)") if ecart else f" (sur {d['total']} en tout)"
        detail = " ; ".join(f"{NOMS_FILIERES.get(f, f)} " + ", ".join(dit(d, k) for k in parts if k in d) + sur(d)
                            for f, d in par.items())
        out.append(f"[[{i}]] {detail} ; {mill}")
    return out


def _regle(enrs: dict, cle: str) -> str:
    r = {x["cle"]: x for x in DONNEES["regles"]}[cle]
    return _enr(enrs, f"regle|{cle}", "regle_acces", r["source"], f"{r['article']} : {r['citation']}")


def ligne_kine(enrs: dict) -> str:
    """D-2 (éclaireur du 10/10, S12 : « une licence STAPS ordinaire ne permet pas de candidater en kiné ») : en kiné, les
    10 crédits santé ne sont pas exigés après une 1re année de licence STS ou STAPS (arrêté du 17/01/2020, art. 1, I-1°),
    ET les parcours d'accès sont ceux que l'université publie (art. 1, II). Les deux moitiés, jamais l'une sans l'autre
    (condition de Jarvis) ; leviers `sante_kine_sans_exception` et `sante_kine_sans_condition`."""
    moities = []
    if sabotage() != "sante_kine_sans_exception":
        moities.append("après une 1re année validée d'une licence (formation du 1° de R631-1) du domaine « sciences, "
                       "technologies, santé » ou de la mention STAPS, les 10 crédits santé ne sont pas exigés pour "
                       f"candidater en kinésithérapie [[{_regle(enrs, 'kine_sans_credits')}]]")
    if sabotage() != "sante_kine_sans_condition":
        moities.append("encore faut-il que cette licence soit un parcours d'accès à la kinésithérapie : chaque "
                       "université indique ces parcours sur Parcoursup et sur son site "
                       f"[[{_regle(enrs, 'kine_parcours_publies')}]]")
    return "   Kinésithérapie, cas particulier (arrêté du 17/01/2020, art. 1) : " + " ; ".join(moities) + "."


def regles_acces(enrs: dict, voies: list[str], kine: bool) -> list[str]:
    """Maillon 3 : règles d'accès, et l'exception kiné quand une LAS peut viser la kiné."""
    ids = {c: _regle(enrs, c) for c in ("deux_candidatures", "pass_epuise", "credits", "une_universite", "derogation")}
    out = [f"3. Règles d'accès (en vigueur pour PASS et LAS) : deux candidatures en tout, la seconde avec 60 crédits de "
           f"plus [[{ids['deux_candidatures']}]] ; l'inscription en PASS compte comme une des deux, même sans "
           f"candidature [[{ids['pass_epuise']}]] ; au moins 10 crédits santé validés [[{ids['credits']}]] ; une même "
           f"filière dans une seule université par an [[{ids['une_universite']}]] ; une troisième seulement par "
           f"dérogation exceptionnelle [[{ids['derogation']}]]."]
    if kine and "LAS" in voies:
        out.append(ligne_kine(enrs))
    return out


def chaine(fid: str | None = None, fiche: dict | None = None, voie: str | None = None, con=None,
           niveau: str | None = None, profil: bool = False, nom: str | None = None) -> tuple[str, dict, list[dict]]:
    """(texte, meta, valeurs) : la chaîne d'une fiche PASS ou LAS (`fid`, `fiche`, `con`) ou d'une voie (« PASS »,
    « LAS », « PASS ou LAS »). `niveau` : niveau du profil (maillon 0). `profil` : l'annexe 6 du SIES (bac, mention,
    origine sociale), seulement sur demande explicite de l'élève sur son profil (D6). `nom` : la désignation de la fiche
    telle que les listes la rendent (R3 du 18/11 : la marque LAS), à défaut l'intitulé et la spécialité."""
    enrs: dict[str, dict] = {}
    valeurs: list[dict] = []
    voies = [_voie_fiche(fiche)] if fiche else (["PASS", "LAS"] if voie == "PASS ou LAS" else [voie])
    if fiche and nom:
        quoi = f"[{fid}] {nom}"
    elif fiche:
        quoi = f"[{fid}] {fiche['intitule']}" + (f" ({fiche['specialite']})" if fiche.get("specialite") else "")
    else:
        quoi = " et ".join(voies)
    lignes = [f"Suite d'études : {quoi}.", PHRASE_VOIE]
    if sabotage() != "sante_sans_pour_qui":
        lignes.append(pour_qui(niveau, enrs))
    def regle(cle: str) -> str:
        return _regle(enrs, cle)

    # 1. la voie
    for v in voies:
        i = regle("pass" if v == "PASS" else "las")
        if v == "PASS":
            c, r = regle("pass_contenu"), regle("pas_de_redoublement_pass")
            lignes.append(f"1. PASS [[{i}]] : une année spécialement proposée par une université qui a une faculté de "
                          f"santé ; au moins 30 crédits santé et au moins 10 crédits d'une autre discipline (la mineure) "
                          f"[[{c}]] ; elle ne se redouble pas [[{r}]].")
        else:
            c = regle("credits")
            lignes.append(f"1. LAS [[{i}]] : une licence d'une discipline (la majeure), dans une université avec ou sans "
                          f"faculté de santé ; pour candidater, au moins 10 crédits santé validés [[{c}]].")
    if fiche:
        nom = "option (mineure)" if fiche["type"] == "pass" else "majeure (licence)"
        if fiche.get("specialite"):
            lignes.append(f"   Pour cette fiche, {nom} : {fiche['specialite']}.")
    # 2. ce que cette fiche ouvre
    filieres = None
    if fiche and con is not None:
        filieres, lien, raison = _filieres_fiche(con, fid)
        if filieres:
            lignes.append(f"2. D'après sa fiche Parcoursup 2026 (bloc « Accès santé », relevé du 25/09/2026), cette "
                          f"formation permet de candidater en : {', '.join(filieres)}.")
        else:
            lignes.append(f"2. Filières où cette formation permet de candidater : {filieres_absentes(raison)}.")
        if lien:
            # Relecture d'affichage V3b (18/11, point 4, S-22) : le lien de la fiche Parcoursup était présenté comme le
            # document des places, alors que les places du point 4 viennent d'un autre document (Lille : lien vers le
            # numerus apertus 2026-27, places lues dans celui de 2027-2028). Mesure du 18/11 sur la base du train : 196
            # fiches sur 209 à lien et à places ont un lien qui n'est pas le document des places (souvent une page web).
            # Le lien est donc dit pour ce qu'il est, et l'écart l'est aussi. Levier `lien_places_sans_reserve`.
            urls = {u for (u,) in con.execute(
                "SELECT DISTINCT s.url FROM fait_expose f JOIN source s ON s.source_id = f.source_id WHERE f.id = ? AND "
                "f.indicateur LIKE 'capacites_mmopk_%'", (fid,))}
            if sabotage() == "lien_places_sans_reserve":
                lignes.append(f"   Places en 2e année publiées par l'université (lien de la fiche Parcoursup, non vérifié "
                              f"par OrientAI) : {lien}")
            else:
                autre = (" ; ce n'est pas le document dont viennent les places données plus bas"
                         if urls and lien not in urls else "")
                lignes.append(f"   Lien donné par la fiche Parcoursup pour les places en 2e année (non vérifié par "
                              f"OrientAI) : {lien}{autre}")
        st = DONNEES["strasbourg"]
        if (fiche.get("etablissement") or "").startswith(st["etablissement"]):
            i = _enr(enrs, "unistra|note", "particularite_universite", st["source"], st["note"])
            lignes.append(f"   Particularité de cette université [[{i}]] : {st['note']} ({st['urls'][0]})")
    else:
        lignes.append("2. Les filières où l'on peut candidater dépendent de chaque formation : lire_fiche ou suites "
                      "avec l'identifiant de la fiche.")
    # 3. règles
    if sabotage() != "sante_sans_regles":
        kine = not fiche or any("kine" in _norme(f) for f in (filieres or []))
        lignes += regles_acces(enrs, voies, kine)
    # 4. places en 2e année
    if fiche and con is not None:
        places = _places(con, fid, voies[0], enrs, valeurs)
        if places:
            lignes.append("4. Places en 2e année publiées par l'université : " + " | ".join(places) + ".")
        else:
            lignes.append("4. Places en 2e année : pas dans ma base pour cette université (voir le lien ci-dessus).")
    # 5. observé national
    n = DONNEES["national"]
    i_sies = _enr(enrs, "sies|par_voie", "taux_national", "sies", n["deux_ans"])
    for v in voies:
        d = n["par_voie"][v]
        detail = ", ".join(f"{NOMS_FILIERES[f]} {_pct(_taux(d[f]))}" for f in NOMS_FILIERES)
        lignes.append(f"5. Observé, {v} ({n['portee']}) [[{i_sies}]] : admis en 2e année d'une filière de santé en un "
                      f"ou deux ans {_pct(_taux(d['ensemble_1_ou_2_ans']))} (en un an {_pct(_taux(d['en_1_an']))}, la "
                      f"deuxième année {_pct(_taux(d['en_2_ans']))}) ; par filière : {detail}.")
        for k, lib in (("ensemble_1_ou_2_ans", "admis en 2e année MMOPK en un ou deux ans"),
                       ("en_1_an", "admis en un an"), ("en_2_ans", "admis la deuxième année")):
            _val(valeurs, round(_taux(d[k]), 1), "pct", i_sies, f"sies.{v}.{k}", f"{v}, {lib} ({n['portee']})")
        for f in NOMS_FILIERES:
            _val(valeurs, round(_taux(d[f]), 1), "pct", i_sies, f"sies.{v}.{f}",
                 f"{v}, admis en 2e année de {NOMS_FILIERES[f]} en un ou deux ans ({n['portee']})")
    if sabotage() == "sante_deux_ans_redoublement":
        lignes.append("   « En deux ans » : après un redoublement.")
    else:
        lignes.append(f"   « En deux ans » ne veut pas dire après un redoublement (le PASS ne se redouble pas) : c'est "
                      f"une seconde candidature, le plus souvent en LAS 2 (SIES : « {n['deux_ans']} »).")
        _val_citation(valeurs, n["deux_ans"], i_sies, "sies.citation.deux_ans", n["portee"])
    if "LAS" in voies:
        m = n["par_majeure_las"]
        i = _enr(enrs, "sies|majeure", "taux_national_par_majeure", "sies",
                 "; ".join(f"{x['discipline']} {x['admis_1_ou_2_ans']['valeur']}" for x in m["lignes"]))
        for x in m["lignes"]:
            _val(valeurs, round(_taux(x["admis_1_ou_2_ans"]), 1), "pct", i, f"sies.LAS.majeure.{x['discipline']}",
                 f"LAS de majeure {x['discipline']}, admis en un ou deux ans ({m['portee']})")
        lignes.append(f"   LAS, par discipline de la majeure ({m['portee']}) [[{i}]] : "
                      + " ; ".join(f"{x['discipline'].capitalize()} {_pct(_taux(x['admis_1_ou_2_ans']))}"
                                   for x in m["lignes"]) + f". Ne dit pas : {m['ne_dit_pas']}.")
    if profil:
        p = n["profil"]
        i = _enr(enrs, "sies|profil", "taux_national_par_profil", "sies",
                 "; ".join(f"{x['caracteristique']} {x['PASS_1_ou_2_ans']['valeur']} {x['LAS_1_ou_2_ans']['valeur']}"
                           for x in p["lignes"]))
        for x in p["lignes"]:
            for v in ("PASS", "LAS"):
                _val(valeurs, round(_taux(x[f"{v}_1_ou_2_ans"]), 1), "pct", i,
                     f"sies.{v}.profil.{x['groupe']}.{x['caracteristique']}",
                     f"{v}, {x['groupe']} {x['caracteristique']}, admis en un ou deux ans ({p['portee']})")
        lignes.append(f"   Selon le profil, admis en un ou deux ans ({p['portee']}) [[{i}]] : "
                      + " ; ".join(f"{x['groupe']} {x['caracteristique']} : PASS {_pct(_taux(x['PASS_1_ou_2_ans']))}, "
                                   f"LAS {_pct(_taux(x['LAS_1_ou_2_ans']))}" for x in p["lignes"])
                      + f". Ne dit pas : {p['ne_dit_pas']}.")
    # 6. si pas admis
    if sabotage() != "sante_sans_regles":
        ids = {c: regle(c) for c in ("poursuite_apres_pass", "pas_de_redoublement_pass", "auxiliaire_medical")}
        dev = n["devenir"]
        i_dev = _enr(enrs, "sies|devenir", "devenir_national", "sies", " ".join(dev["citations"]))
        _val_citation(valeurs, dev["citations"][0], i_dev, "sies.citation.devenir", dev["portee"])
        pass_ = (f"après un PASS validé, l'université propose une poursuite en LAS dans la mention suivie (celle de la "
                 f"mineure), sous réserve de places [[{ids['poursuite_apres_pass']}]] ; une 1re année non validée ne se "
                 f"redouble pas en PASS (réorientation, sans candidature à l'issue) [[{ids['pas_de_redoublement_pass']}]]")
        # M10e (relecture de la prod) : la conception prévoyait la branche LAS (CONCEPTION-lot-pass-las.md, maillon 6 :
        # « la licence continue, 2e chance en L2 ou L3 ») ; le code servait le texte du PASS aux 463 LAS, alors que la
        # règle citée (R631-1) ouvre le redoublement de la LAS dans sa mention.
        las_ = (f"après une LAS validée, les études continuent dans la licence (2e année) [[{regle('las')}]], et une "
                f"seconde candidature reste possible avec au moins 60 crédits de plus [[{regle('deux_candidatures')}]] ; "
                f"une 1re année de LAS non validée peut se redoubler dans la mention de licence, sans crédits de santé et "
                f"sans candidature à l'issue [[{ids['pas_de_redoublement_pass']}]]")
        if sabotage() == "sante_point6_pass_seul" or voies == ["PASS"]:
            cas = pass_
        elif voies == ["LAS"]:
            cas = las_
        else:
            cas = f"pour un PASS, {pass_} ; pour une LAS, {las_}"
        # M17d (relecture de la prod) : « ouvre aussi des formations paramédicales, sauf la kinésithérapie » perdait
        # « peuvent être admis, dans des conditions prévues par arrêté » (R631-1) et semblait contredire la ligne 2, où la
        # kinésithérapie figure parmi les filières candidatables. Levier `sante_phrases_avant`.
        if sabotage() == "sante_phrases_avant":
            para = (f"une 1re année validée ouvre aussi des formations paramédicales, sauf la kinésithérapie "
                    f"[[{ids['auxiliaire_medical']}]]")
        else:
            para = (f"une 1re année validée permet aussi d'être admis, dans des conditions fixées par arrêté, dans "
                    f"d'autres formations paramédicales ; ce dispositif exclut la kinésithérapie, qui a sa propre voie "
                    f"d'accès par le PASS ou la LAS [[{ids['auxiliaire_medical']}]]")
        lignes.append(f"6. Si on n'est pas admis : {cas} ; {para}. Observé ({dev['portee']}) "
                      f"[[{i_dev}]] : « {dev['citations'][0]} »")
    # 7. après l'admission
    if sabotage() == "sante_metiers":
        lignes.append("7. Métiers : " + ", ".join(m["metier"] for m in DONNEES["metiers"]) + ".")
    else:
        parts = []
        for m in DONNEES["metiers"]:
            i = _enr(enrs, f"csp|{m['filiere']}", "diplome_profession", m["source"], f"{m['article']} : {m['citation']}")
            parts.append(f"{NOMS_FILIERES[m['filiere']]} -> {m['diplome']} [[{i}]]")
        lignes.append("7. Après l'admission, chaque filière prépare un diplôme d'État qui ouvre une profession "
                      "réglementée (code de la santé publique) : " + " ; ".join(parts)
                      + ". C'est le diplôme de la filière qui ouvre la profession, pas le PASS ni la LAS.")
    lignes.append(LIBELLE_A_REPRENDRE)
    sources = sorted({e["source"]["libelle"] for e in enrs.values()})
    lignes.append("Sources : " + " ; ".join(sources))
    meta = {"sante": voies, "enregistrements": enrs, "nb": 1, "mentions_master": [], "profil": profil}
    return "\n".join(lignes), meta, valeurs


def vers_voie(metier: dict, niveau: str | None) -> tuple[str, dict, list[dict]]:
    """Métier vers voie (D3) : profession <- diplôme d'État <- filière <- 2e année par PASS, LAS ou passerelle."""
    enrs: dict[str, dict] = {}
    i = _enr(enrs, f"csp|{metier['filiere']}", "diplome_profession", metier["source"],
             f"{metier['article']} : {metier['citation']}")
    R = {r["cle"]: r for r in DONNEES["regles"]}
    j = _enr(enrs, "regle|las", "regle_acces", R["las"]["source"], f"{R['las']['article']} : {R['las']['citation']}")
    lignes = [f"« {metier['metier']} » : profession réglementée. Il faut {metier['diplome']} [[{i}]], préparé dans la "
              f"filière {NOMS_FILIERES[metier['filiere']]} des études de santé, où l'on entre en 2e année.",
              f"Accès à cette 2e année : par un PASS, par une LAS (une licence avec au moins 10 crédits santé) [[{j}]], ou "
              "par une passerelle ; le nombre de places est limité. La chaîne détaillée : suites avec « PASS » ou "
              "« LAS », ou l'identifiant d'une fiche."]
    if metier["filiere"] == "kinesitherapie":
        lignes.append(ligne_kine(enrs).strip())
    if sabotage() != "sante_sans_pour_qui":
        lignes.append(pour_qui(niveau, enrs))
    lignes.append("Sources : " + " ; ".join(sorted({e["source"]["libelle"] for e in enrs.values()})))
    return "\n".join(lignes), {"sante": ["metier"], "enregistrements": enrs, "nb": 0, "mentions_master": []}, []


def regles_sans_formation(texte: str | None, niveau: str | None) -> tuple[str, dict] | None:
    """D-3 (éclaireur du 10/10, S2 : « on peut tenter médecine combien de fois ? » n'a appelé que
    `chercher_connaissance`, dont la page ne dit ni « deux candidatures en tout » ni la dérogation) : quand une recherche
    de connaissances porte sur PASS ou LAS (même lecteur `voie_demandee` que les autres portes), les maillons 0 et 3 de
    la chaîne lui sont joints, avec leurs enregistrements. Rien dans le prompt (Matteo 11833). None sinon. Levier
    `sante_regles_connaissance_absentes`. La ligne kiné (D-2) n'y est jointe que si la question nomme la kiné (arbitrage
    de Jarvis du 12/10 : 8 des 21 sorties changées au rejeu la portaient, « combien de fois » compris) ; levier
    `sante_kine_jointe_partout`."""
    voie = voie_demandee(texte)
    if not voie or sabotage() in ("sante_regles_connaissance_absentes", "sante_sans_regles"):
        return None
    enrs: dict[str, dict] = {}
    voies = ["PASS", "LAS"] if voie == "PASS ou LAS" else [voie]
    lignes = [f"Règles officielles de l'accès aux études de santé ({' et '.join(voies)}), à citer par leur référence :"]
    if sabotage() != "sante_sans_pour_qui":
        lignes.append(pour_qui(niveau, enrs))
    kine = bool(_KINE.search(_norme(texte))) or sabotage() == "sante_kine_jointe_partout"
    lignes += regles_acces(enrs, voies, kine)
    lignes.append("La chaîne entière (places, chiffres nationaux, suite si on n'est pas admis) : suites avec "
                  f"« {voie} ».")
    return "\n".join(lignes), {"sante": voies, "enregistrements": enrs}


def definition_non_selective() -> str:
    """F-HSAN-02 (rebanc du 12/10, 3 passes sur 3) : à « le PASS de Lille est non sélectif », le modèle ajoutait
    « l'admission ne dépend pas d'un classement », « pas d'une sélection sur dossier » ; les outils ne disaient que
    « formation non sélective ». Le code de l'éducation, art. L612-3, IV, dit ce qui se passe quand les candidatures
    dépassent les places : la définition le restitue, puis le cite mot pour mot, avec la copie et son empreinte."""
    r = {x["cle"]: x for x in DONNEES["regles"]}["non_selective_en_tension"]
    src = DONNEES["sources"][r["source"]]
    (fichier, sha), = src["bruts"].items()
    return ("- Définition, formation non sélective avec un taux d'accès inférieur à 100 % : quand les candidatures "
            "dépassent les places, l'établissement prononce les inscriptions, dans la limite des places, au regard de la "
            "cohérence entre le projet de formation, les acquis de la formation antérieure et les compétences du "
            f"candidat, d'une part, et les caractéristiques de la formation, d'autre part. {src['libelle']} : "
            f"« {r['citation']} » Source : {src['organisme']}, fichier {fichier}, sha256 {sha[:12]}.")


def ligne_fiche(con, fid: str, fiche: dict, niveau: str | None = None) -> list[str]:
    """Maillons courts pour `lire_fiche` : pour qui, filières candidatables, lien des places, Strasbourg, et où lire la
    chaîne. Mesure du 10/10 (test d'accès) : lire_fiche servait les taux nationaux et la réforme, rien sur la suite."""
    out = [f"- {pour_qui(niveau, None)[3:]}"] if sabotage() != "sante_sans_pour_qui" else []
    filieres, lien, raison = _filieres_fiche(con, fid)
    out.append("- " + (f"Permet de candidater en (fiche Parcoursup 2026) : {', '.join(filieres)}" if filieres else
                       f"Filières où candidater : {filieres_absentes(raison)}")
               + (f" ; places en 2e année, page de l'université : {lien}" if lien else "") + ".")
    st = DONNEES["strasbourg"]
    if (fiche.get("etablissement") or "").startswith(st["etablissement"]):
        out.append(f"- {st['note']} ({st['urls'][0]})")
    out.append("- Règles d'accès (deux candidatures), suite si on n'est pas admis, diplômes et métiers au bout de la "
               "chaîne : suites avec l'identifiant de cette fiche.")
    return out
