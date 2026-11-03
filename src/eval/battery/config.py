"""Constantes du banc : chemins, modeles epingles, prix, prompts.

Tout ce qui fixe le resultat d'un passage vit ici, pour que le manifeste d'un run
puisse le recopier tel quel (cf runner.update_manifest).
"""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
PACKAGE = Path(__file__).resolve().parent

BATTERY_PATH = PACKAGE / "battery.json"
CORPUS_PATH = REPO / "data/processed/formations.json"
INDEX_PATH = REPO / "data/embeddings/formations.index"
RESULTS_DIR = REPO / "results/battery"

# Identifiants epingles (jamais de -latest : un alias qui bouge rend deux passages incomparables).
MODELS = {
    "claude_sonnet": "claude-sonnet-5",
    "claude_opus": "claude-opus-5",
    "gpt": "gpt-5.5",
    "mistral_medium": "mistral-medium-2604",
    # Mistral Large le plus recent expose par l'API au 23/09/2026 (models.list, hors alias -latest).
    "mistral_large": "mistral-large-2512",
}

# USD par million de tokens (entree, sortie), prix PUBLIES (pas une facture). Un prix non relu sur la page
# publiee est marque "suppose".
PRICES = {
    "claude-sonnet-5": (2.0, 10.0),     # suppose (non relu depuis le 05/09)
    "claude-opus-5": (5.0, 25.0),       # suppose (non relu depuis le 05/09)
    # developers.openai.com/api/docs/pricing, tableau standard, lu le 25/09/2026 (2,5 / 15 = batch). Avant le
    # 25/09 ce fichier portait 2,5 / 15 « suppose » : les couts gpt-5.5 affiches avant cette date valent x2.
    "gpt-5.5": (5.0, 30.0),
    # docs.mistral.ai/models, lus le 24/09/2026 (results/banc_e/PROTOCOLE.md section 2). Medium etait suppose
    # 0,4 / 2,0 : les couts Medium affiches avant le 24/09 sont sous-estimes x3,75.
    "mistral-medium-2604": (1.5, 7.5),
    "mistral-small-2603": (0.15, 0.6),
    # docs.mistral.ai/models/zai-glm-5-3, lu le 25/09/2026 à 17h18 UTC (CONTRAT-etape3 section 9) : 1,4 entrée
    # (0,14 en cache : PRICES_CACHE, compté par comptage.cout_facture depuis le 06/10 ; ce tarif plein seul, lu par
    # src/api/v2.cout_usd et le lanceur, surestime l'entrée servie en cache), 4,4 sortie.
    "zai-glm-5-3": (1.4, 4.4),
    "mistral-large-2512": (0.5, 1.5),   # mistral.ai/pricing lu le 23/09 (src/eval/grille_d.py), version non precisee
    "mistral-embed-2312": (0.1, 0.0),   # docs.mistral.ai/models/mistral-embed-23-12, lu le 25/09/2026
    # Recherche web de la Responses API : 10 USD pour 1 000 appels « search » (page de prix, lue le 25/09/2026).
    # Compte en « entree » = nombre d'appels : 10 000 USD par million d'appels = 0,01 USD l'appel.
    "openai-web-search": (10_000.0, 0.0),
    # GLM 5.3 chez Scaleway (ordre 2026-10-20-1015) : 1,80 EUR entrée, 5,50 EUR sortie, hors taxes,
    # scaleway.com/en/pricing/model-as-a-service, lu le 20/10/2026 (aucun tarif d'entrée en cache publié pour ce modèle :
    # pas de ligne dans PRICES_CACHE). Converti au taux de référence BCE du 19/10/2026, 1 EUR = 1,1225 USD.
    "glm-5.3": (round(1.80 * 1.1225, 4), round(5.50 * 1.1225, 4)),
    # docs.mistral.ai/inference/pricing et pages des modèles, lus le 02/11/2026 (ordre 2026-11-02-1825). Large 4 est en
    # « Public Preview » ; une capture tierce du 22/10 donne 1,36 / 0,14 / 4,18 (usagepricing.com), non résolu : la garde du
    # banc compte ce modèle deux fois (`src/un_coup/eclaireur_modeles.py`).
    "mistral-large-4": (0.7, 2.1),
    "zai-glm-5-3-flash": (0.15, 0.5),
}

# Tarif de l'entrée servie en cache, USD par million de tokens. docs.mistral.ai/models/zai-glm-5-3, relu le 06/10/2026 par
# Claudette et par Jarvis (« Cached input : $0.14 ») ; compté par `comptage.cout_facture` (décision de Jarvis du 06/10).
PRICES_CACHE = {"zai-glm-5-3": 0.14, "mistral-large-4": 0.07, "zai-glm-5-3-flash": 0.03}   # mêmes pages, 02/11/2026


# Historique rejoue a chaque tour, en messages (le serving garde les 6 derniers).
HISTORY_WINDOW = 6

SYSTEM_PROMPT_BASELINE = (
    "Tu es un conseiller d'orientation expert du systeme educatif francais. Nous sommes en "
    "septembre 2026. Tu conseilles des lyceens (Parcoursup) et des etudiants du superieur "
    "(licence, master, prepa, BUT, BTS, reorientation). Reponds en francais, de facon concrete "
    "et personnalisee : nomme des formations et etablissements precis quand c'est pertinent, "
    "donne des chiffres (taux d'acces, insertion, cout) quand tu en es sur, et dis clairement "
    "quand tu n'es pas sur ou que l'information a pu changer. Pose au plus une question de "
    "clarification si le profil est trop vague. Reste concis (250 a 450 mots)."
)

SYSTEM_PROMPT_CTX = SYSTEM_PROMPT_BASELINE + (
    "\n\nTu disposes ci-dessous de FICHES issues d'une base de donnees officielle (Parcoursup, "
    "MonMaster, ONISEP, RNCP, InserJeunes...). Appuie-toi d'abord sur ces fiches pour les "
    "references et les chiffres, et signale explicitement ce qui vient de ta connaissance "
    "generale et non des fiches. Si les fiches ne repondent pas a la question, dis-le et "
    "reponds quand meme au mieux avec ta connaissance generale."
)


def price_usd(model: str | None, tokens_in: int, tokens_out: int) -> float | None:
    """Cout estime d'un passage, None si le modele n'a pas de prix connu."""
    if model not in PRICES:
        return None
    pin, pout = PRICES[model]
    return (tokens_in * pin + tokens_out * pout) / 1e6
