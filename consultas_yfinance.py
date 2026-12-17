import yfinance as yf

def ganadores():
    gainers = yf.screen("day_gainers", count=10)
    for stock in gainers["quotes"]:
        print(f"{stock['symbol']}: {stock['regularMarketChangePercent']:.2f}%")

def perdedores():
    losers = yf.screen("day_losers", count=10)
    for stock in losers["quotes"]:
        print(f"{stock['symbol']}: {stock['regularMarketChangePercent']:.2f}%")

def precioTicker(ticker):
    detalle = yf.Ticker(ticker)
    return detalle.info.get('currentPrice')

def historialTicker(ticker, periodo = '5y'):
    historial = yf.download(ticker, period=periodo, interval='1d', progress=False)

    if isinstance(historial.colums, historial.MultiIndex):
        historial.columns = historial.columns.get_level_values(0)
    
    return historial.tail()