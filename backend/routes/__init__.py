from .auth import bp as auth_bp
from .recipe import bp as recipe_bp
from .recommend import bp as recommend_bp
from .predict import bp as predict_bp
from .train import bp as train_bp
from .dataset import bp as dataset_bp
from .model_manage import bp as model_manage_bp
from .dashboard import bp as dashboard_bp
from .upload import bp as upload_bp
from .favorite import bp as favorite_bp
from .cook_record import bp as cook_record_bp
from .ingredient import bp as ingredient_bp
from .user import bp as user_bp


def register_blueprints(app):
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(recipe_bp, url_prefix="/api/recipes")
    app.register_blueprint(recommend_bp, url_prefix="/api/recommend")
    app.register_blueprint(predict_bp, url_prefix="/api/predict")
    app.register_blueprint(train_bp, url_prefix="/api/train")
    app.register_blueprint(dataset_bp, url_prefix="/api/datasets")
    app.register_blueprint(model_manage_bp, url_prefix="/api/models")
    app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")
    app.register_blueprint(upload_bp, url_prefix="/api/upload")
    app.register_blueprint(favorite_bp, url_prefix="/api/favorites")
    app.register_blueprint(cook_record_bp, url_prefix="/api/cook-records")
    app.register_blueprint(ingredient_bp, url_prefix="/api/ingredients")
    app.register_blueprint(user_bp, url_prefix="/api/users")
