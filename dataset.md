# Black Corpus: Dataset Acquisition Plan (Phase 2)

## 1. Objective
To acquire a "real," non-simulated dataset for both the White (Benign) and Black (Malicious) corpora. The dataset must consist of **raw binaries** (not pre-extracted features) to support our "Genetic" extraction methodology and provide enough diversity for deep-learning (BinBERT/GNN) training.

---

## 2. The White Corpus (Benign)
To ensure the engine can distinguish between "standard" code (shared libraries, compiler stubs) and "threat" code, we need a massive, diverse library of benign binaries across multiple OS/Architectures.

### A. Sources & Strategy
*   **Windows Ecosystem (High Priority):**
    *   **Source:** Official Microsoft symbols and binaries (via the [Microsoft Symbol Server](https://msdl.microsoft.com/download/symbols)).
    *   **Scale:** ~50,000 files (`System32`, `SysWOW64`, `Program Files`).
    *   **Method:** A custom script to pull common Windows OS components (Kernel32, NTDLL, User32) across different build versions (Win10, Win11, Win7).
*   **Linux Ecosystem:**
    *   **Source:** Official Debian/Ubuntu repositories (`main` and `universe`).
    *   **Scale:** ~20,000 ELF binaries.
    *   **Method:** A recursive crawler that downloads `.deb` packages for common tools (e.g., `libc6`, `coreutils`, `gcc`, `nginx`) and extracts the binaries in-memory.
*   **Open Source Libraries (Cross-Platform):**
    *   **Source:** Compiled versions of `OpenSSL`, `zlib`, `boost`, and `sqlite` for x86_64, ARM64, and x86.
    *   **Goal:** To identify and "ignore" code shared by both benign and malicious software.

---

## 3. The Black Corpus (Malware)
To build high-fidelity attribution models, we need a "Golden Set" of malware binaries that are definitively attributed to specific Threat Actors (APTs).

### A. Sources & Strategy
*   **Malpedia (Primary Gold Standard):**
    *   **Source:** [Malpedia](https://malpedia.caad.fkie.fraunhofer.de/) API.
    *   **Scale:** ~5,000-10,000 curated, actor-labeled samples.
    *   **Method:** Use the Malpedia API to download samples for the top 50 most active APTs (Lazarus, APT28, Equation Group, etc.).
*   **vx-underground (Bulk Volume):**
    *   **Source:** [vx-underground "APT-Samples" Repository](https://github.com/vxunderground/APT-Samples).
    *   **Scale:** ~15,000-20,000 attributed binaries.
    *   **Method:** Automate the ingestion of raw, password-protected ZIPs across all major APT subfolders.
*   **MalwareBazaar (High Velocity):**
    *   **Source:** [Abuse.ch MalwareBazaar API](https://mb-api.abuse.ch/).
    *   **Method:** Pull samples tagged with specific family names (e.g., `Emotet`, `TrickBot`, `CobaltStrike`).

---

## 4. Ingestion & Scale Logistics
*   **Storage Requirements:**
    *   **Raw Binaries:** ~500 GB (stored on an isolated, encrypted volume).
    *   **Vector Database (Qdrant):** 1-2 TB (to support millions of high-dimensional "genes").
*   **Processing Pipeline:**
    *   **Distributed Workers:** A pool of 8-16 workers running the `InstructionCanonizer` and `CFG Engine` in parallel.
    *   **Deduplication:** A bloom filter to ignore duplicate "genes" (functions) already present in the database.
*   **Safety Protocol:**
    *   All ingestion will occur in an **air-gapped or strictly firewall-isolated** environment.
    *   Malware ZIPs will be extracted in RAM (`/dev/shm`) and deleted immediately after the "Genetic" features are extracted.

---

## 5. Execution Roadmap

| Step | Task | Deliverable |
| :--- | :--- | :--- |
| **Step 1** | **Benign Crawler** | Automated pull of 10k Windows/Linux binaries into `/data/raw/white_corpus`. |
| **Step 2** | **APT API Ingestion** | Integration with Malpedia/vx-underground APIs to pull the "Gold Set." |
| **Step 3** | **Massive Feature Extraction** | Running the `batch_ingest.py` on the full 50k+ binary set. |
| **Step 4** | **Data Cleaning** | Removal of corrupted/duplicate "genes" and balancing of actor-class distributions. |
