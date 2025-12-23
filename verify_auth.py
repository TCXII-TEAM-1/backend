import requests
import sys

BASE_URL = "http://127.0.0.1:8000"

def test_auth_flow():
    print("Starting Auth Flow Verification...")

    # 1. Register a new user
    email = "testuser@example.com"
    password = "password123"
    user_data = {
        "email": email,
        "password": password,
        "nom": "Test",
        "prenom": "User"
    }
    
    # Check if user already exists (optional, but good for re-running)
    # For simplicity, we'll just try to register and ignore 400 if already exists
    print(f"1. Registering user {email}...")
    response = requests.post(f"{BASE_URL}/auth/registers", json=user_data)
    if response.status_code == 201:
        print("   User registered successfully.")
    elif response.status_code == 400:
        print("   User already exists (expected if re-running).")
    else:
        print(f"   Registration failed: {response.status_code} {response.text}")
        sys.exit(1)

    # 2. Login
    print("2. Logging in...")
    login_data = {
        "email": email,
        "password": password
    }
    response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
    if response.status_code != 200:
        print(f"   Login failed: {response.status_code} {response.text}")
        sys.exit(1)
    
    token_data = response.json()
    access_token = token_data["access_token"]
    print("   Login successful. Token received.")

    # 3. Create Ticket WITH Token
    print("3. Creating ticket WITH token...")
    headers = {"Authorization": f"Bearer {access_token}"}
    ticket_data = {
        "title": "Test Ticket",
        "description": "This is a test ticket created with auth.",
        "priority": "medium",
        "category": "technical"
    }
    response = requests.post(f"{BASE_URL}/tickets/", json=ticket_data, headers=headers)
    if response.status_code == 201:
        print("   Ticket created successfully.")
        ticket_id = response.json()["id"]
        print(f"   Ticket ID: {ticket_id}")
    else:
        print(f"   Failed to create ticket: {response.status_code} {response.text}")
        sys.exit(1)

    # 4. Create Ticket WITHOUT Token
    print("4. Creating ticket WITHOUT token (Should Fail)...")
    response = requests.post(f"{BASE_URL}/tickets/", json=ticket_data)
    if response.status_code == 401:
        print("   Request failed as expected (401 Unauthorized).")
    else:
        print(f"   Unexpected status code: {response.status_code}")
        print("   FAIL: Should have been 401.")
        sys.exit(1)

    # 5. Get Tickets
    print("5. Getting tickets...")
    response = requests.get(f"{BASE_URL}/tickets/", headers=headers)
    if response.status_code == 200:
        tickets = response.json()
        print(f"   Successfully retrieved {len(tickets)} tickets.")
    else:
        print(f"   Failed to get tickets: {response.status_code} {response.text}")
        sys.exit(1)

    print("\nVerification PASSED!")

if __name__ == "__main__":
    try:
        # Check if server is running
        requests.get(BASE_URL)
    except requests.exceptions.ConnectionError:
        print("Server is not running. Please start the server with `uvicorn app.main:app --reload`")
        sys.exit(1)
        
    test_auth_flow()
