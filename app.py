from flask import Flask
from extensions import db, login_manager
from auth.routes import auth_bp
from tasks.routes import tasks_bp
from config import Config


app = Flask(__name__)
app.config.from_object(Config)


db.init_app(app)
login_manager.init_app(app)
login_manager.login_view = 'auth.login'


app.register_blueprint(auth_bp)
app.register_blueprint(tasks_bp)


with app.app_context():
    db.create_all()


if __name__ == '__main__':
    app.run(debug=True)