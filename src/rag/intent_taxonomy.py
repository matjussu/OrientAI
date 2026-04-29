"""Taxonomie intent canonique pour OrientIA — Sprint 10 chantier A.

Fournit ~30-50 intents canoniques organisés par les 7 catégories YAML
(`config/diverse_prompts_50.yaml` Sprint 9-data) :

- lyceen_post_bac (lycéens cherchant orientation post-bac)
- etudiant_reorientation (étudiants en réorientation L1/L2/L3)
- actif_jeune (actifs jeunes en reconversion ou évolution)
- master_debouches (étudiants Master cherchant débouchés)
- famille_social (questions famille / parents / situation sociale)
- meta_question (questions méthodologiques sur l'orientation)
- profil_non_cadre (profils atypiques : neurodiversité, handicap, hors-cadre)

L'`intent` est extrait par AnalystAgent (extension chantier A) et utilisé
par `sop_router.py` pour matcher déterministiquement vers une SOP du corpus
chantier A (Option 3 hybride : intent exact → FAISS fallback → safety net).

Usage typique :
  from src.rag.intent_taxonomy import find_by_canonical, get_by_category
  intent = find_by_canonical("reorientation_l1_droit")  # → IntentDef|None
  cat_intents = get_by_category("etudiant_reorientation")  # → list[IntentDef]

Spec ordre Jarvis : 2026-04-29-1146-claudette-orientia-sprint10-finalisation-rag-complet (chantier A-2).
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class IntentDef:
    """Définition canonique d'un intent.

    Attributes:
        canonical: identifiant snake_case stable (ex 'reorientation_l1_droit').
            Référencé par les SOP via leur frontmatter `intent`.
        category: catégorie YAML diverse_prompts_50.yaml (7 catégories).
        description: description courte pour AnalystAgent (~20-50 mots) —
            sert au LLM pour décider quel intent matcher.
        keywords: mots-clés représentatifs (5-10) pour AnalystAgent + audit
            humain.
    """

    canonical: str
    category: str
    description: str
    keywords: tuple[str, ...]


# ───────────────────────────── Taxonomie 35 intents ─────────────────────────────


# Note ordre Jarvis : "30-50 intents". J'opte pour 35 (5 par catégorie en
# moyenne) — granularité suffisante pour SOP routing déterministe sans
# explosion combinatoire à maintenir.

INTENT_TAXONOMY: tuple[IntentDef, ...] = (
    # ─── lyceen_post_bac (5) ────────────────────────────────────────────────
    IntentDef(
        canonical="choix_post_bac_scientifique",
        category="lyceen_post_bac",
        description="Lycéen scientifique cherche alternatives à la prépa MPSI/PCSI : BUT, écoles d'ingé post-bac, licences, bachelors hybrides.",
        keywords=("terminale", "spé maths", "physique", "prépa", "MPSI", "PCSI", "alternatives", "ingénieur"),
    ),
    IntentDef(
        canonical="choix_post_bac_eco_droit",
        category="lyceen_post_bac",
        description="Lycéen tertiaire (éco-gestion / droit / sciences-po) cherche entre Licence, BTS, IUT, école de commerce post-bac, sciences-po.",
        keywords=("éco", "économie", "droit", "sciences po", "licence", "BTS", "commerce"),
    ),
    IntentDef(
        canonical="cybersecurite_post_bac",
        category="lyceen_post_bac",
        description="Lycéen visant cybersécurité : choix BUT R&T, prépa, école d'ingé, bachelor cyber privé.",
        keywords=("cybersécurité", "cyber", "réseaux", "sécurité informatique", "post-bac"),
    ),
    IntentDef(
        canonical="ia_data_post_bac",
        category="lyceen_post_bac",
        description="Lycéen visant IA/Data Science : licence math-info, BUT informatique, école d'ingé spé IA, bachelor data privé.",
        keywords=("intelligence artificielle", "data science", "data", "ia", "post-bac"),
    ),
    IntentDef(
        canonical="art_design_post_bac",
        category="lyceen_post_bac",
        description="Lycéen visant arts/design/architecture : MANAA défunte, écoles d'art, BUT MMI, bachelors graphic design, prépa beaux-arts.",
        keywords=("art", "design", "architecture", "graphisme", "post-bac"),
    ),
    # ─── etudiant_reorientation (5) ─────────────────────────────────────────
    IntentDef(
        canonical="reorientation_l1_droit",
        category="etudiant_reorientation",
        description="Étudiant en L1 droit en perte de motivation cherche réorientation : passerelles éco, sciences-po, BTS, BUT, abandon vs poursuite.",
        keywords=("L1 droit", "réorientation", "perte motivation", "abandon", "passerelle"),
    ),
    IntentDef(
        canonical="reorientation_pass_echec",
        category="etudiant_reorientation",
        description="Étudiant PASS/LAS en échec cherche alternatives santé (paramédical, kiné, IFSI, recherche biomedicale).",
        keywords=("PASS", "LAS", "médecine", "kiné", "IFSI", "paramédical"),
    ),
    IntentDef(
        canonical="reorientation_prepa_abandon",
        category="etudiant_reorientation",
        description="Étudiant en prépa CPGE abandonne (charge mentale, échec) et cherche alternative : équivalences L2, écoles ingé post-bac, BUT.",
        keywords=("prépa", "CPGE", "abandon", "burn-out", "équivalence", "L2"),
    ),
    IntentDef(
        canonical="reorientation_l2_l3_metier_concret",
        category="etudiant_reorientation",
        description="Étudiant L2/L3 en sciences humaines/lettres cherche débouché concret professionnel : licence pro, master pro, bootcamp.",
        keywords=("L2", "L3", "sciences humaines", "lettres", "métier concret", "professionnalisant"),
    ),
    IntentDef(
        canonical="reorientation_apres_un_an_ecole_privee",
        category="etudiant_reorientation",
        description="Étudiant 1er année école privée (commerce, ingé, design) déçu/sans moyens financiers cherche bascule public.",
        keywords=("école privée", "frais", "déception", "bascule public", "1er année"),
    ),
    # ─── actif_jeune (5) ────────────────────────────────────────────────────
    IntentDef(
        canonical="reconversion_dev_apres_emploi_non_tech",
        category="actif_jeune",
        description="Actif (3-5 ans expérience non-tech) veut se reconvertir vers développement (web/IA/data) tout en gardant son emploi.",
        keywords=("reconversion", "développement", "garder emploi", "tech", "bootcamp", "soir"),
    ),
    IntentDef(
        canonical="reconversion_paramedical_apres_burn_out",
        category="actif_jeune",
        description="Actif tertiaire en burn-out veut sens / contact humain : reconversion paramédical (kiné, infirmier, ergo).",
        keywords=("burn-out", "reconversion", "paramédical", "infirmier", "sens", "contact humain"),
    ),
    IntentDef(
        canonical="reconversion_creation_entreprise",
        category="actif_jeune",
        description="Actif veut créer son entreprise (artisanat, conseil, e-commerce) : formation entrepreneuriat, statut auto-entrepreneur, financement.",
        keywords=("création entreprise", "auto-entrepreneur", "entrepreneuriat", "artisanat", "financement"),
    ),
    IntentDef(
        canonical="evolution_carriere_management",
        category="actif_jeune",
        description="Actif 5-10 ans expérience veut évoluer vers management : MBA, master pro, formation continue.",
        keywords=("évolution", "management", "MBA", "master pro", "formation continue", "cadre"),
    ),
    IntentDef(
        canonical="aides_financieres_reconversion",
        category="actif_jeune",
        description="Actif en reconversion cherche aides financières : CPF, Pôle Emploi, AIF, Transitions Pro, OPCO.",
        keywords=("CPF", "Pôle Emploi", "AIF", "Transitions Pro", "OPCO", "aide financière"),
    ),
    # ─── master_debouches (5) ───────────────────────────────────────────────
    IntentDef(
        canonical="debouches_master_recherche_sciences",
        category="master_debouches",
        description="Étudiant Master sciences (physique, chimie, biologie) cherche débouchés thèse vs industrie vs enseignement.",
        keywords=("master sciences", "thèse", "doctorat", "recherche", "industrie R&D"),
    ),
    IntentDef(
        canonical="debouches_master_droit",
        category="master_debouches",
        description="Étudiant Master droit cherche débouchés : avocat (CRFPA), magistrat (ENM), entreprise juriste, fonction publique.",
        keywords=("master droit", "CRFPA", "ENM", "magistrat", "juriste", "fonction publique"),
    ),
    IntentDef(
        canonical="debouches_master_lettres_humanites",
        category="master_debouches",
        description="Étudiant Master lettres/histoire/philo cherche débouchés non-académiques : édition, communication, RH, ESS.",
        keywords=("master lettres", "histoire", "philo", "édition", "RH", "ESS"),
    ),
    IntentDef(
        canonical="debouches_master_management_finance",
        category="master_debouches",
        description="Étudiant Master management/finance cherche débouchés : conseil, audit, banque, finance d'entreprise.",
        keywords=("master finance", "management", "conseil", "audit", "banque"),
    ),
    IntentDef(
        canonical="debouches_doctorat_thesards",
        category="master_debouches",
        description="Doctorant en fin de thèse cherche débouchés post-PhD : académique, R&D entreprise, conseil, fonction publique.",
        keywords=("doctorat", "PhD", "post-doc", "R&D", "post-thèse"),
    ),
    # ─── famille_social (5) ─────────────────────────────────────────────────
    IntentDef(
        canonical="parent_choix_post_bac_enfant",
        category="famille_social",
        description="Parent cherche conseils pour orienter son enfant (lycéen) post-bac : valoriser apprentissage vs prépa, gestion anxiété.",
        keywords=("parent", "enfant", "post-bac", "lycéen", "anxiété", "apprentissage"),
    ),
    IntentDef(
        canonical="famille_modeste_acces_etudes_sup",
        category="famille_social",
        description="Famille modeste : aides bourses (CROUS), logement, démarches sociales, accès études supérieures sans charge financière.",
        keywords=("bourse", "CROUS", "modeste", "logement étudiant", "famille modeste", "aide sociale"),
    ),
    IntentDef(
        canonical="reorientation_couple_double_carriere",
        category="famille_social",
        description="Couple double-carrière : mobilité géographique, réorientation conjointe, gestion enfants pendant études.",
        keywords=("couple", "mobilité", "double carrière", "enfants", "conjoint"),
    ),
    IntentDef(
        canonical="aide_apres_fratrie_decouragement",
        category="famille_social",
        description="Frère/sœur d'un étudiant en échec cherche à éviter même piège : choix post-bac différenciant, prévention.",
        keywords=("frère", "sœur", "fratrie", "échec familial", "prévention"),
    ),
    IntentDef(
        canonical="separation_familiale_etudes",
        category="famille_social",
        description="Étudiant en séparation/conflit familial : autonomie financière, démarches CROUS sans parents, hébergement.",
        keywords=("séparation famille", "autonomie", "CROUS sans parents", "conflit familial"),
    ),
    # ─── meta_question (5) ──────────────────────────────────────────────────
    IntentDef(
        canonical="meta_comment_choisir_orientation",
        category="meta_question",
        description="Question méta : 'comment choisir entre plusieurs voies ?' — méthode d'arbitrage, critères, exploration métiers.",
        keywords=("comment choisir", "méthode", "arbitrage", "critères", "indécis"),
    ),
    IntentDef(
        canonical="meta_decouvrir_metiers",
        category="meta_question",
        description="Étudiant veut découvrir des métiers concrets sans projet précis : exploration ROME, témoignages, stages d'observation.",
        keywords=("découvrir métiers", "exploration", "ROME", "témoignages", "stage observation"),
    ),
    IntentDef(
        canonical="meta_competences_marche_du_travail",
        category="meta_question",
        description="Question prospective : quelles compétences/métiers seront recherchés dans 5-10 ans ? IA, transition écologique, vieillissement.",
        keywords=("compétences futures", "marché du travail", "prospective", "IA", "écologie"),
    ),
    IntentDef(
        canonical="meta_diplome_vs_competences",
        category="meta_question",
        description="Question méta sur la valeur du diplôme vs compétences pratiques : alternance, autodidacte, certifications, signaling.",
        keywords=("diplôme vs compétences", "alternance", "autodidacte", "certification", "signaling"),
    ),
    IntentDef(
        canonical="meta_orientation_internationale",
        category="meta_question",
        description="Étudiant envisage études à l'étranger : Erasmus, USA, UK, Canada, double-diplôme, équivalences, financement.",
        keywords=("études étranger", "Erasmus", "international", "double diplôme", "équivalence"),
    ),
    # ─── profil_non_cadre (5) ───────────────────────────────────────────────
    IntentDef(
        canonical="neuroatypique_haut_potentiel",
        category="profil_non_cadre",
        description="Étudiant neuroatypique (HPI/HPE/TDAH) cherche orientation respectant son fonctionnement : rythme, autonomie, environnement adapté.",
        keywords=("HPI", "HPE", "TDAH", "neuroatypique", "haut potentiel", "autonomie"),
    ),
    IntentDef(
        canonical="dyslexie_dys_orientation",
        category="profil_non_cadre",
        description="Étudiant dys (dyslexie, dyspraxie, dysphasie) cherche formations/débouchés adaptés : aménagements, métiers visuels/manuels.",
        keywords=("dyslexie", "dyspraxie", "dys", "aménagement", "métiers manuels"),
    ),
    IntentDef(
        canonical="handicap_physique_etudes_sup",
        category="profil_non_cadre",
        description="Étudiant en situation de handicap physique : accès campus, aménagements, accompagnement RQTH, métiers compatibles.",
        keywords=("handicap", "RQTH", "campus accessible", "aménagement", "fauteuil"),
    ),
    IntentDef(
        canonical="reconversion_apres_40_ans",
        category="profil_non_cadre",
        description="Personne 40+ ans en reconversion : VAE, formations adultes, reprise d'études, financement Transitions Pro.",
        keywords=("40 ans", "VAE", "reconversion adulte", "reprise études", "Transitions Pro"),
    ),
    IntentDef(
        canonical="reorientation_apres_drom_metropole",
        category="profil_non_cadre",
        description="Étudiant DROM-COM venant en métropole pour études : aides spécifiques (continuité territoriale), logement, intégration.",
        keywords=("DROM", "outre-mer", "continuité territoriale", "métropole", "intégration"),
    ),
)


# Sanity check : 7 catégories × 5 intents = 35
assert len(INTENT_TAXONOMY) == 35, f"Taxonomie attendue 35 intents, got {len(INTENT_TAXONOMY)}"

CATEGORIES = (
    "lyceen_post_bac",
    "etudiant_reorientation",
    "actif_jeune",
    "master_debouches",
    "famille_social",
    "meta_question",
    "profil_non_cadre",
)


# ───────────────────────────── API publique ─────────────────────────────


def get_all_intents() -> tuple[IntentDef, ...]:
    """Retourne la taxonomie complète (35 intents)."""
    return INTENT_TAXONOMY


def get_by_category(category: str) -> list[IntentDef]:
    """Retourne les intents d'une catégorie YAML donnée.

    Returns liste vide si catégorie inconnue (defensive)."""
    if category not in CATEGORIES:
        return []
    return [i for i in INTENT_TAXONOMY if i.category == category]


def find_by_canonical(canonical: str) -> IntentDef | None:
    """Lookup par canonical name. None si inconnu (utile pour
    validation des SOP qui référencent un intent dans leur frontmatter)."""
    for intent in INTENT_TAXONOMY:
        if intent.canonical == canonical:
            return intent
    return None


def list_canonicals() -> list[str]:
    """Liste plate des canonical names (utile pour AnalystAgent enum)."""
    return [i.canonical for i in INTENT_TAXONOMY]


def list_categories() -> list[str]:
    """Liste des 7 catégories YAML."""
    return list(CATEGORIES)
