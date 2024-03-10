from decimal import Decimal
from enum import Enum, auto
from threading import Lock

from .amount import amount
from .equal_split_strategy import EqualSplitStrategy
from .expense import Expense
from .exact_split_strategy import ExactSplitStrategy
from .group import Group
from .percentage_split_strategy import PercentageSplitStrategy
from .settlement import Settlement
from .split_method import SplitMethod
from .user import User


class SplitwiseService:
    def __init__(self):
        self.users: dict[str, User] = {}
        self.groups: dict[str, Group] = {}
        self.expenses: dict[str, Expense] = {}
        self._debts: dict[tuple[str, str, str], Decimal] = {}
        self._counter = 0
        self._lock = Lock()
        self._strategies = {
            SplitMethod.EQUAL: EqualSplitStrategy(),
            SplitMethod.EXACT: ExactSplitStrategy(),
            SplitMethod.PERCENT: PercentageSplitStrategy(),
        }

    def add_user(self, user_id: str, name: str) -> User:
        if not user_id or not name.strip():
            raise ValueError("User ID and name are required")
        with self._lock:
            if user_id in self.users:
                raise ValueError("User ID already exists")
            user = User(user_id, name.strip())
            self.users[user_id] = user
            return user

    def add_group(self, group_id: str, name: str, member_ids: list[str]) -> Group:
        members = frozenset(member_ids)
        if not group_id or not name.strip() or not members:
            raise ValueError("Group needs an ID, name, and members")
        if len(members) != len(member_ids):
            raise ValueError("Group members must be unique")
        with self._lock:
            if group_id in self.groups or not members.issubset(self.users):
                raise ValueError("Group ID exists or a member is unknown")
            group = Group(group_id, name.strip(), members)
            self.groups[group_id] = group
            return group

    def add_expense(self, group_id: str, payer_id: str, description: str,
                    total: Decimal | str | int | float, participant_ids: list[str],
                    method: SplitMethod = SplitMethod.EQUAL,
                    values: list[Decimal | str | int | float] | None = None) -> Expense:
        total_amount = amount(total)
        if not description.strip() or not participant_ids:
            raise ValueError("Expense needs a description and participants")
        if len(set(participant_ids)) != len(participant_ids):
            raise ValueError("Participants must be unique")

        with self._lock:
            group = self.groups.get(group_id)
            if group is None:
                raise ValueError("Group does not exist")
            if payer_id not in group.member_ids or not set(participant_ids).issubset(group.member_ids):
                raise ValueError("Payer and participants must belong to the group")
            strategy = self._strategies.get(method)
            if strategy is None:
                raise ValueError("Unknown split method")
            shares = strategy.calculate(total_amount, participant_ids, values)
            self._counter += 1
            expense = Expense(
                f"E{self._counter:06d}", group_id, description.strip(),
                total_amount, payer_id, shares,
            )
            for participant_id, share in shares.items():
                if participant_id != payer_id:
                    key = (group_id, participant_id, payer_id)
                    self._debts[key] = self._debts.get(key, Decimal("0.00")) + share
            self.expenses[expense.expense_id] = expense
            return expense

    def balances_for(self, user_id: str) -> dict[str, dict[str, Decimal]]:
        with self._lock:
            if user_id not in self.users:
                raise ValueError("User does not exist")
            owes: dict[str, Decimal] = {}
            owed_by: dict[str, Decimal] = {}
            for (_, debtor, creditor), value in self._debts.items():
                if debtor == user_id:
                    owes[creditor] = owes.get(creditor, Decimal("0.00")) + value
                if creditor == user_id:
                    owed_by[debtor] = owed_by.get(debtor, Decimal("0.00")) + value
            return {"owes": owes, "owed_by": owed_by}

    def settle(self, debtor_id: str, creditor_id: str,
               total: Decimal | str | int | float) -> None:
        value = amount(total)
        with self._lock:
            matching = sorted(
                key for key in self._debts
                if key[1:] == (debtor_id, creditor_id)
            )
            debt = sum((self._debts[key] for key in matching), Decimal("0.00"))
            if debt == 0 or value > debt:
                raise ValueError("Settlement exceeds the outstanding debt")
            outstanding = value
            for key in matching:
                paid = min(self._debts[key], outstanding)
                remaining = self._debts[key] - paid
                outstanding -= paid
                if remaining:
                    self._debts[key] = remaining
                else:
                    self._debts.pop(key)
                if outstanding == 0:
                    break

    def simplify_group(self, group_id: str) -> list[Settlement]:
        with self._lock:
            group = self.groups.get(group_id)
            if group is None:
                raise ValueError("Group does not exist")
            net = {user_id: Decimal("0.00") for user_id in group.member_ids}
            for (debt_group, debtor, creditor), value in self._debts.items():
                if debt_group == group_id and debtor in net and creditor in net:
                    net[debtor] += value
                    net[creditor] -= value

            debtors = [[user_id, value] for user_id, value in net.items() if value > 0]
            creditors = [[user_id, -value] for user_id, value in net.items() if value < 0]
            debtors.sort(key=lambda item: item[0])
            creditors.sort(key=lambda item: item[0])
            result = []
            debtor_index = creditor_index = 0
            while debtor_index < len(debtors) and creditor_index < len(creditors):
                debtor_id, owed = debtors[debtor_index]
                creditor_id, due = creditors[creditor_index]
                transfer = min(owed, due)
                result.append(Settlement(debtor_id, creditor_id, transfer))
                debtors[debtor_index][1] -= transfer
                creditors[creditor_index][1] -= transfer
                if debtors[debtor_index][1] == 0:
                    debtor_index += 1
                if creditors[creditor_index][1] == 0:
                    creditor_index += 1
            return result