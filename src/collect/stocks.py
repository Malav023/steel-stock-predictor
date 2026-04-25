import pandas as pd 
import yfinance as yf

from src.utils.config import ( 
    STOCK_TICKERS,
    INDEX_TICKERS,
    START_DATE,
    CACHE_FILES,
)

from src.utils.logger import get_logger
 
logger = get_logger(__name__)

def _fetch_tickers(tickers: list[str], start:str, end:str | None=None) -> pd.DataFrame: 
    logger.info(f"Fetching {len(tickers)} tickers from yfinance - start={start}")

    df=yf.download(
        tickers=tickers, 
        start=start, 
        end=end, 
        interval="1d", 
        auto_adjust=True, 
        progress=False, 
        threads=True, 
    )    

    if df.emtpy: 
        logger.warning("yfinanace returned empty dataframe")
        return df
    
    logger.info(f"Download {len(df)} rows, {len(df.columns)} columns")
    return df

def _load_cache(cache_path) -> pd.DataFrame | None: 
    if cache_path.exists(): 
        df=pd.read_parquet(cache_path)
        logger.info(f"Loaded cache: {cache_path.name} ({len(df)} rows)")
        return df
    return None

def _save_cache(df:pd.DataFrame, cache_path) -> None: 
    df.to_parquet(cache_path)
    logger.info(f"saved cache: {cache_path.name} ({len(df)} rows)")

def fetch_stocks(force_refresh: bool = False) -> pd.DataFrame:
    """
    Fetch stock prices for all tickers in config.STOCK_TICKERS.
 
    Args:
        force_refresh: If True, ignore cache and re-download everything.
 
    Returns:
        DataFrame with MultiIndex columns (field, ticker) indexed by date.
    """
    cache_path = CACHE_FILES["stocks"]
 
    if not force_refresh:
        cached = _load_cache(cache_path)
        if cached is not None:
            last_date = cached.index.max()
            today = pd.Timestamp.today().normalize()
            if last_date >= today - pd.Timedelta(days=1):
                logger.info("Stock cache is up to date — skipping download.")
                return cached
 
            # Incremental update — only fetch missing dates
            incremental_start = (last_date + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
            logger.info(f"Incremental update from {incremental_start}")
            new_data = _fetch_tickers(STOCK_TICKERS, start=incremental_start)
            if not new_data.empty:
                combined = pd.concat([cached, new_data])
                combined = combined[~combined.index.duplicated(keep="last")]
                _save_cache(combined, cache_path)
                return combined
            return cached
 
    df = _fetch_tickers(STOCK_TICKERS, start=START_DATE)
    _save_cache(df, cache_path)
    return df

def fetch_indices(force_refresh: bool = False) -> pd.DataFrame:
    """
    Fetch benchmark index prices (Nifty 50, Nifty Metal, Nifty Auto).
 
    Returns:
        DataFrame with MultiIndex columns (field, ticker) indexed by date.
    """
    cache_path = CACHE_FILES["indices"]
 
    if not force_refresh:
        cached = _load_cache(cache_path)
        if cached is not None:
            last_date = cached.index.max()
            today = pd.Timestamp.today().normalize()
            if last_date >= today - pd.Timedelta(days=1):
                logger.info("Index cache is up to date — skipping download.")
                return cached
 
            incremental_start = (last_date + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
            new_data = _fetch_tickers(INDEX_TICKERS, start=incremental_start)
            if not new_data.empty:
                combined = pd.concat([cached, new_data])
                combined = combined[~combined.index.duplicated(keep="last")]
                _save_cache(combined, cache_path)
                return combined
            return cached
 
    df = _fetch_tickers(INDEX_TICKERS, start=START_DATE)
    _save_cache(df, cache_path)
    return df

def get_close_prices(force_refresh:bool=False) -> pd.DataFrame: 
    stocks_df=fetch_stocks(force_refresh=force_refresh)
    indices_df=fetch_indices(force_refresh=force_refresh)

    frames=[]
    for df, label in [(stocks_df, "stocks"), (indices_df, "indices")]:
        if df.empty: 
            continue

        if isinstance(df.columns, pd.MultiIndex): 
            close=df["Close"].copy()
        else: 
            close=df[['Close']].copy()
        frames.append(close)

    if not frames: 
        logger.error("No price data retrieved")
        return pd.DataFrame()
    
    combined=pd.concat(frames, axis=1)
    combined.index = pd.to_datetime(combined.index)
    combined.sort_index(inplace=True)
 
    logger.info(f"Close prices shape: {combined.shape}")
    return combined

if __name__=="__main__":
    df=get_close_prices(force_refresh=False)
    print(df.tail())
    print(df.info())