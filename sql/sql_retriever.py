from sqlalchemy import or_


class SQLRetriever:

    def __init__(self, db):
        self.db = db

    # --------------------------------------------------
    # Generic Search
    # --------------------------------------------------

    def search(
        self,
        model,
        keyword,
        fields
    ):

        filters = []

        keyword = keyword.strip()

        for field in fields:

            filters.append(
                getattr(model, field).ilike(
                    f"%{keyword}%"
                )
            )

        return (
            self.db.query(model)
            .filter(or_(*filters))
            .all()
        )