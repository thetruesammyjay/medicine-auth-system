from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.drug import DrugLookupRequest, DrugVerificationResponse
from app.services.verification import verify_drug_identifier

router = APIRouter()


@router.post("", response_model=DrugVerificationResponse)
async def verify_drug(
    request: DrugLookupRequest,
    session: AsyncSession = Depends(get_db),
):
    """
    Verify a drug against the NAFDAC registry using its identifier (NAFDAC number).
    """
    try:
        return await verify_drug_identifier(session, request.identifier)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
