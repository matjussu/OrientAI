"""Industrialisation génération SOP — Sprint 10 chantier A Phase 3.

Prend la taxonomie 35 intents (`src/rag/intent_taxonomy.py`) et génère
1 SOP par intent via Claude Opus subprocess `claude --print`. Méta-prompt
strict garantit le format :

- Frontmatter YAML 7 champs (id, intent, category, niveau_min, niveau_max, secteur, sources)
- Body Markdown 3 sections (Posture & Empathie / Arbre IF/THEN / Pièges)
- 250-280 mots body strict (cible Matteo "Lost in the middle")
- IF/THEN logique formelle avec 2-3 branches
- Sources réelles citées (ONISEP / CIDJ / ONEPS / France Compétences / etc.)

Modes :
  --all                            Générer toutes les SOP non-déjà-présentes
  --filter-intent <canonical>      Générer 1 seule SOP pour cet intent
  --dry-run-no-subprocess          Mode debug : fake responses sans appel Claude
  --output-dir data/sop_orientation/ (default)

Pattern réutilisé de `generate_golden_qa_v1.py` (Sprint 9-data) :
- subprocess claude --print + retry exponential backoff sur 429
- Stop condition propagation (>10 consecutive 429 → _shutdown_event.set)
- Checkpointing : skip les SOP déjà présentes dans output-dir

Usage typique (post-validation Jarvis) :
  PYTHONPATH=. python3 scripts/generate_sop.py --all --rate-limit-delay 2.0

Coût estimé : 28 intents non encore couverts × ~$2.5-3 = ~$70-85.
ETA wall-clock : ~3-4h en parallel=1 (sage nuit 2 quota).

Spec ordre Jarvis : 2026-04-29-1146-claudette-orientia-sprint10-finalisation-rag-complet (chantier A Phase 3 prep).
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.rag.intent_taxonomy import IntentDef, get_all_intents, find_by_canonical


# Paramètres rate limit / retry (cohérents generate_golden_qa_v1.py)
DEFAULT_TIMEOUT_S = 300
DEFAULT_RATE_LIMIT_DELAY = 2.0
DEFAULT_MAX_RETRIES = 3
RATE_LIMIT_BACKOFF_BASE = 2.0
MAX_CONSECUTIVE_429 = 10

DEFAULT_OUTPUT_DIR = ROOT / "data" / "sop_orientation"

# Cible body strict (Matteo "Lost in the middle"). Marge ±20 mots tolérée
# pour éviter rework si Claude génère 245 ou 305.
TARGET_BODY_MIN = 230
TARGET_BODY_MAX = 320


# Global shutdown event pour propagation stop condition (réutilisé pattern fix bug nuit 1)
_shutdown_event = threading.Event()

_RATE_LIMIT_PATTERNS = [
    re.compile(r"rate[\s_-]?limit", re.IGNORECASE),
    re.compile(r"\b429\b"),
    re.compile(r"too many requests", re.IGNORECASE),
    re.compile(r"\bquota", re.IGNORECASE),
    re.compile(r"\bout of (?:extra )?usage", re.IGNORECASE),
    re.compile(r"\busage limit", re.IGNORECASE),
]


# ────────────────────────────── Datatypes ──────────────────────────────


@dataclass
class GenerateConfig:
    output_dir: Path = DEFAULT_OUTPUT_DIR
    filter_intent: str | None = None
    rate_limit_delay: float = DEFAULT_RATE_LIMIT_DELAY
    max_retries: int = DEFAULT_MAX_RETRIES
    timeout_s: int = DEFAULT_TIMEOUT_S
    model: str = "claude-opus-4-7"
    dry_run_no_subprocess: bool = False


# ────────────────────────────── Méta-prompt strict ──────────────────────────────


def build_sop_prompt(intent: IntentDef) -> str:
    """Construit le méta-prompt Claude pour générer 1 SOP au format strict.

    Le prompt impose :
    - Frontmatter YAML 7 champs (id calculé / intent / category / niveau_min / niveau_max / secteur / sources)
    - 3 sections body (Posture & Empathie / Arbre IF/THEN / Pièges à éviter)
    - 250-280 mots body strict (target Matteo Lost in the middle)
    - IF/THEN logique formelle 2-3 branches
    - Sources réelles citées
    - Pas de chiffres précis non sourcés (cohérent prompt v3.1 anti-hallu Q&A Golden)
    """
    sid = f"sop-{intent.canonical.replace('_', '-')}"
    keywords_str = ", ".join(intent.keywords)

    return f"""Tu es expert orientation France 2026, conseiller bienveillant et pragmatique. Tu rédiges UNE Standard Operating Procedure (SOP) qui servira de méthode de raisonnement à un autre LLM (Mistral) pour traiter les questions correspondant à l'intent ci-dessous.

