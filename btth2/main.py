from enum import Enum
from typing import List
from fastapi import FastAPI, Header, HTTPException, status, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()
class Role(str, Enum):
    DISPATCHER = "DISPATCHER"
    DRIVER = "DRIVER"
    CUSTOMER_SUPPORT = "CUSTOMER_SUPPORT"

class AssignOrderRequest(BaseModel):
    order_id: str
    driver_id: str

class UpdateStatusRequest(BaseModel):
    order_id: str
    status: str
def RoleChecker(allowed_roles: List[Role]):
    def dependency(x_role_identity: str = Header(..., alias="X-Role-Identity")):
        if x_role_identity not in [role.value for role in allowed_roles]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "status": "Rejected",
                    "reason": "Unauthorized action for this role"
                }
            )
        return x_role_identity
    return dependency
@app.post(
    "/api/v1/orders/assign",
    dependencies=[Depends(RoleChecker([Role.DISPATCHER]))],
    status_code=status.HTTP_200_OK
)
async def assign_order(payload: AssignOrderRequest):
    return {
        "status": "Success",
        "message": f"Order {payload.order_id} assigned to driver {payload.driver_id}"
    }
@app.patch(
    "/api/v1/orders/status",
    dependencies=[Depends(RoleChecker([Role.DISPATCHER, Role.DRIVER]))],
    status_code=status.HTTP_200_OK
)
async def update_order_status(payload: UpdateStatusRequest):
    return {
        "status": "Success",
        "message": f"Order {payload.order_id} status updated to '{payload.status}'"
    }
@app.get(
    "/api/v1/orders/track",
    dependencies=[Depends(RoleChecker([Role.DISPATCHER, Role.DRIVER, Role.CUSTOMER_SUPPORT]))],
    status_code=status.HTTP_200_OK
)
async def track_order(order_id: str):
    return {
        "status": "Success",
        "order_id": order_id,
        "current_location": {"lat": 10.7769, "lng": 106.7009},
        "delivery_status": "IN_TRANSIT"
    }
origins = [
    "https://driver.flashmove.io",
    "https://hub.flashmove.io",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,            
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH"],  
    allow_headers=["Content-Type", "X-Role-Identity"],
)