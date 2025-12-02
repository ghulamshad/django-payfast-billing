"""
Django app configuration for PayFast Billing
"""
from django.apps import AppConfig


class PayfastBillingConfig(AppConfig):
    """App configuration for PayFast Billing"""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'payfast_billing'
    verbose_name = 'PayFast Billing'

    def ready(self):
        """Import signals when app is ready"""
        import payfast_billing.signals  # noqa

