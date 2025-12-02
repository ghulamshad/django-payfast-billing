# Quick Start Guide

This guide will help you get started with Django PayFast Billing in 5 minutes.

## Step 1: Installation

```bash
pip install django-payfast-billing
```

Or install from source:

```bash
git clone https://github.com/ghulamshad/django-payfast-billing.git
cd django-payfast-billing
pip install -e .
```

## Step 2: Add to Django Settings

Add `payfast_billing` to your `INSTALLED_APPS`:

```python
# settings.py
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    # ... other apps
    'payfast_billing',
]
```

## Step 3: Configure PayFast Settings

Add PayFast configuration to your settings:

```python
# settings.py
PAYFAST_BILLING = {
    'API_CLIENT_ID': 'your_client_id_here',
    'API_CLIENT_SECRET': 'your_client_secret_here',
    'CALLBACK_URL_PREFIX': 'https://yourdomain.com',  # Your domain
    'EXPIRY_TIME_DAYS': 2,  # Optional, defaults to 2
}
```

## Step 4: Run Migrations

```bash
python manage.py migrate payfast_billing
```

## Step 5: Add URLs

Add PayFast URLs to your main `urls.py`:

```python
# urls.py
from django.urls import path, include

urlpatterns = [
    # ... other patterns
    path('payfast/', include('payfast_billing.urls')),
]
```

## Step 6: Create a Payment

In your view or order processing logic:

```python
from payfast_billing.helpers import create_order_payment

def process_order(request):
    # Your order creation logic here
    order_id = '12345'
    customer_email = 'customer@example.com'
    total_amount = 1000.00
    
    # Create PayFast invoice
    result = create_order_payment(
        order_id=order_id,
        customer_email=customer_email,
        total_amount=total_amount,
        description=f"Order #{order_id}"
    )
    
    if result['success']:
        # Redirect to payment page
        invoice = result['invoice_client']
        return render(request, 'payment.html', {
            'payment_link': invoice.payment_link,
            'bill_number': invoice.bill_consumer_number,
            'amount': invoice.total_amount,
        })
    else:
        # Handle error
        return render(request, 'error.html', {
            'error': result['error']
        })
```

## Step 7: Handle Callbacks

The callback is automatically handled by the package. Make sure your callback URL is accessible:

```
https://yourdomain.com/payfast/callback/
```

PayFast will send payment notifications to this URL.

## Step 8: Check Payment Status

```python
from payfast_billing.helpers import get_order_payment_status

status_info = get_order_payment_status('12345')

if status_info['status'] == 'PAID':
    # Update your order status
    order.status = 'paid'
    order.save()
```

## Step 9: View Transactions in Admin

Access the Django admin to view all transactions:

```
http://yourdomain.com/admin/payfast_billing/payfasttransaction/
```

## That's It!

You're now ready to accept payments via PayFast Billing. Customers can pay using any Pakistani bank's mobile app through 1Bill.

## Next Steps

- Customize the payment page template
- Set up order status updates using Django signals
- Configure email notifications
- Add payment status checks to your order views

For more details, see the full [README.md](README.md).

