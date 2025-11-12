from flask import Flask, jsonify, request

app = Flask(__name__)

products = [
    {
        "id": 1,
        "name": "Брендовая футболка",
        "shortDescription": "Стильная футболка из хлопка",
        "description": "Качественная хлопковая футболка с классическим дизайном, подходит для повседневной носки.",
        "price": 49.99,
        "images": [
            "https://example.com/images/product1-1.jpg",
            "https://example.com/images/product1-2.jpg"
        ],
        "availableStock": 20,
        "categories": ["Одежда", "Мужская"]
    },
    {
        "id": 2,
        "name": "Кроссовки Nike",
        "shortDescription": "Легкие спортивные кроссовки",
        "description": "Легкие и комфортные кроссовки для тренировок и повседневной носки.",
        "price": 89.99,
        "images": [
            "https://example.com/images/product2-1.jpg"
        ],
        "availableStock": 15,
        "categories": ["Обувь", "Спорт"]
    },
    {
        "id": 3,
        "name": "Смартфон Pro X",
        "shortDescription": "Мощный смартфон",
        "description": "Флагманский смартфон с продвинутой камерой.",
        "price": 999.00,
        "images": [
            "https://example.com/images/product3-1.jpg"
        ],
        "availableStock": 5,
        "categories": ["Электроника", "Гаджеты"]
    }
]

# --- Корзина (эмуляция сессии) ---
cart = {
    "items": [],
    "totalCost": 0.0
}

# --- 1. Получить список всех товаров ---
@app.route('/api/products', methods=['GET'])
def get_products():
    result = []
    for p in products:
        result.append({
            "id": p["id"],
            "name": p["name"],
            "shortDescription": p["shortDescription"],
            "price": p["price"],
            "imageUrl": p["images"][0] if p["images"] else ""
        })
    return jsonify(result)

@app.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    product = next((p for p in products if p["id"] == product_id), None)
    if product:
        return jsonify(product)
    else:
        return jsonify({"error": "Product not found"}), 404

@app.route('/api/cart', methods=['POST'])
def add_to_cart():
    try:
        data = request.json
        product_id = data.get("productId")
        quantity = data.get("quantity", 1)
    except Exception:
        return jsonify({"error": "Invalid request body"}), 400

    if not product_id or not isinstance(quantity, int) or quantity < 1:
        return jsonify({"error": "Invalid productId or quantity"}), 400

    product = next((p for p in products if p["id"] == product_id), None)
    if not product:
        return jsonify({"error": "Product not found"}), 404

    if quantity > product["availableStock"]:
        return jsonify({"error": f"Not enough stock. Only {product['availableStock']} available."}), 400

    # Добавляем товар
    item = next((i for i in cart["items"] if i["productId"] == product_id), None)

    if item:
        item["quantity"] += quantity
        item["totalPrice"] = round(item["quantity"] * product["price"], 2)
    else:
        cart["items"].append({
            "productId": product["id"],
            "name": product["name"],
            "quantity": quantity,
            "pricePerUnit": product["price"],
            "totalPrice": round(quantity * product["price"], 2)
        })

    # Пересчет общей суммы
    total_cost = sum(i["totalPrice"] for i in cart["items"])
    cart["totalCost"] = round(total_cost, 2)

    return jsonify(cart), 200

@app.route('/api/cart', methods=['GET'])
def get_cart():
    return jsonify(cart)

@app.route('/api/cart', methods=['DELETE'])
def clear_cart():
    global cart
    cart = {
        "items": [],
        "totalCost": 0.0
    }
    return jsonify({"message": "Cart cleared successfully"}), 200



if __name__ == '__main__':
    app.run(debug=True, port=5001)

    