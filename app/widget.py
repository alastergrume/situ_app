import sys
from tkinter import EventType
from PyQt5 import QtWidgets
import app.main_window_form as mw_fom
import app.second_window_form as sv_form
from app.model import Students
from app.validator import StudentsValidate
from pydantic_core import ValidationError


class MainWindow(QtWidgets.QMainWindow, mw_fom.Ui_MainWindow):
    def __init__(self, second_window):
        super().__init__()
        self.setupUi(self)
        self.create_list()
        self.second_window = second_window
        self.btnCreate.clicked.connect(self.create_values)
        self.btnUpd.clicked.connect(self.update_values)
        self.btnDel.clicked.connect(self.remove_values)

    def create_values(self) -> None:
        self.second_window.is_new = True
        self.second_window.lineEdit_name.clear()
        self.second_window.lineEdit_email.clear()
        self.second_window.lineEdit_age.clear()
        self.second_window.show()

    def update_values(self) -> None:
        self.second_window.is_new = False
        current_row = self.listWidget.currentRow()
        self.second_window.retranslateUi(
            self,
            Students.all_students[current_row].name,
            Students.all_students[current_row].email,
            str(Students.all_students[current_row].age),
        )
        self.second_window.show()

    def remove_values(self, event: EventType) -> None:

        char_list = [i.text() for i in self.listWidget.selectedItems()]
        name, email, age = char_list[0].split("\t")

        reply = QtWidgets.QMessageBox.question(
            self,
            "Удаление",
            f"Вы действительно хотите удалить запись: {name}  {email}  {age}?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.No,
        )
        if reply == QtWidgets.QMessageBox.Yes:
            for student in Students.all_students:
                if all([
                    student.name == name,
                    student.email == email,
                    int(student.age) == int(age)
                ]):
                    student.is_update = "delete"
        self.create_list()

    def create_list(self) -> None:
        self.listWidget.clear()
        for student in Students.all_students:
            if student.is_update != "delete":
                self.listWidget.addItem(
                    student.name + "\t" + student.email + "\t" + str(student.age)
                )

    def closeEvent(self, event) -> None:

        if Students.check_update():
            reply = QtWidgets.QMessageBox.question(
                self,
                "Выход",
                "Форма содержит изменения. "
                "\nПрименить изменения и выйти? ",
                QtWidgets.QMessageBox.Yes
                | QtWidgets.QMessageBox.No
                | QtWidgets.QMessageBox.Cancel,
                QtWidgets.QMessageBox.Cancel,
            )
            if reply == QtWidgets.QMessageBox.Cancel:
                event.ignore()
            elif reply == QtWidgets.QMessageBox.No:
                event.accept()
            elif reply == QtWidgets.QMessageBox.Yes:
                Students.apply_changes()
                event.accept()
            else:
                raise Exception("Something wrong")


class SecondWindow(QtWidgets.QMainWindow, sv_form.Ui_MainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setupUi(self)
        self.btn_save.clicked.connect(self.save_values)
        self.is_new = True

    def student_validate(self) -> str | StudentsValidate:
        try:
            student = StudentsValidate(
                name=self.lineEdit_name.text(),
                email=self.lineEdit_email.text(),
                age=self.lineEdit_age.text()
            )
            return student
        except ValidationError as ex:
            return (ex.errors()[0]["msg"])

    def failed_validate(self, error_message: str) -> None:
        reply = QtWidgets.QMessageBox.question(
            self,
            "Ошибка Валидации",
            f"Ошибка валидации {error_message}",
            QtWidgets.QMessageBox.Cancel,
        )
        if reply == QtWidgets.QMessageBox.Cancel:
            pass
        else:
            raise Exception("Something wrong")

    def save_values(self) -> None:

        validate_student = self.student_validate()
        if isinstance(validate_student, StudentsValidate):
            if self.is_new:
                try:
                    Students(
                        id=len(Students.all_students) + 1,
                        name=validate_student.name,
                        email=validate_student.email,
                        age=str(validate_student.age),
                        is_update="create",
                    )
                except Exception as ex:
                    print(ex)
            else:
                current_row = main_window.listWidget.currentRow()
                current_name = Students.all_students[current_row].name
                current_email = Students.all_students[current_row].email
                current_age = Students.all_students[current_row].age

                for student in Students.all_students:
                    if all([
                        student.name == current_name,
                        student.email == current_email,
                        int(student.age) == int(current_age)
                    ]):
                        student.name = validate_student.name
                        student.email = validate_student.email
                        student.age = validate_student.age
                        student.is_update = "update"
            main_window.create_list()
            self.close()
        else:
            self.failed_validate(validate_student)


def main():
    global main_window
    Students.get_all_students()
    app = QtWidgets.QApplication(sys.argv)
    second_window = SecondWindow()
    main_window = MainWindow(second_window)
    main_window.show()
    app.exec_()
