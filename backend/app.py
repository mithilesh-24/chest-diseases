from flask import Flask
from flask_cors import CORS
from pymongo import MongoClient
from config import Config
from utils.jwt_utils import init_jwt
import os

app = Flask(__name__)
app.config.from_object(Config)
CORS(app, supports_credentials=True)

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

init_jwt(app.config["SECRET_KEY"])

client = MongoClient(app.config["MONGO_URI"], serverSelectionTimeoutMS=5000)
db = client["chestdiseases"]

try:
    db.users.create_index("email", unique=True)
    print("[OK] Connected to MongoDB Atlas")
except Exception as e:
    print(f"[WARN] MongoDB index creation deferred: {e}")

from routes.auth_routes import auth_bp
from routes.predict_routes import predict_bp
from routes.review_routes import review_bp

app.register_blueprint(auth_bp, url_prefix="/auth")
app.register_blueprint(predict_bp)
app.register_blueprint(review_bp)


@app.route("/")
def index():
    return {"message": "Chest X-Ray Disease Detection API", "status": "running"}


if __name__ == "__main__":
    app.run(debug=True, port=5000)
