from sqlalchemy.orm import Session

from app.models.contact import Contact
from app.repositories.base_repository import BaseRepository


class ContactRepository(BaseRepository[Contact]):

    def __init__(self):
        super().__init__(Contact)

    def get_contacts(self, db: Session):
        return db.query(Contact).all()

    def get_contact_by_type(
        self,
        db: Session,
        contact_type: str
    ):
        return (
            db.query(Contact)
            .filter(Contact.contact_type.ilike(contact_type))
            .first()
        )


contact_repository = ContactRepository()