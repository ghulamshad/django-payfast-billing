# Django PayFast Billing

A Django payment gateway integration package for PayFast Billing API. This package allows customers to pay via Pakistani banks and 1Bill using mobile banking apps, similar to the PayFast WooCommerce plugin.

## Features

- ✅ PayFast Billing API integration
- ✅ Invoice creation and management
- ✅ Payment callback handling with hash validation
- ✅ Transaction tracking and status management
- ✅ Django models for transaction storage
- ✅ Admin interface for transaction management
- ✅ **REST API endpoints for frontend frameworks (Next.js, React, Vue, etc.)**
- ✅ **JSON API responses for easy frontend integration**
- ✅ Configurable payment expiry time
- ✅ Support for multiple stores/terminals

## Installation

Install the package using pip:

```bash
pip install django-payfast-billing
```

## Quick Start

### 1. Add to INSTALLED_APPS

Add `payfast_billing` to your Django `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # ... other apps
    'payfast_billing',
]
```

### 2. Run Migrations

```bash
python manage.py migrate payfast_billing
```

### 3. Configure Settings

Add PayFast settings to your Django settings file:

```python
PAYFAST_BILLING = {
    'API_CLIENT_ID': 'your_client_id',
    'API_CLIENT_SECRET': 'your_client_secret',
    'API_BASE_URL': 'https://invoice.apps.net.pk:7088/api/merchant',
    'EXPIRY_TIME_DAYS': 2,  # Default expiry time in days
    'STORE_ID': '',  # Optional store/terminal ID
    'CALLBACK_URL_PREFIX': 'https://yourdomain.com',  # Your domain for callbacks
}
```

### 4. Include URLs

Add PayFast URLs to your main `urls.py`:

```python
from django.urls import path, include

urlpatterns = [
    # ... other patterns
    path('payfast/', include('payfast_billing.urls')),
]
```

## Usage

### Creating an Invoice (Easy Way)

The easiest way to create a payment invoice:

```python
from payfast_billing.helpers import create_order_payment

# Create payment invoice for an order
result = create_order_payment(
    order_id='12345',
    customer_email='customer@example.com',
    total_amount=1000.00,
    description='Payment for Order #12345'
)

if result['success']:
    transaction = result['transaction']
    invoice = result['invoice_client']
    payment_link = invoice.payment_link
    bill_number = invoice.bill_consumer_number
    # Redirect user to payment page
else:
    error = result['error']
    # Handle error
```

### Creating an Invoice (Advanced)

For more control, use the client directly:

```python
from payfast_billing.client import PayFastBillingClient
from payfast_billing.models import PayFastTransaction
from payfast_billing.utils import generate_local_transaction_id, get_callback_url
from django.conf import settings

# Initialize client
client = PayFastBillingClient(
    api_client_id=settings.PAYFAST_BILLING['API_CLIENT_ID'],
    api_client_secret=settings.PAYFAST_BILLING['API_CLIENT_SECRET']
)

# Generate local transaction ID
local_txn_id = generate_local_transaction_id()

# Create invoice for an order
success = client.create_invoice(
    invoice_ref_id=str(order.id),
    customer_email=order.customer_email,
    total_amount=order.total_amount,
    description=f"Payment for Order ID: {order.id}",
    callback_url=get_callback_url(
        settings.PAYFAST_BILLING['CALLBACK_URL_PREFIX'],
        local_txn_id
    ),
    expiry_days=2
)

if success and client.invoice_number:
    # Store transaction locally
    transaction = PayFastTransaction.objects.create(
        transaction_id=local_txn_id,
        order_id=str(order.id),
        invoice_number=client.invoice_number,
        bill_number=client.bill_consumer_number or '',
        amount=client.total_amount,
        status='PENDING',
        expiry_date=client.expiry_date or ''
    )
```

### Handling Payment Callbacks

The package includes a callback view that handles PayFast payment notifications. Make sure your callback URL is accessible:

```
https://yourdomain.com/payfast/callback/?_local_ref={local_ref}&invoice_number={invoice_number}&invoice_ref_id={order_id}&validation_hash={hash}
```

### Checking Invoice Status (Easy Way)

```python
from payfast_billing.helpers import get_order_payment_status

# Get payment status for an order
status_info = get_order_payment_status('12345')

if status_info['status'] == 'PAID':
    # Payment received
    order.status = 'processing'
    order.save()
elif status_info['error']:
    # Handle error
    print(f"Error: {status_info['error']}")
```

### Checking Invoice Status (Advanced)

```python
from payfast_billing.client import PayFastBillingClient
from payfast_billing.models import PayFastTransaction
from django.conf import settings

# Get transaction
transaction = PayFastTransaction.get_pending_for_order(order_id)

if transaction:
    # Get invoice status from PayFast
    client = PayFastBillingClient(
        api_client_id=settings.PAYFAST_BILLING['API_CLIENT_ID'],
        api_client_secret=settings.PAYFAST_BILLING['API_CLIENT_SECRET']
    )
    
    if client.get_invoice(transaction.invoice_number):
        if client.status == 'PAID':
            # Payment received
            transaction.status = 'COMPLETED'
            transaction.payment_transaction_id = client.payment_transaction_id
            transaction.payment_channel = client.payment_channel
            transaction.payment_date = client.last_payment_date
            transaction.save()
            
            order.status = 'processing'
            order.save()
```

