"""Provision a login from the server console, preserving existing workflow ownership."""

import argparse
from getpass import getpass

from argon2 import PasswordHasher

from app.core.database import Base, SessionLocal, engine
from app.models import User


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("email")
    parser.add_argument(
        "--reset", action="store_true", help="Replace an existing password"
    )
    args = parser.parse_args()
    email = args.email.strip().lower()
    if not email or "@" not in email:
        parser.error("Enter an email address")
    password = getpass("Password (12 characters minimum): ")
    if len(password) < 12 or password != getpass("Confirm password: "):
        parser.error("Passwords must match and contain at least 12 characters")

    Base.metadata.create_all(engine)
    with SessionLocal.begin() as db:
        user = db.query(User).filter_by(email=email).first()
        if user and not args.reset:
            parser.error("Account already exists. Use --reset to change the password.")
        if not user:
            if args.reset:
                parser.error("Account does not exist")
            user = User(email=email)
            db.add(user)
        user.hashed_password = PasswordHasher().hash(password)
    print(f"Password saved for {email}")


if __name__ == "__main__":
    main()
