# app/config.py
import os

# Elasticsearch connection settings
ES_HOST = os.getenv("ELASTICSEARCH_HOST", "localhost")
ES_PORT = int(os.getenv("ELASTICSEARCH_PORT", "9200"))
ES_SCHEME = "http"
ES_HOSTS = [{"host": ES_HOST, "port": ES_PORT, "scheme": ES_SCHEME}]
