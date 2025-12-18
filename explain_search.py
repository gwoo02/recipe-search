
from elasticsearch import Elasticsearch
from app.config import ES_HOSTS
import json

try:
    es_client = Elasticsearch(hosts=ES_HOSTS)
    index_name = "recipes"
    search_term = "김치찌개"
    
    # First, find a document that should match, e.g., one with "닭고기김치찌개"
    doc_to_explain_query = {
        "query": {
            "match": {
                "recipe_name": "닭고기김치찌개"
            }
        },
        "size": 1
    }
    response = es_client.search(index=index_name, body=doc_to_explain_query)
    
    if not response['hits']['hits']:
        print("Could not find a document with '닭고기김치찌개' to explain.")
    else:
        doc_id = response['hits']['hits'][0]['_id']
        print(f"Found document with ID: {doc_id}")

        # Now, explain why the search for "김치찌개" doesn't match this document
        explain_query = {
            "query": {
                "match": {
                    "recipe_name": search_term
                }
            }
        }
        
        print(f"\n--- Explaining match for '{search_term}' against doc {doc_id} ---")
        explain_response = es_client.explain(index=index_name, id=doc_id, body=explain_query)
        
        print(json.dumps(explain_response.body, indent=2, ensure_ascii=False))

except Exception as e:
    print(f"An error occurred: {e}")
