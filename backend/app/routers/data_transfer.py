import datetime

from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.data_transfer import (
    DataImportRequest,
    DataImportResult,
    DataTransferPayload,
)
from app.services.data_transfer_service import (
    export_data,
    get_template_payload,
    import_data,
)

router = APIRouter(prefix="/data", tags=["data"])


@router.get("/export", response_model=DataTransferPayload)
def export_all_data(
    response: Response,
    download: bool = False,
    db: Session = Depends(get_db),
):
    payload = export_data(db)
    if download:
        today = datetime.date.today().isoformat()
        response.headers["Content-Disposition"] = (
            f'attachment; filename="rango-backup-{today}.json"'
        )
    return payload


@router.get("/template", response_model=DataTransferPayload)
def get_import_template():
    return get_template_payload()


@router.post("/import", response_model=DataImportResult)
def import_all_data(
    req: DataImportRequest,
    db: Session = Depends(get_db),
):
    return import_data(db, req)
