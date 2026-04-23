from datetime import datetime


def create_user_doc(name, email, hashed_password):
    return {
        "name": name,
        "email": email,
        "password": hashed_password,
        "created_at": datetime.utcnow(),
        "predictions_count": 0,
    }
