from sqlalchemy import text
from app.utils.db_helper import SessionLocal


class GenericRepository:

    def serialize_row(self, row):
        return {
            key: value.isoformat() if hasattr(value, "isoformat") else value
            for key, value in row._mapping.items()
        }

    def fetch_all(self, table_name: str):
        db = SessionLocal()

        try:
            query = text(f"SELECT * FROM {table_name}")
            result = db.execute(query).fetchall()

            return [self.serialize_row(row) for row in result]

        finally:
            db.close()

    def fetch_by_id(self, table_name: str, record_id: int):
        db = SessionLocal()

        try:
            query = text(f"SELECT * FROM {table_name} WHERE id = :id")
            result = db.execute(query, {"id": record_id}).fetchone()

            return self.serialize_row(result) if result else None

        finally:
            db.close()


repo = GenericRepository()
