from fastapi import FastAPI, HTTPException
from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime
from sqlalchemy.orm import declarative_base, Session
from sqlalchemy.sql import func
from pydantic import BaseModel
from typing import Optional
import os

app = FastAPI(title="Order Service")

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "order_db")
DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS", "root123")

DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL)
Base = declarative_base()


class Order(Base):
    __tablename__ = "orders"
    id         = Column(Integer, primary_key=True, index=True)
    user_id    = Column(Integer, nullable=False)
    menu_id    = Column(Integer, nullable=False)
    qty        = Column(Integer, nullable=False)
    total      = Column(Float, nullable=False)
    status     = Column(String(50), default="pending")
    address    = Column(String(255))
    created_at = Column(DateTime, server_default=func.now())


Base.metadata.create_all(bind=engine)


class OrderCreate(BaseModel):
    user_id: int
    menu_id: int
    qty: int
    total: float
    address: Optional[str] = None


class OrderUpdate(BaseModel):
    status: Optional[str] = None
    qty: Optional[int] = None
    total: Optional[float] = None
    address: Optional[str] = None


def get_db():
    return Session(engine)


@app.get("/api/orders")
def get_all():
    db = get_db()
    orders = db.query(Order).all()
    db.close()
    return orders


@app.get("/api/orders/{id}")
def get_one(id: int):
    db = get_db()
    order = db.query(Order).filter(Order.id == id).first()
    db.close()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@app.post("/api/orders", status_code=201)
def create(data: OrderCreate):
    db = get_db()
    order = Order(**data.model_dump(), status="pending")
    db.add(order)
    db.commit()
    db.refresh(order)
    db.close()
    return order


@app.put("/api/orders/{id}")
def update(id: int, data: OrderUpdate):
    db = get_db()
    order = db.query(Order).filter(Order.id == id).first()
    if not order:
        db.close()
        raise HTTPException(status_code=404, detail="Order not found")
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(order, field, value)
    db.commit()
    db.refresh(order)
    db.close()
    return order


@app.delete("/api/orders/{id}")
def delete(id: int):
    db = get_db()
    order = db.query(Order).filter(Order.id == id).first()
    if not order:
        db.close()
        raise HTTPException(status_code=404, detail="Order not found")
    db.delete(order)
    db.commit()
    db.close()
    return {"message": "Deleted"}


@app.get("/health")
def health():
    return {"status": "Order Service OK"}