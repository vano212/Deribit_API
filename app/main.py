from fastapi import FastAPI, Query, HTTPException, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
from pydantic import BaseModel, ConfigDict
from typing import List

from app.database import get_db, init_db
from app.models import Price


class PriceResponse(BaseModel):
    ticker: str
    price: float
    timestamp: int

    model_config = ConfigDict(from_attributes=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title="Deribit API", lifespan=lifespan)


@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/docs")


@app.get("/prices/all", response_model=List[PriceResponse])
async def get_all_prices(
        ticker: str = Query(..., description="Например: btc_usd"),
        db: AsyncSession = Depends(get_db)
):
    #Получает все записи
    query = select(Price).where(Price.ticker == ticker)
    result = await db.execute(query)
    return result.scalars().all()


@app.get("/prices/last", response_model=PriceResponse)
async def get_last_price(
        ticker: str = Query(..., description="Например: btc_usd"),
        db: AsyncSession = Depends(get_db)
):
    #Получает самую последнюю цену
    query = select(Price).where(Price.ticker == ticker).order_by(Price.timestamp.desc()).limit(1)
    result = await db.execute(query)
    price = result.scalar_one_or_none()

    if not price:
        raise HTTPException(status_code=404, detail="Данных по этой валюте пока нет")
    return price


@app.get("/prices/filter", response_model=List[PriceResponse])
async def get_prices_by_date(
        ticker: str = Query(..., description="Например: btc_usd"),
        start_ts: int = Query(..., description="Начало периода (UNIX)"),
        end_ts: int = Query(..., description="Конец периода (UNIX)"),
        db: AsyncSession = Depends(get_db)
):
    #Фильтрация по датам
    query = select(Price).where(
        Price.ticker == ticker,
        Price.timestamp >= start_ts,
        Price.timestamp <= end_ts
    ).order_by(Price.timestamp.asc())

    result = await db.execute(query)
    return result.scalars().all()