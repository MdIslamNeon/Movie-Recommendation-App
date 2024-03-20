#The __init__.py serves double duty: it will contain the application factory,
#and it tells Python that the flaskr directory should be treated as a python package.

from flask import Flask

def create_app():
    # initializing Flask framework
    app = Flask(__name__)
    app.config['SECRET_KEY'] = "key"

    # import all blueprints
    #from .views import views

    # now register these blueprints with the flask application
    #app.register_blueprint(views, url_prefix='/')
    
    return app