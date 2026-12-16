# Projekti teema: Pythoni API, mis väljastab retsepte neid sisaldavast .json failist.
# Autorid: Aimar Karrik, Henri Ausin
# Eeskujuna kasutatud allikad: 
# https://flask.palletsprojects.com/en/latest/quickstart/
# https://docs.python.org/3/library/random.html
# https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status
#
# Käivitamisjuhend:
# 1. Vaja on Pythonit ja Flaski (pip install flask)
# 2. Ava terminal programmi kaustas, sisesta   flask --app program run
# 3. Ava Postmanis või veebibrauseris http://127.0.0.1:5000/recipe

from flask import Flask, request
import json
import random

recipe_file_path = 'recipes.json'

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

recipes = read_json_file(recipe_file_path)
categories = list(set(recipe.get('category', '') for recipe in recipes))
tools = list(set(tool for recipe in recipes for tool in recipe.get('necessary_tools', [])))
app = Flask(__name__)

# tagastab kõik retseptides kasutatavad tööriistad
@app.route("/tools")
def get_all_tools():
    return tools

# tagastab kõik retseptide kategooriad
@app.route("/categories")
def get_all_categories():
    return categories

# tagastab kõik retseptid
@app.route("/recipe")
def get_all_recipes():
    return recipes

# tagastab ühe juhuslikult valitud retsepti
@app.route("/recipe/random")
def random_recipe():
    return random.choice(recipes)

# otsib retsepte, mille koostisosade loendis esineb otsitav koostisosa
@app.route("/recipe/ingredient/<string:search_ingredient>")
def search_recipes_by_ingredient(search_ingredient):
    filtered_recipes = []
    search_ingredient_lower = search_ingredient.lower().strip()

    for recipe in recipes:
        for ingredient in recipe["ingredients"]:
            # kontrollib, kas otsitav sõna on koostisosa nimetuses
            if search_ingredient_lower in ingredient.lower():
                filtered_recipes.append(recipe)
                break

    if len(filtered_recipes) == 0:
        return {"error": "Sellise koostisosaga retsepte ei leitud"}, 404
    return filtered_recipes

# tagastab retseptid, mille valmistamisaeg jääb alla etteantud aja
@app.route("/recipe/max-time/<int:max_time>")
def recipes_by_max_time(max_time):
    filtered_recipes = []

    for recipe in recipes:
        preparation_time = recipe["preparation_time"]
        if preparation_time <= max_time:
            filtered_recipes.append(recipe)

    if len(filtered_recipes) == 0:
        return {"error": "Sobiva valmistamisajaga retsepte ei leitud"}, 404
    return filtered_recipes

# koostab komadega eraldatud retseptide ID-de põhjal ostunimekirja
@app.route("/shopping-list/<string:recipe_ids_text>")
def create_shopping_list(recipe_ids_text):
    recipe_ids = []
    # jagab sisestatud retseptide ID-d komade järgi osadeks
    for recipe_id_text in recipe_ids_text.split(","):
        recipe_ids.append(int(recipe_id_text))
        
    shoppinglist = []
    selected_recipe_names = []

    for recipe_id in recipe_ids:
        recipe_found = False
        for recipe in recipes:
            if recipe["id"] == recipe_id:
                recipe_found = True
                selected_recipe_names.append(recipe["name"])
                for ingredient in recipe["ingredients"]:
                    shoppinglist.append(ingredient)
                break

        if recipe_found == False:
            return {"error": f"Retsepti ID-ga {recipe_id} ei leitud"}, 404
        
    return {"recipes": selected_recipe_names, "shopping_list": shoppinglist}

# tagastab retseptid, milles on kuni etteantud arv koostisosi
@app.route("/recipe/max-ingredients/<int:max_ingredients>")
def recipes_by_max_ingredients(max_ingredients):
    filtered_recipes = []

    for recipe in recipes:
        ingredients = recipe["ingredients"]
        if len(ingredients) <= max_ingredients:
            filtered_recipes.append(recipe)

    if len(filtered_recipes) == 0:
        return {"error": "Sobiva arvu koostisosadega retsepte ei leitud"}, 404
    return filtered_recipes

# lisab uue retsepti ja salvestab selle faili (väljaarvatud juhul, kui see juba on olemas)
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

# kustutab failist retsepti etteantud ID põhjal
@app.route("/recipe/id/<int:recipe_id>", methods=["DELETE"])
def delete_recipe(recipe_id):
    for recipe in recipes:
            if recipe.get('id') == recipe_id:
                recipes.pop(recipes.index(recipe))
                write_json_file(recipes)
    return {"success": "Item was removed"}, 200

# tagastab ühe retsepti tema ID järgi
@app.route("/recipe/id/<int:recipe_id>")
def get_recipe_by_id(recipe_id):
    for recipe in recipes:
        if recipe.get('id') == recipe_id:
            return recipe
    return {"error": "Retsepti ei leitud"}, 404

# tagastab kõik valitud kategooria retseptid
@app.route("/recipe/category/<string:category>")
def recipes_by_category(category):
    filtered_recipes = []

    for recipe in recipes:
        if recipe["category"].lower() == category.lower():
            filtered_recipes.append(recipe)

    if len(filtered_recipes) == 0:
        return {"error": "Sellise kategooriaga retsepte ei leitud"}, 404
    
    return filtered_recipes

# otsib retsepte nende nimede või nimede osade järgi
@app.route("/recipe/search/<string:search_name>")
def recipes_by_name(search_name):
    filtered_recipes = []
    search_name_lower = search_name.lower()

    for recipe in recipes:
        recipe_name = recipe["name"]

        if search_name_lower in recipe_name.lower():
            filtered_recipes.append(recipe)

    if len(filtered_recipes) == 0:
        return {"error": "Sellise nimega retsepte ei leitud"}, 404
    return filtered_recipes

# tagastab retseptid, mille valmistamiseks kasutataks otsitavat tööriista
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