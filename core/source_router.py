def route_sources(drug_rxcui:str):
    """
    Decicde which source to query
    """
    return{
        "openfda":True,
        "who":True,
        "fallback":True,
    }
    