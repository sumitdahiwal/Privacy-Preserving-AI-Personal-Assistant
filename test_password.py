from backend.auth.password import hash_password, verify_password

password = "sumit123"

hashed = hash_password(password)

print("Original Password :", password)
print("Hashed Password   :", hashed)

print("Verification :", verify_password(password, hashed))