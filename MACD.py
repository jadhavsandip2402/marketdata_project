import urllib.parse
import pytz, os
import requests
import json, requests
from datetime import datetime, timedelta, time
import pandas as pd
import create_db

def generateMACD(isin, lastdate=datetime.now(create_db.TIMEZONE).strftime('%Y-%m-%d')):
    dbconn = create_db.set_db_connection()
    dbcursor = dbconn.cursor()
    sql_select_query = "select data_time,close from symbol_data, symbols where symbols.idsymbols=symbol_data.idsymbol "\
                        "and symbols.isin ='" + isin + "' and data_time <= '" + lastdate + "' order by data_time;"
    dbcursor.execute(sql_select_query)
    closepx_df = pd.DataFrame(dbcursor.fetchall())
    closepx_df.columns = ['date', 'close']

    dbconn.close()

    # Calculate the 12-period and 26-period EMA
    closepx_df['ema8'] = closepx_df['close'].ewm(span=7, adjust=False).mean()
    closepx_df['ema17'] = closepx_df['close'].ewm(span=17, adjust=False).mean()

    # Calculate MACD
    closepx_df['macd'] = closepx_df['ema8'] - closepx_df['ema17']

    # Calculate Signal Line (9-period EMA of MACD)
    closepx_df['signal_line'] = closepx_df['macd'].ewm(span=9, adjust=False).mean()
    #last_row = closepx_df.iloc[-1]
    #second_last_row = closepx_df.iloc[-2]
    #print(second_last_row)
    #print(last_row)
    #action = "NA"
    #if second_last_row['macd'] > second_last_row['signal_line'] and last_row['macd'] < last_row['signal_line']:
    #    action = "SELL"
    #elif second_last_row['macd'] < second_last_row['signal_line'] and last_row['macd'] > last_row['signal_line']:
    #    action = "BUY"
    #else:
    #    action = "NA"

    #return  action

    closepx_df['buy_signal'] = (closepx_df['macd'] > closepx_df['signal_line']) & (closepx_df['macd'].shift(1) <= closepx_df['signal_line'].shift(1))
    closepx_df['sell_signal'] = (closepx_df['macd'] < closepx_df['signal_line']) & (closepx_df['macd'].shift(1) >= closepx_df['signal_line'].shift(1))

    return closepx_df[-2:]

    # Display the first few rows with MACD and Signal Line
    #print(closepx_df[['date', 'close', 'macd', 'signal_line','buy_signal','sell_signal']])

#generateMACD("INE144J01027")