import requests

OPENFDA_BASE_URL="https://api.fda.gov/drug/label.json"

def fetch_openfda_data(drug_name:str):
    params={
        "search":f'openfda.generic_name:"{drug_name}"',
        "limit":1
    }
    res = requests.get(OPENFDA_URL, params=params, timeout=10)
    if res.status_code != 200:
        return None

    return res.json()["results"][0]
    