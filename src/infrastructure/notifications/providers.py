import logging
from abc import ABC, abstractmethod


logger = logging.getLogger(__name__)


class NotificationProvider(ABC):
    @abstractmethod
    def send(self, destination: str, message: str) -> None:
        raise NotImplementedError


class EmailProvider(NotificationProvider):
    def send(self, email: str, message: str) -> None:
        logger.info("EMAIL SENT to %s: %s", email, message)


class SMSProvider(NotificationProvider):
    def send(self, phone: str, message: str) -> None:
        logger.info("SMS SENT to %s: %s", phone, message)


class NotificationFactory:
    @staticmethod
    def get_provider(notification_type: str) -> NotificationProvider:
        if notification_type.lower() == "email":
            return EmailProvider()
        if notification_type.lower() == "sms":
            return SMSProvider()
        raise ValueError(f"Tipo de notificación {notification_type} no soportado")