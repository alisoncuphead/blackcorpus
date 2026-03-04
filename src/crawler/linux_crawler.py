import os
import requests
import gzip
import io
import re
import tarfile
import subprocess
from canonizer.core import InstructionCanonizer
from canonizer.features import FeatureExtractor
from database.client import BlackCorpusDB
from ingest_sample import ingest_binary

class LinuxBenignCrawler:
    def __init__(self, distro="ubuntu", release="jammy"):
        self.distro = distro
        self.release = release
        # Standard mirror for Ubuntu
        self.mirror = "http://archive.ubuntu.com/ubuntu"
        self.index_url = f"{self.mirror}/dists/{self.release}/main/binary-amd64/Packages.gz"
        self.root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
        self.tmp_dir = os.path.join(self.root_dir, "data/tmp_crawler")
        os.makedirs(self.tmp_dir, exist_ok=True)

    def fetch_package_index(self, limit=100):
        """
        Fetches and parses the Packages.gz index.
        Returns a list of dictionaries with package metadata.
        """
        print(f"[*] Fetching package index from {self.index_url}...")
        r = requests.get(self.index_url, timeout=30)
        r.raise_for_status()
        
        with gzip.GzipFile(fileobj=io.BytesIO(r.content)) as f:
            content = f.read().decode('utf-8')
        
        packages = []
        # Split by empty line (deb package separator)
        entries = content.split('\n\n')
        for entry in entries[:limit]:
            pkg = {}
            for line in entry.split('\n'):
                if line.startswith('Package: '):
                    pkg['name'] = line[9:]
                elif line.startswith('Filename: '):
                    pkg['url'] = f"{self.mirror}/{line[10:]}"
                elif line.startswith('Size: '):
                    pkg['size'] = int(line[6:])
            if 'url' in pkg:
                packages.append(pkg)
        
        print(f"[*] Identified {len(packages)} packages to process.")
        return packages

    def download_and_extract_binaries(self, pkg_url):
        """
        Downloads a .deb, extracts it, and returns paths to discovered binaries.
        """
        print(f"    [~] Downloading package: {pkg_url.split('/')[-1]}")
        r = requests.get(pkg_url, timeout=60)
        r.raise_for_status()
        
        deb_path = os.path.join(self.tmp_dir, "current.deb")
        with open(deb_path, "wb") as f:
            f.write(r.content)
            
        # Use ar to extract the .deb (standard format)
        # Then extract data.tar.xz (or .gz/.zst)
        extract_path = os.path.join(self.tmp_dir, "extracted")
        if os.path.exists(extract_path):
            import shutil
            shutil.rmtree(extract_path)
        os.makedirs(extract_path)
        
        try:
            # Extract control.tar.gz and data.tar.*
            subprocess.run(["ar", "x", deb_path], cwd=self.tmp_dir, check=True)
            
            # Find the data tarball (could be .xz, .gz, or .zst)
            data_tar = None
            for f in os.listdir(self.tmp_dir):
                if f.startswith("data.tar"):
                    data_tar = os.path.join(self.tmp_dir, f)
                    break
            
            if data_tar:
                # Extract the binaries
                subprocess.run(["tar", "xf", data_tar, "-C", extract_path], check=True)
                
            binaries = []
            for root, _, filenames in os.walk(extract_path):
                for filename in filenames:
                    f_path = os.path.join(root, filename)
                    # Simple check: executable bit and in a bin folder
                    if os.path.isfile(f_path) and os.access(f_path, os.X_OK):
                        # Avoid symlinks
                        if not os.path.islink(f_path):
                            binaries.append(f_path)
            return binaries
            
        except Exception as e:
            print(f"    [!] Extraction failed: {e}")
            return []
        finally:
            # Cleanup the .deb and temporary data tarball
            if os.path.exists(deb_path): os.remove(deb_path)

    def run(self, limit=50):
        packages = self.fetch_package_index(limit=limit)
        
        for pkg in packages:
            try:
                bin_paths = self.download_and_extract_binaries(pkg['url'])
                print(f"    [+] Found {len(bin_paths)} binaries in {pkg['name']}")
                
                for b in bin_paths:
                    # Run the standard ingestion pipeline
                    # Tag as 'white_corpus' and family as the package name
                    ingest_binary(b, actor="white_corpus", family=f"pkg:{pkg['name']}")
                    
            except Exception as e:
                print(f"    [!] Failed to process package {pkg['name']}: {e}")
            finally:
                # Cleanup extracted files to save space
                extract_path = os.path.join(self.tmp_dir, "extracted")
                if os.path.exists(extract_path):
                    import shutil
                    shutil.rmtree(extract_path)

if __name__ == "__main__":
    crawler = LinuxBenignCrawler()
    # Let's start with a small batch to verify
    crawler.run(limit=10)
