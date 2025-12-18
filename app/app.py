from flask import Flask, render_template, request, jsonify
from es_utils import ElasticsearchManager
from config import ES_HOSTS

app = Flask(__name__)
app.config.from_object('config')  # Load config from config.py

es_manager = ElasticsearchManager(hosts=ES_HOSTS)

@app.route('/count_documents', methods=['GET'])
def count_documents():
    count = es_manager.count_documents()
    return jsonify({"count": count})

@app.route('/', methods=['GET', 'POST'])
def index():
    context = {
        'recipes': [],
        'search_performed': False,
        'all_categories': es_manager.get_all_categories(),
        'selected_categories': [],
        'recipe_name_str': '',
        'include_str': '',
        'exclude_str': ''
    }

    if request.method == 'POST':
        context['search_performed'] = True
        context['recipe_name_str'] = request.form.get('recipe_name', '')
        context['include_str'] = request.form.get('include_ingredients', '')
        context['exclude_str'] = request.form.get('exclude_ingredients', '')
        context['selected_categories'] = request.form.getlist('categories')

        include_ingredients = [ing.strip() for ing in context['include_str'].split(',') if ing.strip()]
        exclude_ingredients = [ing.strip() for ing in context['exclude_str'].split(',') if ing.strip()]
        
        context['recipes'] = es_manager.search_recipes(
            context['recipe_name_str'],
            include_ingredients, 
            exclude_ingredients, 
            context['selected_categories']
        )

    return render_template('index.html', **context)

@app.route('/api/ingredients/<recipe_name>')
def get_ingredients_api(recipe_name):
    """레시피 이름으로 재료 목록을 찾아 JSON으로 반환하는 API"""
    ingredients = es_manager.get_ingredients_by_name(recipe_name)
    return jsonify(ingredients=ingredients)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)