## Models

### PayFastTransaction

Stores local transaction records:

- `transaction_id`: Local transaction UUID
- `order_id`: Your order ID
- `invoice_number`: PayFast invoice number
- `bill_number`: Bill consumer number
- `status`: PENDING, COMPLETED, or EXPIRED
- `amount`: Transaction amount
- `expiry_date`: Invoice expiry date
- `payment_date`: Payment received date
- `payment_channel`: Payment channel used
- `payment_transaction_id`: PayFast transaction ID

## Admin Interface

The package includes Django admin integration. Access transaction records through:

```
/admin/payfast_billing/payfasttransaction/
```

## API Reference

### PayFastBillingClient

#### Methods

- `create_invoice(**kwargs)`: Create a new invoice
- `get_invoice(invoice_number)`: Get invoice details by invoice number

#### Invoice Parameters

- `invoice_ref_id`: Your order/reference ID
- `customer_email`: Customer email address
- `total_amount`: Total amount to charge
- `description`: Invoice description
- `callback_url`: Callback URL for payment notifications
- `expiry_days`: Number of days until invoice expires
- `due_days`: Number of days until payment is due (defaults to expiry_days)
- `invoice_location`: Location/store name
- `billing_month`: Billing month (YYYY-MM format)

## Security

The package includes hash validation for callbacks to ensure requests are from PayFast:

```python
from payfast_billing.utils import validate_callback_hash

is_valid = validate_callback_hash(
    received_hash=request.GET.get('validation_hash'),
    order_id=order_id,
    invoice_number=invoice_number,
    api_client_id=settings.PAYFAST_BILLING['API_CLIENT_ID']
)
```

## Management Commands

The package includes a management command to check invoice statuses:

```bash
# Check all pending transactions
python manage.py check_payfast_invoices --all-pending

# Check specific order
python manage.py check_payfast_invoices --order-id 12345
```

## Helper Functions

The package provides helper functions for easier integration:

```python
from payfast_billing.helpers import (
    create_order_payment,
    get_order_payment_status,
    get_payfast_client,
    get_payfast_settings
)

# Create payment
result = create_order_payment(
    order_id='12345',
    customer_email='customer@example.com',
    total_amount=1000.00
)

# Check status
status = get_order_payment_status('12345')

# Get client
client = get_payfast_client()

# Get settings
settings = get_payfast_settings()
```

## REST API for Frontend Frameworks

The package includes REST API endpoints for integration with Next.js, React, Vue, Angular, and other frontend frameworks.

### Available Endpoints

- `POST /payfast/api/create/` - Create payment invoice
- `GET /payfast/api/status/<order_id>/` - Get payment status
- `GET /payfast/api/transaction/<transaction_id>/` - Get transaction details
- `POST /payfast/api/refresh/` - Refresh invoice status from PayFast

### Quick Example (Next.js)

```typescript
// Create payment
const response = await fetch('https://yourdomain.com/payfast/api/create/', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    order_id: '12345',
    customer_email: 'customer@example.com',
    total_amount: 1000.00,
  }),
});

const result = await response.json();
if (result.success) {
  // Redirect to payment link
  window.location.href = result.invoice.payment_link;
}
```

For complete API documentation and frontend integration examples, see [API_DOCUMENTATION.md](API_DOCUMENTATION.md).

## Example Integration

See the `examples/` directory for a complete Django integration example.

### Basic Integration Example

```python
# views.py
from django.shortcuts import render, redirect
from django.contrib import messages
from payfast_billing.helpers import create_order_payment

def checkout(request):
    # After order creation
    order = create_order(request)
    
    # Create PayFast invoice
    result = create_order_payment(
        order_id=str(order.id),
        customer_email=order.customer_email,
        total_amount=float(order.total),
        description=f"Order #{order.id}"
    )
    
    if result['success']:
        return render(request, 'payment/checkout.html', {
            'transaction': result['transaction'],
            'invoice': result['invoice_client'],
            'payment_link': result['invoice_client'].payment_link,
        })
    else:
        messages.error(request, f"Payment error: {result['error']}")
        return redirect('checkout')
```

## License

MIT License

## Support

**Package Development:**
- Developed by [ZEESHAD Private Limited](https://zeeshad.com)
- GitHub: [https://github.com/ghulamshad](https://github.com/ghulamshad)
- For package issues, please open an issue on GitHub

**PayFast API Support:**
- For PayFast API questions, contact support@gopayfast.com
- Visit [https://www.gopayfast.com](https://www.gopayfast.com)

## Changelog

### 1.0.0
- Initial release
- PayFast Billing API integration
- Django models and admin interface
- Callback handling with hash validation
- Transaction management

