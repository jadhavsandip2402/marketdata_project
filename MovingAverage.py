import urllib.parse
import pytz, os
import requests
import json, requests
from datetime import datetime, timedelta, time
import pandas as pd
import create_db

def generateSMA(isin, lastdate=datetime.now(create_db.TIMEZONE).strftime('%Y-%m-%d')):
    dbconn = create_db.set_db_connection()
    dbcursor = dbconn.cursor()
    sql_select_query = "select data_time,close from symbol_data, symbols where symbols.idsymbols=symbol_data.idsymbol "\
                        "and symbols.isin ='" + isin + "' and data_time <= '" + lastdate + "' order by data_time;"
    dbcursor.execute(sql_select_query)
    closepx_df = pd.DataFrame(dbcursor.fetchall())
    closepx_df.columns = ['date', 'close']

    dbconn.close()
    short_window = 10
    long_window = 200

    # Calculate the 10-period and 200-period SMA
    closepx_df['sma_short'] = closepx_df['close'].rolling(window=short_window).mean()
    closepx_df['sma_long'] = closepx_df['close'].rolling(window=long_window).mean()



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

    closepx_df['buy_signal'] = (closepx_df['sma_short'] > closepx_df['sma_long'])
    closepx_df['sell_signal'] = (closepx_df['sma_short'] < closepx_df['sma_long'])
    return closepx_df[-2:]

    # Display the first few rows with MACD and Signal Line
    #print(closepx_df[['date', 'close', 'sma_short', 'sma_long','buy_signal','sell_signal']])

def generateEMA(isin, lastdate=datetime.now(create_db.TIMEZONE).strftime('%Y-%m-%d')):
    dbconn = create_db.set_db_connection()
    dbcursor = dbconn.cursor()
    sql_select_query = "select data_time,close from symbol_data, symbols where symbols.idsymbols=symbol_data.idsymbol "\
                        "and symbols.isin ='" + isin + "' and data_time <= '" + lastdate + "' order by data_time;"
    dbcursor.execute(sql_select_query)
    closepx_df = pd.DataFrame(dbcursor.fetchall())
    closepx_df.columns = ['date', 'close']

    dbconn.close()
    short_window = 10
    long_window = 200

    # Calculate the 10-period and 200-period SMA
    closepx_df['ema_short'] = closepx_df['close'].ewm(span=short_window, adjust=False).mean()
    closepx_df['ema_long'] = closepx_df['close'].ewm(span=long_window, adjust=False).mean()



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

    closepx_df['buy_signal'] = (closepx_df['ema_short'] > closepx_df['ema_long'])
    closepx_df['sell_signal'] = (closepx_df['ema_short'] < closepx_df['ema_long'])
    return closepx_df[-2:]

    # Display the first few rows with MACD and Signal Line
    #print(closepx_df[['date', 'close', 'ema_short', 'ema_long', 'buy_signal', 'sell_signal']])


#generateSMA("INE144J01027")


#generateEMA("INE144J01027")