class DomainException(Exception):
    """Base para excepciones del dominio"""
    pass

class InsufficientBalanceException(DomainException):
    def __init__(self, fund_name: str):
        self.message = f"No tiene saldo disponible para vincularse al fondo {fund_name}"
        super().__init__(self.message)

class MinimumAmountNotMetException(DomainException):
    def __init__(self, fund_name: str, min_amount: float):
        self.message = f"El monto para el fondo {fund_name} debe ser al menos {min_amount}"
        super().__init__(self.message)


class NotSubscribedException(DomainException):
    """El cliente no está suscrito a este fondo."""
    def __init__(self, fund_name: str):
        self.message = f"No está suscrito al fondo {fund_name}"
        super().__init__(self.message)