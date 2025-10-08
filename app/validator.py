from pydantic import BaseModel, EmailStr, field_validator


class StudentsValidate(BaseModel):
    name: str
    email: EmailStr
    age: int

    @field_validator("name", mode="before")
    def validate_name(cls, value):
        if value.isalpha():
            return value
        else:
            raise ValueError("Имя должно быть строкой")

    @field_validator("age")
    def check_age(cls, value):
        if value >= 100:
            raise ValueError("Люди столько не живут")
        return value
