"""
Helper functions for easier PayFast Billing integration
"""
from django.conf import settings
from .views import create_payment_invoice
from .models import PayFastTransaction
from .client import PayFastBillingClient
import logging

logger = logging.getLogger(__name__)


def get_payfast_settings():
    """
    Get PayFast settings from Django settings
    
    Returns:
        dict: PayFast settings
    """
    return getattr(settings, 'PAYFAST_BILLING', {})


def get_payfast_client():
    """
    Get initialized PayFast client instance
    
    Returns:
        PayFastBillingClient: Initialized client or None if not configured
    """
    payfast_settings = get_payfast_settings()
    api_client_id = payfast_settings.get('API_CLIENT_ID')
    api_client_secret = payfast_settings.get('API_CLIENT_SECRET')
    api_base_url = payfast_settings.get('API_BASE_URL',
                                       'https://invoice.apps.net.pk:7088/api/merchant')
    
    if not api_client_id or not api_client_secret:
        logger.warning('PayFast API credentials not configured')
        return None
    
    return PayFastBillingClient(
        api_client_id=api_client_id,
        api_client_secret=api_client_secret,
        api_base_url=api_base_url
    )


def create_order_payment(order_id: str, customer_email: str, total_amount: float,
                        description: str = None, expiry_days: int = None,
                        store_id: str = None) -> dict:
    """
    Convenience function to create a payment invoice for an order
    
    This is a wrapper around create_payment_invoice() for easier usage.
    
    Args:
        order_id: Your order ID
        customer_email: Customer email address
        total_amount: Total amount to charge
        description: Invoice description (optional)
        expiry_days: Days until invoice expires (optional, uses settings default)
        store_id: Store ID (optional)
    
    Returns:
        dict: Result dictionary with 'success', 'transaction', 'invoice_client', 'error'
    
    Example:
        result = create_order_payment(
            order_id='12345',
            customer_email='customer@example.com',
            total_amount=1000.00
        )
        
        if result['success']:
            transaction = result['transaction']
            invoice = result['invoice_client']
            # Redirect to payment page
        else:
            # Handle error
            error = result['error']
    """
    return create_payment_invoice(
        order_id=order_id,
        customer_email=customer_email,
        total_amount=total_amount,
        description=description,
        expiry_days=expiry_days,
        store_id=store_id
    )


def get_order_payment_status(order_id: str) -> dict:
    """
    Get payment status for an order
    
    Args:
        order_id: Your order ID
    
    Returns:
        dict: Status information with 'transaction', 'invoice', 'status', 'error'
    """
    transaction = PayFastTransaction.get_pending_for_order(order_id)
    
    if not transaction:
        return {
            'transaction': None,
            'invoice': None,
            'status': None,
            'error': 'No transaction found for this order'
        }
    
    client = get_payfast_client()
    if not client:
        return {
            'transaction': transaction,
            'invoice': None,
            'status': transaction.status,
            'error': 'PayFast not configured'
        }
    
    if client.get_invoice(transaction.invoice_number):
        return {
            'transaction': transaction,
            'invoice': client,
            'status': client.status,
            'error': None
        }
    else:
        return {
            'transaction': transaction,
            'invoice': None,
            'status': transaction.status,
            'error': client.error
        }

