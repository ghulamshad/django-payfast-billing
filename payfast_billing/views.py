"""
Django views for PayFast Billing payment processing
"""
import logging
from django.conf import settings
from django.http import HttpResponse, Http404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.views import View
from django.shortcuts import get_object_or_404
from .client import PayFastBillingClient
from .models import PayFastTransaction
from .utils import validate_callback_hash, generate_local_transaction_id

logger = logging.getLogger(__name__)


class PayFastCallbackView(View):
    """
    Handle PayFast payment callback
    Equivalent to payfast_billing_response_handler() in the PHP plugin
    """
    
    @method_decorator(csrf_exempt)
    @method_decorator(require_http_methods(["GET", "POST"]))
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    def get(self, request):
        """Handle GET callback request"""
        return self._handle_callback(request)
    
    def post(self, request):
        """Handle POST callback request"""
        return self._handle_callback(request)
    
    def _handle_callback(self, request):
        """
        Process PayFast callback
        
        Callback parameters:
        - _local_ref: Local transaction reference ID
        - invoice_number: PayFast invoice number
        - invoice_ref_id: Order ID
        - validation_hash: Hash for validation
        - err_msg: Error message (if any)
        - err_code: Error code (if any)
        - redirect: Redirect URL (if any)
        """
        # Get callback parameters
        local_ref = request.GET.get('_local_ref') or request.POST.get('_local_ref', '')
        invoice_number = request.GET.get('invoice_number') or request.POST.get('invoice_number', '')
        order_id = request.GET.get('invoice_ref_id') or request.POST.get('invoice_ref_id', '')
        validation_hash = request.GET.get('validation_hash') or request.POST.get('validation_hash', '')
        error_message = request.GET.get('err_msg') or request.POST.get('err_msg', '')
        error_code = request.GET.get('err_code') or request.POST.get('err_code', '')
        
        logger.info(f'Receiving PayFast callback: local_ref={local_ref}, '
                   f'invoice_number={invoice_number}, order_id={order_id}')
        
        # Get PayFast settings
        payfast_settings = getattr(settings, 'PAYFAST_BILLING', {})
        api_client_id = payfast_settings.get('API_CLIENT_ID')
        
        if not api_client_id:
            logger.error('PayFast API_CLIENT_ID not configured')
            return self._set_callback_response(500, 'PayFast not configured')
        
        # Validate hash
        if not validate_callback_hash(validation_hash, order_id, invoice_number, api_client_id):
            logger.error(f'Invalid hash validation for order {order_id}, invoice {invoice_number}')
            return self._set_callback_response(401, 'Unauthorized Access.')
        
        # Get local transaction
        local_txn = PayFastTransaction.get_by_transaction_id(
            local_ref, order_id, invoice_number
        )
        
        if not local_txn:
            logger.error(f'Local transaction not found: local_ref={local_ref}, '
                        f'order_id={order_id}, invoice_number={invoice_number}')
            return self._set_callback_response(404, 'Local transaction not found')
        
        # Get invoice inquiry from PayFast
        api_client_secret = payfast_settings.get('API_CLIENT_SECRET')
        api_base_url = payfast_settings.get('API_BASE_URL', 
                                          'https://invoice.apps.net.pk:7088/api/merchant')
        
        invoice_client = PayFastBillingClient(
            api_client_id=api_client_id,
            api_client_secret=api_client_secret,
            api_base_url=api_base_url
        )
        invoice_client.logger = logger
        
        if not invoice_client.get_invoice(invoice_number):
            logger.error(f'Invoice inquiry failed for invoice {invoice_number}')
            return self._set_callback_response(404, 'Invoice inquiry failed from PayFast')
        
        # Check invoice status
        if invoice_client.status == 'ACTIVE':
            logger.error(f'Invoice not PAID. Status: {invoice_client.status}')
            return self._set_callback_response(404, 'Invoice not PAID. Cannot update order status.')
        
        if invoice_client.status == 'EXPIRED':
            logger.error(f'Invoice expired for order {order_id}')
            self._update_local_transaction(local_txn, 'EXPIRED', invoice_client)
            return self._set_callback_response(404, 'Invoice expired. Cannot update order status.')
        
        # Handle paid invoice
        if invoice_client.status == 'PAID' and local_txn.status == 'PENDING':
            message = (
                f"Order {order_id} has been paid for invoice number {invoice_number}. "
                f"Payment received {invoice_client.total_amount}"
            )
            
            # Update local transaction
            self._update_local_transaction(local_txn, 'COMPLETED', invoice_client)
            
            # Update order status (this should be handled by your order model)
            # You can use Django signals or call a custom function here
            self._update_order_on_success(order_id, invoice_client, message)
            
            logger.info(message)
            return self._set_callback_response(200, message)
        
        # Already processed
        if local_txn.status == 'COMPLETED':
            return self._set_callback_response(200, 'Order Already PAID')
        
        # Unknown status
        logger.warning(f'Unknown invoice status: {invoice_client.status} for order {order_id}')
        return self._set_callback_response(400, f'Unknown invoice status: {invoice_client.status}')
    
    def _update_local_transaction(self, transaction: PayFastTransaction, 
                                 status: str, invoice_client: PayFastBillingClient):
        """Update local transaction record"""
        transaction.status = status
        transaction.payment_transaction_id = invoice_client.payment_transaction_id
        transaction.payment_channel = invoice_client.payment_channel
        transaction.payment_date = invoice_client.last_payment_date
        transaction.save()
        logger.info(f'Updated transaction {transaction.transaction_id} to status {status}')
    
    def _update_order_on_success(self, order_id: str, invoice_client: PayFastBillingClient, 
                                 message: str):
        """
        Update order status on successful payment
        
        Override this method or use Django signals to handle order updates
        in your application.
        """
        # This is a placeholder - implement based on your order model
        # You can use Django signals (see signals.py) or call your order model directly
        logger.info(f'Order {order_id} payment successful: {message}')
    
    def _set_callback_response(self, http_code: int, message: str) -> HttpResponse:
        """Set HTTP response for callback"""
        return HttpResponse(message, status=http_code, content_type='text/plain')


