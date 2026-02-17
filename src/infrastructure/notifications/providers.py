from abc import ABC, abstractmethod

class NotificationProvider(ABC):
    @abstractmethod
    def send(self, destination: str, message: str):
        pass

class EmailProvider(NotificationProvider):
    def send(self, email: str, message: str):
        # Aquí iría la integración con AWS SES o SMTP
        print(f"📧 [EMAIL SENT TO {email}]: {message}")

class SMSProvider(NotificationProvider):
    def send(self, phone: str, message: str):
        # Aquí iría la integración con AWS SNS o Twilio
        print(f"📱 [SMS SENT TO {phone}]: {message}")

class NotificationFactory:
    @staticmethod
    def get_provider(notification_type: str) -> NotificationProvider:
        if notification_type.lower() == "email":
            return EmailProvider()
        elif notification_type.lower() == "sms":
            return SMSProvider()
        raise ValueError(f"Tipo de notificación {notification_type} no soportado")