"""Sprint 12 — Bench Mistral Large vs Medium en gen finale.

Objectif : tester si le bottleneck performance d'`our_rag_enriched` est le modèle
de génération finale (Mistral Medium) plutôt que l'architecture RAG. Variable
isolée : seule `OrientIAPipeline.model` change entre les 2 systèmes (corpus,
prompt, metadata filter, Q&A Golden, rerank, MMR, intent classifier — TOUS
identiques).

## Hypothèses testées

- **H1 (GO Large)** : `Δ Claude rubric > +1.5 cumul` sur 30q (>3×stdev = signal robuste)
  → Mistral Large est le bottleneck, fix recommandé sur tout le pipeline
- **H0 (NO-GO)** : `Δ < +0.5` → modèle pas le bottleneck, problème ailleurs
  (architecture, données, fine-tuning RAFT future)
- **Signal médiocre** : `0.5 ≤ Δ < 1.5` → flag honnête, n=30 insuffisant pour trancher

## Méthodologie ROBUSTE (Apprentissage #15 appliqué)

- **N=30 questions** test set hold-out (vs n=10 v1+v2+Test 1 sprint 12 axe 2 = bruit dominant)
- **3 juges cross-vendor** :
  - Claude Sonnet 4.5 (`src/eval/judge.py` v1 rubric 6 critères × 3pts = /18)
  - GPT-4o (`src/eval/judge_openai.py`)
  - Claude Haiku 4.5 fact-check (`src/eval/run_haiku_factcheck.py` v3 vérifiabilité)
- **κ inter-judge mesuré** (cohérence entre Claude Sonnet et GPT-4o sur le rubric)
- **Métriques** :
  - Rubric standard 6 critères × 3pts = /18 (Claude + GPT-4o)
  - Vérifiabilité factuelle (Haiku) : ratio claims `verified_*` vs `unverified`
  - Latence avg per query
  - Coût per query

## Coût estimé

- 30 q × 2 systems × Mistral medium gen ($0.005) = $0.30
- 30 q × 2 systems × Mistral large gen ($0.025 réel ≈ 5× medium) = $1.50 (uniquement large system)
- Mistral embed retrieval : ~$0.10
- 30 q × Claude Sonnet judge (n=2 labels) ~$0.012 × 0.67 = $0.24
- 30 q × GPT-4o judge ~$0.020 × 0.67 = $0.40
- 30 q × Haiku factcheck (×2 labels) ~$0.003 × 2 = $0.18
- **Total estimé : ~$2.62** (vs budget $30-50 plan, économie via API moderne)
- ETA : ~30-45 min wall-clock (genérations parallèles via parallel_apply pas mises en place — séquentiel)

## Usage

    PYTHONPATH=. python3 scripts/bench_sprint12_mistral_large_vs_medium.py

Plan ordre : 2026-05-02-1239-claudette-orientia-sprint12-bench-mistral-large-vs-medium.
"""
from __future__ import annotations

import json
import math
import statistics
import sys
import time
from pathlib import Path

from anthropic import Anthropic
from mistralai.client import Mistral

from src.config import load_config
from src.eval.judge import judge_all
from src.eval.judge_openai import judge_all_openai
from src.eval.rate_limit import RateLimiter
from src.eval.run_haiku_factcheck import run_haiku_factcheck
from src.eval.systems import OurRagSystem
from src.rag.pipeline import OrientIAPipeline


ROOT = Path(__file__).resolve().parents[1]

# --- Sources ---
QUESTIONS_PATH = ROOT / "src" / "eval" / "questions.json"
LEGACY_FICHES_PATH = ROOT / "data" / "processed" / "formations_unified.json"
LEGACY_INDEX_PATH = ROOT / "data" / "embeddings" / "formations_unified.index"
GOLDEN_QA_INDEX_PATH = ROOT / "data" / "embeddings" / "golden_qa.index"
GOLDEN_QA_META_PATH = ROOT / "data" / "processed" / "golden_qa_meta.json"

# --- Output ---
OUTPUT_DIR = ROOT / "results" / "bench_sprint12_mistral_large_vs_medium"
RESPONSES_PATH = OUTPUT_DIR / "responses_blind.json"
SCORES_CLAUDE_PATH = OUTPUT_DIR / "scores_claude.json"
SCORES_GPT4O_PATH = OUTPUT_DIR / "scores_gpt4o.json"
HAIKU_FACTCHECK_PATH = OUTPUT_DIR / "haiku_factcheck.json"
LATENCY_PATH = OUTPUT_DIR / "latency.json"
VERDICT_PATH = OUTPUT_DIR / "verdict.json"

