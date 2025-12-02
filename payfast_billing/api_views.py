"""
REST API views for PayFast Billing
Compatible with Next.js, React, Vue, and other frontend frameworks
"""
import json
import logging
from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.views import View
from .client import PayFastBillingClient
from .models import PayFastTransaction
from .helpers import create_order_payment, get_order_payment_status, get_payfast_client

logger = logging.getLogger(__name__)


@method_decorator(csrf_exempt, name='dispatch')
class CreatePaymentAPIView(View):
    """
    REST API endpoint to create a PayFast payment invoice
    
    POST /api/payfast/create/
    
    Request Body (JSON):
    {
        "order_id": "12345",
        "customer_email": "customer@example.com",
        "total_amount": 1000.00,
        "description": "Payment for Order #12345",
        "expiry_days": 2,
        "store_id": "optional_store_id"
    }
    
    Response (JSON):
    {
        "success": true,
        "transaction": {
            "transaction_id": "uuid",
            "order_id": "12345",
            "invoice_number": "INV123",
            "bill_number": "BILL123",
            "amount": "1000.00",
            "status": "PENDING",
            "expiry_date": "2024-01-15"
        },
        "invoice": {
            "invoice_number": "INV123",
            "bill_consumer_number": "BILL123",
            "total_amount": 1000.00,
            "payment_link": "https://...",
            "due_date": "2024-01-15",
            "expiry_date": "2024-01-15"
        }
    }
    """
    
    @method_decorator(require_http_methods(["POST"]))
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    def post(self, request):
        """Create a payment invoice"""
        try:
            # Parse JSON body
            try:
                data = json.loads(request.body)
            except json.JSONDecodeError:
                return JsonResponse({
                    'success': False,
                    'error': 'Invalid JSON format'
                }, status=400)
            
            # Validate required fields
            required_fields = ['order_id', 'customer_email', 'total_amount']
            for field in required_fields:
                if field not in data:
                    return JsonResponse({
                        'success': False,
                        'error': f'Missing required field: {field}'
                    }, status=400)
            
            # Extract and validate data
            order_id = str(data['order_id'])
            customer_email = data['customer_email']
            total_amount = float(data['total_amount'])
            description = data.get('description', f'Payment for Order ID: {order_id}')
            expiry_days = data.get('expiry_days')
            store_id = data.get('store_id')
            
            # Validate email
            if '@' not in customer_email:
                return JsonResponse({
                    'success': False,
                    'error': 'Invalid email address'
                }, status=400)
            
            # Validate amount
            if total_amount <= 0:
                return JsonResponse({
                    'success': False,
                    'error': 'Amount must be greater than 0'
                }, status=400)
            
            # Create payment invoice
            result = create_order_payment(
                order_id=order_id,
                customer_email=customer_email,
                total_amount=total_amount,
                description=description,
                expiry_days=expiry_days,
                store_id=store_id
            )
            
            if result['success']:
                transaction = result['transaction']
                invoice = result['invoice_client']
                
                return JsonResponse({
                    'success': True,
                    'transaction': {
                        'transaction_id': transaction.transaction_id,
                        'order_id': transaction.order_id,
                        'invoice_number': transaction.invoice_number,
                        'bill_number': transaction.bill_number,
                        'amount': str(transaction.amount),
                        'currency_code': transaction.currency_code,
                        'status': transaction.status,
                        'expiry_date': transaction.expiry_date,
                        'created_at': transaction.createdon.isoformat() if transaction.createdon else None,
                    },
                    'invoice': {
                        'invoice_number': invoice.invoice_number,
                        'bill_consumer_number': invoice.bill_consumer_number,
                        'total_amount': float(invoice.total_amount) if invoice.total_amount else 0,
                        'payment_link': invoice.payment_link,
                        'due_date': invoice.due_date,
                        'expiry_date': invoice.expiry_date,
                        'invoice_key': invoice.invoice_key,
                    }
                }, status=201)
            else:
                return JsonResponse({
                    'success': False,
                    'error': result.get('error', 'Failed to create payment invoice')
                }, status=500)
                
        except ValueError as e:
            return JsonResponse({
                'success': False,
                'error': f'Invalid value: {str(e)}'
            }, status=400)
        except Exception as e:
            logger.error(f'Error creating payment: {e}', exc_info=True)
            return JsonResponse({
                'success': False,
                'error': 'Internal server error'
            }, status=500)


