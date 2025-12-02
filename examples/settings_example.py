"""
Example Django settings configuration for PayFast Billing

Add this to your Django settings.py file
"""

# PayFast Billing Configuration
PAYFAST_BILLING = {
    # Required: Your PayFast API credentials
    'API_CLIENT_ID': 'your_client_id_here',
    'API_CLIENT_SECRET': 'your_client_secret_here',
    
    # Optional: API base URL (defaults to production)
    'API_BASE_URL': 'https://invoice.apps.net.pk:7088/api/merchant',
    
    # Optional: Payment expiry time in days (default: 2)
    'EXPIRY_TIME_DAYS': 2,
    
    # Optional: Store/Terminal ID
    'STORE_ID': '',
    
    # Required: Your domain for callback URLs
    'CALLBACK_URL_PREFIX': 'https://yourdomain.com',
    
    # Optional: Currency code (default: PKR)
    'CURRENCY_CODE': 'PKR',
}

# Add to INSTALLED_APPS
INSTALLED_APPS = [
    # ... other apps
    'payfast_billing',
]

# URL Configuration (in your main urls.py)
"""
from django.urls import path, include

urlpatterns = [
    # ... other patterns
    path('payfast/', include('payfast_billing.urls')),
]
"""

