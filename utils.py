from typing import Literal
from models import db, Purchase, Sell
from sqlalchemy import func

def string_handler(input: str) -> str:
    return input.lower().strip()

def sum_quantity(db_table: Literal[Purchase,Sell], product_id: int) -> int:
     return (db.session.query(func.sum(db_table.quantity))
            .filter(db_table.product_id == product_id)
            .scalar() #pojedyńcza wartość
            ) or 0