"""
Test script to check profile picture upload functionality
Run this after trying to register with a profile picture to see detailed logs
"""
import sys

print("="*60)
print("PROFILE PICTURE UPLOAD - DEBUGGING GUIDE")
print("="*60)

print("\n1. Make sure uvicorn is running with reload:")
print("   uvicorn app.main:app --reload")

print("\n2. Try to register a user with the following request:")
print("   URL: POST http://localhost:8000/auth/registers")
print("   Method: POST")
print("   Body Type: form-data")
print("   Fields:")
print("     - email: test@example.com")
print("     - nom: Test")
print("     - prenom: User") 
print("     - password: testpassword123")
print("     - profile_picture: [Select an image file]")

print("\n3. After making the request, check the terminal where uvicorn")
print("   is running. You should see detailed logs like:")
print("   - Creating user with email: ...")
print("   - Profile picture provided: ...")
print("   - Processing profile picture upload...")
print("   - Validating file: ...")
print("   - File extension: ...")
print("   - Saving file to: ...")
print("   - ✓ File saved successfully")
print("   - ✓ User created successfully with ID: ...")

print("\n4. If you see an error (✗), the log will show exactly where")
print("   the problem occurred and what the error message is.")

print("\n5. Common issues:")
print("   - Missing field in form-data")
print("   - Invalid file type (only JPG, JPEG, PNG, GIF allowed)")
print("   - File too large (max 5MB)")
print("   - Database column missing (run add_profile_picture_column.py)")

print("\n" + "="*60)
print("Now try your registration request and watch the logs!")
print("="*60)
