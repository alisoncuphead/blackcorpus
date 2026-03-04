import os
import sys
import glob
from ingest_sample import ingest_binary

def batch_process(directory, actor="benign", family="system_binary"):
    """
    Processes all executable files in a directory.
    """
    print(f"[*] Starting batch ingestion for: {directory}")
    
    # Common executable extensions or patterns
    # For Linux, we'll look for files without extensions in bin folders
    # or common patterns.
    files = []
    for root, _, filenames in os.walk(directory):
        for filename in filenames:
            file_path = os.path.join(root, filename)
            # Basic check: is it a file and is it executable?
            if os.path.isfile(file_path) and os.access(file_path, os.X_OK):
                files.append(file_path)

    print(f"[*] Found {len(files)} potential binaries.")
    
    for i, file_path in enumerate(files):
        print(f"\n[~] Processing {i+1}/{len(files)}: {file_path}")
        try:
            ingest_binary(file_path, actor=actor, family=family)
        except Exception as e:
            print(f"[!] Error processing {file_path}: {e}")

    print("\n[*] Batch ingestion complete.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python src/batch_ingest.py <directory> [actor] [family]")
    else:
        dir_path = sys.argv[1]
        actor = sys.argv[2] if len(sys.argv) > 2 else "benign"
        family = sys.argv[3] if len(sys.argv) > 3 else "system_binary"
        batch_process(dir_path, actor, family)
