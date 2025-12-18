
from app.es_utils import ElasticsearchManager
from app.config import ES_HOSTS

manager = ElasticsearchManager(hosts=ES_HOSTS)
if manager.wait_for_es():
    manager.delete_index()
    print("Index 'recipes' deleted.")
else:
    print("Elasticsearch is not available.")
