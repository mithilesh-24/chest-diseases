import os

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "chest-xray-secret-key-2024")
    MONGO_URI = (
        "mongodb+srv://mithilesh_24:Mithi%402406@cluster0.j5q6jku.mongodb.net/"
        "chestdiseases?retryWrites=true&w=majority&appName=Cluster0"
    )
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")
    MODEL_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "model")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    JWT_EXPIRATION_HOURS = 24
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

    NUM_CLASSES = 8

    DISEASE_CLASSES = [
        "Atelectasis", "Cardiomegaly", "Effusion", "Infiltration",
        "Mass", "Nodule", "Pneumonia", "Pneumothorax",
    ]
