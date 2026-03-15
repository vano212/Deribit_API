import asyncio
import os
from celery import Celery
from celery.schedules import crontab
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from app.deribit import DeribitClient
from app.models import Price
from app.database import DATABASE_URL

broker_url = os.getenv("CELERY_BROKER_URL", "redis://redis:6379/0")
celery_app = Celery("tasks", broker=broker_url)

celery_app.conf.beat_schedule = {
    "parse-prices-every-minute": {
        "task": "app.worker.fetch_prices",
        "schedule": crontab(minute="*"),
    },
}


async def save_prices_to_db():
    local_engine = create_async_engine(DATABASE_URL, echo=False)
    local_session = async_sessionmaker(local_engine, expire_on_commit=False)

    client = DeribitClient()
    tickers = ["btc_usd", "eth_usd"]

    async with local_session() as session:
        for ticker in tickers:
            try:
                data = await client.get_index_price(ticker)
                new_entry = Price(
                    ticker=data["ticker"],
                    price=data["price"],
                    timestamp=data["timestamp"]
                )
                session.add(new_entry)
            except Exception as e:
                # Оставляем только важные ошибки в консоли
                print(f"CRITICAL ERROR [{ticker}]: {e}")

        await session.commit()

    await local_engine.dispose()


@celery_app.task
def fetch_prices():
    asyncio.run(save_prices_to_db())