# --- Config ---
N_QUESTIONS = 30
SPLIT_FILTER = "test"  # hold-out only
OPENAI_JUDGE_RPM = 12
SYSTEMS_LABELS = ["our_rag_enriched_medium", "our_rag_enriched_large"]

# --- Critères verdict ---
DELTA_GO = 1.5      # Δ rubric Claude cumul (sum 30q) > 1.5 = GO Large
DELTA_NO_GO = 0.5   # Δ < 0.5 = NO-GO Large


# ============================================================================
# 1. Loading
# ============================================================================


def load_hold_out_questions(n: int = N_QUESTIONS) -> list[dict]:
    """Pioche les N premières questions split=test triées par id (reproductible)."""
    with QUESTIONS_PATH.open("r", encoding="utf-8") as f:
        data = json.load(f)
    qs = [q for q in data["questions"] if q.get("split") == SPLIT_FILTER]
    qs_sorted = sorted(qs, key=lambda q: q["id"])
    selected = qs_sorted[:n]
    print(f"Loaded {len(selected)} hold-out questions (split={SPLIT_FILTER})")
    return selected


# ============================================================================
# 2. Build systems
# ============================================================================


def build_pipeline(client: Mistral, model: str) -> OrientIAPipeline:
    """OrientIAPipeline canonical config (rerank + MMR + intent + golden_qa)
    avec model paramétré pour gen finale."""
    print(f"  Loading legacy fiches : {LEGACY_FICHES_PATH}")
    with LEGACY_FICHES_PATH.open("r", encoding="utf-8") as f:
        fiches = json.load(f)
    print(f"    {len(fiches):,} fiches")

    pipeline = OrientIAPipeline(
        client=client,
        fiches=fiches,
        model=model,
        use_metadata_filter=True,
        use_golden_qa=GOLDEN_QA_INDEX_PATH.exists(),
        golden_qa_index_path=str(GOLDEN_QA_INDEX_PATH) if GOLDEN_QA_INDEX_PATH.exists() else None,
        golden_qa_meta_path=str(GOLDEN_QA_META_PATH) if GOLDEN_QA_META_PATH.exists() else None,
    )
    pipeline.load_index_from(str(LEGACY_INDEX_PATH))
    print(f"    index ntotal={pipeline.index.ntotal:,}, dim={pipeline.index.d}")
    return pipeline


def build_systems(client: Mistral) -> dict[str, OurRagSystem]:
    print("\n==> Building system: our_rag_enriched_medium (mistral-medium-latest)")
    medium_pipeline = build_pipeline(client, model="mistral-medium-latest")
    medium = OurRagSystem(medium_pipeline, name="our_rag_enriched_medium")

    print("\n==> Building system: our_rag_enriched_large (mistral-large-latest)")
    large_pipeline = build_pipeline(client, model="mistral-large-latest")
    large = OurRagSystem(large_pipeline, name="our_rag_enriched_large")

    return {medium.name: medium, large.name: large}


# ============================================================================
# 3. Generate responses + latency tracking
# ============================================================================


