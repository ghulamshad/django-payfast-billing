# Installation Guide

## Prerequisites

- Python 3.8 or higher
- Django 3.2 or higher
- PayFast API credentials (Client ID and Client Secret)

## Installation Methods

### Method 1: Install from PyPI (Recommended)

Once published to PyPI:

```bash
pip install django-payfast-billing
```

### Method 2: Install from Source

```bash
# Clone or download the package
cd django-payfast-billing

# Install in development mode
pip install -e .

# Or install normally
pip install .
```

### Method 3: Install from Git

```bash
pip install git+https://github.com/ghulamshad/django-payfast-billing.git
```

## Post-Installation Steps

### 1. Add to INSTALLED_APPS

Add `payfast_billing` to your Django `INSTALLED_APPS` in `settings.py`:

```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # ... your other apps
    'payfast_billing',  # Add this
]
```

### 2. Configure Settings

Add PayFast configuration to your `settings.py`:

```python
# PayFast Billing Configuration
PAYFAST_BILLING = {
    # Required: Get these from PayFast
    'API_CLIENT_ID': 'your_client_id_here',
    'API_CLIENT_SECRET': 'your_client_secret_here',
    
    # Required: Your domain for callback URLs
    'CALLBACK_URL_PREFIX': 'https://yourdomain.com',
    
    # Optional: API base URL (defaults to production)
    'API_BASE_URL': 'https://invoice.apps.net.pk:7088/api/merchant',
    
    # Optional: Payment expiry time in days (default: 2)
    'EXPIRY_TIME_DAYS': 2,
    
    # Optional: Store/Terminal ID
    'STORE_ID': '',
    
    # Optional: Currency code (default: PKR)
    'CURRENCY_CODE': 'PKR',
}
```

### 3. Run Migrations

Create the database tables:

```bash
python manage.py migrate payfast_billing
```

This will create the `payfast_invoice_transactions` table.

### 4. Add URLs

Include PayFast URLs in your main `urls.py`:

```python
from django.urls import path, include

urlpatterns = [
    # ... your other URL patterns
    path('payfast/', include('payfast_billing.urls')),
]
```

This will make the callback URL available at:
```
https://yourdomain.com/payfast/callback/
```

### 5. Collect Static Files (if needed)

If the package includes static files:

```bash
python manage.py collectstatic
```

### 6. Verify Installation

Check that the package is installed correctly:

```bash
python manage.py check
```

You should see no errors related to `payfast_billing`.

### 7. Access Admin Interface

Start your Django development server:

```bash
python manage.py runserver
```

Access the admin interface:
```
http://localhost:8000/admin/payfast_billing/payfasttransaction/
```

## Verifying Installation

### Test 1: Import Check

```python
python manage.py shell
```

```python
>>> from payfast_billing import client, models, views
>>> from payfast_billing.helpers import get_payfast_client
>>> client = get_payfast_client()
>>> print("Installation successful!")
```

### Test 2: Model Check

```python
python manage.py shell
```

```python
>>> from payfast_billing.models import PayFastTransaction
>>> PayFastTransaction.objects.count()
0  # Should return 0 for new installation
```

### Test 3: Settings Check

```python
python manage.py shell
```

```python
>>> from django.conf import settings
>>> settings.PAYFAST_BILLING
{'API_CLIENT_ID': '...', ...}  # Should show your configuration
```

## Troubleshooting

### Issue: ModuleNotFoundError

**Solution:** Make sure `payfast_billing` is in `INSTALLED_APPS` and you've run `pip install`.

### Issue: No such table: payfast_invoice_transactions

**Solution:** Run migrations:
```bash
python manage.py migrate payfast_billing
```

### Issue: PayFast API credentials not configured

**Solution:** Add `PAYFAST_BILLING` settings to your `settings.py` with valid credentials.

### Issue: Callback URL not accessible

**Solution:** 
1. Make sure you've added PayFast URLs to your `urls.py`
2. Check that `CALLBACK_URL_PREFIX` in settings matches your domain
3. Ensure your server is accessible from the internet (for production)

### Issue: Import errors

**Solution:** Make sure all dependencies are installed:
```bash
pip install -r requirements.txt
```

## Next Steps

After installation:

1. Read the [Quick Start Guide](QUICKSTART.md)
2. Check the [Examples](examples/) directory
3. Review the [Full Documentation](README.md)
4. See the [Comparison Guide](COMPARISON.md) if migrating from WooCommerce

## Uninstallation

To remove the package:

```bash
pip uninstall django-payfast-billing
```

Then remove from `INSTALLED_APPS` and optionally drop the database table:

```bash
python manage.py migrate payfast_billing zero
```