## INTENT À COUVRIR

Canonical : `{intent.canonical}`
Catégorie : `{intent.category}`
Description : {intent.description}
Mots-clés : {keywords_str}

## FORMAT STRICT OBLIGATOIRE

### Frontmatter YAML (7 champs exactement)

```yaml
---
id: {sid}
intent: {intent.canonical}
category: {intent.category}
niveau_min: <int 0-6 OU null si SOP générique applicable tous niveaux>
niveau_max: <int 0-6 OU null>
secteur: [<liste secteurs canoniques applicables, ex: droit / juridique / sciences_humaines>]
sources: ["<source réelle 1>", "<source réelle 2>", "<source réelle 3>"]
---
```

Sources autorisées (réelles uniquement) : ONISEP / CIDJ / France Compétences / France Travail / Pôle Emploi / Service Civique / Erasmus+ / Transitions Pro / INETOP / Parcoursup / Studyrama / témoignages institutionnels documentés.

### Body Markdown — 3 sections OBLIGATOIRES

```markdown
## Posture & Empathie

[2-4 phrases. Reconnaissance émotion / situation. Posture conseiller. NE PAS minimiser ni dramatiser. Reformuler ce qui est en jeu pour identifier l'angle réel — quelles 2-3 causes/sous-cas mènent à recommandations différentes.]

## Arbre IF/THEN

**IF** [condition 1, sous-cas le plus fréquent] :
- THEN [action concrète 1, recommandation factuelle]
- THEN [action 2]
- THEN [action 3 si pertinent]

**IF** [condition 2, autre sous-cas] :
- THEN [actions différenciées]
- THEN [...]

**IF** [condition 3, edge case important] :
- THEN [actions]

### Pièges à éviter

- **[Anti-pattern 1]** : [explication courte pourquoi piège]
- **[Anti-pattern 2]** : [...]
- **[Anti-pattern 3]** : [...]
- **[Anti-pattern 4]** : [...]
```

## CONTRAINTES STRICTES

### Longueur body
- Cible : **250-280 mots** dans le body Markdown (HORS frontmatter YAML)
- Tolérance : 230-320 mots. En dehors → reformulation requise.

### Anti-hallucination chiffrée (cohérent prompt v3.1 Sprint 9-data)
JAMAIS de chiffres précis non sourcés explicitement :
- INTERDIT : taux d'admission précis, salaires précis, dates de concours précises, nombres de places précis, frais précis
- AUTORISÉ : statistiques publiques sourcées (ex "~30% changent de filière selon CIDJ"), fourchettes ordre de grandeur ("frais 8-12k€/an école privée"), termes qualitatifs ("très sélectif", "places limitées", "bonne insertion documentée")

