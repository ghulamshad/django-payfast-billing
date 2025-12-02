# PayFast WooCommerce Plugin vs Django Package Comparison

This document explains how the Django PayFast Billing package maps to the original WooCommerce plugin functionality.

## Architecture Comparison

### WooCommerce Plugin Structure
```
apps-payfast-payfast-billing-woocommerce-3-plugin/
├── payfast-api/
│   └── payfast-billing-api-client.php      → API Client
├── admin/
│   ├── class-payfast-billing-gateway.php     → Payment Gateway
│   └── partials/
│       ├── class-payfast-billing-gateway-request.php  → Request Handler
│       └── payfast-billing-admin-settings.php          → Settings
├── includes/
│   └── class-payfast-billing-woocommerce.php → Main Plugin Class
└── storefront/
    └── partials/
        └── payfast-billing-woocommerce-checkout.php → Checkout Template
```

### Django Package Structure
```
django-payfast-billing/
├── payfast_billing/
│   ├── client.py          → PayFastBillingClient (API Client)
│   ├── models.py          → PayFastTransaction (Database Model)
│   ├── views.py           → Payment Processing & Callbacks
│   ├── admin.py           → Django Admin Interface
│   ├── utils.py           → Utility Functions
│   ├── helpers.py         → Helper Functions
│   ├── urls.py            → URL Configuration
│   └── signals.py         → Django Signals
└── examples/
    └── integration_example.py → Integration Examples
```

## Feature Mapping

### 1. API Client

**WooCommerce Plugin:**
- `PayFast_BillingAPIClient` class in `payfast-api/payfast-billing-api-client.php`
- Handles API communication with PayFast
- Methods: `generateInvoice()`, `getInvoice()`

**Django Package:**
- `PayFastBillingClient` class in `payfast_billing/client.py`
- Same functionality with Python implementation
- Methods: `create_invoice()`, `get_invoice()`

### 2. Payment Gateway

**WooCommerce Plugin:**
- `payfast_billing_Gateway` extends `WC_Payment_Gateway`
- Handles payment processing, callbacks, order updates
- Methods: `process_payment()`, `receipt_page()`, `payfast_billing_response_handler()`

**Django Package:**
- `PayFastCallbackView` in `payfast_billing/views.py`
- `create_payment_invoice()` helper function
- Django view-based approach instead of gateway class

### 3. Request Handler

**WooCommerce Plugin:**
- `payfast_billing_Gateway_Request` class
- Handles invoice creation, transaction storage
- Methods: `create_order_invoice()`, `create_local_transaction()`

**Django Package:**
- Integrated into `views.py` and `helpers.py`
- `create_payment_invoice()` function handles both invoice creation and transaction storage

### 4. Database Storage

**WooCommerce Plugin:**
- Custom WordPress table: `wp_payfast_invoice_transactions`
- Created via `create_payfast_txn_table()` function
- Direct SQL queries using `$wpdb`

**Django Package:**
- Django model: `PayFastTransaction` in `payfast_billing/models.py`
- Managed via Django migrations
- Uses Django ORM for database operations

### 5. Settings/Configuration

**WooCommerce Plugin:**
- WooCommerce payment gateway settings
- Stored in `payfast-billing-admin-settings.php`
- Fields: `api_client_id`, `api_client_secret`, `expiry_time`, `store_id`

**Django Package:**
- Django settings dictionary: `PAYFAST_BILLING`
- Same configuration fields
- More flexible and Django-native

### 6. Admin Interface

**WooCommerce Plugin:**
- WooCommerce admin settings page
- Custom template: `payfast-billing-admin-settings-template.php`

**Django Package:**
- Django admin interface
- `PayFastTransactionAdmin` in `payfast_billing/admin.py`
- Automatic admin interface with filtering and search

### 7. Checkout Display

**WooCommerce Plugin:**
- Template: `payfast-billing-woocommerce-checkout.php`
- Displays bill information, payment link, QR code

**Django Package:**
- No built-in template (Django apps don't include templates by default)
- Example template in `examples/integration_example.py`
- You create your own template using transaction and invoice data

### 8. Callback Handling

**WooCommerce Plugin:**
- `payfast_billing_response_handler()` method
- Validates hash, updates order status
- Uses WooCommerce order API

**Django Package:**
- `PayFastCallbackView` class in `views.py`
- Same hash validation logic
- Uses Django signals or custom order update logic

## Key Differences

### 1. Framework Approach
- **WooCommerce:** Plugin-based, extends WooCommerce classes
- **Django:** App-based, uses Django patterns (views, models, admin)

### 2. Database
- **WooCommerce:** Direct SQL via WordPress `$wpdb`
- **Django:** Django ORM with migrations

### 3. Order Management
- **WooCommerce:** Direct WooCommerce order object manipulation
- **Django:** Signals or custom integration (you implement order updates)

### 4. Templates
- **WooCommerce:** PHP templates included
- **Django:** You create Django templates (examples provided)

### 5. Configuration
- **WooCommerce:** WooCommerce settings API
- **Django:** Django settings dictionary

## Migration Guide

If you're migrating from WooCommerce to Django:

1. **API Credentials:** Use the same PayFast API credentials
2. **Database:** Run migrations to create the transaction table
3. **Order Updates:** Implement order status updates using Django signals or views
4. **Templates:** Create Django templates based on the example provided
5. **URLs:** Add PayFast URLs to your Django URL configuration

## Functionality Parity

✅ **Fully Implemented:**
- API client (invoice creation, inquiry)
- Transaction storage
- Callback handling with hash validation
- Admin interface
- Payment status checking
- Invoice expiry handling

✅ **Equivalent Features:**
- Hash validation
- Transaction status management
- Payment channel tracking
- Error handling

⚠️ **Requires Custom Implementation:**
- Order status updates (use Django signals)
- Payment page templates (examples provided)
- Email notifications (use Django email)

## Testing

Both implementations should work identically with the PayFast API. The Django package maintains the same API communication patterns and validation logic as the WooCommerce plugin.

