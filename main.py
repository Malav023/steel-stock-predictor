import argparse
import sys

from src.utils.logger import get_logger 
from src.collect import (
    get_close_prices, 
    fetch_commodities, 
    fetch_forex, 
    fetch_fred, 
    fetch_world_bank, 
    fetch_gdelt_sentiment, 
    fetch_news_sentiment, 
)

logger=get_logger(__name__)

def run_collection(force_refresh:bool=False) -> dict: 

    results={}
    errors=[]

    steps=[

    ]

    for name, fn in steps: 
        logger.info(f"-----Running : {name}")

        try: 
            df=fn()
            if df.empty:
                logger.warning("f{name}: returned empty Dataframe")
                errors.append(name)
            else:
                results[name]=df
                logger.info(f"{name}: Ok - shape {df.shape}")
        except Exception as e: 
            logger.error(f"{name}: FAILED - {e}")
            errors.append(name)

    logger.info(f"\n{'='*50}")
    logger.info(f"Collection complete. Success: {len(results)}/{len(steps)}")
    if errors: 
        logger.warning(f"Failed sources: {errors}")

    return results

if __name__=="__main__":
    parser=argparse.ArgumentParser(description="Steel price predictor data pipeline")
    parser.add_argument(
        "--refresh", 
        action="store_true",
        help="Force re-download all data (ignore cache)", 
    )
    args=parser.parse_args()

    run_collection(force_refresh=args.refresh)