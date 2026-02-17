import pytest
from unittest.mock import MagicMock

from src.domain.entities import Client, Fund, Transaction, TransactionType
from src.application.ports import FundRepository


@pytest.fixture
def sample_client():
    return Client(
        id="client-1",
        name="Usuario Prueba",
        balance=500000.0,
        email="test@test.com",
        phone="+573001234567",
        subscriptions=[],
    )


@pytest.fixture
def sample_fund():
    return Fund(
        id="1",
        name="FPV_BTG_PACTUAL_RECAUDADORA",
        min_amount=75000.0,
        category="FPV",
    )


@pytest.fixture
def mock_repository(sample_client, sample_fund):
    repo = MagicMock(spec=FundRepository)
    repo.get_client.return_value = sample_client
    repo.get_fund.return_value = sample_fund
    repo.get_transactions.return_value = []
    return repo
