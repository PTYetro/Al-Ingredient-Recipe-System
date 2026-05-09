from datetime import datetime

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(32), nullable=False, default="user")
    nickname = db.Column(db.String(64))
    avatar = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "role": self.role,
            "nickname": self.nickname or self.username,
            "avatar": self.avatar,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None,
        }


class Ingredient(db.Model):
    __tablename__ = "ingredients"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, nullable=False)
    name_en = db.Column(db.String(64))
    category = db.Column(db.String(32), nullable=False, default="other")
    image_url = db.Column(db.String(255))

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "name_en": self.name_en,
            "category": self.category,
            "image_url": self.image_url,
        }


class Recipe(db.Model):
    __tablename__ = "recipes"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(128), nullable=False)
    description = db.Column(db.Text, nullable=False, default="")
    steps = db.Column(db.Text, nullable=False, default="")
    difficulty = db.Column(db.String(16), nullable=False, default="easy")
    cook_minutes = db.Column(db.Integer, nullable=False, default=30)
    image_url = db.Column(db.String(255))
    status = db.Column(db.String(16), nullable=False, default="approved")
    author_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    author = db.relationship("User", backref="recipes")
    ingredients = db.relationship(
        "RecipeIngredient", backref="recipe", cascade="all, delete-orphan"
    )

    def to_dict(self, include_ingredients=False):
        data = {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "steps": self.steps,
            "difficulty": self.difficulty,
            "cook_minutes": self.cook_minutes,
            "image_url": self.image_url,
            "status": self.status,
            "author_id": self.author_id,
            "author_name": self.author.username if self.author else "unknown",
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None,
        }
        if include_ingredients:
            data["ingredients"] = [
                {
                    "id": ri.ingredient_id,
                    "name": ri.ingredient.name if ri.ingredient else "",
                    "amount": ri.amount,
                }
                for ri in self.ingredients
            ]
        return data


class RecipeIngredient(db.Model):
    __tablename__ = "recipe_ingredients"
    id = db.Column(db.Integer, primary_key=True)
    recipe_id = db.Column(db.Integer, db.ForeignKey("recipes.id"), nullable=False)
    ingredient_id = db.Column(db.Integer, db.ForeignKey("ingredients.id"), nullable=False)
    amount = db.Column(db.String(64), nullable=False, default="适量")

    ingredient = db.relationship("Ingredient")


class Favorite(db.Model):
    __tablename__ = "favorites"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    recipe_id = db.Column(db.Integer, db.ForeignKey("recipes.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    recipe = db.relationship("Recipe")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "recipe_id": self.recipe_id,
            "recipe": self.recipe.to_dict() if self.recipe else None,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None,
        }


class CookRecord(db.Model):
    __tablename__ = "cook_records"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    recipe_id = db.Column(db.Integer, db.ForeignKey("recipes.id"), nullable=False)
    rating = db.Column(db.Integer, nullable=False, default=5)
    status = db.Column(db.String(16), nullable=False, default="done")
    note = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    recipe = db.relationship("Recipe")
    user = db.relationship("User")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "recipe_id": self.recipe_id,
            "recipe_title": self.recipe.title if self.recipe else "",
            "user_name": self.user.username if self.user else "",
            "rating": self.rating,
            "status": self.status,
            "note": self.note,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None,
        }


class TrainTask(db.Model):
    __tablename__ = "train_tasks"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)
    dataset_id = db.Column(db.Integer, db.ForeignKey("datasets.id"))
    epochs = db.Column(db.Integer, nullable=False, default=50)
    current_epoch = db.Column(db.Integer, default=0)
    status = db.Column(db.String(16), nullable=False, default="pending")
    loss = db.Column(db.Float, default=0.0)
    accuracy = db.Column(db.Float, default=0.0)
    map50 = db.Column(db.Float, default=0.0)
    note = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    finished_at = db.Column(db.DateTime)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "dataset_id": self.dataset_id,
            "epochs": self.epochs,
            "current_epoch": self.current_epoch,
            "status": self.status,
            "loss": round(self.loss or 0.0, 4),
            "accuracy": round(self.accuracy or 0.0, 4),
            "map50": round(self.map50 or 0.0, 4),
            "note": self.note,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None,
            "finished_at": self.finished_at.strftime("%Y-%m-%d %H:%M:%S") if self.finished_at else None,
        }


class Dataset(db.Model):
    __tablename__ = "datasets"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)
    description = db.Column(db.Text, default="")
    image_count = db.Column(db.Integer, default=0)
    class_count = db.Column(db.Integer, default=0)
    source = db.Column(db.String(64), default="custom")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "image_count": self.image_count,
            "class_count": self.class_count,
            "source": self.source,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None,
        }


class ModelVersion(db.Model):
    __tablename__ = "model_versions"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)
    weight_path = db.Column(db.String(255), nullable=False)
    map50 = db.Column(db.Float, default=0.0)
    note = db.Column(db.Text, default="")
    is_active = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "weight_path": self.weight_path,
            "map50": round(self.map50 or 0.0, 4),
            "note": self.note,
            "is_active": bool(self.is_active),
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None,
        }
