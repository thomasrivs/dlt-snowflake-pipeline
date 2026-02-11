import os
from dotenv import load_dotenv
import requests 

load_dotenv()

BASE_URL = "https://api.francetravail.io/partenaire/offresdemploi/v2/offres/search"
TOKEN_URL = "https://entreprise.francetravail.fr/connexion/oauth2/access_token?realm=/partenaire"

def get_token() -> str:
    client_id = os.environ["FR_TRAVAIL_CLIENT_ID"]
    client_secret = os.environ["FR_TRAVAIL_CLIENT_SECRET"]

    payload = {
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": client_secret,
        "scope": 'api_offresdemploiv2 o2dsoffre'
    }

    r = requests.post(TOKEN_URL, data=payload)
    r.raise_for_status()
    return r.json()["access_token"]

def search_jobs(token: str, codeROME: str) -> list:
    headers: dict = {
        "Authorization": f"Bearer {token}",
        'Accept': 'application/json',
    }    

    params: dict = {
        "codeROME": codeROME,
    }

    r = requests.get(BASE_URL, params=params, headers=headers)
    r.raise_for_status()
    
    data_range = r.headers.get("Content-Range")
    range_part = data_range.split(' ')[1]  # "0-X/total"
    start_end, total = range_part.split('/')
    current_start, current_end = map(int, start_end.split('-'))
    total_results = int(total)
    
    yield r.json()['resultats']
    
    # S'il n'y a qu'une page, on s'arrête
    if current_end >= total_results - 1:
        return
    
    # Pagination à partir de la page suivante
    start = current_end + 1
    while start < total_results:
        end = min(start + 149, total_results - 1)
        params["range"] = f'{start}-{end}'
        
        r = requests.get(BASE_URL, params=params, headers=headers)
        yield r.json()['resultats']
        
        start = end + 1

        

def normalize_offer(offer_raw: dict) -> dict:    
    normalized = {
        'offer_id' : offer_raw.get('id', None),
        'intitule' : offer_raw.get('intitule', None),
        'description' : offer_raw.get('description', None),
        'date_creation' : offer_raw.get('dateCreation', None),
        'date_actualisation' : offer_raw.get('dateActualisation', None),
        'libelle_lieu_travail' : offer_raw.get('lieuTravail', {}).get('libelle', None),
        'code_postal' : offer_raw.get('lieuTravail', {}).get('codePostal', None),
        'commune' : offer_raw.get('lieuTravail', {}).get('commune', None),
        'rome_code' : offer_raw.get('romeCode', None),
        'rome_libelle' : offer_raw.get('romeLibelle', None),
        'appellation_libelle' : offer_raw.get('appellationlibelle', None),
        'entreprise_name' : offer_raw.get('entreprise', {}).get('name', None) or offer_raw.get('entreprise', {}).get('nom', None),
        'type_contrat' : offer_raw.get('typeContrat', None),
        'salaire_libelle' : offer_raw.get('salaire', {}).get('libelle', None),
        'salaire_commentaire' : offer_raw.get('salaire', {}).get('commentaire', None),
        'experience_libelle' : offer_raw.get('experienceLibelle', None)
    }
    
    return normalized    


def fetch_offer_normalized(token: str, codeROME: str) -> list[dict]:
    offers = []
    for page_offer in search_jobs(token=token , codeROME=codeROME):
        for job in page_offer:
            offers.append(normalize_offer(job))
    return offers


if __name__ == "__main__":
    token = get_token()
    print(token)
    offres = fetch_offer_normalized(token=token, codeROME='M1805')
    print(f"NB OFFRES NORMALISÉES: {len(offres)}")
    print("PREMIÈRE OFFRE NORMALISÉE:", offres[0])

