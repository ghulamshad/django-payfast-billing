"""
Example Django integration for PayFast Billing

This example shows how to integrate PayFast Billing into your Django application.
"""

# In your Django views or order processing logic:

from payfast_billing.views import create_payment_invoice
from payfast_billing.models import PayFastTransaction
from django.shortcuts import render, redirect
from django.contrib import messages


def checkout_view(request):
    """
    Example checkout view that creates a PayFast invoice
    """
    # Assuming you have an Order model
    # order = Order.objects.get(id=order_id)
    
    # Create PayFast invoice
    result = create_payment_invoice(
        order_id='12345',  # Your order ID
        customer_email='customer@example.com',
        total_amount=1000.00,
        description='Payment for Order #12345',
        expiry_days=2
    )
    
    if result['success']:
        transaction = result['transaction']
        invoice_client = result['invoice_client']
        
        # Redirect to payment page with invoice details
        return render(request, 'payment/payfast_checkout.html', {
            'transaction': transaction,
            'invoice': invoice_client,
            'payment_link': invoice_client.payment_link,
            'bill_number': invoice_client.bill_consumer_number,
        })
    else:
        messages.error(request, f"Payment error: {result['error']}")
        return redirect('checkout')


def payment_status_view(request, order_id):
    """
    Example view to check payment status
    """
    transaction = PayFastTransaction.get_pending_for_order(order_id)
    
    if not transaction:
        messages.info(request, "No pending payment found for this order")
        return redirect('order_detail', order_id=order_id)
    
    # Get latest invoice status from PayFast
    from payfast_billing.client import PayFastBillingClient
    from django.conf import settings
    
    payfast_settings = getattr(settings, 'PAYFAST_BILLING', {})
    client = PayFastBillingClient(
        api_client_id=payfast_settings.get('API_CLIENT_ID'),
        api_client_secret=payfast_settings.get('API_CLIENT_SECRET'),
        api_base_url=payfast_settings.get('API_BASE_URL',
                                         'https://invoice.apps.net.pk:7088/api/merchant')
    )
    
    if client.get_invoice(transaction.invoice_number):
        return render(request, 'payment/payment_status.html', {
            'transaction': transaction,
            'invoice': client,
        })
    else:
        messages.error(request, f"Error checking payment: {client.error}")
        return redirect('order_detail', order_id=order_id)


# Example template: payment/payfast_checkout.html
"""
{% extends "base.html" %}

{% block content %}
<div class="payment-page">
    <h4>Your PayFast bill is ready for payment.</h4>
    
    <h5>Billing Details</h5>
    
    <table class="table border">
        <thead>
            <tr>
                <th colspan="2" align="right">
                    <img src="{% static 'img/payfast_logo.png' %}" width="20%">
                </th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <th width="35%" align="left">Bill Number:</th>
                <td>{{ bill_number }}</td>
            </tr>
            <tr>
                <th width="35%" align="left">Order ID</th>
                <td>{{ transaction.order_id }}</td>
            </tr>
            <tr>
                <th width="35%" align="left">Total Amount</th>
                <td>{{ transaction.currency_code }} {{ transaction.amount|floatformat:2 }}</td>
            </tr>
            <tr>
                <th width="35%" align="left">Bill Expiry</th>
                <td>{{ transaction.expiry_date }}</td>
            </tr>
            <tr>
                <th width="35%" align="left">Download Invoice</th>
                <td>
                    <a href="{{ payment_link }}" target="_blank">Click here</a> to download invoice
                </td>
            </tr>
        </tbody>
    </table>
    
    <p>
        <hr>
        <strong>Instructions:</strong><br>
        You can pay this bill using any Pakistani bank's mobile app via 1Bill.
        Scan the QR code or use the bill number to make payment.
    </p>
</div>
{% endblock %}
"""

