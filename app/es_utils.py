import time
from elasticsearch import Elasticsearch

class ElasticsearchManager:
    def __init__(self, hosts):
        self.es_client = Elasticsearch(hosts=hosts)
        self.index_name = "recipes"
        # Assuming only one host for simplicity here, though hosts can be a list
        self.es_host = hosts[0]["host"] 

    def count_documents(self):
        """인덱스의 모든 문서 수를 반환합니다."""
        try:
            response = self.es_client.count(index=self.index_name)
            return response['count']
        except Exception as e:
            print(f"Error counting documents: {e}")
            return 0


    def delete_index(self):
        """'recipes' 인덱스를 삭제합니다."""
        if self.es_client.indices.exists(index=self.index_name):
            print(f"Deleting index '{self.index_name}'...")
            self.es_client.indices.delete(index=self.index_name)

    def wait_for_es(self):
        """Elasticsearch가 준비될 때까지 대기합니다."""
        for _ in range(30):
            try:
                if self.es_client.ping():
                    print("Elasticsearch is ready.")
                    return True
            except Exception as e:
                print(f"Waiting for Elasticsearch... ({e})")
            time.sleep(2)
        return False

    def create_index(self):
        """'recipes' 인덱스를 생성합니다."""
        print(f"Creating index '{self.index_name}'...")
        mappings = {
            "properties": {
                "recipe_name": {"type": "text", "analyzer": "nori_custom", "search_analyzer": "standard", "fields": {"raw": {"type": "keyword"}}},
                "ingredients": {"type": "text", "analyzer": "nori_custom"},
                "instructions": {"type": "text", "analyzer": "nori"},
                "source_url": {"type": "keyword"},
                "category": {"type": "keyword"},
                "crawled_at": {"type": "date"}
            }
        }
        settings = {
            "analysis": {
                "tokenizer": {
                    "nori_tokenizer": {
                        "type": "nori_tokenizer",
                        "decompound_mode": "mixed"
                    }
                },
                "analyzer": {
                    "nori_custom": {
                        "tokenizer": "nori_tokenizer"
                    }
                }
            }
        }
        self.es_client.indices.create(
            index=self.index_name,
            mappings=mappings,
            settings=settings
        )


    def index_recipe(self, recipe_data):
        """레시피 데이터를 인덱싱합니다."""
        try:
            self.es_client.index(index=self.index_name, document=recipe_data)
        except Exception as e:
            print(f"Error indexing recipe: {e}")

    def search_recipes(self, recipe_name, include_ingredients, exclude_ingredients, categories):
        """재료, 카테고리 및 레시피 이름을 기반으로 레시피를 검색합니다."""
        
        search_query = {
            "query": {
                "bool": {
                    "must": [],
                    "should": [],
                    "must_not": [],
                    "filter": []
                }
            }
        }

        # 레시피 이름 쿼리 (제공된 경우)
        if recipe_name:
            search_query["query"]["bool"]["must"].append({
                "match": {
                    "recipe_name": {
                        "query": recipe_name,
                        "operator": "and"
                    }
                }
            })

        # 포함 재료 쿼리 (OR 조건)
        should_clauses_for_ingredients = []
        if include_ingredients:
            for ingredient in include_ingredients:
                should_clauses_for_ingredients.append({"match": {"ingredients": ingredient.strip()}})
            if should_clauses_for_ingredients: # should 절이 비어있지 않은 경우에만 추가
                search_query["query"]["bool"]["must"].append({"bool": {"should": should_clauses_for_ingredients, "minimum_should_match": 1}})

        # 제외 재료 쿼리
        if exclude_ingredients:
            for ingredient in exclude_ingredients:
                search_query["query"]["bool"]["must_not"].append({"match": {"ingredients": ingredient.strip()}})

        # 카테고리 필터 쿼리
        if categories:
            search_query["query"]["bool"]["filter"].append({"terms": {"category": categories}})
        
        
        try:
            response = self.es_client.search(index=self.index_name, body=search_query, size=100)
            return [hit['_source'] for hit in response['hits']['hits']]
        except Exception as e:
            print(f"Error during search: {e}")
            return []

    def get_all_categories(self):
        """Elasticsearch에서 모든 고유 카테고리 목록을 가져옵니다."""
        try:
            query = {
                "size": 0,
                "aggs": {
                    "categories": {
                        "terms": {"field": "category", "size": 100}
                    }
                }
            }
            response = self.es_client.search(index=self.index_name, body=query)
            categories = [bucket['key'] for bucket in response['aggregations']['categories']['buckets']]
            return sorted(categories)
        except Exception as e:
            print(f"Error getting categories: {e}")
            return []

    def get_ingredients_by_name(self, recipe_name):
        """레시피 이름으로 재료 목록을 가져옵니다."""
        try:
            query = {
                "query": {
                    "term": { # 정확한 매치를 위해 term 쿼리 사용
                        "recipe_name.raw": recipe_name
                    }
                },
                "_source": ["ingredients"]
            }
            response = self.es_client.search(index=self.index_name, body=query, size=1)
            if response['hits']['hits']:
                return response['hits']['hits'][0]['_source'].get('ingredients', [])
            return []
        except Exception as e:
            print(f"Error getting ingredients by name: {e}")
            return []

if __name__ == '__main__':
    # es_utils.py를 직접 실행했을 때 인덱스를 생성하도록 설정
    # ElasticsearchManager 인스턴스 생성 (여기서는 더미 호스트를 사용)
    # 실제 환경에서는 환경 변수 또는 적절한 설정을 통해 호스트를 전달해야 합니다.
    manager = ElasticsearchManager(hosts=[{"host": "localhost", "port": 9200}])
    if manager.wait_for_es():
        manager.create_index()
