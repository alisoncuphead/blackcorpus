# Black Corpus: Malware Threat Attribution Engine
## Project Plan & Architecture

### 1. Vision & Objective
To build a world-class Malware Threat Attribution Engine that identifies the "genetic" lineage of malware, attributing code to specific threat actors (APTs) even after recompilation, obfuscation, or environmental keying. This system moves beyond static signatures into deep semantic and structural "DNA" matching.

---

### 2. System Design & Architecture (The Genetic Pipeline)

The system is designed as a **Distributed multi-modal pipeline** for high-velocity and high-fidelity analysis.

#### A. Stealth Ingestion & Dynamic Extraction (The Sandbox)
*   **Hardened Sandbox:** A distributed cluster of KVM-based Type-1 hypervisors with hardened BIOS/UEFI to bypass anti-VM/anti-sandbox checks.
*   **Hardware-Assisted Tracing:** Utilizing Intel Processor Trace (PT) for low-overhead, transparent recording of code execution paths.
*   **Environmental Emulation:** Rotating system fingerprints (Registry, Filesystem, MAC addresses) to bypass "Environmental Keying."
*   **Memory Reconstruction:** Automatic extraction of unpacked payloads and injected code directly from guest memory.

#### B. Multi-Modal Feature Extraction (Static + Dynamic + Structural)
*   **Normalization:** Disassembly using Ghidra/Binary Ninja. Instructions are "canonized" (e.g., `MOV EAX, 1` -> `MOV REG, IMM`) to remove compiler noise.
*   **Control Flow Graphs (CFG):** Extraction of function-level CFGs to capture the "logic flow" of the malware.
*   **Symbolic Execution:** Using Angr for path-specific semantic analysis of critical loops (e.g., custom XOR/RC4 decryption).

#### C. Hybrid Embedding Engine (BinBERT + GNN)
*   **Transformer (BinBERT):** A custom Transformer model trained on canonized instruction sequences for local semantic meaning.
*   **Graph Neural Network (GNN):** Operates on the CFGs to capture the structural "skeleton" of the malware, which is often more resilient to re-compilation than instruction sequences.
*   **Contrastive Learning:** The engine is trained to map functionally identical code (even with different registers or instruction order) to the same vector space.

#### D. Attribution & Explainability Layer
*   **Vector Database (Milvus/Pinecone):** Sub-second similarity search against the **Black Corpus** (curated APT code).
*   **Weighted Scoring:** Attribution based on the "uniqueness" of the matched genes (e.g., a standard `OpenSSL` function has low weight; a custom `FancyBear` C2-handler has high weight).
*   **LLM Interpretation (DeepSeek-R1):** Generates natural language reports explaining the attribution: *"Attributed to APT28 based on a 98% structural match in the C2 handshake logic and a custom XOR implementation found in 2021 X-Agent samples."*

---

### 3. Data Strategy

#### The Black Corpus (Malware)
*   **Malpedia & vx-underground:** Curated, actor-attributed malware families for high-fidelity training.
*   **EMBER2024:** For pre-extracted feature sets to benchmark initial model accuracy.
*   **Internal Honeypots:** Real-time ingestion from globally distributed SSH/RDP/IoT honeypots.

#### The White Corpus (Benign)
*   **OS Binaries:** Comprehensive collection of Windows/Linux/macOS system files to filter "Standard" genes.
*   **Open Source (GitHub/StackOverflow):** Scanning common libraries (OpenSSL, Zlib, Boost) to ignore "Shared" genes.

---

### 4. Operationalization & MLOps

*   **Task Queue (Celery/RabbitMQ):** Manages the distributed processing of thousands of binaries.
*   **Human-in-the-Loop (HITL):** A web-based analyst interface for manual verification of attributions. Analyst corrections are fed back into the model via **Active Learning**.
*   **Model Drift Monitoring:** Tracking the effectiveness of embeddings as new compiler versions or obfuscation techniques emerge.

---

### 5. 12-Week Execution Roadmap

| Phase | Weeks | Focus | Key Deliverables |
| :--- | :--- | :--- | :--- |
| **Phase 1: Foundation** | 1-2 | Infrastructure & Ingestion | Hardened KVM cluster, Ingestion API, Basic Disassembly. |
| **Phase 2: Data** | 3-4 | Corpus Curation | Automated scraping of Malpedia/vx-underground. White-list filtering. |
| **Phase 3: Embedding** | 5-8 | Model Development | Training BinBERT & GNN on canonized samples. Vector DB setup. |
| **Phase 4: Attribution** | 9-10 | Scoring & LLM | Implementation of weighted scoring and LLM report generation. |
| **Phase 5: Validation** | 11-12 | Testing & Deployment | Benchmarking against known APT samples. HITL UI deployment. |

---

### 6. Identified Gaps & Mitigations (Soundness Check)
*   **Gap:** Malware using "Living off the Land" (LotL) binaries.
    *   **Mitigation:** Track API call sequences and behavioral artifacts in the dynamic layer, not just binary code.
*   **Gap:** High computational cost of GNN/Transformer training.
    *   **Mitigation:** Use instruction-level pre-training on a massive unlabelled corpus before fine-tuning on the Black Corpus.
*   **Gap:** Legal/Safety risks of running malware.
    *   **Mitigation:** Air-gapped sandbox network; strictly controlled egress; no real internet access for guest VMs.
