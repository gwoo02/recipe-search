from elasticsearch import Elasticsearch
from config import ES_HOSTS

try:
    # Use the first host configuration
    es_client = Elasticsearch(hosts=ES_HOSTS)

    text_to_analyze = "닭고기김치찌개" # Changed text to analyze
    
    response = es_client.indices.analyze(
        index="recipes",
        body={
            "analyzer": "nori",
            "text": text_to_analyze
        }
    )
    
    print(f"Analysis of '{text_to_analyze}':")
    for token in response['tokens']:
        print(f"  - token: {token['token']}, start: {token['start_offset']}, end: {token['end_offset']}, type: {token['type']}")

except Exception as e:
    print(f"An error occurred: {e}")