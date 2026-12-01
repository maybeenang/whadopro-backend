import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# create engine to connect to database
engine = create_engine(os.environ.get("WHADOPRO_DATABASE_URL", "mysql+mysqlconnector://root:@localhost:3306/whadopro"))
