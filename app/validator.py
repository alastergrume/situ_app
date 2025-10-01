from pydantic import BaseModel, EmailStr


class StudentsModel(BaseModel):
    id: int
    name: str
    email: EmailStr
    age: int
