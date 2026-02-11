import dlt
from app import get_token, fetch_offer_normalized 

@dlt.resource(name="offres_francetravail_m1805")
def offres_france_travail():
    token = get_token()
    offers = fetch_offer_normalized(token=token, codeROME="M1805")
    for offer in offers:
        yield offer

pipeline = dlt.pipeline(
    pipeline_name="france_travail_offres",
    destination="snowflake",
    dataset_name="raw_offres"
)

if __name__ == "__main__":
    load_info = pipeline.run(offres_france_travail())
    print(load_info)