def generate_responses(
    questions: list[dict],
    systems: dict[str, OurRagSystem],
    save_path: Path,
    latency_path: Path,
) -> tuple[list[dict], dict]:
    """Génère responses + track latency par (qid, system).

    Returns:
        responses_blind : format judge_all-compatible
        latency : {qid: {system_label: elapsed_s}}
    """
    save_path.parent.mkdir(parents=True, exist_ok=True)

    # Resume from existing
    responses: list[dict] = []
    done_ids: set[str] = set()
    if save_path.exists():
        try:
            responses = json.loads(save_path.read_text(encoding="utf-8"))
            done_ids = {e["id"] for e in responses}
            print(f"\n==> Resuming responses : {len(done_ids)} questions déjà générées, skip")
        except Exception as e:
            print(f"   (parse fail {save_path}: {e} — fresh)")

    latency: dict[str, dict[str, float]] = {}
    if latency_path.exists():
        try:
            latency = json.loads(latency_path.read_text(encoding="utf-8"))
        except Exception:
            pass

    labels = sorted(systems.keys())

    for q in questions:
        if q["id"] in done_ids:
            continue
        print(f"\n==> Generating Q={q['id']} [{q.get('category','?')}] : {q['text'][:60]}...")
        answers: dict[str, str] = {}
        q_latency: dict[str, float] = {}
        for label in labels:
            sys_obj = systems[label]
            t0 = time.time()
            try:
                ans = sys_obj.answer(q["id"], q["text"])
            except Exception as e:
                ans = f"[ERROR {type(e).__name__}: {e}]"
            elapsed = time.time() - t0
            q_latency[label] = elapsed
            print(f"    {label}: {elapsed:.1f}s, {len(ans)} chars")
            answers[label] = ans

        responses.append({
            "id": q["id"],
            "category": q.get("category", ""),
            "text": q["text"],
            "answers": answers,
        })
        latency[q["id"]] = q_latency
        save_path.write_text(json.dumps(responses, ensure_ascii=False, indent=2), encoding="utf-8")
        latency_path.write_text(json.dumps(latency, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"\n==> Wrote responses → {save_path}")
    print(f"==> Wrote latency → {latency_path}")
    return responses, latency


# ============================================================================
# 4. Multi-judge orchestration
# ============================================================================


def run_multi_judge(
    responses: list[dict],
    cfg,
    out_dir: Path,
) -> tuple[list[dict], list[dict], list[dict]]:
    """Lance Claude Sonnet + GPT-4o + Haiku factcheck. Retourne 3 listes."""
    out_dir.mkdir(parents=True, exist_ok=True)

    print("\n==> Claude Sonnet 4.5 judge…")
    anthropic = Anthropic(api_key=cfg.anthropic_api_key, timeout=120.0)
    scores_claude = judge_all(anthropic, responses, save_path=SCORES_CLAUDE_PATH)
    print(f"    → {SCORES_CLAUDE_PATH}")

    print("\n==> GPT-4o judge…")
    if not cfg.openai_api_key:
        print("    ⚠️  OPENAI_API_KEY absent — skip GPT-4o judge")
        scores_gpt4o = []
    else:
        from openai import OpenAI
        openai_client = OpenAI(api_key=cfg.openai_api_key, timeout=120.0)
        limiter = RateLimiter(max_per_minute=OPENAI_JUDGE_RPM)
        scores_gpt4o = judge_all_openai(openai_client, responses, rate_limiter=limiter, save_path=SCORES_GPT4O_PATH)
        print(f"    → {SCORES_GPT4O_PATH}")

    print("\n==> Claude Haiku 4.5 fact-check…")
    haiku_results = run_haiku_factcheck(anthropic, responses, save_path=HAIKU_FACTCHECK_PATH)
    print(f"    → {HAIKU_FACTCHECK_PATH}")

    return scores_claude, scores_gpt4o, haiku_results


# ============================================================================
# 5. κ inter-judge (Cohen's kappa simplifié sur "win" categorical)
# ============================================================================


def _extract_total(entry: dict, label: str) -> int | None:
    s = entry.get("scores", {}).get(label)
    if not isinstance(s, dict):
        return None
    return s.get("total") or s.get("score_total")


def compute_inter_judge_agreement(
    scores_claude: list[dict],
    scores_gpt4o: list[dict],
    labels: list[str],
) -> dict:
    """Calcule l'agreement inter-judge sur le winner par question.

    Méthodologie : pour chaque question, déterminer le "winner" (label avec
    score_total max) côté Claude et côté GPT-4o. Compter le pct d'accord
    (Claude winner == GPT-4o winner).

    Cohen's kappa serait approprié pour un classifier binaire ; ici on a
    2 labels (binaire effectif). On computes :
    - agreement_pct : % accord brut
    - cohen_kappa : kappa (corrigé du hasard)
    """
    if not scores_gpt4o:
        return {"agreement_pct": None, "cohen_kappa": None, "n": 0, "note": "GPT-4o skip"}

    by_id_claude = {e["id"]: e for e in scores_claude}
    by_id_gpt = {e["id"]: e for e in scores_gpt4o}
    common_ids = set(by_id_claude) & set(by_id_gpt)

    def winner(entry):
        scores = {l: _extract_total(entry, l) for l in labels}
        scores = {l: v for l, v in scores.items() if v is not None}
        if not scores:
            return None
        return max(scores, key=scores.get)

    agreements = 0
    total = 0
    contingency = {l: {l2: 0 for l2 in labels} for l in labels}
    for qid in sorted(common_ids):
        wc = winner(by_id_claude[qid])
        wg = winner(by_id_gpt[qid])
        if wc is None or wg is None:
            continue
        total += 1
        if wc == wg:
            agreements += 1
        contingency[wc][wg] += 1

    if total == 0:
        return {"agreement_pct": None, "cohen_kappa": None, "n": 0}

    agreement_pct = agreements / total

    # Cohen's kappa
    p_e = 0.0
    for l in labels:
        marg_claude = sum(contingency[l].values()) / total
        marg_gpt = sum(contingency[l2][l] for l2 in labels) / total
        p_e += marg_claude * marg_gpt
    kappa = (agreement_pct - p_e) / (1 - p_e) if p_e < 1 else None

    return {
        "agreement_pct": round(agreement_pct, 3),
        "cohen_kappa": round(kappa, 3) if kappa is not None else None,
        "n": total,
        "contingency": contingency,
    }


# ============================================================================
# 6. Compute verdict
# ============================================================================


def compute_verdict(
    scores_claude: list[dict],
    scores_gpt4o: list[dict],
    haiku: list[dict],
    latency: dict,
) -> dict:
    labels = SYSTEMS_LABELS
    medium_label = labels[0]
    large_label = labels[1]

    # Rubric totals per question (Claude)
    per_q_claude = []
    for entry in scores_claude:
        med = _extract_total(entry, medium_label)
        lar = _extract_total(entry, large_label)
        per_q_claude.append({
            "id": entry["id"],
            "category": entry.get("category"),
            "medium_total_claude": med,
            "large_total_claude": lar,
            "delta_claude": (lar - med) if (med is not None and lar is not None) else None,
        })

    # Cumul Δ Claude
    deltas_claude = [p["delta_claude"] for p in per_q_claude if p["delta_claude"] is not None]
    cumul_delta_claude = sum(deltas_claude) if deltas_claude else 0
    mean_delta_claude = statistics.mean(deltas_claude) if deltas_claude else 0
    stdev_delta_claude = statistics.stdev(deltas_claude) if len(deltas_claude) > 1 else 0

    # Rubric totals (GPT-4o) si dispo
    per_q_gpt = []
    for entry in scores_gpt4o:
        med = _extract_total(entry, medium_label)
        lar = _extract_total(entry, large_label)
        per_q_gpt.append({
            "id": entry["id"],
            "medium_total_gpt": med,
            "large_total_gpt": lar,
            "delta_gpt": (lar - med) if (med is not None and lar is not None) else None,
        })
    deltas_gpt = [p["delta_gpt"] for p in per_q_gpt if p["delta_gpt"] is not None]
    cumul_delta_gpt = sum(deltas_gpt) if deltas_gpt else 0
    mean_delta_gpt = statistics.mean(deltas_gpt) if deltas_gpt else 0

    # Vérifiabilité Haiku
    haiku_med_scores = []
    haiku_large_scores = []
    for entry in haiku:
        fc = entry.get("factcheck", {})
        if medium_label in fc:
            haiku_med_scores.append(fc[medium_label]["score"])
        if large_label in fc:
            haiku_large_scores.append(fc[large_label]["score"])
    haiku_med_mean = statistics.mean(haiku_med_scores) if haiku_med_scores else None
    haiku_large_mean = statistics.mean(haiku_large_scores) if haiku_large_scores else None

    # Latence avg
    lat_med = []
    lat_large = []
    for q_lat in latency.values():
        if medium_label in q_lat:
            lat_med.append(q_lat[medium_label])
        if large_label in q_lat:
            lat_large.append(q_lat[large_label])
    lat_med_mean = statistics.mean(lat_med) if lat_med else None
    lat_large_mean = statistics.mean(lat_large) if lat_large else None

    # Wins per system (Claude)
    wins_med = sum(1 for d in deltas_claude if d < 0)
    wins_large = sum(1 for d in deltas_claude if d > 0)
    ties = sum(1 for d in deltas_claude if d == 0)

    # κ inter-judge
    kappa = compute_inter_judge_agreement(scores_claude, scores_gpt4o, labels)

    # Decision
    if cumul_delta_claude > DELTA_GO:
        decision = "GO_LARGE"
        decision_reason = f"Δ cumul Claude {cumul_delta_claude:+.1f} > +{DELTA_GO} (signal robuste)"
    elif cumul_delta_claude < DELTA_NO_GO:
        decision = "NO_GO"
        decision_reason = f"Δ cumul Claude {cumul_delta_claude:+.1f} < +{DELTA_NO_GO} (modèle pas bottleneck)"
    else:
        decision = "SIGNAL_MEDIOCRE"
        decision_reason = f"Δ cumul Claude {cumul_delta_claude:+.1f} entre {DELTA_NO_GO} et {DELTA_GO} (n=30 insuffisant)"

    return {
        "n_questions": len(per_q_claude),
        "decision": decision,
        "decision_reason": decision_reason,
        "criteria": {
            "delta_go_threshold": DELTA_GO,
            "delta_no_go_threshold": DELTA_NO_GO,
        },
        "claude": {
            "cumul_delta": cumul_delta_claude,
            "mean_delta": round(mean_delta_claude, 3),
            "stdev_delta": round(stdev_delta_claude, 3),
            "wins_medium": wins_med,
            "wins_large": wins_large,
            "ties": ties,
        },
        "gpt4o": {
            "cumul_delta": cumul_delta_gpt,
            "mean_delta": round(mean_delta_gpt, 3),
        } if deltas_gpt else None,
        "haiku_factcheck": {
            "medium_mean": round(haiku_med_mean, 3) if haiku_med_mean is not None else None,
            "large_mean": round(haiku_large_mean, 3) if haiku_large_mean is not None else None,
            "delta": round((haiku_large_mean - haiku_med_mean), 3) if haiku_med_mean is not None and haiku_large_mean is not None else None,
        },
        "latency_s_avg": {
            "medium": round(lat_med_mean, 2) if lat_med_mean is not None else None,
            "large": round(lat_large_mean, 2) if lat_large_mean is not None else None,
        },
        "inter_judge": kappa,
        "per_question_claude": per_q_claude,
        "per_question_gpt4o": per_q_gpt,
    }


# ============================================================================
# Main
# ============================================================================


def main() -> int:
    print("=" * 70)
    print("Sprint 12 — Bench Mistral Large vs Medium en gen finale")
    print(f"  N={N_QUESTIONS} questions hold-out, multi-judge cross-vendor")
    print("=" * 70)

    cfg = load_config()
    if not cfg.mistral_api_key:
        print("❌  MISTRAL_API_KEY absent")
        return 1
    if not cfg.anthropic_api_key:
        print("❌  ANTHROPIC_API_KEY absent")
        return 1

    mistral = Mistral(api_key=cfg.mistral_api_key)

    # 1. Questions
    questions = load_hold_out_questions(N_QUESTIONS)
    for q in questions[:5]:
        print(f"  - {q['id']} [{q.get('category', '?')}] : {q['text'][:60]}")
    print(f"  ... ({len(questions) - 5} more)")

    # 2. Systems
    systems = build_systems(mistral)

    # 3. Generate
    responses, latency = generate_responses(questions, systems, RESPONSES_PATH, LATENCY_PATH)

    # 4. Multi-judge
    scores_claude, scores_gpt4o, haiku = run_multi_judge(responses, cfg, OUTPUT_DIR)

    # 5. Verdict
    print("\n==> Computing verdict")
    verdict = compute_verdict(scores_claude, scores_gpt4o, haiku, latency)
    VERDICT_PATH.write_text(json.dumps(verdict, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"==> Verdict → {VERDICT_PATH}")

    print("\n" + "=" * 70)
    print(f"Decision: {verdict['decision']}")
    print(f"  {verdict['decision_reason']}")
    print(f"\nClaude rubric : Δ cumul {verdict['claude']['cumul_delta']:+.1f}, "
          f"mean {verdict['claude']['mean_delta']:+.2f}, stdev {verdict['claude']['stdev_delta']:.2f}")
    print(f"  Wins medium : {verdict['claude']['wins_medium']}/{verdict['n_questions']}")
    print(f"  Wins large  : {verdict['claude']['wins_large']}/{verdict['n_questions']}")
    print(f"  Ties        : {verdict['claude']['ties']}/{verdict['n_questions']}")
    if verdict.get("gpt4o"):
        print(f"\nGPT-4o rubric : Δ cumul {verdict['gpt4o']['cumul_delta']:+.1f}, "
              f"mean {verdict['gpt4o']['mean_delta']:+.2f}")
    if verdict["haiku_factcheck"]["medium_mean"] is not None:
        print(f"\nHaiku factcheck mean : medium {verdict['haiku_factcheck']['medium_mean']:.3f}, "
              f"large {verdict['haiku_factcheck']['large_mean']:.3f}, "
              f"Δ {verdict['haiku_factcheck']['delta']:+.3f}")
    print(f"\nLatency avg : medium {verdict['latency_s_avg']['medium']}s, "
          f"large {verdict['latency_s_avg']['large']}s")
    if verdict["inter_judge"]["cohen_kappa"] is not None:
        kappa = verdict["inter_judge"]["cohen_kappa"]
        flag = " ⚠️ faible" if kappa < 0.6 else ""
        print(f"\nκ inter-judge (Claude vs GPT-4o) : {kappa}{flag}, "
              f"agreement {verdict['inter_judge']['agreement_pct']*100:.1f}%, n={verdict['inter_judge']['n']}")
    print("=" * 70)

    return 0


if __name__ == "__main__":
    sys.exit(main())
