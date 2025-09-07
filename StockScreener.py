from datetime import datetime, timedelta, time
import pandas as pd
import create_db
from MACD import generateMACD
from Stochastic import generateSTOCAHSTIC
from MovingAverage import generateSMA, generateEMA


def stockscreener():
    todate = datetime.now(create_db.TIMEZONE).strftime("%Y-%m-%d")
    fromdate = (datetime.today() - timedelta(days=7)).strftime("%Y-%m-%d")

    dbconn = create_db.set_db_connection()
    dbcursor = dbconn.cursor()
    sql_select_query = "SELECT idsymbols,isin,symbol,company_name FROM stock_data.symbols,stock_data.symbol_data where" \
                       " symbols.idsymbols = symbol_data.idsymbol and symbol_data.volume > 1000000 and data_time" \
                       " between '" + fromdate + "' and '" + todate + "' group by idsymbols"
    dbcursor.execute(sql_select_query)
    stock_list = dbcursor.fetchall()

    screener_df = pd.DataFrame(
        columns=['ISIN', 'Name', 'Date', 'MACD_buy', 'MACD_sell', 'stoch_buy', 'stoch_sell', 'sma_buy', 'sma_sell', 'ema_buy',
                 'ema_sell'])
    for row in stock_list:
        screener = []
        macd_signal = generateMACD(row[1])
        stochastic_signal = generateSTOCAHSTIC(row[1])
        sma_signal = generateSMA(row[1])
        ema_signal = generateEMA(row[1])
        screener.append(row[1])
        screener.append(row[3])
        screener.append(macd_signal.iloc[1]['date'])
        screener.append(macd_signal.iloc[1]['buy_signal'])
        screener.append(macd_signal.iloc[1]['sell_signal'])
        screener.append(stochastic_signal.iloc[1]['buy_signal'])
        screener.append(stochastic_signal.iloc[1]['sell_signal'])
        screener.append(sma_signal.iloc[1]['buy_signal'])
        screener.append(sma_signal.iloc[1]['sell_signal'])
        screener.append(ema_signal.iloc[1]['buy_signal'])
        screener.append(ema_signal.iloc[1]['sell_signal'])
        new_row = pd.DataFrame([screener], columns=screener_df.columns)
        screener_df = pd.concat([screener_df, new_row], ignore_index=True)

    #filtered_buy = screener_df[
    #   (screener_df['MACD_buy'] == True) & (screener_df['stoch_buy'] == True) & (screener_df['sma_buy'] == True) & (
    #           screener_df['ema_buy'] == True)]
    #filtered_buy = screener_df[(screener_df['MACD_buy'] == True) & (screener_df['stoch_buy'] == True)]
    screener_df.to_csv('output.csv', sep=';', index=False)
    #print(filtered_buy)
    dbconn.close()
    #print(screen_df)


stockscreener()
