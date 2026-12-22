# After Hours — Question Deduplication Strategy

## 1. Cross-Library Uniqueness (15,000 English Templates)
Semantic uniqueness is enforced globally across the **entire 15,000-template library** (the 12,000 original bank + the 3,000 advanced adult relationship expansion), not merely within individual categories or packs.

## 2. Multi-Layer Detection Pipeline
1. **Normalized Text Fingerprint (`canonical_hash`)**: Strip slot names (`{player_name}` -> `{slot}`), lowercase, remove punctuation, and compute SHA-256 across normalized English stem.
2. **Lexical & Structural Similarity**: Tokenize non-stopword stems and compute Jaccard overlap (`>= 0.72` flagged as duplicate) + 64-bit SimHash (`hamming_distance <= 6` with Jaccard `>= 0.55`).
3. **Semantic Equivalence Cluster (`semantic_cluster_id`)**: Near-duplicate stems ("Have you ever kissed someone on a first date?" vs "Have you ever had a kiss on your first date?") receive a shared `semantic_cluster_id` computed at ingestion/background maintenance time, never during live gameplay.
4. **English semantic validation** compares candidate stems across the full active library and the current batch.

## 3. Live Session Enforcement
Each session tracks `exposed_clusters` alongside `exposed_template_ids` so two templates in the same semantic cluster never appear in the same session.
