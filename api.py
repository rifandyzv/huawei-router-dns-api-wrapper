from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from huawei_dns import HuaweiDNSWrapper
import os

app = FastAPI(title="Huawei EG8041V5 DNS API", description="REST API for managing Huawei router DNS hosts")

# Dependency to get the router instance
# In a real app, you might want to handle session persistence better
def get_router():
    # Using default credentials from the previous task
    router = HuaweiDNSWrapper(
        ip=os.getenv("ROUTER_IP", "192.168.0.1"),
        username=os.getenv("ROUTER_USER", "Epuser"),
        password=os.getenv("ROUTER_PASS", "userEp")
    )
    if not router.login():
        raise HTTPException(status_code=503, detail="Could not login to router")
    return router

class DNSRecord(BaseModel):
    domain_name: str
    ip_address: str
    domain_path: Optional[str] = None

class DNSCreate(BaseModel):
    domain_name: str
    ip_address: str

class DNSUpdate(BaseModel):
    domain_name: str
    ip_address: str

@app.get("/dns", response_model=List[DNSRecord])
def list_dns(router: HuaweiDNSWrapper = Depends(get_router)):
    """List all DNS hosts configuration from the router."""
    return router.get_dns_records()

@app.post("/dns", response_model=dict)
def add_dns(record: DNSCreate, router: HuaweiDNSWrapper = Depends(get_router)):
    """Add a new DNS host entry."""
    if router.add_dns_record(record.domain_name, record.ip_address):
        return {"message": "Record added successfully"}
    raise HTTPException(status_code=400, detail="Failed to add record")

@app.put("/dns/{domain_name}", response_model=dict)
def update_dns(domain_name: str, record: DNSUpdate, router: HuaweiDNSWrapper = Depends(get_router)):
    """Update an existing DNS host entry by its domain name."""
    # Lookup the path by domain name
    records = router.get_dns_records()
    target = next((r for r in records if r['domain_name'] == domain_name), None)
    
    if not target:
        raise HTTPException(status_code=404, detail=f"Domain '{domain_name}' not found")
        
    if router.update_dns_record(target['domain_path'], record.domain_name, record.ip_address):
        return {"message": f"Record '{domain_name}' updated successfully"}
    raise HTTPException(status_code=400, detail="Failed to update record")

@app.delete("/dns/{domain_name}", response_model=dict)
def delete_dns(domain_name: str, router: HuaweiDNSWrapper = Depends(get_router)):
    """Delete a DNS host entry by its domain name."""
    # Lookup the path by domain name
    records = router.get_dns_records()
    target = next((r for r in records if r['domain_name'] == domain_name), None)
    
    if not target:
        raise HTTPException(status_code=404, detail=f"Domain '{domain_name}' not found")

    if router.delete_dns_record(target['domain_path']):
        return {"message": f"Record '{domain_name}' deleted successfully"}
    raise HTTPException(status_code=400, detail="Failed to delete record")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

