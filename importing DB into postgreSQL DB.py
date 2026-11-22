import pandas as pd
from sqlalchemy import create_engine
import logging
import os

#configure logging format
logging.basicConfig(level=logging.INFO,format="%(asctime)s- %(levelname)s - %(message)s")

#loaded the files using pandas
titles=pd.read_csv(r"C:\Users\city\Desktop\archive\titles.csv")
credits=pd.read_csv(r"C:\Users\city\Desktop\archive\credits.csv")

#connect python script to the PostgreSQL docker container
logging.info("Loading CSV files...")
engine=os.getenv(create_engine("postgresql+psycopg2://postgres:yourpassword@localhost:5432/postgres"))

#inserting the data directly into PostgreSQL tables
logging.info("Inserting titles into PostgreSQL...")
titles.to_sql("products",engine,if_exists="replace",index=False)
logging.info("Inserting credits into PostgreSQL...")
credits.to_sql("credits",engine,if_exists="replace",index=False)


