import json
import sys

def find_test_recipe_id():
    recipes = json.load(sys.stdin)
    for recipe in recipes:
        if recipe.get('recipe_name') == 'Test Recipe':
            return recipe.get('_id')
    return None

if __name__ == "__main__":
    test_recipe_id = find_test_recipe_id()
    if test_recipe_id:
        print(test_recipe_id)
