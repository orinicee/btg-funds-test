from abc import ABC, abstractmethod
from src.domain.entities import Client, Fund, Transaction

class FundRepository(ABC):
    @abstractmethod
    def get_client(self, client_id: str) -> Client: pass
    
    @abstractmethod
    def get_fund(self, fund_id: str) -> Fund: pass
    
    @abstractmethod
    def save_transaction(self, transaction: Transaction, client: Client): pass

    @abstractmethod
    def get_transactions(self, client_id: str ) -> list[Transaction]: pass