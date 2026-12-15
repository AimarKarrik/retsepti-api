from flask import Flask, request
import json
import random

def read_json_file(recipe_file_path):
    with open(recipe_file_path, 'r', encoding='utf-8') as file:
        data = json.load(file)
    return data

def write_json_file(data):
    try:
        with open(recipe_file_path, 'w', encoding='utf-8') as file:
            json.dump(data, file, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Error writing to file: {e}")
        return False
    return True

recipe_file_path = 'recipes.json'
recipes = read_json_file(recipe_file_path)
categories = list(set(recipe.get('category', '') for recipe in recipes))
tools = list(set(tool for recipe in recipes for tool in recipe.get('necessary_tools', [])))


app = Flask(__name__)


@app.route("/tools")
def get_all_tools():
    return tools

@app.route("/categories")
def get_all_categories():
    return categories

@app.route("/recipe")
def get_all_recipes():
    return recipes

@app.route("/recipe/random")
def get_random_recipe():
    if not recipes:
        return {"error": "Retsepte ei ole"}, 404
    return random.choice(recipes)

@app.route("/recipe/sorted-by-time")
def get_recipes_sorted_by_time():
    sorted_recipes = recipes.copy()

    for i in range(len(sorted_recipes)):
        for j in range(len(sorted_recipes) - 1):
            if sorted_recipes[j]["preparation_time"] > sorted_recipes[j + 1]["preparation_time"]:
                sorted_recipes[j], sorted_recipes[j + 1] = sorted_recipes[j + 1], sorted_recipes[j]
    return sorted_recipes

@app.route("/recipe/ingredient/<string:search_ingredient>")
def search_recipes_by_ingredient(search_ingredient):
    filtered_recipes = []
    search_ingredient_lower = search_ingredient.lower().strip()

    for recipe in recipes:
        recipe_ingredients = recipe.get('ingredients', [])
        ingredient_found = False
        for ingredient in recipe_ingredients:
            if search_ingredient_lower in ingredient.lower():
                ingredient_found = True
                break

        if ingredient_found:
            filtered_recipes.append(recipe)

    if not filtered_recipes:
        return {"error": "Sellise koostisosaga retsepte ei leitud"}, 404
    return filtered_recipes

@app.route("/recipe/max-time/<int:max_time>")
def get_recipes_by_max_time(max_time):
    filtered_recipes = []
    if max_time <= 0:
        return {"error": "Valmistamisaeg peab olema suurem kui 0"}, 400

    for recipe in recipes:
        preparation_time = recipe.get('preparation_time')
        if preparation_time is not None:
            if preparation_time <= max_time:
                filtered_recipes.append(recipe)

    if not filtered_recipes:
        return {"error": "Sobiva valmistamisajaga retsepte ei leitud"}, 404
    return filtered_recipes

@app.route("/shopping-list/<string:recipe_ids_text>")
def create_shopping_list(recipe_ids_text):
    recipe_ids = []
    for recipe_id_text in recipe_ids_text.split(","):
        try:
            recipe_ids.append(int(recipe_id_text.strip()))
        except ValueError:
            return {"error": "Retseptide ID-d peavad olema täisarvud"}, 400
        
    shoppinglist = []
    selected_recipe_names = []

    for recipe_id in recipe_ids:
        recipe_found = False
        for recipe in recipes:
            if recipe.get("id") == recipe_id:
                recipe_found = True
                selected_recipe_names.append(recipe["name"])
                shoppinglist.extend(recipe.get("ingredients", []))
                break

        if not recipe_found:
            return {"error": f"Retsepti ID-ga {recipe_id} ei leitud"}, 404
        
    return {"recipes": selected_recipe_names, "shopping_list": shoppinglist}

@app.route("/recipe", methods=["POST"])
def post_recipe():
    data = json.loads(request.data)
    recipes_without_id = [{k: v for k, v in d.items() if k != 'id'} for d in recipes]
    if data in recipes_without_id:
        return {"error": "Recipe Already Exists"}, 400
    
    data["id"] = recipes[-1]["id"] + 1 
    recipes.append(data)
    write_json_file(recipes)
    return data, 201


@app.route("/recipe/id/<int:recipe_id>", methods=["DELETE"])
def delete_recipe(recipe_id):
    for recipe in recipes:
            if recipe.get('id') == recipe_id:
                recipes.pop(recipes.index(recipe))
                write_json_file(recipes)
    return {"success": "Item was removed"}, 200

@app.route("/recipe/id/<int:recipe_id>")
def get_recipe_by_id(recipe_id):
    for recipe in recipes:
        if recipe.get('id') == recipe_id:
            return recipe
    return {"error": "Retsepti ei leitud"}, 404

@app.route("/recipe/category/<string:category>")
def get_recipes_by_category(category):
    filtered_recipes = []

    for recipe in recipes:
        if recipe.get('category', '').lower() == category.lower():
            filtered_recipes.append(recipe)

    if not filtered_recipes:
        return {"error": "Sellise kategooriaga retsepte ei leitud"}, 404
    
    return filtered_recipes

@app.route("/recipe/search/<string:search_name>")
def search_recipes_by_name(search_name):
    filtered_recipes = []
    search_name_lower = search_name.lower()

    for recipe in recipes:
        recipe_name = recipe.get('name', '')

        if search_name_lower in recipe_name.lower():
            filtered_recipes.append(recipe)

    if not filtered_recipes:
        return {"error": "Sellise nimega retsepte ei leitud"}, 404
    return filtered_recipes

@app.route("/recipe/tools/<string:search_tool>")
def search_recipes_by_tool(search_tool):
    filtered_recipes = []
    search_tool_lower = search_tool.lower().strip()

    for recipe in recipes:
        recipe_tools = recipe.get('necessary_tools', [])
        if any(search_tool_lower in tool.lower().strip() for tool in recipe_tools):
            filtered_recipes.append(recipe)

    if not filtered_recipes:
        return {"error": "Sellise tööriistaga retsepte ei leitud"}, 404
    return filtered_recipes