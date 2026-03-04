import networkx as nx
import numpy as np
from collections import Counter

class FeatureExtractor:
    @staticmethod
    def extract_cfg_features(cfg):
        """
        Extracts structural features from a Control Flow Graph.
        """
        if cfg.number_of_nodes() == 0:
            return {}

        # 1. Structural Metrics
        nodes = cfg.number_of_nodes()
        edges = cfg.number_of_edges()
        density = nx.density(cfg)
        
        # Centrality measures
        try:
            betweenness = list(nx.betweenness_centrality(cfg).values())
            avg_betweenness = np.mean(betweenness) if betweenness else 0
        except:
            avg_betweenness = 0

        # 2. Semantic Instruction Distribution (per CFG)
        all_instrs = []
        for _, data in cfg.nodes(data=True):
            all_instrs.extend(data.get('instructions', []))
        
        # Count mnemonics (e.g., MOV, PUSH, XOR)
        mnemonics = [i.split()[0] for i in all_instrs]
        mnemonic_counts = Counter(mnemonics)
        
        # Calculate XOR density (common in malware for obfuscation/decryption)
        xor_count = mnemonic_counts.get('XOR', 0)
        xor_density = xor_count / len(all_instrs) if all_instrs else 0

        return {
            'node_count': nodes,
            'edge_count': edges,
            'density': density,
            'avg_betweenness': avg_betweenness,
            'xor_density': xor_density,
            'instruction_count': len(all_instrs),
            'top_mnemonics': dict(mnemonic_counts.most_common(5))
        }

    @staticmethod
    def get_combined_feature_vector(cfg_features):
        """
        Place-holder for converting raw features into a normalized vector.
        In Sprint 2/3, this will be replaced by actual BinBERT/GNN embeddings.
        """
        # For now, we'll create a dummy 1024-dim vector based on our basic metrics
        # to test the database ingestion.
        vec = np.zeros(1024)
        vec[0] = cfg_features.get('node_count', 0)
        vec[1] = cfg_features.get('edge_count', 0)
        vec[2] = cfg_features.get('density', 0)
        vec[3] = cfg_features.get('xor_density', 0)
        # Normalize slightly
        if np.linalg.norm(vec) > 0:
            vec = vec / np.linalg.norm(vec)
        return vec.tolist()
