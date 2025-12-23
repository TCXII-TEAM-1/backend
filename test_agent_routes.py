"""
Test script for all Agent routes
This script:
1. Logs in as admin to create an agent user
2. Logs in as the agent to get a token
3. Creates a test client and ticket
4. Tests all agent routes with the token
"""
import requests
import json

BASE_URL = "http://127.0.0.1:8000"

# Colors for terminal output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def success(msg):
    print(f"{Colors.GREEN}✓ {msg}{Colors.END}")

def error(msg):
    print(f"{Colors.RED}✗ {msg}{Colors.END}")

def info(msg):
    print(f"{Colors.BLUE}→ {msg}{Colors.END}")

def header(msg):
    print(f"\n{Colors.YELLOW}{'='*60}")
    print(f"  {msg}")
    print(f"{'='*60}{Colors.END}")


# ============ STEP 1: ADMIN LOGIN ============
def admin_login():
    header("STEP 1: Admin Login")
    
    response = requests.post(
        f"{BASE_URL}/admin/login",
        json={"email": "admin@example.com", "password": "admin123"}
    )
    
    if response.status_code == 200:
        token = response.json()["access_token"]
        success(f"Admin logged in successfully")
        return token
    else:
        error(f"Admin login failed: {response.text}")
        return None


# ============ STEP 2: CREATE AGENT USER ============
def create_agent(admin_token):
    header("STEP 2: Create Agent User")
    
    agent_data = {
        "email": "testagent@example.com",
        "nom": "Test",
        "prenom": "Agent",
        "password": "agent123",
        "role": "agent"
    }
    
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    response = requests.post(
        f"{BASE_URL}/admin/users",
        json=agent_data,
        headers=headers
    )
    
    if response.status_code == 201:
        success(f"Agent created: {response.json()}")
        return response.json()
    elif response.status_code == 400 and "existe déjà" in response.text:
        info("Agent already exists, continuing...")
        return {"email": agent_data["email"]}
    else:
        error(f"Create agent failed: {response.text}")
        return None


# ============ STEP 3: CREATE CLIENT USER ============
def create_client(admin_token):
    header("STEP 3: Create Client User (for tickets)")
    
    client_data = {
        "email": "testclient@example.com",
        "nom": "Test",
        "prenom": "Client",
        "password": "client123",
        "role": "client"
    }
    
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    response = requests.post(
        f"{BASE_URL}/admin/users",
        json=client_data,
        headers=headers
    )
    
    if response.status_code == 201:
        success(f"Client created: {response.json()}")
        return response.json()
    elif response.status_code == 400 and "existe déjà" in response.text:
        info("Client already exists, continuing...")
        # Get client ID from users list
        resp = requests.get(f"{BASE_URL}/admin/users?role=client", headers=headers)
        clients = resp.json()
        for c in clients:
            if c["email"] == client_data["email"]:
                return c
        return {"email": client_data["email"]}
    else:
        error(f"Create client failed: {response.text}")
        return None


# ============ STEP 4: AGENT LOGIN ============
def agent_login():
    header("STEP 4: Agent Login")
    
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={"email": "testagent@example.com", "password": "agent123"}
    )
    
    if response.status_code == 200:
        token = response.json()["access_token"]
        success(f"Agent logged in successfully")
        return token
    else:
        error(f"Agent login failed: {response.text}")
        return None


# ============ STEP 5: CLIENT LOGIN & CREATE TICKET ============
def client_login_and_create_ticket():
    header("STEP 5: Client Login & Create Ticket")
    
    # Login as client
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={"email": "testclient@example.com", "password": "client123"}
    )
    
    if response.status_code != 200:
        error(f"Client login failed: {response.text}")
        return None
    
    client_token = response.json()["access_token"]
    success("Client logged in")
    
    # Create a ticket
    headers = {"Authorization": f"Bearer {client_token}"}
    ticket_data = {
        "title": "Test Ticket for Agent Routes",
        "description": "This is a test ticket created for testing agent routes",
        "category": "technical",
        "priority": "medium"
    }
    
    response = requests.post(
        f"{BASE_URL}/client/tickets",
        json=ticket_data,
        headers=headers
    )
    
    if response.status_code == 201:
        ticket = response.json()
        success(f"Ticket created: ID={ticket['id']}, Reference={ticket.get('reference', 'N/A')}")
        return ticket
    else:
        error(f"Create ticket failed: {response.text}")
        return None


