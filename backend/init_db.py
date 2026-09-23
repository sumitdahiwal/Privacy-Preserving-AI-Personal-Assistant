from backend.database import Base, engine

# Import all models
from backend.models import *

Base.metadata.create_all(bind=engine)

print("Database Created Successfully!")