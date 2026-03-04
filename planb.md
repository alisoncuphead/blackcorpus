# Black Corpus: Phase B - Database & Embedding Strategy

## 1. Focused Objective
To architect the core intellectual property of the engine: the high-dimensional vector space representing malware "DNA" and the robust database infrastructure required to store, query, and version these embeddings. This phase bypasses the live execution pipeline to focus on the static and structural analysis of existing datasets.

---

## 2. Database Architecture (The Knowledge Vault)

### A. Vector Storage (Milvus / Qdrant)
*   **Collection Schema:**
    *   `gene_id`: UUID (Primary Key).
    *   `vector_embedding`: 768-dim (BinBERT) + 256-dim (GNN) concatenated or multi-vector.
    *   `function_hash`: Canonical hash of the normalized disassembly.
    *   `metadata`: JSONB containing:
        *   `actor_affinity`: (e.g., APT28, Lazarus).
        *   `malware_family`: (e.g., Emotet, X-Agent).
        *   `is_benign`: Boolean (for White Corpus filtering).
        *   `library_origin`: (e.g., OpenSSL, CRT) if known.
*   **Indexing Strategy:** HNSW (Hierarchical Navigable Small World) for sub-10ms similarity searches across millions of "genes."

### B. Relational Metadata (PostgreSQL)
*   **Tracking Samples:** Managing the relationship between raw binaries, their constituent functions, and the resulting embeddings.
*   **Provenance:** Logging the source of each sample (vx-underground, Malpedia) to weigh the reliability of the attribution.

---

## 3. Embedding Engine Development (The DNA Encoder)

### A. BinBERT: Sequence-Level Semantics
*   **Tokenization:** Custom tokenizer for canonized assembly (e.g., `PUSH REG`, `CALL ADDR`).
*   **Pre-training:** Masked Language Modeling (MLM) on a massive corpus of diverse binaries (White + Black) to learn the "grammar" of executable code.
*   **Fine-tuning:** Contrastive learning using Siamese networks. Goal: Minimize distance between functionally equivalent but syntactically different code (e.g., different compiler optimizations).

### B. GNN: Structural Logic
*   **Graph Construction:** Convert function Control Flow Graphs (CFGs) into NetworkX/PyTorch Geometric objects.
*   **Architecture:** Graph Isomorphism Network (GIN) or SageConv to capture the "shape" of the logic flow.
*   **Fusion:** Concatenate BinBERT function-level embeddings with GNN structural embeddings to create a "Hybrid Gene."

---

## 4. Execution Roadmap (Revised)

| Step | Focus | Key Deliverables |
| :--- | :--- | :--- |
| **Step 1: Data Prep** | Corpus Normalization | Canonized disassembly of Malpedia & EMBER datasets. |
| **Step 2: Database Setup** | Vector DB Cluster | Local/Cloud Milvus instance with defined schemas and HNSW indexing. |
| **Step 3: Training I** | BinBERT MLM | Transformer model that understands "Assembly Grammar." |
| **Step 4: Training II** | Contrastive Fine-tuning | Embedding space where "FancyBear XOR" maps to a unique, tight cluster. |
| **Step 5: GNN Integration** | Structural Fusion | Combined vector space representing both content and structure. |
| **Step 6: Validation** | Top-K Retrieval Test | Querying unknown samples against the DB to verify attribution accuracy. |

---

## 5. Key Technical Challenges
*   **Collision Avoidance:** Ensuring standard library functions (e.g., `printf`) don't pollute the APT-specific search space.
*   **Version Drift:** Handling how embeddings change as the model is retrained on more data.
*   **Cross-Architecture Matching:** Training the model to recognize the same logic implemented in both x64 and ARM64.
