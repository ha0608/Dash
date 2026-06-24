from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import datetime
import random

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:8080", "http://localhost:8080"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Mocked Database Generation ---
MOCK_DATABASE = []
# Common account names that might be duplicated across different servers
COMMON_NAMES = ["Administrator", "root", "oracle_dba", "svc_sql", "ec2-user"]

for i in range(1, 13001):  # 13,000 Safes
    safe_name = f"Safe_Enterprise_{'Prod' if i % 2 == 0 else 'Dev'}_{i}"
    for j in range(1, 9):
        # Assign a generic name to create realistic duplicates, but unique IPs
        account_name = random.choice(COMMON_NAMES)
        ip_address = f"10.{i % 255}.{j * 10}.{random.randint(10, 99)}"
        
        MOCK_DATABASE.append({
            "id": f"{account_name}_{i}_{j}", # Unique Backend ID
            "display_name": account_name,    # What the user sees
            "safe": safe_name,
            "address": ip_address,
            "platform": "Windows Server" if i % 2 == 0 else "Linux SSH"
        })

class MoveRequest(BaseModel):
    account_ids: List[str]
    target_safe: str

@app.get("/api/accounts")
async def get_accounts(
    search: Optional[str] = Query(None, description="Search by Name, Safe, or Address"),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    filtered_list = MOCK_DATABASE
    
    # 1. Enhanced Search: Looks at Name, Safe, AND Address
    if search:
        search_lower = search.lower()
        filtered_list = [
            acc for acc in MOCK_DATABASE 
            if search_lower in acc["display_name"].lower() 
            or search_lower in acc["safe"].lower()
            or search_lower in acc["address"].lower()
        ]
    
    # 2. Slice data for Pagination
    total_records = len(filtered_list)
    paginated_slice = filtered_list[offset : offset + limit]
    
    return {
        "total": total_records,
        "limit": limit,
        "offset": offset,
        "accounts": paginated_slice
    }

@app.post("/api/accounts/move")
async def bulk_move_accounts(req: MoveRequest, token: str = "mock_token"):
    results = {"successful": [], "failed": []}
    for account_id in req.account_ids:
        print(f"AUDIT LOG -> Moving {account_id} to {req.target_safe}")
        results["successful"].append(account_id)
    return {"message": "Bulk move completed", "details": results}