# ============ STEP 6: TEST AGENT ROUTES ============
def test_agent_routes(agent_token, ticket_id=None, client_id=None):
    header("STEP 6: Testing Agent Routes")
    
    headers = {"Authorization": f"Bearer {agent_token}"}
    results = []
    
    # Test 1: GET /agent/tickets - Get all tickets
    info("Testing: GET /agent/tickets")
    response = requests.get(f"{BASE_URL}/agent/tickets", headers=headers)
    if response.status_code == 200:
        tickets = response.json()
        success(f"GET /agent/tickets - OK ({len(tickets)} tickets)")
        results.append(("GET /agent/tickets", True))
        if tickets and not ticket_id:
            ticket_id = tickets[0]["id"]
    else:
        error(f"GET /agent/tickets - FAILED: {response.text}")
        results.append(("GET /agent/tickets", False))
    
    # Test 2: GET /agent/tickets/{ticket_id} - Get specific ticket
    if ticket_id:
        info(f"Testing: GET /agent/tickets/{ticket_id}")
        response = requests.get(f"{BASE_URL}/agent/tickets/{ticket_id}", headers=headers)
        if response.status_code == 200:
            success(f"GET /agent/tickets/{ticket_id} - OK")
            results.append(("GET /agent/tickets/{id}", True))
        else:
            error(f"GET /agent/tickets/{ticket_id} - FAILED: {response.text}")
            results.append(("GET /agent/tickets/{id}", False))
    
    # Test 3: GET /agent/tickets/search - Search tickets
    info("Testing: GET /agent/tickets/search?status=untreated")
    response = requests.get(f"{BASE_URL}/agent/tickets/search?status=untreated", headers=headers)
    if response.status_code == 200:
        success(f"GET /agent/tickets/search - OK ({len(response.json())} results)")
        results.append(("GET /agent/tickets/search", True))
    else:
        error(f"GET /agent/tickets/search - FAILED: {response.text}")
        results.append(("GET /agent/tickets/search", False))
    
    # Test 4: GET /agent/tickets/user/{user_id} - Get user's tickets
    if client_id:
        info(f"Testing: GET /agent/tickets/user/{client_id}")
        response = requests.get(f"{BASE_URL}/agent/tickets/user/{client_id}", headers=headers)
        if response.status_code == 200:
            success(f"GET /agent/tickets/user/{client_id} - OK ({len(response.json())} tickets)")
            results.append(("GET /agent/tickets/user/{id}", True))
        else:
            error(f"GET /agent/tickets/user/{client_id} - FAILED: {response.text}")
            results.append(("GET /agent/tickets/user/{id}", False))
    
    # Test 5: GET /agent/my-tickets - Get assigned tickets
    info("Testing: GET /agent/my-tickets")
    response = requests.get(f"{BASE_URL}/agent/my-tickets", headers=headers)
    if response.status_code == 200:
        success(f"GET /agent/my-tickets - OK ({len(response.json())} tickets)")
        results.append(("GET /agent/my-tickets", True))
    else:
        error(f"GET /agent/my-tickets - FAILED: {response.text}")
        results.append(("GET /agent/my-tickets", False))
    
    # Test 6: PATCH /agent/tickets/{ticket_id} - Update ticket
    if ticket_id:
        info(f"Testing: PATCH /agent/tickets/{ticket_id}")
        update_data = {"internal_notes": "Test note from agent"}
        response = requests.patch(
            f"{BASE_URL}/agent/tickets/{ticket_id}",
            json=update_data,
            headers=headers
        )
        if response.status_code == 200:
            success(f"PATCH /agent/tickets/{ticket_id} - OK")
            results.append(("PATCH /agent/tickets/{id}", True))
        else:
            error(f"PATCH /agent/tickets/{ticket_id} - FAILED: {response.text}")
            results.append(("PATCH /agent/tickets/{id}", False))
    
    # Test 7: POST /agent/tickets/{ticket_id}/assign/{agent_id} - Assign ticket
    if ticket_id:
        info(f"Testing: POST /agent/tickets/{ticket_id}/assign/1")
        response = requests.post(
            f"{BASE_URL}/agent/tickets/{ticket_id}/assign/1",
            headers=headers
        )
        # This might fail if agent ID doesn't exist, that's okay
        if response.status_code == 200:
            success(f"POST /agent/tickets/{ticket_id}/assign - OK")
            results.append(("POST /agent/tickets/{id}/assign/{agent_id}", True))
        else:
            error(f"POST /agent/tickets/{ticket_id}/assign - FAILED: {response.text}")
            results.append(("POST /agent/tickets/{id}/assign/{agent_id}", False))
    
    # Test 8: POST /agent/tickets/{ticket_id}/unassign - Unassign ticket
    if ticket_id:
        info(f"Testing: POST /agent/tickets/{ticket_id}/unassign")
        response = requests.post(
            f"{BASE_URL}/agent/tickets/{ticket_id}/unassign",
            headers=headers
        )
        if response.status_code == 200:
            success(f"POST /agent/tickets/{ticket_id}/unassign - OK")
            results.append(("POST /agent/tickets/{id}/unassign", True))
        else:
            error(f"POST /agent/tickets/{ticket_id}/unassign - FAILED: {response.text}")
            results.append(("POST /agent/tickets/{id}/unassign", False))
    
    # Test 9: PATCH /agent/tickets/{ticket_id}/status - Update status
    if ticket_id:
        info(f"Testing: PATCH /agent/tickets/{ticket_id}/status?status=treated")
        response = requests.patch(
            f"{BASE_URL}/agent/tickets/{ticket_id}/status?status=treated",
            headers=headers
        )
        if response.status_code == 200:
            success(f"PATCH /agent/tickets/{ticket_id}/status - OK")
            results.append(("PATCH /agent/tickets/{id}/status", True))
        else:
            error(f"PATCH /agent/tickets/{ticket_id}/status - FAILED: {response.text}")
            results.append(("PATCH /agent/tickets/{id}/status", False))
    
    # Test 10: POST /agent/tickets/{ticket_id}/messages - Add message
    if ticket_id:
        info(f"Testing: POST /agent/tickets/{ticket_id}/messages")
        message_data = {
            "message": "This is a test message from agent",
            "sender_type": "agent"
        }
        response = requests.post(
            f"{BASE_URL}/agent/tickets/{ticket_id}/messages",
            json=message_data,
            headers=headers
        )
        if response.status_code == 200:
            success(f"POST /agent/tickets/{ticket_id}/messages - OK")
            results.append(("POST /agent/tickets/{id}/messages", True))
        else:
            error(f"POST /agent/tickets/{ticket_id}/messages - FAILED: {response.text}")
            results.append(("POST /agent/tickets/{id}/messages", False))
    
    # Test 11: GET /agent/tickets/{ticket_id}/messages - Get messages
    if ticket_id:
        info(f"Testing: GET /agent/tickets/{ticket_id}/messages")
        response = requests.get(
            f"{BASE_URL}/agent/tickets/{ticket_id}/messages",
            headers=headers
        )
        if response.status_code == 200:
            success(f"GET /agent/tickets/{ticket_id}/messages - OK ({len(response.json())} messages)")
            results.append(("GET /agent/tickets/{id}/messages", True))
        else:
            error(f"GET /agent/tickets/{ticket_id}/messages - FAILED: {response.text}")
            results.append(("GET /agent/tickets/{id}/messages", False))
    
    # Test 12: GET /agent/stats/dashboard - Get stats
    info("Testing: GET /agent/stats/dashboard")
    response = requests.get(f"{BASE_URL}/agent/stats/dashboard", headers=headers)
    if response.status_code == 200:
        stats = response.json()
        success(f"GET /agent/stats/dashboard - OK (total: {stats.get('total', 0)} tickets)")
        results.append(("GET /agent/stats/dashboard", True))
    else:
        error(f"GET /agent/stats/dashboard - FAILED: {response.text}")
        results.append(("GET /agent/stats/dashboard", False))
    
    return results