### IF/THEN logique formelle
- 2-3 branches IF distinctes (sous-cas mutuellement exclusifs ou complémentaires)
- 2-3 actions THEN concrètes par branche (verbe d'action : "explorer", "demander", "ne PAS recommander", "encourager", "vérifier")
- Pattern markdown stable : `**IF** condition :` puis bullets `- THEN action`

### Pièges à éviter
- 3-5 anti-patterns concrets, actionnables, avec explication courte
- Pattern : `- **[Titre piège]** : [explication piège]`
- Couvrir les erreurs typiques de conseil (orientation prescriptive, école privée sans finance, urgence forcée, méconnaissance dispositifs sociaux)

### Frontmatter
- `id` exactement : `{sid}`
- `intent` exactement : `{intent.canonical}`
- `category` exactement : `{intent.category}`
- `niveau_min`/`niveau_max` : int 0-6 (Bac+N) ou null pour SOP générique
- `secteur` : liste secteurs canoniques (informatique / data_science / cybersecurite / ingenierie / industriel / sante / droit / juridique / commerce / finance / economie / lettres / humanites / sciences_humaines / psychologie / sociologie / sport / education / enseignement / tourisme / hotellerie / services / agriculture / vivant / art / design / sciences / recherche / langues / communication / medical / securite). Tableau vide `[]` si SOP générique tous secteurs (cas meta_question).

## OUTPUT

Réponds UNIQUEMENT avec le contenu du fichier .md complet (frontmatter + body). PAS de préambule, PAS de markdown autour, PAS d'explication. Le résultat doit être directement écrivable comme `data/sop_orientation/{sid}.md`.

GO."""


# ────────────────────────────── Subprocess wrapper ──────────────────────────────


def is_rate_limit_error(stderr: str, stdout: str) -> bool:
    for text in (stderr or "", stdout or ""):
        for pattern in _RATE_LIMIT_PATTERNS:
            if pattern.search(text):
                return True
    return False


def call_claude_subprocess(
    prompt: str, model: str = "claude-opus-4-7", timeout_s: int = DEFAULT_TIMEOUT_S,
) -> tuple[str, str, int]:
    """Invoque `claude --print` subprocess. Retourne (stdout, stderr, returncode)."""
    cmd = ["claude", "--print", "--model", model, prompt]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_s)
        return result.stdout.strip(), result.stderr.strip(), result.returncode
    except subprocess.TimeoutExpired:
        return "", f"timeout after {timeout_s}s", -1
    except FileNotFoundError:
        return "", "claude CLI not found in PATH", -2


def _fake_sop_response_for_debug(intent: IntentDef) -> str:
    """Fake response pour --dry-run-no-subprocess (CI/tests).

    Génère une SOP au format compliant minimal pour valider le parser
    + la validation post-génération sans appel Claude réel.
    Body ciblé ~250 mots (centre du range 230-320).
    """
    sid = f"sop-{intent.canonical.replace('_', '-')}"
    return f"""---
id: {sid}
intent: {intent.canonical}
category: {intent.category}
niveau_min: 1
niveau_max: 5
secteur: [services]
sources: ["ONISEP 2026", "CIDJ 2025", "France Compétences 2026"]
---

## Posture & Empathie

Fake posture pour dry-run debug — texte généré sans appel Claude réel pour valider le parser et le validator. Reconnaissance situation user, posture conseiller bienveillant et pragmatique. Reformuler avec l'utilisateur ce qui est en jeu pour identifier l'angle réel de la question — différencier 2-3 sous-cas qui mènent à des recommandations distinctes. Ne pas minimiser le ressenti ni dramatiser la situation. Identifier ce qui appartient au contexte personnel versus aux contraintes externes (famille, école, finance).

## Arbre IF/THEN

**IF** condition typique 1 (situation standard du sous-cas le plus fréquent) :
- THEN action concrète 1 — exploration précise de la voie principale
- THEN action concrète 2 — vérification critères admissibilité et finances
- THEN ne PAS recommander piège typique sans évaluation préalable

**IF** condition typique 2 (sous-cas alternatif courant) :
- THEN exploration différenciée vers voie secondaire pertinente
- THEN encourager prise de recul, journées portes ouvertes, immersion terrain
- THEN vérifier prérequis et accompagnement disponible (CIO/SUIO)

**IF** condition typique 3 (edge case important) :
- THEN action spécialisée pour le profil atypique identifié
- THEN évoquer dispositif spécifique sourcé (Transitions Pro, CPF, CROUS)

### Pièges à éviter

- **Imposer une voie unique** : l'orientation est plurielle, profils différents demandent méthodes différentes (pragmatique vs intuitif).
- **Sous-estimer dispositifs sociaux** : bourses CROUS, aides régionales, Transitions Pro souvent ignorés alors qu'ils débloquent.
- **Précipiter le choix** : un projet murit en semaines/mois, pas en une conversation. Encourager itérations.
- **Oublier la dimension émotionnelle** : conseil purement factuel sans empathie ne fonctionne pas en orientation.
"""


def call_claude_with_retry(
    prompt: str, cfg: GenerateConfig,
) -> str:
    """Subprocess avec backoff exponentiel sur 429. Pattern fix bug stop condition Sprint 9-data."""
    if cfg.dry_run_no_subprocess:
        # Pas d'intent ici, on retourne le fake générique. Les call-sites
        # qui veulent un fake spécifique passent par _fake_sop_response_for_debug.
        return ""  # fallback géré par caller pour dry-run

    consecutive_429 = 0
    for attempt in range(cfg.max_retries + 1):
        if _shutdown_event.is_set():
            raise RuntimeError("shutdown signal received")

        stdout, stderr, rc = call_claude_subprocess(
            prompt, model=cfg.model, timeout_s=cfg.timeout_s,
        )

        if rc == 0 and stdout:
            time.sleep(cfg.rate_limit_delay)
            return stdout

        if is_rate_limit_error(stderr, stdout):
            consecutive_429 += 1
            if consecutive_429 > MAX_CONSECUTIVE_429:
                _shutdown_event.set()
                raise RuntimeError(
                    f"Stop condition: {consecutive_429} consecutive 429 — abort"
                )
            backoff = (RATE_LIMIT_BACKOFF_BASE ** attempt) + cfg.rate_limit_delay
            print(f"  ⚠️  429 detected, backoff {backoff:.1f}s (consecutive={consecutive_429})", flush=True)
            time.sleep(backoff)
            continue

        if attempt < cfg.max_retries:
            time.sleep(cfg.rate_limit_delay * (attempt + 1))
            continue
        raise RuntimeError(f"claude --print failed after {cfg.max_retries} retries (rc={rc}): {(stderr or stdout)[:300]}")

    raise RuntimeError("call_claude_with_retry: unreachable")


# ────────────────────────────── Validation post-génération ──────────────────────────────


@dataclass
class ValidationResult:
    valid: bool
    body_word_count: int
    has_frontmatter: bool
    has_3_sections: bool
    has_if_then_pattern: bool
    has_pieges_section: bool
    intent_matches: bool
    errors: list[str]


_FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n(.*)$", re.DOTALL)


def validate_sop_output(text: str, intent: IntentDef) -> ValidationResult:
    """Vérifie que l'output Claude respecte le format strict.

    Tests :
    - Frontmatter YAML présent
    - Body 250-280 mots (tolérance 230-320)
    - 3 sections présentes (Posture & Empathie / Arbre IF/THEN / Pièges)
    - Pattern `**IF**` `- THEN` présent
    - Frontmatter `intent:` matche le canonical input
    """
    errors: list[str] = []

    m = _FRONTMATTER_RE.match(text)
    has_frontmatter = m is not None
    if not has_frontmatter:
        errors.append("Frontmatter YAML manquant ou mal formé")
        return ValidationResult(
            valid=False, body_word_count=0, has_frontmatter=False,
            has_3_sections=False, has_if_then_pattern=False, has_pieges_section=False,
            intent_matches=False, errors=errors,
        )

    front_text, body = m.group(1), m.group(2).strip()
    body_word_count = len(body.split())

    has_posture = "Posture" in body and "Empathie" in body
    has_ifthen = "Arbre IF/THEN" in body or "IF/THEN" in body
    has_pieges = "Pièges" in body or "à éviter" in body
    has_3_sections = has_posture and has_ifthen and has_pieges
    if not has_3_sections:
        missing = []
        if not has_posture:
            missing.append("Posture & Empathie")
        if not has_ifthen:
            missing.append("Arbre IF/THEN")
        if not has_pieges:
            missing.append("Pièges")
        errors.append(f"Sections manquantes : {', '.join(missing)}")

    if_then_pattern = re.search(r"\*\*IF\*\*[^\n]*\n.*?- *THEN", body, re.DOTALL)
    has_if_then_pattern = if_then_pattern is not None
    if not has_if_then_pattern:
        errors.append("Pattern `**IF** ... - THEN` introuvable")

    if not (TARGET_BODY_MIN <= body_word_count <= TARGET_BODY_MAX):
        errors.append(
            f"Body word count {body_word_count} hors range [{TARGET_BODY_MIN}-{TARGET_BODY_MAX}]"
        )

    intent_matches = f"intent: {intent.canonical}" in front_text
    if not intent_matches:
        errors.append(f"Frontmatter `intent: {intent.canonical}` absent")

    valid = (
        has_frontmatter and has_3_sections and has_if_then_pattern
        and TARGET_BODY_MIN <= body_word_count <= TARGET_BODY_MAX
        and intent_matches
    )

    return ValidationResult(
        valid=valid, body_word_count=body_word_count,
        has_frontmatter=has_frontmatter, has_3_sections=has_3_sections,
        has_if_then_pattern=has_if_then_pattern, has_pieges_section=has_pieges,
        intent_matches=intent_matches, errors=errors,
    )


# ────────────────────────────── Main orchestration ──────────────────────────────


def select_intents_to_generate(cfg: GenerateConfig) -> list[IntentDef]:
    """Filtre les intents à traiter selon --filter-intent + checkpointing."""
    if cfg.filter_intent:
        intent = find_by_canonical(cfg.filter_intent)
        if intent is None:
            print(f"⚠️  Intent '{cfg.filter_intent}' inconnu dans la taxonomie")
            return []
        return [intent]

    # Mode --all : toutes les intents non encore présentes dans output_dir
    all_intents = list(get_all_intents())
    existing_ids = {p.stem for p in cfg.output_dir.glob("sop-*.md")}
    todo = []
    for intent in all_intents:
        sid = f"sop-{intent.canonical.replace('_', '-')}"
        if sid in existing_ids:
            continue
        todo.append(intent)
    return todo


def generate_one_sop(intent: IntentDef, cfg: GenerateConfig) -> dict:
    """Génère 1 SOP pour l'intent donné. Retourne un dict log structuré."""
    sid = f"sop-{intent.canonical.replace('_', '-')}"
    out_path = cfg.output_dir / f"{sid}.md"

    log: dict = {
        "intent": intent.canonical, "category": intent.category,
        "id": sid, "out_path": str(out_path),
        "status": "pending", "validation": None, "error": None,
    }

    try:
        if cfg.dry_run_no_subprocess:
            text = _fake_sop_response_for_debug(intent)
        else:
            prompt = build_sop_prompt(intent)
            text = call_claude_with_retry(prompt, cfg)

        validation = validate_sop_output(text, intent)
        log["validation"] = {
            "valid": validation.valid,
            "body_word_count": validation.body_word_count,
            "errors": validation.errors,
        }

        if not validation.valid:
            log["status"] = "invalid"
            log["error"] = f"Validation échouée : {'; '.join(validation.errors)}"
            return log

        # Écriture
        cfg.output_dir.mkdir(parents=True, exist_ok=True)
        out_path.write_text(text, encoding="utf-8")
        log["status"] = "ok"
    except Exception as e:
        log["status"] = "error"
        log["error"] = f"{type(e).__name__}: {e}"

    return log


def parse_cli() -> GenerateConfig:
    p = argparse.ArgumentParser(description="Industrialisation génération SOP — Sprint 10 chantier A.")
    p.add_argument("--all", action="store_true", help="Générer toutes les SOP non-déjà-présentes")
    p.add_argument("--filter-intent", type=str, default=None, help="Générer 1 SOP pour cet intent canonical")
    p.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    p.add_argument("--rate-limit-delay", type=float, default=DEFAULT_RATE_LIMIT_DELAY)
    p.add_argument("--max-retries", type=int, default=DEFAULT_MAX_RETRIES)
    p.add_argument("--timeout-s", type=int, default=DEFAULT_TIMEOUT_S)
    p.add_argument("--model", type=str, default="claude-opus-4-7")
    p.add_argument("--dry-run-no-subprocess", action="store_true",
                   help="Debug : fake responses sans appel Claude")
    args = p.parse_args()

    if not args.all and not args.filter_intent:
        p.error("Précise --all OU --filter-intent <canonical>")

    return GenerateConfig(
        output_dir=args.output_dir,
        filter_intent=args.filter_intent,
        rate_limit_delay=args.rate_limit_delay,
        max_retries=args.max_retries,
        timeout_s=args.timeout_s,
        model=args.model,
        dry_run_no_subprocess=args.dry_run_no_subprocess,
    )


def main() -> int:
    cfg = parse_cli()
    intents = select_intents_to_generate(cfg)

    print(f"==> generate_sop.py")
    print(f"    output_dir : {cfg.output_dir}")
    print(f"    rate_limit_delay : {cfg.rate_limit_delay}s, max_retries : {cfg.max_retries}")
    print(f"    model : {cfg.model}")
    if cfg.dry_run_no_subprocess:
        print("    ⚠️  --dry-run-no-subprocess : fake responses, no API calls")
    print(f"    intents à générer : {len(intents)}")
    print()

    if not intents:
        print("==> Rien à faire (toutes les SOP déjà présentes ou intent inconnu).")
        return 0

    counts = {"ok": 0, "invalid": 0, "error": 0}
    t_start = time.time()

    for i, intent in enumerate(intents, 1):
        print(f"[{i}/{len(intents)}] Generating SOP for `{intent.canonical}` (cat={intent.category})...", flush=True)
        log = generate_one_sop(intent, cfg)
        counts[log["status"]] = counts.get(log["status"], 0) + 1

        if log["status"] == "ok":
            v = log["validation"]
            print(f"    ✅ ok — body {v['body_word_count']} mots, written to {log['out_path']}", flush=True)
        elif log["status"] == "invalid":
            print(f"    ❌ invalid : {log['error']}", flush=True)
        else:
            print(f"    💥 error : {log['error']}", flush=True)
            if _shutdown_event.is_set():
                print("==> Shutdown event détecté, abort", flush=True)
                break

    elapsed = time.time() - t_start
    print(f"\n==> DONE. Elapsed: {elapsed/60:.1f} min")
    print(f"    Counts : {counts}")
    return 0 if counts["ok"] == len(intents) else 2


if __name__ == "__main__":
    raise SystemExit(main())
