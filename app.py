from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()


def create_app():
    app = Flask(__name__)

    # basic config
    app.config['SECRET_KEY'] = 'change-this-in-prod'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///petitions.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # init extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # where to redirect if not logged in
    login_manager.login_view = 'login'

    # import models so Alembic sees them
    from models import User, Petition, Signature  # noqa

    # register routes
    from routes import bp
    app.register_blueprint(bp)

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
