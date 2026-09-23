from backend.auth.jwt_handler import (
    create_access_token,
    verify_token
)

token = create_access_token(
    {
        "email": "sumit@gmail.com"
    }
)

print("Generated Token:\n")
print(token)

print("\nDecoded Data:\n")

print(verify_token(token))