from fastapi import APIRouter, Depends, HTTPException, Query
from decimal import Decimal, ROUND_HALF_UP
from typing import Annotated, Dict, Any, List, Optional
from app.services.cache import get_revenue_summary
from app.services.reservations import get_tenant_properties, property_belongs_to_tenant
from app.core.auth import authenticate_request as get_current_user

router = APIRouter()

@router.get("/dashboard/properties")
async def get_dashboard_properties(
    current_user: dict = Depends(get_current_user)
) -> List[Dict[str, Any]]:

    tenant_id = getattr(current_user, "tenant_id", None)
    if not tenant_id:
        raise HTTPException(status_code=403, detail="No tenant associated with this user")

    return await get_tenant_properties(tenant_id)

@router.get("/dashboard/summary")
async def get_dashboard_summary(
    property_id: str,
    current_user: dict = Depends(get_current_user),
    month: Annotated[Optional[int], Query(ge=1, le=12)] = None,
    year: Annotated[Optional[int], Query(ge=2000, le=2100)] = None
) -> Dict[str, Any]:
    
    tenant_id = getattr(current_user, "tenant_id", None)
    if not tenant_id:
        raise HTTPException(status_code=403, detail="No tenant associated with this user")

    # A property outside the user's tenant is "not found", not "$0 revenue"
    if not await property_belongs_to_tenant(property_id, tenant_id):
        raise HTTPException(status_code=404, detail="Property not found")
    
    # A month needs its year (and the reverse); without both, keep the all-time total
    if (month is None) != (year is None):
        raise HTTPException(status_code=422, detail="month and year must be given together")

    revenue_data = await get_revenue_summary(property_id, tenant_id, month, year)
    
    # Keep money as Decimal and round once, to cents, half-up; send as a string to avoid float errors
    total_revenue = Decimal(revenue_data['total']).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    
    return {
        "property_id": revenue_data['property_id'],
        "total_revenue": str(total_revenue),
        "currency": revenue_data['currency'],
        "reservations_count": revenue_data['count'],
        "month": month,
        "year": year
    }
