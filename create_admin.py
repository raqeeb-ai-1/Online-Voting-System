from models.admin import create_admin

try:
    create_admin(
        "System Administrator",
        "admin",
        "admin@example.com",
        "Admin@12345"
    )

    print("Admin account created successfully!")

except Exception as error:
    print("Admin creation failed:", error)