def create_payment_invoice(order_id: str, customer_email: str, total_amount: float,
                          description: str = None, expiry_days: int = None,
                          store_id: str = None) -> dict:
    """
    Helper function to create a PayFast invoice for an order
    
    This function can be called from your order processing logic.
    
    Args:
        order_id: Your order ID
        customer_email: Customer email
        total_amount: Total amount
        description: Invoice description
        expiry_days: Days until invoice expires
        store_id: Store ID (optional)
    
    Returns:
        dict: Result with 'success', 'transaction', 'invoice_client', and 'error' keys
    """
    from django.conf import settings
    
    payfast_settings = getattr(settings, 'PAYFAST_BILLING', {})
    api_client_id = payfast_settings.get('API_CLIENT_ID')
    api_client_secret = payfast_settings.get('API_CLIENT_SECRET')
    api_base_url = payfast_settings.get('API_BASE_URL',
                                       'https://invoice.apps.net.pk:7088/api/merchant')
    expiry_days = expiry_days or payfast_settings.get('EXPIRY_TIME_DAYS', 2)
    callback_url_prefix = payfast_settings.get('CALLBACK_URL_PREFIX', '')
    
    if not api_client_id or not api_client_secret:
        return {
            'success': False,
            'error': 'PayFast API credentials not configured'
        }
    
    # Generate local transaction ID
    local_txn_id = generate_local_transaction_id()
    
    # Check for existing pending transaction
    existing_txn = PayFastTransaction.get_pending_for_order(order_id)
    if existing_txn:
        logger.info(f'Using existing pending transaction for order {order_id}')
        return {
            'success': True,
            'transaction': existing_txn,
            'invoice_client': None,
            'error': None
        }
    
    # Initialize PayFast client
    invoice_client = PayFastBillingClient(
        api_client_id=api_client_id,
        api_client_secret=api_client_secret,
        api_base_url=api_base_url
    )
    invoice_client.logger = logger
    
    # Generate callback URL
    from .utils import get_callback_url
    callback_url = get_callback_url(callback_url_prefix, local_txn_id)
    
    # Create invoice
    try:
        success = invoice_client.create_invoice(
            invoice_ref_id=str(order_id),
            customer_email=customer_email,
            total_amount=float(total_amount),
            description=description or f"Payment for Order ID: {order_id}",
            callback_url=callback_url,
            expiry_days=expiry_days
        )
        
        if not success or not invoice_client.invoice_number:
            error_msg = invoice_client.error or 'Could not generate invoice'
            logger.error(f'Invoice creation failed: {error_msg}')
            return {
                'success': False,
                'error': error_msg
            }
        
        # Create local transaction record
        transaction = PayFastTransaction.objects.create(
            transaction_id=local_txn_id,
            order_id=str(order_id),
            invoice_number=invoice_client.invoice_number,
            bill_number=invoice_client.bill_consumer_number or '',
            amount=invoice_client.total_amount,
            currency_code=payfast_settings.get('CURRENCY_CODE', 'PKR'),
            store_id=store_id or payfast_settings.get('STORE_ID', ''),
            status='PENDING',
            expiry_date=invoice_client.expiry_date or ''
        )
        
        logger.info(f'Created invoice {invoice_client.invoice_number} for order {order_id}')
        
        return {
            'success': True,
            'transaction': transaction,
            'invoice_client': invoice_client,
            'error': None
        }
        
    except Exception as e:
        logger.error(f'Error creating invoice: {e}', exc_info=True)
        return {
            'success': False,
            'error': str(e)
        }

