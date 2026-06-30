from typing import Type, TypeVar, Generic

from sqlalchemy.orm import Session

ModelType = TypeVar("ModelType")


class BaseRepository(Generic[ModelType]):

    def __init__(self, model: Type[ModelType]):
        self.model = model

    def get_by_id(self, db: Session, record_id: int):
        return (
            db.query(self.model)
            .filter(self.model.id == record_id)
            .first()
        )

    def get_all(self, db: Session):
        return db.query(self.model).all()

    def create(self, db: Session, obj):
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    def delete(self, db: Session, record_id: int):

        record = self.get_by_id(db, record_id)

        if record:
            db.delete(record)
            db.commit()

        return record