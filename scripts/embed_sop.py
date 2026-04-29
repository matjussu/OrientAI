"""Embed le corpus SOP en FAISS index dédié — Sprint 10 chantier A.

Charge `data/sop_orientation/*.md` via `src.rag.sop_router.load_sop_corpus()`,
embed le contenu (titre intent + Markdown body) via Mistral-embed dim 1024,
produit :

- `data/embeddings/sop.index` (FAISS IndexFlatL2)
- `data/processed/sop_meta.json` (mapping idx → SopRecord pour récupérer
  le content post-retrieve fallback)

Coût Mistral-embed : ~30 SOP × ~400 tokens ≈ 12k tokens × $0.10/1M ≈ ~$0.001
(négligeable). ETA wall-clock <30s.

Usage :
  PYTHONPATH=. python3 scripts/embed_sop.py

Spec ordre Jarvis : 2026-04-29-1146-claudette-orientia-sprint10-finalisation-rag-complet (chantier A-4).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from mistralai.client import Mistral

from src.config import load_config
from src.rag.embeddings import embed_texts_batched
from src.rag.index import build_index, save_index
from src.rag.sop_router import SopRecord, load_sop_corpus

ROOT = Path(__file__).resolve().parents[1]
INPUT_CORPUS_DIR = ROOT / "data" / "sop_orientation"
OUTPUT_INDEX = ROOT / "data" / "embeddings" / "sop.index"
OUTPUT_META = ROOT / "data" / "processed" / "sop_meta.json"


def build_embed_text(sop: SopRecord) -> str:
    """Assemble le texte à embedder pour une SOP.

    Décision sync architecture chantier A : embed le **content complet**
    (Markdown 200-300 mots) — la richesse sémantique du IF/THEN est
    nécessaire pour le matching FAISS fallback. Embed seulement intent
    serait trop pauvre.

    Inclut intent + category en préfixe pour booster la sémantique vers
    les 7 catégories YAML.
    """
    prefix_parts = []
    if sop.intent:
        prefix_parts.append(f"intent: {sop.intent}")
    if sop.category:
        prefix_parts.append(f"category: {sop.category}")
    prefix = " | ".join(prefix_parts) + "\n\n" if prefix_parts else ""
    return prefix + sop.content


def serialize_meta(sop: SopRecord, idx: int) -> dict:
    """Serialize SopRecord en dict JSON-able pour sop_meta.json."""
    return {
        "idx": idx,
        "id": sop.id,
        "path": str(sop.path),
        "intent": sop.intent,
        "category": sop.category,
        "niveau_min": sop.niveau_min,
        "niveau_max": sop.niveau_max,
        "secteur": sop.secteur,
        "sources": sop.sources,
        "content": sop.content,
    }


def main() -> int:
    print(f"==> Loading SOP corpus depuis {INPUT_CORPUS_DIR}")
    sop_records = load_sop_corpus(INPUT_CORPUS_DIR)
    print(f"    {len(sop_records)} SOP records chargées")

    if not sop_records:
        print("⚠️  Aucune SOP dans le corpus — abort")
        return 1

    # Build embed texts
    texts = [build_embed_text(sop) for sop in sop_records]

    # Sample preview
    print(f"\n--- Sample first SOP embed text ---")
    if texts:
        preview = texts[0][:300] + ("..." if len(texts[0]) > 300 else "")
        print(f"  {preview}")

    print(f"\n==> Embedding {len(texts)} SOP via Mistral-embed dim 1024...")
    cfg = load_config()
    client = Mistral(api_key=cfg.mistral_api_key)
    embeddings = embed_texts_batched(client, texts, batch_size=16)

    arr = np.array(embeddings, dtype="float32")
    if arr.shape[0] != len(sop_records):
        print(f"⚠️  Mismatch : {arr.shape[0]} embeddings vs {len(sop_records)} records")
        return 1

    print(f"\n==> Building FAISS index (dim {arr.shape[1]})")
    OUTPUT_INDEX.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_META.parent.mkdir(parents=True, exist_ok=True)

    index = build_index(arr)
    save_index(index, str(OUTPUT_INDEX))
    print(f"==> Index sauvé : {OUTPUT_INDEX} ({index.ntotal} vectors)")

    metas = [serialize_meta(sop, i) for i, sop in enumerate(sop_records)]
    OUTPUT_META.write_text(
        json.dumps({"records": metas, "n": len(metas)}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"==> Meta sauvé : {OUTPUT_META} ({len(metas)} records)")

    # Stats
    by_category = {}
    by_intent_present = 0
    for sop in sop_records:
        by_category[sop.category] = by_category.get(sop.category, 0) + 1
        if sop.intent:
            by_intent_present += 1
    print(f"\n--- Stats ---")
    print(f"    by category : {by_category}")
    print(f"    avec intent canonique : {by_intent_present}/{len(sop_records)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
