from sqlalchemy import create_engine, text
from datetime import datetime, timedelta
import yfinance as yf
import pandas as pd

USUARIO = 'root'
PASSWORD = 'abc.12345'
HOST = 'localhost'
PUERTO = '3306'
BASE_DATOS = 'tickers_agente'

URL_CONECCION = f"mysql+pymysql://{USUARIO}:{PASSWORD}@{HOST}:{PUERTO}/{BASE_DATOS}"
engine = create_engine(URL_CONECCION)

def registrarEmpresa(ticker : str, sector : str = None):
    ticker = ticker.upper().strip()
    info = yf.Ticker(ticker).info

    nombre = info.get('shortName') or info.get('longName') or ticker
    sectorTicker = sector or info.get('sector') or 'General'

    query = text("""
        INSERT IGNORE INTO empresas (ticker, nombre, sector, activa)
        VALUES (:ticker, :nombre, :sector, 1)
    """)

    with engine.begin() as conn:
        conn.execute(query, {"ticker": ticker, "nombre": nombre, "sector": sectorTicker})

def descargar_historico_ticker(ticker : str):
    ticker = ticker.upper().strip()

    query_fecha = text('SELECT MAX(fecha) FROM precios_diarios WHERE ticker = :ticker')
    with engine.connect() as conn:
        ultima_fecha = conn.execute(query_fecha, {'ticker' : ticker}).scalar()

    if ultima_fecha is None:
        #Sin historial previo Descargando 5 años
        df = yf.download(ticker, period='5y', interval='1d', progress=False)
    else:
        fecha_inicio = (ultima_fecha + timedelta(days=1)).strftime('%Y-%m-%d')
        hoy = datetime.now().strftime('%Y-%m-%d')

        if fecha_inicio <= hoy:
            #actualiza
            df = yf.download(ticker, start=fecha_inicio, interval='1d', progress=False)
        else: 
            #ya esta actualizado
            return

    if df.empty:
        return

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df = df.reset_index()
    df['ticker'] = ticker
    df['fecha'] = pd.to_datetime(df['Date']).dt.date
    df = df.rename(columns={
        'Open'  : 'open',
        'High'  : 'high', 
        'Low'   : 'low',
        'Close' : 'close',
        'Volume': 'volume'
    })

    columnas_tabla = ['ticker', 'fecha', 'open', 'high', 'low', 'close', 'volume']
    df_final = df[columnas_tabla].dropna(subset=['close'])

    df_final.to_sql('precios_diarios', con=engine, if_exists='append', index=False)

def actualizar_todas_las_empresas():
    query = text('SELECT ticker FROM empresas WHERE activa = 1')
    with engine.connect() as conn:
        tickers = [fila[0] for fila in conn.execute(query)]

    for t in tickers:
        descargar_historico_ticker(t)


descargar_historico_ticker('AMD')

