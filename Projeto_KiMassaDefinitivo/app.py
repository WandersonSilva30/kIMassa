from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
import os
from utils.excel_manager import ExcelManager
from datetime import datetime

app = Flask(__name__)
app.config.from_object("config")
app.secret_key = 'super secret key'  # Necessário para flash messages

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Usuário fixo para demonstração
USERS = {
    "ADM": {"password": "123456", "id": "ADM"}
}

class User(UserMixin):
    def __init__(self, id):
        self.id = id

    def get_id(self):
        return str(self.id)

@login_manager.user_loader
def load_user(user_id):
    if user_id in USERS:
        return User(user_id)
    return None

excel_manager = ExcelManager(base_path=os.path.dirname(os.path.abspath(__file__)))

@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        user_data = USERS.get(username)

        if user_data and user_data["password"] == password:
            user = User(username)
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash("Usuário ou senha inválidos")
    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route("/")
@login_required
def index():
    return redirect(url_for('dashboard'))

@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")

@app.route("/estoque")
@login_required
def estoque():
    products = excel_manager.get_products().to_dict(orient='records')
    return render_template("estoque.html", products=products)

@app.route("/pedidos-pendentes")
@login_required
def pedidos_pendentes():
    orders = excel_manager.get_orders()
    pending_orders = orders[orders["Status_Pagamento"] == "Pendente"].to_dict(orient='records')
    return render_template("pedidos_pendentes.html", pending_orders=pending_orders)

@app.route("/novo-pedido", methods=["GET", "POST"])
@login_required
def novo_pedido():
    if request.method == "POST":
        client = request.form["cliente"]
        product_id = request.form["produto_id"]
        quantity = int(request.form["quantidade"])

        product = excel_manager.get_product_by_id(product_id)
        if not product:
            flash("Produto não encontrado")
            return redirect(url_for('novo_pedido'))

        if not excel_manager.update_product_stock(product_id, quantity):
            flash("Estoque insuficiente ou erro ao atualizar estoque")
            return redirect(url_for('novo_pedido'))

        valor_total = quantity * product["Preco_Unitario"]
        order_data = {
            "Cliente": client,
            "Produto_ID": int(product_id),
            "Nome_Produto": product["Nome"] + " " + product["Tamanho"],
            "Quantidade": quantity,
            "Preco_Unitario": product["Preco_Unitario"],
            "Valor_Total": valor_total,
            "Data_Pedido": datetime.now().strftime("%Y-%m-%d"),
            "Status_Pagamento": "Pendente",
            "Data_Pagamento": ""
        }

        if excel_manager.add_order(order_data):
            excel_manager.update_daily_sales(datetime.now(), valor_total)
            month_year = datetime.now().strftime("%Y-%m")
            excel_manager.update_monthly_sales(month_year, valor_total)
            flash("Pedido registrado com sucesso!")
            return redirect(url_for('pedidos_pendentes'))
        else:
            flash("Erro ao registrar pedido")
    
    products = excel_manager.get_products().to_dict(orient='records')
    return render_template("novo_pedido.html", products=products)

@app.route("/vendas-dia")
@login_required
def vendas_dia():
    today_str = datetime.now().strftime("%Y-%m-%d")
    daily_reports = excel_manager.get_daily_reports()
    total_sales_today = daily_reports[daily_reports["Data"] == today_str]["Total_Vendas_Dia"].sum()
    
    # Buscar pedidos do dia
    orders = excel_manager.get_orders()
    today_orders = orders[orders["Data_Pedido"] == today_str].to_dict(orient='records')
    
    return render_template("vendas_dia.html", total_sales_today=total_sales_today, today_orders=today_orders)

@app.route("/reports")
@login_required
def reports():
    return render_template("reports.html")

# APIs existentes mantidas para compatibilidade
@app.route("/api/v1/products", methods=["GET"])
@login_required
def get_products():
    products = excel_manager.get_products().to_dict(orient='records')
    return jsonify(products)

@app.route("/api/v1/orders", methods=["GET", "POST"])
@login_required
def handle_orders():
    if request.method == "POST":
        data = request.json
        product_id = data["produto_id"]
        quantity = int(data["quantidade"])
        client = data["cliente"]

        product = excel_manager.get_product_by_id(product_id)
        if not product:
            return jsonify({"error": "Produto não encontrado"}), 404

        if not excel_manager.update_product_stock(product_id, quantity):
            return jsonify({"error": "Estoque insuficiente ou erro ao atualizar estoque"}), 400

        valor_total = quantity * product["Preco_Unitario"]
        order_data = {
            "Cliente": client,
            "Produto_ID": int(product_id),
            "Nome_Produto": product["Nome"] + " " + product["Tamanho"],
            "Quantidade": quantity,
            "Preco_Unitario": product["Preco_Unitario"],
            "Valor_Total": valor_total,
            "Data_Pedido": datetime.now().strftime("%Y-%m-%d"),
            "Status_Pagamento": "Pendente",
            "Data_Pagamento": ""
        }

        if excel_manager.add_order(order_data):
            excel_manager.update_daily_sales(datetime.now(), valor_total)
            month_year = datetime.now().strftime("%Y-%m")
            excel_manager.update_monthly_sales(month_year, valor_total)
            return jsonify({"message": "Pedido registrado com sucesso!"}), 201
        return jsonify({"error": "Erro ao registrar pedido"}), 500
    else: # GET
        orders = excel_manager.get_orders().to_dict(orient='records')
        return jsonify(orders)

