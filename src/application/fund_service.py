from typing import List

from fastapi import HTTPException, status

from src.application.ports import FundRepository
from src.domain.entities import Transaction, TransactionType
from src.domain.exceptions import InsufficientBalanceException, NotSubscribedException
from src.infrastructure.notifications.providers import NotificationFactory


class FundService:
    """Caso de uso de fondos: suscripción, cancelación e historial."""

    def __init__(self, repository: FundRepository) -> None:
        self.repository = repository

    def subscribe(self, client_id: str, fund_id: str, notify_by: str) -> Transaction:
        client = self.repository.get_client(client_id)
        try:
            fund = self.repository.get_fund(fund_id)
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"El fondo con ID {fund_id} no existe.",
            )

        if fund.min_amount > client.balance:
            raise InsufficientBalanceException(fund.name)

        client.balance -= fund.min_amount
        client.subscriptions.append(fund.id)

        transaction = Transaction(
            fund_id=fund.id,
            fund_name=fund.name,
            amount=fund.min_amount,
            type=TransactionType.SUBSCRIBE,
        )

        self.repository.save_transaction(transaction, client)

        provider = NotificationFactory.get_provider(notify_by)
        destination = client.email if notify_by == "email" else client.phone
        provider.send(destination, f"Te has vinculado al fondo {fund.name}")

        return transaction

    def unsubscribe(self, client_id: str, fund_id: str) -> Transaction:
        client = self.repository.get_client(client_id)
        try:
            fund = self.repository.get_fund(fund_id)
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"El fondo con ID {fund_id} no existe.",
            )

        if fund.id not in client.subscriptions:
            raise NotSubscribedException(fund.name)

        client.balance += fund.min_amount
        if fund.id in client.subscriptions:
            client.subscriptions.remove(fund.id)

        transaction = Transaction(
            fund_id=fund.id,
            fund_name=fund.name,
            amount=fund.min_amount,
            type=TransactionType.CANCEL,
        )

        self.repository.save_transaction(transaction, client)
        return transaction

    def get_history(self, client_id: str) -> List[Transaction]:
        return self.repository.get_transactions(client_id)