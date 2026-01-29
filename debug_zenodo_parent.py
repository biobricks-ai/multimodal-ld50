import requests
import json

def check_zenodo_record(record_id):
    api_url = f"https://zenodo.org/api/records/{record_id}"
    response = requests.get(api_url)
    print(json.dumps(response.json(), indent=2))

if __name__ == "__main__":
    check_zenodo_record("15800695")
