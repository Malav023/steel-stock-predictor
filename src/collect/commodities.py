import requests 
import time
import pandas as pd

from src.utils.config import (
    ALPHA_VANTAGE_KEY,
    ALPHA_VANTAGE_BASE_URL,
    ALPHA_VANTAGE_DELAY_SECONDS,
    COMMODITY_FUNCTIONS,
    FOREX_PAIRS,
    START_DATE,
    CACHE_FILES,
)
from src.utils.logger import get_logger
 
logger = get_logger(__name__)

def _get(params: dict) -> dict|None: 
    if not ALPHA_VANTAGE_KEY: 
        raise EnvironmentError("ALPHA_VANTAGE_KEY not set in .env")
    
    params["apikey"]=ALPHA_VANTAGE_KEY
    
    logger.debug(f"AV request: function={params.get('function')}")
    time.sleep(ALPHA_VANTAGE_DELAY_SECONDS)

    try: 
        response=requests.get(ALPHA_VANTAGE_BASE_URL, params=params, timeout=30)
        response.raise_for_status()
        data=response.json()

        if "Error Message" in data:
            logger.error(f"AV error: {data['Error Message']}")
            return None
        if "Note" in data:
            logger.warning(f"AV rate limit hit: {data['Note']}")
            return None
        if "Information" in data:
            logger.warning(f"AV info message: {data['Information']}")
            return None
        
        return data
    
    except requests.RequestException as e: 
        logger.error(f"Request failed: {e}")
        return None

def _parse_commodity_response(data, name):
    return 

def fetch_commodities(force_refresh: bool=False) -> pd.DataFrame: 
    cache_path=CACHE_FILES["commodities"]

    if not force_refresh and cache_path.exists(): 
        df=pd.read_parquet(cache_path)
        logger.info(f"Loaded community cache ({df.shape})")
        return df
    
    logger.info(f"Fetching {len(COMMODITY_FUNCTIONS)} commodity series from Alpha Vantage...")
    series_list=[]

    for name, cfg in COMMODITY_FUNCTIONS.items(): 
        params={
            "function":cfg["functions"],
            "interval":cfg["interval"], 
        }
        data=_get(params)

        if data: 
            s=_parse_commodity_response(data, name)
            series_list.append(s)
        else: 
            logger.warning(f"Skipping {name} - no data returned.")
        
    if not series_list: 
        logger.error("No commodity data fetched.")
        return pd.DataFrame()
    
    df=pd.concat(series_list, axis=1)
    pd.index=pd.to_datetime(df.index)
    df.sort_index(inplace=True)

    df.to_parquet(cache_path)
    logger.info(f"Saved commodity cache: {df.shape}")
    return df

if __name__=="__main__":
    comm_df=fetch_commodities(force_refresh=False)
    forex_df=fetch_forex(force_refresh=False)
    print("\n--- Commodities ---")
    print(comm_df.tail())
    print("\n--- Forex ---")
    print(forex_df.tail())