import urllib.parse
import pytz, os
import requests
import json, requests
from datetime import datetime, timedelta, time
import pandas as pd
import create_db

def generateSTOCAHSTIC(isin, lastdate=datetime.now(create_db.TIMEZONE).strftime('%Y-%m-%d')):
    dbconn = create_db.set_db_connection()
    dbcursor = dbconn.cursor()
    sql_select_query = "select data_time,open,high,low,close from symbol_data, symbols where "\
                       "symbols.idsymbols=symbol_data.idsymbol and symbols.isin ='" + isin + "' and data_time <= '"\
                       + lastdate + "' order by data_time;"
    dbcursor.execute(sql_select_query)
    ohlc_df = pd.DataFrame(dbcursor.fetchall())
    ohlc_df.columns = ['date', 'open', 'high', 'low', 'close']

    dbconn.close()
    k_period = 14
    d_period = 5

    ohlc_df['lowest_low'] = ohlc_df['low'].rolling(window=k_period).min()
    ohlc_df['highest_high'] = ohlc_df['high'].rolling(window=k_period).max()
    ohlc_df['%K'] = 100 * ((ohlc_df['close'] - ohlc_df['lowest_low']) / (ohlc_df['highest_high'] - ohlc_df['lowest_low']))

    # Calculate %D (3-period moving average of %K)
    ohlc_df['%D'] = ohlc_df['%K'].rolling(window=d_period).mean()

    #last_row = ohlc_df.iloc[-1]
    #econd_last_row = ohlc_df.iloc[-2]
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

    ohlc_df['buy_signal'] = (ohlc_df['%K'] > ohlc_df['%D'])
    ohlc_df['sell_signal'] = (ohlc_df['%K'] < ohlc_df['%D'])
    return ohlc_df[-2:]

    # Display the first few rows with MACD and Signal Line
    #print(ohlc_df[['date', 'close', '%K', '%D', 'buy_signal', 'sell_signal']])

#generateSTOCAHSTIC("INE144J01027")