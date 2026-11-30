from sqlalchemy.orm import Session

from app.models.models import Store


def get_or_create_default_store(db: Session) -> Store:
    default_store = db.query(Store).filter(Store.is_default.is_(True)).first()
    if not default_store:
        default_store = db.query(Store).order_by(Store.id.asc()).first()
    if not default_store:
        default_store = Store(name="Supermarket", icon="🛒", is_default=True)
        db.add(default_store)
        db.flush()
    return default_store
