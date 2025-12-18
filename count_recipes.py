
from app.es_utils import ElasticsearchManager
from app.config import ES_HOSTS

manager = ElasticsearchManager(hosts=ES_HOSTS)
if manager.wait_for_es():
    count = manager.count_documents()
    print(f"Total recipes in Elasticsearch: {count}")
else:
    print("Elasticsearch is not available.")
