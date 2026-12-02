from flask import Flask
from config import Config
from utils.toast import register_toast_context
from routes.auth_routes import auth_bp
from routes.dashboard_routes import dashboard_bp
from routes.book_routes import book_bp
from routes.customer_routes import customer_bp
from routes.sales_routes import sales_bp
from routes.rental_routes import rental_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    register_toast_context(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(book_bp)
    app.register_blueprint(customer_bp)
    app.register_blueprint(sales_bp)
    app.register_blueprint(rental_bp)

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=app.config["DEBUG"])
