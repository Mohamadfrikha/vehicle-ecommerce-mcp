from beanie import Document
from pydantic import EmailStr

class User(Document):
    nom: str
    prenom: str
    email: EmailStr
    mot_de_passe: str
    telephone: str = ""
    role: str = "client"  # client, admin

    class Settings:
        name = "users"