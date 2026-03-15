from sqlalchemy import String, Numeric, BigInteger, Index
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class Price(Base):
    __tablename__ = "prices"

    id: Mapped[int] = mapped_column(primary_key=True)

    ticker: Mapped[str] = mapped_column(String(20), index=True)

    price: Mapped[float] = mapped_column(Numeric(40, 20), nullable=False)

    timestamp: Mapped[int] = mapped_column(BigInteger, index=True)

    __table_args__ = (
        Index('ix_ticker_timestamp', 'ticker', 'timestamp'),
    )