from abc import ABC, abstractmethod


# --- Базовый класс для всех пользователей ---

class BaseUser(ABC):
    """
    Абстрактный класс для всех акторов в системе (для аутентификации и базовых данных).
    """

    def __init__(self, user_id: int, username: str):
        self.user_id = user_id
        self.username = username
        self.role = "Base"

    @abstractmethod
    def get_role_description(self):
        """Абстрактный метод, описывающий роль."""
        pass


# --- 1. Актор: Читатель (Базовый функционал) ---

class Читатель(BaseUser):
    """
    Реализует базовые варианты использования (Просмотр, Поиск, Бронирование).
    """

    def __init__(self, user_id: int, username: str):
        super().__init__(user_id, username)
        self.role = "Читатель"

    def get_role_description(self):
        return "Может просматривать каталог и бронировать книги."

    # Вариант использования: Просмотр и поиск книг (UC_VIEW)
    def browse_books(self):
        print(f"[{self.role}] {self.username} просматривает доступный каталог.")

    # Вариант использования: Бронирование книги (UC_BOOK)
    def book_item(self, book_id: str):
        # Логика: Проверить наличие экземпляра (<<include>>)
        print(f"[{self.role}] {self.username} бронирует книгу ID: {book_id}.")


# --- 2. Актор: Библиотекарь (Наследует Читателя) ---

class Библиотекарь(Читатель):
    """
    Наследует функционал Читателя и добавляет управление каталогом и выдачей/возвратом.
    """

    def __init__(self, user_id: int, username: str):
        super().__init__(user_id, username)
        self.role = "Библиотекарь"

    def get_role_description(self):
        return "Управляет книгами, выдачей/возвратом и активными бронированиями."

    # Вариант использования: Управление книгами (UC_CRUD_BOOK)
    def add_book(self, title: str):
        # Логика: Управление книгой (<<include>>)
        print(f"[{self.role}] Добавляет новую книгу: {title}.")

    # Вариант использования: Выдача/возврат книг (UC_LOAN)
    def manage_loan(self, book_id: str, client_id: int, action: str):
        # Логика: Изменение статуса книги (<<include>>)
        print(f"[{self.role}] Выполняет действие '{action}' для книги {book_id} и клиента {client_id}.")


# --- 3. Актор: Администратор (Наследует Библиотекаря) ---

class Администратор(Библиотекарь):
    """
    Наследует функционал Библиотекаря и добавляет системное управление (Филиалы, Пользователи, Аналитика).
    """

    def __init__(self, user_id: int, username: str):
        super().__init__(user_id, username)
        self.role = "Администратор"

    def get_role_description(self):
        return "Управляет всей системой, филиалами и учетными записями."

    # Вариант использования: Управление филиалами (UC_CRUD_BRANCH)
    def create_branch(self, branch_name: str):
        print(f"[{self.role}] Создает новый филиал: {branch_name}.")

    # Вариант использования: Просмотр аналитики (UC_ANALYTICS)
    def view_analytics(self):
        print(f"[{self.role}] Просматривает системную аналитику (популярность книг, активность филиалов).")


# --- Демонстрация Иерархии ---
if __name__ == "__main__":
    reader = Читатель(101, "Анна")
    librarian = Библиотекарь(201, "Игорь")
    admin = Администратор(301, "Виктор")

    print(f"--- Проверка ролей ---")
    print(f"Читатель: {reader.get_role_description()}")
    print(f"Библиотекарь: {librarian.get_role_description()}")
    print(f"Администратор: {admin.get_role_description()}")

    print("\n--- Демонстрация наследования функционала ---")
    # Библиотекарь использует базовый функционал Читателя
    librarian.browse_books()
    # Администратор использует функционал Библиотекаря
    admin.add_book("UML Patterns")
    # Администратор использует свой уникальный функционал
    admin.create_branch("Филиал на Красной площади")