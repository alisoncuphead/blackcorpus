# Black Corpus: Project Documentation

## 1. Overview
The **Black Corpus** is a malware threat attribution engine designed to identify the "genetic" lineage of malicious binaries. It focuses on capturing the underlying structural and semantic logic of code—referred to here as "genes"—making it resilient to simple recompilation or minor obfuscation.

## 2. Methodology: The "Genetic" Extraction Pipeline

The current system implements **Sprint 1: Foundations & The Canonizer**. The workflow for a single binary is as follows:

### A. Disassembly & Normalization (Canonization)
- **Tooling:** Uses `Lief` for binary parsing (PE/ELF) and `Capstone` for instruction-level disassembly.
- **Canonization:** To reduce "compiler noise" (the variation introduced by different compilers, optimization levels, or register allocations), we normalize instructions.
    - **Registers:** All registers (e.g., `RAX`, `EBX`, `R10`) are replaced with a generic `REG` token.
    - **Immediates:** All hardcoded values (e.g., `0x4000`, `123`) are replaced with an `IMM` token.
    - **Example:** `MOV EAX, 0x5` becomes `MOV REG, IMM`.

### B. Control Flow Graph (CFG) Construction
- Instructions are grouped into **Basic Blocks** (sequences of instructions with no internal jumps).
- A **Directed Graph** is constructed where:
    - **Nodes:** Represent basic blocks containing canonized instructions.
    - **Edges:** Represent the flow of execution (Fall-through or Jump).
- This structure captures the *logic* of a function, which is often more stable across versions than the specific bytes.

### C. Feature Extraction & Vectorization
- For each CFG (gene), we extract:
    - **Structural Metrics:** Node/edge counts, graph density, and centrality measures (how "important" a block is to the flow).
    - **Semantic Metrics:** Distribution of instruction mnemonics, with a specific focus on "indicators of interest" like `XOR` density (frequently used in decryption stubs).
- **Vector Space:** These features are currently mapped to a 1024-dimensional space. In future sprints, this will be replaced by deep-learning embeddings (**BinBERT** for semantics and **GNN** for structure).

### D. Vector Storage (Qdrant)
- We use **Qdrant** as our high-performance vector database.
- Each "gene" is stored with its vector embedding and rich metadata (origin file, suspected actor, structural stats).
- **Similarity Search:** Allows for sub-millisecond lookups to find similar code across the entire corpus.

---

## 3. Project Structure
- `/src/canonizer/`: Core logic for disassembly, normalization, and graph building.
- `/src/database/`: Qdrant client and collection management.
- `/src/models/`: (Planned) BinBERT and GNN model definitions.
- `docker-compose.yml`: Infrastructure for local vector storage.

## 4. How to Use
1. **Start Database:** `docker-compose up -d`
2. **Ingest a Sample:** `python src/ingest_sample.py <path_to_binary> <actor_name> <malware_family>`
3. **Analyze:** The binary's "genes" are now searchable in the `black_corpus_genes` collection.
