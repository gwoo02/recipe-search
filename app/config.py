# app/config.py
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Elasticsearch connection settings
ES_HOST = os.getenv("ELASTICSEARCH_HOST", "localhost")
ES_PORT = int(os.getenv("ELASTICSEARCH_PORT", "9200"))
ES_SCHEME = "http"
ES_HOSTS = [{"host": ES_HOST, "port": ES_PORT, "scheme": ES_SCHEME}]

# Flask secret key. This should be overridden with a strong, random value in production.
# WARNING: The default key is for development only and is not secure.
SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev-secret-key")
