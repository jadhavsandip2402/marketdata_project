import mysql.connector
from mysql.connector import errorcode
import pytz, os

TIMEZONE = pytz.timezone("Asia/Calcutta")
def set_db_connection():
    mydb = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="stock_data"
    )
    return mydb
