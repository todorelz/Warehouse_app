from flask import Flask, render_template, request, redirect, url_for
from models import db, Purchase, Product, Sell
from utils import string_handler, sum_quantity
from sqlalchemy import func, literal


app = Flask(__name__) 

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///warehouse.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()

@app.get('/')
def index():
    return render_template('index.html')    

@app.get('/form/purchase')
def index_purchase():
    return render_template('index_purchase.html')

@app.get('/form/sell')
def index_sell():
    products = Product.query.all()
    message = 'Brak brak poduktów w magazynie' if not products else None
    return render_template('index_sell.html', products_zmienna = products, message = message) # przekazuję z Pytona do httml product_zmienna, by po niej iterować
        
@app.get('/warehouse')
def index_warehouse():
    # wylistować wszystkie produkty z tabeli Products i dodać saldo zakupu i sprzedaży dla każdego z produktów
    products = Product.query.all()
    warehouse = []
    print(products)
    for product in products:
        warehouse_quantity = sum_quantity(Purchase,product.id)-sum_quantity(Sell,product.id)
        if warehouse_quantity > 0:
            warehouse_product =  product.name, warehouse_quantity
            warehouse.append(warehouse_product)
   
    return render_template('index_warehouse.html', warehouse = warehouse)

@app.get('/history')
def index_history():
    # kwerenda sql
    q1 = (
        db.session.query(
            Purchase.id.label("tx_id"),
            Purchase.quantity,
            Purchase.price,
            Purchase.created_at,
            Purchase.product_id,
            Product.name.label("product_name"),
            literal("zakup").label("typ"),
            )
            .join(Product, Purchase.product_id == Product.id)
        )
    q2 = (
        db.session.query(
            Sell.id.label("tx_id"),
            Sell.quantity,
            Sell.price,
            Sell.created_at,
            Sell.product_id,
            Product.name.label("product_name"),
            literal("sprzedaż").label("typ"),
        )
        .join(Product, Sell.product_id == Product.id)
    )
    result = q1.union_all(q2).all()
    
    print(result)

  
    return render_template('index_history.html')

@app.post('/purchase/add')
def add_purchase():
    data=request.form
    name = string_handler(data.get('nazwa_produktu'))
    try:
        purchase_price = float(string_handler(data.get('cena_zakupu')))
        purchase_quantity = int(string_handler(data.get('ilosc_sztuk')))
    except ValueError:
        return render_template('index_purchase.html', message = 'błąd danych')
    
    if name:
        exists = Product.query.filter(Product.name == name).first() #sprawdzam w bazie danych Product czy dany produkt istnieje juz w bazie
        if not exists:  #jeżeli nie isyiej e trzeba stworzyć instancję Python (nową linijkę) i wpisać do bazy
            product_instancja = Product(name=name) #obiekt Python o atrybucie name, id doda się dopiero po dodaniu do bazy danych
            db.session.add(product_instancja)
            db.session.commit()
            product_instancja = Product.query.filter(Product.name==name).first()
        else:
            product_instancja = Product.query.filter(Product.name==name).first()

        purchase_instancja = Purchase(product_id=product_instancja.id, price=purchase_price, quantity=purchase_quantity)
        db.session.add(purchase_instancja)
        db.session.commit()

        return render_template('index_purchase.html', message = 'dane wprowadzone poprawnie')

@app.post('/sell/add')
def add_sell():
    data=request.form
    product_id = int(string_handler(data.get('product_id')))
    try:
        sell_price = float(string_handler(data.get('cena_sprzedazy')))
        sell_quantity = int(string_handler(data.get('ilosc_sztuk')))
    except ValueError:
        return render_template('index_sell.html', message = 'błąd danych') 

# aby sprzedać produkt musz a zaistnieć następujące warunki:
# 1. produkt musi istnieć w bazie purchase 
# 2.  musi być wystarczajaca ilość produktów w magazynie tzn że suma zakupów danego produktu minus suma dotychczasowych sprzedaży 
#   >= od planowanej sprzedaży
    if product_id:
        warehouse_quantity = sum_quantity(Purchase,product_id)-sum_quantity(Sell,product_id)
        if sell_quantity <=warehouse_quantity:
            sale_instancja = Sell(product_id=product_id, price=sell_price, quantity=sell_quantity)
            db.session.add(sale_instancja)
            db.session.commit()
            return render_template('index_sell.html', message = 'sprzedaż utworzona poprawnie')
        else:
            return render_template('index_sell.html', message = 'za mało produktów w magazynie')

if __name__== "__main__":
    app.run(debug=True)