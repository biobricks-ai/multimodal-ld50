import requests
import os
import json

def download_zenodo_record(record_id, download_dir):
    api_url = f"https://zenodo.org/api/records/{record_id}"
    response = requests.get(api_url)
    if response.status_code != 200:
        raise Exception(f"Failed to fetch record {record_id}: {response.text}")
    
    data = response.json()
    files = data.get('files', [])
    
    if not files:
        raise Exception("No files found in record")
        
    for file_info in files:
        file_url = file_info['links']['self']
        filename = file_info['key']
        file_path = os.path.join(download_dir, filename)
        
        print(f"Downloading {filename} from {file_url}")
        
        with requests.get(file_url, stream=True) as r:
            r.raise_for_status()
            with open(file_path, 'wb') as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)
        print(f"Downloaded {filename}")

if __name__ == "__main__":
    download_dir = "download"
    os.makedirs(download_dir, exist_ok=True)
    download_zenodo_record("15800696", download_dir)