@method_decorator(csrf_exempt, name='dispatch')
class PaymentStatusAPIView(View):
    """
    REST API endpoint to get payment status for an order
    
    GET /api/payfast/status/<order_id>/
    
    Response (JSON):
    {
        "success": true,
        "order_id": "12345",
        "status": "PENDING" | "COMPLETED" | "EXPIRED",
        "transaction": {
            "transaction_id": "uuid",
            "invoice_number": "INV123",
            "bill_number": "BILL123",
            "amount": "1000.00",
            "status": "PENDING",
            "expiry_date": "2024-01-15"
        },
        "invoice": {
            "invoice_number": "INV123",
            "status": "PENDING",
            "total_amount": 1000.00,
            "payment_link": "https://...",
            "last_payment_date": null,
            "payment_channel": null
        }
    }
    """
    
    @method_decorator(require_http_methods(["GET"]))
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    def get(self, request, order_id):
        """Get payment status for an order"""
        try:
            status_info = get_order_payment_status(str(order_id))
            
            if status_info['error'] and not status_info['transaction']:
                return JsonResponse({
                    'success': False,
                    'error': status_info['error']
                }, status=404)
            
            response_data = {
                'success': True,
                'order_id': str(order_id),
                'status': status_info['status'] or 'NOT_FOUND',
            }
            
            if status_info['transaction']:
                transaction = status_info['transaction']
                response_data['transaction'] = {
                    'transaction_id': transaction.transaction_id,
                    'invoice_number': transaction.invoice_number,
                    'bill_number': transaction.bill_number,
                    'amount': str(transaction.amount),
                    'currency_code': transaction.currency_code,
                    'status': transaction.status,
                    'expiry_date': transaction.expiry_date,
                    'payment_date': transaction.payment_date,
                    'payment_channel': transaction.payment_channel,
                    'payment_transaction_id': transaction.payment_transaction_id,
                    'created_at': transaction.createdon.isoformat() if transaction.createdon else None,
                }
            
            if status_info['invoice']:
                invoice = status_info['invoice']
                response_data['invoice'] = {
                    'invoice_number': invoice.invoice_number,
                    'bill_consumer_number': invoice.bill_consumer_number,
                    'status': invoice.status,
                    'total_amount': float(invoice.total_amount) if invoice.total_amount else 0,
                    'payment_link': invoice.payment_link,
                    'due_date': invoice.due_date,
                    'expiry_date': invoice.expiry_date,
                    'last_payment_date': invoice.last_payment_date,
                    'payment_channel': invoice.payment_channel,
                    'payment_transaction_id': invoice.payment_transaction_id,
                }
            
            return JsonResponse(response_data)
            
        except Exception as e:
            logger.error(f'Error getting payment status: {e}', exc_info=True)
            return JsonResponse({
                'success': False,
                'error': 'Internal server error'
            }, status=500)


@method_decorator(csrf_exempt, name='dispatch')
class TransactionDetailAPIView(View):
    """
    REST API endpoint to get transaction details
    
    GET /api/payfast/transaction/<transaction_id>/
    
    Response (JSON):
    {
        "success": true,
        "transaction": {
            "transaction_id": "uuid",
            "order_id": "12345",
            "invoice_number": "INV123",
            "bill_number": "BILL123",
            "amount": "1000.00",
            "status": "PENDING",
            ...
        }
    }
    """
    
    @method_decorator(require_http_methods(["GET"]))
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    def get(self, request, transaction_id):
        """Get transaction details"""
        try:
            transaction = PayFastTransaction.objects.filter(
                transaction_id=transaction_id
            ).first()
            
            if not transaction:
                return JsonResponse({
                    'success': False,
                    'error': 'Transaction not found'
                }, status=404)
            
            return JsonResponse({
                'success': True,
                'transaction': {
                    'transaction_id': transaction.transaction_id,
                    'order_id': transaction.order_id,
                    'invoice_number': transaction.invoice_number,
                    'bill_number': transaction.bill_number,
                    'amount': str(transaction.amount),
                    'currency_code': transaction.currency_code,
                    'status': transaction.status,
                    'store_id': transaction.store_id,
                    'expiry_date': transaction.expiry_date,
                    'transaction_date': transaction.transaction_date,
                    'payment_date': transaction.payment_date,
                    'payment_channel': transaction.payment_channel,
                    'payment_transaction_id': transaction.payment_transaction_id,
                    'payment_bank': transaction.payment_bank,
                    'payment_auth_id': transaction.payment_auth_id,
                    'created_at': transaction.createdon.isoformat() if transaction.createdon else None,
                }
            })
            
        except Exception as e:
            logger.error(f'Error getting transaction: {e}', exc_info=True)
            return JsonResponse({
                'success': False,
                'error': 'Internal server error'
            }, status=500)


