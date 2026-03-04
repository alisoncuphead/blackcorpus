import os
import sys
import zipfile
import requests
import io
import shutil
from ingest_sample import ingest_binary

def remote_ingest_zip(url, actor, family, password=b'infected'):
    """
    Downloads a password-protected ZIP of malware, extracts it,
    and runs the ingestion pipeline.
    """
    tmp_dir = "data/tmp_malware"
    os.makedirs(tmp_dir, exist_ok=True)
    
    print(f"[*] Downloading malware from: {url}")
    try:
        r = requests.get(url, timeout=30)
        r.raise_for_status()
        
        with zipfile.ZipFile(io.BytesIO(r.content)) as z:
            # Extract all files into tmp_dir
            z.extractall(path=tmp_dir, pwd=password)
            
        print(f"[*] Extracted sample to {tmp_dir}. Starting ingestion...")
        
        # Ingest all extracted files
        for root, _, filenames in os.walk(tmp_dir):
            for filename in filenames:
                file_path = os.path.join(root, filename)
                # Skip the ZIP itself or common non-binary metadata
                if os.path.isfile(file_path):
                    print(f"    [~] Processing: {filename}")
                    ingest_binary(file_path, actor=actor, family=family)
                    
    except Exception as e:
        print(f"[!] Remote ingestion failed: {e}")
    finally:
        # CLEANUP: Securely delete the raw malware samples
        if os.path.exists(tmp_dir):
            shutil.rmtree(tmp_dir)
            print(f"[*] Securely cleaned up raw samples in {tmp_dir}")

if __name__ == "__main__":
    # Example targets: WannaCry (Lazarus), Emotet (Mealybug)
    targets = [
        {
            "url": "https://github.com/ytisf/theZoo/raw/master/malwares/Binaries/Ransomware.WannaCry/Ransomware.WannaCry.zip",
            "actor": "Lazarus Group",
            "family": "WannaCry"
        },
        {
            "url": "https://github.com/ytisf/theZoo/raw/master/malwares/Binaries/Trojan.Emotet/Trojan.Emotet.zip",
            "actor": "Mealybug",
            "family": "Emotet"
        }
    ]
    
    # Allow manual override from CLI
    if len(sys.argv) > 1:
        remote_ingest_zip(sys.argv[1], sys.argv[2], sys.argv[3])
    else:
        for target in targets:
            remote_ingest_zip(target["url"], target["actor"], target["family"])
