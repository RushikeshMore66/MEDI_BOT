import requests

OPENFDA_URL="https://api.fda.gov/drug/label.json"
RXNORM_BASE = "https://rxnav.nlm.nih.gov/REST"

def fetch_fda_data(medicine_name):
    params = {
    "search": f"openfda.generic_name:{medicine_name} OR openfda.brand_name:{medicine_name}",
    "limit": 1
    }

    response=requests.get(OPENFDA_URL,params=params,timeout=10)

    if response.status_code !=200:
        return None 

    results=response.json().get("results",[])

    if not results:
        return None

    return results[0]

def parse_drug_label(label: dict):
    return {
        "Indications": label.get("indications_and_usage", []),
        "Dosage": label.get("dosage_and_administration", []),
        "Warnings": label.get("warnings", []),
        "Side Effects": label.get("adverse_reactions", []),
        "Contraindications": label.get("contraindications", [])
    }

def get_rxcui(drug_name:str):
    url=f"{RXNORM_BASE}/rxcui.json"
    params={"name":drug_name}

    response=requests.get(url,params=params,timeout=10)
    if response.status_code !=200:
        return None

    data=response.json()
    return data.get("idGroup",{}).get("rxnormId",[])

def get_generic_name(rxcui:str):
    url=f"{RXNORM_BASE}/rxcui/{rxcui}/property.json"
    params={"propName":"proper_name"}

    response=requests.get(url,params=params,timeout=10)
    if response.status_code !=200:
        return None

    props=response.json().get("propConceptGroup",{}).get("propConcept",[])
    return props[0].get("propValue") if props else None

def normalize_drug_name(drug_name: str):
    rxcuis = get_rxcui(drug_name)
    if not rxcuis:
        return drug_name


    generic = get_generic_name(rxcuis[0])
    return generic.lower() if generic else drug_name

def classify_query(query: str) -> str:
    q = query.lower()

    if any(word in q for word in ["dosage", "dose", "how much"]):
        return "DOSAGE"

    if any(word in q for word in ["side effect", "adverse", "reaction"]):
        return "SIDE_EFFECTS"

    if any(word in q for word in ["interaction", "with", "+"]):
        return "INTERACTIONS"

    if q.startswith("what is") or "disease" in q:
        return "DISEASE_INFO"

    return "MEDICINE_INFO"

def extract_medicine_name(query: str):
    q = query.lower()
    stop_words = [
        "dosage", "dose", "of", "side", "effects",
        "what", "is", "the", "for", "with", "interaction"
    ]

    words = q.split()
    filtered = [w for w in words if w not in stop_words]

    return filtered[-1] if filtered else None

def build_medical_context(drug_name:str, sections: dict)->str:
    """
    Build a safe, temporary medical context from FDA data.
    This context is discarded after the request.
    """
    context=[]
    context.append(f"Medicine Name: {drug_name}")
    context.append("Sections:FDA drug label")

    for section, content in sections.items():
        if content:
            context.append(f"\n{section.upper()}:")
            for line in content:
                context.append(f"- {line}")

    return "\n".join(context)
    
def generate_safe_response(llm,user_query:str,context:str)->str:
    if not context.strip():
        return "No medical information available in provided medical resources."

    message=[

        {"role":"system","content":SYSTEM_PROMPT},
        {"role":"user","content":f"""
        Context:
        {context}

        User Question: {user_query}
        """}
    ]

    response=llm(message)
    return response.content

    
    
    