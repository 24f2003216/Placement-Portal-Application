import os
from flask import Flask
from models import db, User
from flask_login import LoginManager

def create_app():
    app = Flask(__name__)

    app.config['SECRET_KEY'] = 'a_very_secret_key_12345'

    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///placement_portal.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False 

    upload_path = os.path.join(app.root_path , "static/uploads")

    # making folder if it doesn't exist already
    os.makedirs(upload_path , exist_ok = True)

    app.config['UPLOAD_FOLDER'] = upload_path

    db.init_app(app)


    # manager login
    login_manager = LoginManager()
    login_manager.login_view = "auth.login"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        user_id = int(user_id)
        user_obj = User.query.get(user_id)
        return user_obj

    from routes.auth import auth_bp
    from routes.admin import admin_bp
    from routes.company import company_bp
    from routes.student import student_bp

    # route register
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp , url_prefix="/admin")
    app.register_blueprint(company_bp , url_prefix="/company")
    app.register_blueprint(student_bp , url_prefix="/student")

    @app.route("/")
    def home():

        from flask import redirect , url_for
        return redirect(url_for("auth.login"))

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug = True, port = 5000)
