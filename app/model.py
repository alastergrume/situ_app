from typing import List, Tuple
from dataclasses import dataclass

from pydantic_core import ValidationError

from app.db_manager import DbManager
from app.validator import StudentsModel


@dataclass
class Students:
    all_students = []

    def __init__(
        self, id: int, name: str, email: str, age: str, is_update: str = None
    ) -> None:

        self.id = id
        self.name = name
        self.email = email
        self.age = age
        self.is_update = is_update
        self.remove_list = []
        self.student_validate()
        Students.all_students.append(self)

    @classmethod
    def get_all_students(cls) -> List[Tuple[str, int]]:
        db_manager = DbManager()
        result = db_manager.select_all()
        for row in result:
            Students(*row)
        return Students.all_students

    # TODO Нужно внедрить в работу
    def student_validate(self):
        try:
            StudentsModel(
                id=self.id,
                name=self.name,
                email=self.email,
                age=self.age
            )
        except ValidationError as ex:
            raise (ex.errors()[0]["msg"])

    @staticmethod
    def formating_lists():
        remove_list = []
        update_list = []
        insert_list = []
        for student in Students.all_students:
            if student.is_update == "create":
                insert_list.append((student.name, student.email, student.age))
            elif student.is_update == "update":
                update_list.append(
                    (student.name, student.email, student.age, student.id)
                )
            elif student.is_update == "delete":
                remove_list.append(student.id)
        return remove_list, update_list, insert_list

    @staticmethod
    def apply_changes() -> None:
        db_manager = DbManager()
        remove_list, update_list, insert_list = Students.formating_lists()
        db_manager.update_rows(update_list)
        db_manager.insert_data(insert_list)
        db_manager.remove_rows(remove_list)

    def __str__(self) -> str:
        return (
            "\nИмя: "
            + self.name
            + "\nПочтовый адрес: "
            + self.email
            + "\nВозраст: "
            + str(self.age)
        )
