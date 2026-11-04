import os
from functools import lru_cache

from google.cloud import firestore

from app.core.config import settings


@lru_cache
def get_db():
    """Crea el cliente de Firestore la primera vez que se necesita (no al importar)."""
    if settings.FIRESTORE_EMULATOR_HOST:
        # El cliente detecta esta variable y se conecta al emulador sin credenciales.
        os.environ["FIRESTORE_EMULATOR_HOST"] = settings.FIRESTORE_EMULATOR_HOST
        return firestore.Client(project=settings.FIREBASE_PROJECT_ID)

    if settings.FIREBASE_CREDENTIALS_PATH:
        import firebase_admin
        from firebase_admin import credentials
        from firebase_admin import firestore as admin_firestore

        if not firebase_admin._apps:
            cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
            firebase_admin.initialize_app(cred, {"projectId": settings.FIREBASE_PROJECT_ID})
        return admin_firestore.client()

    return firestore.Client(project=settings.FIREBASE_PROJECT_ID)