@app.route("/api/v1/orders/<int:order_id>/payment", methods=["PUT"])
@login_required
def update_payment_status(order_id):
    data = request.json
    status = data["status"]
    payment_date = datetime.now().strftime("%Y-%m-%d") if status == "Pago" else ""

    if excel_manager.update_order_payment_status(order_id, status, payment_date):
        return jsonify({"message": "Status de pagamento atualizado com sucesso!"}), 200
    return jsonify({"error": "Erro ao atualizar status de pagamento ou pedido não encontrado"}), 404

@app.route("/api/v1/production", methods=["POST"])
@login_required
def add_production():
    data = request.json
    massas_produzidas = int(data["massas_produzidas"])
    sacos_10kg = int(data.get("sacos_trigo_10kg", 0))
    sacos_20kg = int(data.get("sacos_trigo_20kg", 0))

    consumption_data = {
        "Data": datetime.now().strftime("%Y-%m-%d"),
        "Massas_Produzidas": massas_produzidas,
        "Sacos_Trigo_10kg": sacos_10kg,
        "Sacos_Trigo_20kg": sacos_20kg
    }

    if excel_manager.add_consumption_record(consumption_data):
        return jsonify({"message": "Produção e consumo de trigo registrados com sucesso!"}), 201
    return jsonify({"error": "Erro ao registrar produção e consumo de trigo"}), 500

@app.route("/api/v1/stock", methods=["GET"])
@login_required
def get_stock():
    products = excel_manager.get_products().to_dict(orient='records')
    return jsonify(products)

# Novas rotas para controle de estoque
@app.route("/api/v1/stock/add", methods=["POST"])
@login_required
def add_stock():
    try:
        data = request.json
        product_id = int(data["product_id"])
        quantity = int(data["quantity"])

        if quantity <= 0:
            return jsonify({"success": False, "message": "Quantidade deve ser maior que zero"}), 400

        if excel_manager.add_product_stock(product_id, quantity):
            return jsonify({"success": True, "message": "Estoque adicionado com sucesso!"})
        else:
            return jsonify({"success": False, "message": "Erro ao adicionar estoque"}), 500
    except Exception as e:
        return jsonify({"success": False, "message": f"Erro: {str(e)}"}), 500

@app.route("/api/v1/stock/update", methods=["POST"])
@login_required
def update_stock():
    try:
        data = request.json
        product_id = int(data["product_id"])
        new_quantity = int(data["new_quantity"])

        if new_quantity < 0:
            return jsonify({"success": False, "message": "Quantidade não pode ser negativa"}), 400

        if excel_manager.set_product_stock(product_id, new_quantity):
            return jsonify({"success": True, "message": "Estoque atualizado com sucesso!"})
        else:
            return jsonify({"success": False, "message": "Erro ao atualizar estoque"}), 500
    except Exception as e:
        return jsonify({"success": False, "message": f"Erro: {str(e)}"}), 500

# Nova rota para calcular valor total do pedido
@app.route("/api/v1/calculate-order-total", methods=["POST"])
@login_required
def calculate_order_total():
    try:
        data = request.json
        product_id = int(data["product_id"])
        quantity = int(data["quantity"])

        product = excel_manager.get_product_by_id(product_id)
        if not product:
            return jsonify({"success": False, "message": "Produto não encontrado"}), 404

        total_value = quantity * product["Preco_Unitario"]
        
        return jsonify({
            "success": True,
            "product_name": f"{product['Nome']} {product['Tamanho']}",
            "unit_price": product["Preco_Unitario"],
            "quantity": quantity,
            "total_value": total_value,
            "available_stock": product["Estoque_Atual"]
        })
    except Exception as e:
        return jsonify({"success": False, "message": f"Erro: {str(e)}"}), 500

@app.route("/api/v1/reports/daily", methods=["GET"])
@login_required
def get_daily_reports():
    reports = excel_manager.get_daily_reports().to_dict(orient='records')
    return jsonify(reports)

@app.route("/api/v1/reports/monthly", methods=["GET"])
@login_required
def get_monthly_reports():
    reports = excel_manager.get_monthly_reports().to_dict(orient='records')
    return jsonify(reports)

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0')
