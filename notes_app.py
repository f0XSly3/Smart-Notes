import sys
import os
import json
import ctypes  # для иконки в панели задач Windows

from PyQt5.QtWidgets import QApplication, QWidget, QTextEdit, QListWidget
from PyQt5.QtWidgets import QLabel, QPushButton, QLineEdit
from PyQt5.QtWidgets import QHBoxLayout, QVBoxLayout
from PyQt5.QtWidgets import QInputDialog
from PyQt5.QtGui import QIcon

FILE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "notes_data.json")


def get_resource_path(filename):
    """Правильный путь к файлу иконки — работает и из exe, и из скрипта."""
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, filename)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)

# Создаём файл с приветственной заметкой ТОЛЬКО если его ещё нет
if not os.path.exists(FILE_PATH):
    notes = {
        "Добро пожаловать!": {
            "text": "Это умные заметки. Выберите заметку в списке справа, "
                    "чтобы открыть её. Текст пишется слева, теги добавляются снизу.",
            "tags": ["инструкция"]
        }
    }
    with open(FILE_PATH, "w", encoding="utf-8") as file:
        json.dump(notes, file, ensure_ascii=False, indent=4)


# Убираем стандартную иконку python.exe из панели задач Windows.
# На Linux и macOS этот блок просто пропустится благодаря try/except.
try:
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("myapp.smartnotes")
except Exception:
    pass


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Умные заметки")
        self.resize(1120, 740)

        self.note_text = QTextEdit()

        self.notes_label = QLabel("Список заметок")
        self.notes_list = QListWidget()

        self.btn_create = QPushButton("Создать заметку")
        self.btn_delete = QPushButton("Удалить заметку")
        self.btn_save = QPushButton("Сохранить заметку")

        self.tags_label = QLabel("Список тегов")
        self.tags_list = QListWidget()

        self.tag_input = QLineEdit()
        self.tag_input.setPlaceholderText("Введите тег...")

        self.btn_add_tag = QPushButton("Добавить к заметке")
        self.btn_remove_tag = QPushButton("Открепить от заметки")
        self.btn_search = QPushButton("Искать по тегу")

        right_layout = QVBoxLayout()

        right_layout.addWidget(self.notes_label)
        right_layout.addWidget(self.notes_list)

        row1 = QHBoxLayout()
        row1.addWidget(self.btn_create)
        row1.addWidget(self.btn_delete)
        right_layout.addLayout(row1)

        right_layout.addWidget(self.btn_save)

        right_layout.addWidget(self.tags_label)
        right_layout.addWidget(self.tags_list)

        right_layout.addWidget(self.tag_input)

        row2 = QHBoxLayout()
        row2.addWidget(self.btn_add_tag)
        row2.addWidget(self.btn_remove_tag)
        right_layout.addLayout(row2)

        right_layout.addWidget(self.btn_search)

        main_layout = QHBoxLayout()
        main_layout.addWidget(self.note_text, 1)
        main_layout.addLayout(right_layout, 1)

        self.setLayout(main_layout)

        self.notes = {}
        self.filtered_notes = {}  # сюда попадает результат поиска
        self.current_note = None  # какая заметка сейчас открыта
        self._loading_text = False  # флаг: текст подставляет программа, а не пользователь

        self.notes_list.itemClicked.connect(self.show_results)

        # автосохранение при вводе текста
        self.note_text.textChanged.connect(self.autosave_text)

        self.btn_create.clicked.connect(self.create_note)
        self.btn_delete.clicked.connect(self.delete_note)
        self.btn_save.clicked.connect(self.save_note)
        self.btn_add_tag.clicked.connect(self.add_tag)
        self.btn_remove_tag.clicked.connect(self.remove_tag)
        self.btn_search.clicked.connect(self.search_note)

    def autosave_text(self):
        # не сохраняем, если текст подставила сама программа
        # или заметка ещё не открыта
        if self._loading_text or self.current_note is None:
            return
        self.notes[self.current_note]["text"] = self.note_text.toPlainText()
        self.save_notes_to_file()

    def closeEvent(self, event):
        # сохранение при закрытии окна
        if self.current_note is not None:
            self.notes[self.current_note]["text"] = self.note_text.toPlainText()
            self.save_notes_to_file()
        event.accept()

    def show_results(self, item):
        if item is None:
            return  # заметок нет — нечего открывать

        note_name = item.text()
        note = self.notes[note_name]

        # подставляем текст, не запуская автосохранение
        self._loading_text = True
        self.note_text.setPlainText(note["text"])
        self._loading_text = False

        self.tags_list.clear()
        for tag in note["tags"]:
            self.tags_list.addItem(tag)

        self.current_note = note_name

    def save_notes_to_file(self):
        with open(FILE_PATH, "w", encoding="utf-8") as file:
            json.dump(self.notes, file, ensure_ascii=False, indent=4)

    def load_notes_from_file(self):
        with open(FILE_PATH, "r", encoding="utf-8") as file:
            self.notes = json.load(file)

        self.notes_list.clear()
        for note_name in self.notes:
            self.notes_list.addItem(note_name)

    def create_note(self):
        name, ok = self.get_text_from_dialog("Новая заметка", "Введите название заметки:")
        if not ok or name == "":
            return

        if name in self.notes:
            return

        self.notes[name] = {"text": "", "tags": []}
        self.save_notes_to_file()
        self.notes_list.addItem(name)

    def delete_note(self):
        item = self.notes_list.currentItem()
        if item is None:
            return

        note_name = item.text()
        del self.notes[note_name]
        self.save_notes_to_file()

        row = self.notes_list.row(item)
        self.notes_list.takeItem(row)

        self.note_text.clear()
        self.tags_list.clear()
        self.current_note = None  # открытой заметки больше нет

    def save_note(self):
        if self.notes_list.currentItem() is None:
            return

        note_name = self.notes_list.currentItem().text()
        self.notes[note_name]["text"] = self.note_text.toPlainText()
        self.save_notes_to_file()

    def add_tag(self):
        if self.notes_list.currentItem() is None:
            return

        tag = self.tag_input.text()
        if tag == "":
            return

        note_name = self.notes_list.currentItem().text()
        if tag not in self.notes[note_name]["tags"]:
            self.notes[note_name]["tags"].append(tag)

        self.save_notes_to_file()
        self.tag_input.clear()
        self.tags_list.addItem(tag)

    def remove_tag(self):
        if self.notes_list.currentItem() is None:
            return

        item = self.tags_list.currentItem()
        if item is None:
            return

        note_name = self.notes_list.currentItem().text()
        self.notes[note_name]["tags"].remove(item.text())

        self.save_notes_to_file()
        self.tags_list.takeItem(self.tags_list.row(item))

    def search_note(self):
        if self.btn_search.text() == "Искать по тегу":
            # Ветка 1: поиск заметок по введённому тегу
            tag = self.tag_input.text()
            if tag == "":
                return

            self.filtered_notes = {}
            for row in range(self.notes_list.count()):
                item = self.notes_list.item(row)
                note_name = item.text()
                if tag in self.notes[note_name]["tags"]:
                    item.setHidden(False)
                    self.filtered_notes[note_name] = self.notes[note_name]
                else:
                    item.setHidden(True)

            self.btn_search.setText("Сбросить поиск")

        else:
            # Ветка 2: сброс поиска — снова показываем полный список
            self.tag_input.clear()
            self.filtered_notes = {}
            for row in range(self.notes_list.count()):
                self.notes_list.item(row).setHidden(False)

            self.btn_search.setText("Искать по тегу")

    def get_text_from_dialog(self, title, message):
        return QInputDialog.getText(self, title, message)


if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Иконка для всего приложения
    app.setWindowIcon(QIcon(get_resource_path("Smart_Notes.png")))

    window = MainWindow()
    window.setWindowTitle("Умные заметки")
    window.setWindowIcon(QIcon(get_resource_path("Smart_Notes.png")))  # Иконка для окна

    window.show()

    window.load_notes_from_file()

    if window.notes_list.count() > 0:
        window.show_results(window.notes_list.item(0))

    sys.exit(app.exec_())
