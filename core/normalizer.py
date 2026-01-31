import requests

RXNORM_API_URL="https://rxnav.nlm.nih.gov/REST/rxcui.json"

def normalize_drug_name(drug_name:str):
    params={"name":drug_name}
    res= requests.get(RXNORM_API_URL,params=params, timeout=10)

    if res.status_code !=200:
        return None

    data = res.json()
    rxcuids = data.get("idGroup",{}).get("rxnormId",[])

    return rxcuids[0] if rxcuids else None
