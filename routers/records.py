from fastapi import APIRouter, Depends, HTTPException, status

import database
from auth import verify_token
from schemas import MessageResponse, RecordCreate, RecordResponse

router = APIRouter(
    prefix="/records",
    tags=["records"],
    dependencies=[Depends(verify_token)],  # every endpoint requires X-Token
)


def _not_found(record_id: int) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Record with id {record_id} not found",
    )


@router.post("", response_model=RecordResponse, status_code=status.HTTP_201_CREATED)
async def create_record(record: RecordCreate) -> dict:
    return await database.insert_record(record)


@router.get("", response_model=list[RecordResponse])
async def list_records() -> list[dict]:
    return await database.get_all_records()


@router.get("/{record_id}", response_model=RecordResponse)
async def read_record(record_id: int) -> dict:
    record = await database.get_record(record_id)
    if record is None:
        raise _not_found(record_id)
    return record


@router.delete("/{record_id}", response_model=MessageResponse)
async def remove_record(record_id: int) -> MessageResponse:
    if not await database.delete_record(record_id):
        raise _not_found(record_id)
    return MessageResponse(detail=f"Record {record_id} deleted")
