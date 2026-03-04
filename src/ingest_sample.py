import sys
import uuid
import hashlib
from canonizer.core import InstructionCanonizer
from canonizer.features import FeatureExtractor
from database.client import BlackCorpusDB

def ingest_binary(file_path, actor="unknown", family="unknown"):
    # 1. Initialize Components
    canonizer = InstructionCanonizer()
    extractor = FeatureExtractor()
    db = BlackCorpusDB()
    db.init_collection()

    # 2. Process Binary to get CFGs
    print(f"[*] Processing binary: {file_path}")
    cfgs = canonizer.process_binary(file_path)
    if not cfgs:
        print("[!] Failed to parse binary or no executable sections found.")
        return

    print(f"[*] Extracted {len(cfgs)} Control Flow Graphs.")

    # 3. Extract Features and Ingest
    for i, cfg in enumerate(cfgs):
        if cfg.number_of_nodes() < 3: # Skip trivial blocks/stubs
            continue
            
        features = extractor.extract_cfg_features(cfg)
        vector = extractor.get_combined_feature_vector(features)
        
        # Generate a unique ID for this gene
        # We use a hash of the instructions to avoid duplicates
        instr_data = "".join(["".join(d['instructions']) for _, d in cfg.nodes(data=True)])
        gene_hash = hashlib.sha256(instr_data.encode()).hexdigest()
        
        # Metadata for attribution
        metadata = {
            "source_file": file_path,
            "actor_affinity": actor,
            "malware_family": family,
            "node_count": features['node_count'],
            "edge_count": features['edge_count'],
            "xor_density": features['xor_density'],
            "top_mnemonics": features['top_mnemonics']
        }

        # Upsert to Qdrant
        # Note: Qdrant IDs can be UUIDs or integers. We'll use a deterministic UUID from our hash.
        gene_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, gene_hash))
        db.upsert_gene(gene_id, vector, metadata)
        
        if i % 10 == 0:
            print(f"    [+] Ingested gene {i}/{len(cfgs)} (ID: {gene_id[:8]}...)")

    print(f"[*] Ingestion complete for {file_path}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python src/ingest_sample.py <path_to_binary> [actor] [family]")
    else:
        path = sys.argv[1]
        actor = sys.argv[2] if len(sys.argv) > 2 else "unknown"
        family = sys.argv[3] if len(sys.argv) > 3 else "unknown"
        ingest_binary(path, actor, family)
