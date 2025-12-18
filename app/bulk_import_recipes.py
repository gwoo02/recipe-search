import requests
import json
import time
import os
from datetime import datetime
from es_utils import ElasticsearchManager
from config import ES_HOSTS

API_KEY = os.getenv("FOOD_API_KEY")
SERVICE_ID = "COOKRCP01"
DATA_TYPE = "json"

def fetch_and_index_recipes():
    """Fetch all recipes from the Food Safety Korea API and index them into Elasticsearch."""
    if not API_KEY:
        print("Error: FOOD_API_KEY environment variable not set.")
        return
        
    manager = ElasticsearchManager(hosts=ES_HOSTS)
    if not manager.wait_for_es():
        print("Elasticsearch is not available. Exiting.")
        return

    # Delete and re-create the index to ensure a clean slate
    try:
        manager.delete_index()
        manager.create_index()
        print("Index 'recipes' re-created successfully.")
    except Exception as e:
        print(f"Error re-creating index: {e}")
        return

    start_index = 1
    batch_size = 100
    total_indexed = 0

    while True:
        end_index = start_index + batch_size - 1
        url = f"http://openapi.foodsafetykorea.go.kr/api/{API_KEY}/{SERVICE_ID}/{DATA_TYPE}/{start_index}/{end_index}"
        
        print(f"Fetching recipes from index {start_index} to {end_index}...")

        try:
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()

            if "COOKRCP01" not in data or "row" not in data["COOKRCP01"]:
                print("No more recipes found or invalid API response format.")
                break
                
            recipes = data["COOKRCP01"]["row"]
            total_count = int(data["COOKRCP01"]["total_count"])

            if not recipes:
                print("No more recipes found.")
                break

            for recipe in recipes:
                instructions = []
                for i in range(1, 21):
                    manual_key = f"MANUAL{str(i).zfill(2)}"
                    manual_desc = recipe.get(manual_key)
                    if manual_desc:
                        instructions.append(manual_desc.strip())
                    else:
                        break
                
                recipe_data = {
                    "recipe_name": recipe.get("RCP_NM"),
                    "ingredients": [ing.strip() for ing in recipe.get("RCP_PARTS_DTLS", "").split(',')],
                    "instructions": "\n".join(instructions),
                    "source_url": recipe.get("ATT_FILE_NO_MK") or recipe.get("ATT_FILE_NO_MAIN", ""),
                    "category": recipe.get("RCP_PAT2"),
                    "crawled_at": datetime.utcnow().isoformat()
                }
                
                # Filter out recipes with no name or ingredients
                if not recipe_data["recipe_name"] or not recipe_data["ingredients"]:
                    continue

                manager.index_recipe(recipe_data)
                total_indexed += 1

            print(f"Indexed {len(recipes)} recipes. Total indexed: {total_indexed} / {total_count}")

            if end_index >= total_count:
                print("Finished indexing all recipes.")
                break

            start_index = end_index + 1
            time.sleep(1) # Be polite to the API server

        except requests.exceptions.RequestException as e:
            print(f"Error fetching data: {e}")
            break
        except (KeyError, json.JSONDecodeError) as e:
            print(f"Error parsing data: {e}")
            print(f"Problematic response content: {response.text}")
            break
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            break

if __name__ == "__main__":
    fetch_and_index_recipes()
