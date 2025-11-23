from abc import ABC, abstractmethod
from enum import Enum
import time


# --- 1. Контекст (Автомат) ---

class TicketVendingMachine:
    """Контекст: Автомат по продаже билетов."""

    def __init__(self, ticket_cost: float = 100.0):
        self._current_state = IdleState()
        self._current_state.context = self
        self.ticket_cost = ticket_cost
        self.money_inserted = 0.0
        print(f"Автомат инициализирован. Стоимость билета: {self.ticket_cost} руб.")

    @property
    def current_state(self):
        return self._current_state

    @current_state.setter
    def current_state(self, state):
        """Переключение состояния."""
        print(f"\n--- Переход: {type(self._current_state).__name__} -> {type(state).__name__} ---")
        self._current_state = state
        self._current_state.context = self

    # --- Методы, делегирующие выполнение текущему состоянию ---

    def select_ticket(self):
        """Действие: Выбрать билет."""
        self._current_state.handle_select_ticket()

    def insert_money(self, amount: float):
        """Действие: Внести деньги."""
        self.money_inserted += amount
        print(f"Внесено {amount} руб. Всего: {self.money_inserted} руб.")
        self._current_state.handle_insert_money()

    def dispense_ticket(self):
        """Действие: Выдать билет."""
        self._current_state.handle_dispense_ticket()

    def cancel_transaction(self):
        """Действие: Отменить транзакцию."""
        self._current_state.handle_cancel()


# --- 2. Абстрактное Состояние ---

class AbstractState(ABC):
    """Абстрактный класс состояния."""

    @property
    def context(self) -> TicketVendingMachine:
        return self._context

    @context.setter
    def context(self, context: TicketVendingMachine):
        self._context = context

    # Определяем все возможные переходы (с реализацией по умолчанию)
    def handle_select_ticket(self):
        print("Действие невозможно в текущем состоянии.")

    def handle_insert_money(self):
        print("Внесенные средства добавлены.")

    def handle_dispense_ticket(self):
        print("Действие невозможно в текущем состоянии.")

    def handle_cancel(self):
        print("Действие невозможно в текущем состоянии.")

    def handle_refund(self):
        pass


# --- 3. Конкретные Состояния (Concrete States) ---

class IdleState(AbstractState):
    """Состояние: Ожидание (Idle)."""

    def handle_select_ticket(self):
        print("Выбран билет. Ожидаем внесения средств...")
        self.context.current_state = WaitingForMoneyState()


class WaitingForMoneyState(AbstractState):
    """Состояние: Ожидание внесения денег (WaitingForMoney)."""

    def handle_insert_money(self):
        if self.context.money_inserted >= self.context.ticket_cost:
            print(f"Достаточно средств ({self.context.money_inserted} >= {self.context.ticket_cost}).")
            self.context.current_state = MoneyReceivedState()
        else:
            print(f"Необходимо внести еще {self.context.ticket_cost - self.context.money_inserted} руб.")

    def handle_cancel(self):
        print("Отмена запрошена.")
        self.context.current_state = TransactionCanceledState()


class MoneyReceivedState(AbstractState):
    """Состояние: Деньги получены (MoneyReceived)."""

    def handle_dispense_ticket(self):
        # Бизнес-логика: выдача
        print("Билет успешно выдан.")
        self.context.current_state = TicketDispensedState()

    def handle_cancel(self):
        print("Отмена запрошена.")
        self.context.current_state = TransactionCanceledState()


class TicketDispensedState(AbstractState):
    """Состояние: Билет выдан (TicketDispensed)."""

    def handle_refund(self):
        change = self.context.money_inserted - self.context.ticket_cost
        if change > 0:
            print(f"Выдана сдача: {change} руб.")
            self.context.money_inserted = 0
            self.context.current_state = RefundGivenState()
        else:
            print("Сдача не требуется.")
            self.context.money_inserted = 0
            self.context.current_state = IdleState()

    def handle_select_ticket(self):
        self.handle_refund()  # Сначала выдаем сдачу, потом сброс


class TransactionCanceledState(AbstractState):
    """Состояние: Транзакция отменена (TransactionCanceled)."""

    def handle_refund(self):
        if self.context.money_inserted > 0:
            print(f"Возврат средств: {self.context.money_inserted} руб.")
        self.context.current_state = RefundGivenState()

    def handle_select_ticket(self):
        self.handle_refund()  # Сначала возврат, потом сброс


class RefundGivenState(AbstractState):
    """Дополнительное состояние: Сдача/Возврат выданы."""

    def handle_select_ticket(self):
        # Сброс и переход к Idle
        self.context.money_inserted = 0
        print("Автомат готов к следующему заказу.")
        self.context.current_state = IdleState()


# --- 4. Демонстрация работы ---

if __name__ == "__main__":
    # 1. Сценарий: Успешная покупка со сдачей
    print("\n================ СЦЕНАРИЙ 1: УСПЕШНАЯ ПОКУПКА СО СДАЧЕЙ ================")
    machine = TicketVendingMachine(ticket_cost=150.0)

    machine.select_ticket()  # Idle -> WaitingForMoney
    machine.insert_money(100.0)  # WaitingForMoney (Недостаточно)
    machine.insert_money(100.0)  # WaitingForMoney -> MoneyReceived (200 руб.)
    machine.dispense_ticket()  # MoneyReceived -> TicketDispensed
    machine.select_ticket()  # Trigger RefundGiven (200 - 150 = 50 руб. сдача) -> Idle

    # 2. Сценарий: Отмена транзакции
    print("\n================ СЦЕНАРИЙ 2: ОТМЕНА ТРАНЗАКЦИИ ================")
    machine_cancel = TicketVendingMachine(ticket_cost=250.0)

    machine_cancel.select_ticket()  # Idle -> WaitingForMoney
    machine_cancel.insert_money(200.0)  # WaitingForMoney (Недостаточно)
    machine_cancel.cancel_transaction()  # WaitingForMoney -> TransactionCanceled
    machine_cancel.select_ticket()  # Trigger RefundGiven (200 руб. возврат) -> Idle