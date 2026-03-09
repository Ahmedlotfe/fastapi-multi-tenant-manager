import pytest

pytestmark = pytest.mark.asyncio

async def test_authentication(client):
    # Register a new user
    res = await client.post("/register", json={"email": "test@domain.com", "password": "123"})
    assert res.status_code == 201
    
    # Login with correct credentials
    res = await client.post("/login", data={"username": "test@domain.com", "password": "123"})
    assert res.status_code == 200
    assert "access_token" in res.json()

async def test_rbac_and_data_isolation(client):
    # Register both admin and member users
    await client.post("/register", json={"email": "admin@domain.com", "password": "pass"})
    await client.post("/register", json={"email": "member@domain.com", "password": "pass"})
    
    # Login both admin and member to get their tokens
    admin_token = (await client.post("/login", data={"username": "admin@domain.com", "password": "pass"})).json()["access_token"]
    member_token = (await client.post("/login", data={"username": "member@domain.com", "password": "pass"})).json()["access_token"]
    
    # Headers with tokens for admin and member
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    member_headers = {"Authorization": f"Bearer {member_token}"}
    
    # Admin creates an organization
    res = await client.post("/organizations", json={"name": "Test Org"}, headers=admin_headers)
    assert res.status_code == 201
    org_id = res.json()["id"]
    
    # Member should not be able to invite other members or create items in the organization
    res_fail = await client.post(f"/organizations/{org_id}/members", json={"email": "member@domain.com", "role": "Member"}, headers=member_headers)
    assert res_fail.status_code == 403
    
    # Admin invites member to the organization
    res_success = await client.post(f"/organizations/{org_id}/members", json={"email": "member@domain.com", "role": "Member"}, headers=admin_headers)
    assert res_success.status_code == 200
    
    # Create items with both admin and member
    await client.post(f"/organizations/{org_id}/item", json={"title": "Admin Item"}, headers=admin_headers)
    await client.post(f"/organizations/{org_id}/item", json={"title": "Member Item"}, headers=member_headers)
    
    # Admin should see all items in the organization
    res_admin_items = await client.get(f"/organizations/{org_id}/item", headers=admin_headers)
    assert len(res_admin_items.json()) == 2
    
    # member should only see their own item, not the admin's item
    res_member_items = await client.get(f"/organizations/{org_id}/item", headers=member_headers)
    assert len(res_member_items.json()) == 1
    assert res_member_items.json()[0]["title"] == "Member Item"