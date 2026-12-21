from fastapi import FastAPI
from pydantic import BaseModel, Field, EmailStr
import sqlite3

app = FastAPI()

conn = sqlite3.connect(
    "contact.db",
    check_same_thread=False
)

conn.execute("""
CREATE TABLE IF NOT EXISTS contacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    message TEXT NOT NULL
)
""")

conn.commit()


class Contact(BaseModel):
    name: str = Field(..., min_length=2)
    email: EmailStr
    message: str = Field(..., min_length=1)


@app.post("/submit")
def submit_contact(contact: Contact):

    conn.execute(
        """
        INSERT INTO contacts (name, email, message)
        VALUES (?, ?, ?)
        """,
        (
            contact.name,
            contact.email,
            contact.message
        )
    )

    conn.commit()

    return {
        "message": "Contact submitted successfully!",
        "data": contact
    }


@app.get("/contacts")
def get_contacts():

    cursor = conn.execute(
        "SELECT * FROM contacts"
    )

    data = cursor.fetchall()

    return {"contacts": data}