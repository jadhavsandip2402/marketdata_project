import csv
import string
import create_db
from datetime import datetime

def read_symbol_data(filename: string):
    with open(filename, mode='r') as file:
        dbconn = create_db.set_db_connection()
        dbcursor = dbconn.cursor()
        symbol_data = csv.reader(file)
        next(symbol_data, None)
        for line in symbol_data:
            sql_query = "INSERT INTO symbols (symbol,company_name,series,listing_date,paid_up_value,market_lot,isin,\
            face_value,idexchange) VALUES ('%s','%s','%s','%s',%s,%s,'%s',%s,%s);" % (line[0], line[1].replace("'",""), line[2],
                                                                                      datetime.strftime(datetime.strptime(line[3],"%d"
                                                                                                                "-%b-%y"),"%Y-%m-%d"),
                                                                                      int(line[4]),line[5], line[6],line[7], 2)
            print(sql_query)
            dbcursor.execute(sql_query)
            dbconn.commit()




