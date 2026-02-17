"""Pruebas unitarias del FundService."""
import pytest
from unittest.mock import MagicMock

from src.application.fund_service import FundService
from src.domain.entities import Client, Fund, TransactionType
from src.domain.exceptions import InsufficientBalanceException, NotSubscribedException


class TestFundServiceSubscribe:
    def test_subscribe_ok_descuenta_saldo_y_registra_transaccion(self, mock_repository, sample_client, sample_fund):
        service = FundService(repository=mock_repository)
        transaction = service.subscribe("client-1", "1", "email")

        assert transaction.fund_id == sample_fund.id
        assert transaction.fund_name == sample_fund.name
        assert transaction.amount == sample_fund.min_amount
        assert transaction.type == TransactionType.SUBSCRIBE
        assert sample_client.balance == 500000.0 - 75000.0
        assert sample_fund.id in sample_client.subscriptions
        mock_repository.save_transaction.assert_called_once()

    def test_subscribe_saldo_insuficiente_lanza_excepcion(self, mock_repository, sample_fund):
        client_pobre = Client(
            id="poor",
            name="Poor",
            balance=10000.0,
            email="p@x.com",
            phone="+57000",
            subscriptions=[],
        )
        mock_repository.get_client.return_value = client_pobre
        service = FundService(repository=mock_repository)

        with pytest.raises(InsufficientBalanceException) as exc_info:
            service.subscribe("poor", "1", "sms")

        assert sample_fund.name in str(exc_info.value.message)
        assert "No tiene saldo disponible" in exc_info.value.message
        mock_repository.save_transaction.assert_not_called()

    def test_subscribe_usa_canal_email_o_sms(self, mock_repository):
        service = FundService(repository=mock_repository)
        service.subscribe("client-1", "1", "sms")
        mock_repository.save_transaction.assert_called_once()


class TestFundServiceUnsubscribe:
    def test_unsubscribe_ok_devuelve_saldo_y_quita_suscripcion(self, mock_repository, sample_client, sample_fund):
        sample_client.subscriptions.append(sample_fund.id)
        sample_client.balance = 425000.0
        service = FundService(repository=mock_repository)

        transaction = service.unsubscribe("client-1", "1")

        assert transaction.type == TransactionType.CANCEL
        assert transaction.amount == sample_fund.min_amount
        assert sample_client.balance == 425000.0 + 75000.0
        assert sample_fund.id not in sample_client.subscriptions
        mock_repository.save_transaction.assert_called_once()

    def test_unsubscribe_sin_estar_suscrito_lanza_excepcion(self, mock_repository, sample_client, sample_fund):
        assert sample_fund.id not in sample_client.subscriptions
        service = FundService(repository=mock_repository)

        with pytest.raises(NotSubscribedException) as exc_info:
            service.unsubscribe("client-1", "1")

        assert sample_fund.name in str(exc_info.value.message)
        assert "No está suscrito" in exc_info.value.message
        mock_repository.save_transaction.assert_not_called()


class TestFundServiceGetHistory:
    def test_get_history_delega_al_repositorio(self, mock_repository):
        from src.domain.entities import Transaction
        from datetime import datetime
        from uuid import uuid4
        mock_repository.get_transactions.return_value = [
            Transaction(
                id=uuid4(),
                fund_id="1",
                fund_name="Fondo A",
                amount=100000.0,
                type=TransactionType.SUBSCRIBE,
                timestamp=datetime.utcnow(),
            ),
        ]
        service = FundService(repository=mock_repository)

        result = service.get_history("client-1")

        mock_repository.get_transactions.assert_called_once_with("client-1")
        assert len(result) == 1
        assert result[0].fund_name == "Fondo A"
