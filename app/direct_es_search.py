
from elasticsearch import Elasticsearch
from config import ES_HOSTS

try:
    es_client = Elasticsearch(hosts=ES_HOSTS)
    index_name = "recipes"
    search_term = "김치찌개"

    search_query = {
        "query": {
            "match": {
                "recipe_name": search_term
            }
        },
        "size": 10
    }

    print(f"Searching for '{search_term}' in '{index_name}' index...")
    response = es_client.search(index=index_name, body=search_query)

    if response['hits']['hits']:
        print(f"Found {len(response['hits']['hits'])} results:")
        for hit in response['hits']['hits']:
            print(f"  - {hit['_source']['recipe_name']}")
    else:
        print(f"No results found for '{search_term}'.")

except Exception as e:
    print(f"An error occurred: {e}")
