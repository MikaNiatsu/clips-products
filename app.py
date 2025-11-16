from flask import Flask
from controller.product_controller import bp as product_bp
from model.db import init_db


def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'dev-secret-key'

    # Initialize database (create tables if not exist)
    init_db()

    # Register blueprints (controllers)
    app.register_blueprint(product_bp)

    # Jinja filter para formato de moneda COP
    def format_cop(value):
        try:
            num = float(value)
        except (TypeError, ValueError):
            return value
        s = f"{num:,.0f}".replace(",", ".")
        return f"COP $ {s}"
    app.jinja_env.filters['cop'] = format_cop

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='127.0.0.1', port=5000, debug=True)