@method_decorator(csrf_exempt, name='dispatch')
class RefreshInvoiceStatusAPIView(View):
    """
    REST API endpoint to refresh invoice status from PayFast
    
    POST /api/payfast/refresh/
    
    Request Body (JSON):
    {
        "order_id": "12345"  // or "invoice_number": "INV123"
    }
    
    Response (JSON):
    {
        "success": true,
        "status": "PENDING" | "PAID" | "EXPIRED" | "ACTIVE",
        "invoice": {...}
    }
    """
    
    @method_decorator(require_http_methods(["POST"]))
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)
    
    def post(self, request):
        """Refresh invoice status from PayFast"""
        try:
            data = json.loads(request.body)
            order_id = data.get('order_id')
            invoice_number = data.get('invoice_number')
            
            if not order_id and not invoice_number:
                return JsonResponse({
                    'success': False,
                    'error': 'Either order_id or invoice_number is required'
                }, status=400)
            
            client = get_payfast_client()
            if not client:
                return JsonResponse({
                    'success': False,
                    'error': 'PayFast not configured'
                }, status=500)
            
            # Get invoice number if we have order_id
            if order_id and not invoice_number:
                transaction = PayFastTransaction.get_pending_for_order(str(order_id))
                if not transaction:
                    return JsonResponse({
                        'success': False,
                        'error': 'No transaction found for this order'
                    }, status=404)
                invoice_number = transaction.invoice_number
            
            # Get invoice from PayFast
            if client.get_invoice(invoice_number):
                # Update local transaction if exists
                transaction = PayFastTransaction.objects.filter(
                    invoice_number=invoice_number
                ).first()
                
                if transaction:
                    if client.status == 'PAID' and transaction.status == 'PENDING':
                        transaction.status = 'COMPLETED'
                        transaction.payment_transaction_id = client.payment_transaction_id
                        transaction.payment_channel = client.payment_channel
                        transaction.payment_date = client.last_payment_date
                        transaction.save()
                    elif client.status == 'EXPIRED' and transaction.status == 'PENDING':
                        transaction.status = 'EXPIRED'
                        transaction.save()
                
                return JsonResponse({
                    'success': True,
                    'status': client.status,
                    'invoice': {
                        'invoice_number': client.invoice_number,
                        'bill_consumer_number': client.bill_consumer_number,
                        'status': client.status,
                        'total_amount': float(client.total_amount) if client.total_amount else 0,
                        'payment_link': client.payment_link,
                        'due_date': client.due_date,
                        'expiry_date': client.expiry_date,
                        'last_payment_date': client.last_payment_date,
                        'payment_channel': client.payment_channel,
                        'payment_transaction_id': client.payment_transaction_id,
                    }
                })
            else:
                return JsonResponse({
                    'success': False,
                    'error': client.error or 'Failed to get invoice status'
                }, status=500)
                
        except json.JSONDecodeError:
            return JsonResponse({
                'success': False,
                'error': 'Invalid JSON format'
            }, status=400)
        except Exception as e:
            logger.error(f'Error refreshing invoice: {e}', exc_info=True)
            return JsonResponse({
                'success': False,
                'error': 'Internal server error'
            }, status=500)

