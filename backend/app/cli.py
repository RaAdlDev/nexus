"""Create a teacher account: python -m app.cli teacher@school.org "Full Name" """
import sys
from getpass import getpass

from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.database import engine
from app.schemas.auth import RegisterRequest
from app.services import auth




def main() -> None:
    if len(sys.argv) != 3:
        sys.exit('Usage: python -m app.cli EMAIL "FULL NAME"')
    try:
        data = RegisterRequest(email=sys.argv[1], full_name=sys.argv[2], password=getpass("Password: "))
    except ValidationError as error:
        sys.exit("; ".join(f"{e['loc'][0]}: {e['msg']}" for e in error.errors()))
    with Session(engine) as db:
        try:
            auth.register(db, data.email, data.password, data.full_name, role="teacher")
        except auth.EmailTaken:
            sys.exit("Email already registered")
    print("Teacher account created")


if __name__ == "__main__":
    main()
