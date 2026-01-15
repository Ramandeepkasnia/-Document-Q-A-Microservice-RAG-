from app.core.database import Base, engine
from app.models.document import Document  # important: registers model

if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    print("✅ Database initialized successfully")