# ============ MAIN ============
def main():
    print("\n" + "="*60)
    print("        AGENT ROUTES TEST SCRIPT")
    print("="*60)
    
    # Step 1: Admin login
    admin_token = admin_login()
    if not admin_token:
        print("\nTest aborted: Could not login as admin")
        return
    
    # Step 2: Create agent
    agent = create_agent(admin_token)
    if not agent:
        print("\nTest aborted: Could not create agent")
        return
    
    # Step 3: Create client
    client = create_client(admin_token)
    client_id = client.get("id") if client else None
    
    # Step 4: Agent login
    agent_token = agent_login()
    if not agent_token:
        print("\nTest aborted: Could not login as agent")
        return
    
    # Step 5: Create test ticket
    ticket = client_login_and_create_ticket()
    ticket_id = ticket.get("id") if ticket else None
    
    # Step 6: Test agent routes
    results = test_agent_routes(agent_token, ticket_id, client_id)
    
    # Summary
    header("TEST SUMMARY")
    passed = sum(1 for _, r in results if r)
    failed = sum(1 for _, r in results if not r)
    
    print(f"\nTotal tests: {len(results)}")
    print(f"{Colors.GREEN}Passed: {passed}{Colors.END}")
    print(f"{Colors.RED}Failed: {failed}{Colors.END}")
    
    if failed > 0:
        print(f"\n{Colors.RED}Failed tests:{Colors.END}")
        for name, result in results:
            if not result:
                print(f"  - {name}")
    
    print("\n" + "="*60)


if __name__ == "__main__":
    main()
