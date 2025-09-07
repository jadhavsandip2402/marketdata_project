import urllib.parse

import requests
import json, requests
from datetime import datetime, timedelta, time
import pandas as pd
import create_db


def get_historical_data(symbol, recordIndex):
    try:
        dbconn = create_db.set_db_connection()
        dbcursor = dbconn.cursor()
        fromDate = (symbol[3] + timedelta(days=1)).strftime("%Y-%m-%d")
        toDate = datetime.now(create_db.TIMEZONE).strftime("%Y-%m-%d")
        url = f'https://api.upstox.com/v2/historical-candle/NSE_EQ|{symbol[2]}/day/{toDate}/{fromDate}'
        #url = f'https://api.upstox.com/v2/historical-candle/NSE_EQ|INE221H01019/day/2024-07-06/1997-01-01'

        #print(url)
        req_result = requests.get(url, headers={'accept': 'application/json', }, params={}, timeout=5.0)
        candleResult = req_result.json()
        records = 0

        if 'data' in candleResult and 'candles' in candleResult['data'] and candleResult['data']['candles']:
            print('Retrieving record', recordIndex, 'for symbol', symbol)
            candleData = pd.DataFrame(candleResult['data']['candles'])
            candleData.columns = ['data_time', 'open', 'high', 'low', 'close', 'volume', 'open_interest']
            candleData['data_time'] = pd.to_datetime(candleData['data_time']).dt.tz_convert('Asia/Calcutta')
            candleData['idsymbol'] = symbol[0]
            dbcolumns = ",".join([str(i) for i in candleData.columns.tolist()])
            print("=======No of records in request: ", len(candleData), "======")
            records = len(candleData)
            updateDate = candleData['data_time'].max()
            for i, row in candleData.iterrows():
                sql_insert = "INSERT INTO symbol_data (" + dbcolumns + ") VALUES (" + "%s," * (len(row) - 1) + "%s)"
                #print(sql_insert)
                dbcursor.execute(sql_insert, tuple(row))
                dbconn.commit()
            sql_update = "UPDATE symbols set last_fetched_on='" + updateDate.strftime('%Y-%m-%d') + "' WHERE idsymbols=" + str(symbol[0])
            dbcursor.execute(sql_update)
            dbconn.commit()
        else:
            print("no data found for recordIndex ", recordIndex, ' for symbol ', symbol)

        #print(sql_update)

        #dbconn.close()
        return records


    except Exception as e:
        print(f'Exception occurred {e}')
        dbconn.close()


def get_isin_from_db():
    dbconn = create_db.set_db_connection()
    dbcursor = dbconn.cursor()
    sql_query = "select idsymbols, company_name, isin, last_fetched_on from symbols order by idsymbols"
    dbcursor.execute(sql_query)
    isin_info = dbcursor.fetchall()
    print("Fetching data for ", len(isin_info), " records")
    total_records = 0
    i = 0
    dbconn.close()
    for sym in isin_info:
        i += 1
        total_records += get_historical_data(sym, i)

    print("Downloaded ", total_records, " from Upstox")


def update_date_in_symbol_table():
    dbconn = create_db.set_db_connection()
    dbcursor = dbconn.cursor()
    sql_query = "update symbols set last_fetched_on = '1997-01-01'"
    dbcursor.execute(sql_query)
    dbconn.commit()
    dbconn.close()


#get_historical_data("dummy",1)
get_isin_from_db()
#update_date_in_symbol_table()
