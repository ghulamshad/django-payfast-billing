# Package Structure

This document describes the structure of the `django-payfast-billing` package.

## Directory Structure

```
django-payfast-billing/
├── payfast_billing/              # Main package directory
│   ├── __init__.py              # Package initialization
│   ├── apps.py                  # Django app configuration
│   ├── admin.py                 # Django admin interface
│   ├── client.py                # PayFast API client
│   ├── models.py                # Database models
│   ├── views.py                 # Payment views and callbacks
│   ├── urls.py                  # URL configuration
│   ├── utils.py                 # Utility functions
│   ├── helpers.py               # Helper functions for easy integration
│   ├── signals.py               # Django signals (for order updates)
│   ├── migrations/              # Database migrations
│   │   ├── __init__.py
│   │   └── 0001_initial.py      # Initial migration
│   └── management/              # Django management commands
│       └── commands/
│           ├── __init__.py
│           └── check_payfast_invoices.py  # Command to check invoice statuses
├── examples/                    # Example code and configurations
│   ├── integration_example.py   # Example Django integration
│   └── settings_example.py      # Example settings configuration
├── setup.py                     # Package setup file for pip
├── requirements.txt             # Python dependencies
├── pyproject.toml              # Modern Python project configuration
├── MANIFEST.in                  # Files to include in package
├── README.md                    # Main documentation
├── QUICKSTART.md                # Quick start guide
├── INSTALLATION.md              # Detailed installation guide
├── COMPARISON.md                # Comparison with WooCommerce plugin
├── PACKAGE_STRUCTURE.md         # This file
├── LICENSE                      # MIT License
└── .gitignore                   # Git ignore file

```

## File Descriptions

### Core Package Files

#### `payfast_billing/__init__.py`
- Package initialization
- Version information
- App config reference

#### `payfast_billing/apps.py`
- Django app configuration
- App metadata and ready() method

#### `payfast_billing/client.py`
- **PayFastBillingClient** class
- Main API client for PayFast Billing API
- Methods: `create_invoice()`, `get_invoice()`
- Handles HTTP requests, authentication, response parsing

#### `payfast_billing/models.py`
- **PayFastTransaction** model
- Database model for storing transaction records
- Equivalent to WordPress `payfast_invoice_transactions` table
- Includes status management methods

#### `payfast_billing/views.py`
- **PayFastCallbackView** class
- Handles PayFast payment callbacks
- `create_payment_invoice()` helper function
- Payment processing logic

#### `payfast_billing/api_views.py` ⭐ NEW
- **REST API views for frontend frameworks**
- `CreatePaymentAPIView` - Create payment endpoint
- `PaymentStatusAPIView` - Get status endpoint
- `TransactionDetailAPIView` - Transaction details endpoint
- `RefreshInvoiceStatusAPIView` - Refresh status endpoint
- JSON responses for easy frontend integration

#### `payfast_billing/admin.py`
- **PayFastTransactionAdmin** class
- Django admin interface for transactions
- List display, filtering, search functionality

#### `payfast_billing/urls.py`
- URL patterns for PayFast endpoints
- Callback URL routing

#### `payfast_billing/utils.py`
- Utility functions:
  - `generate_local_transaction_id()` - Generate UUID
  - `validate_callback_hash()` - Validate PayFast callback hash
  - `format_amount()` - Format currency amounts
  - `get_callback_url()` - Generate callback URLs

#### `payfast_billing/helpers.py`
- High-level helper functions for easy integration:
  - `create_order_payment()` - Create payment invoice
  - `get_order_payment_status()` - Check payment status
  - `get_payfast_client()` - Get initialized client
  - `get_payfast_settings()` - Get configuration

#### `payfast_billing/signals.py`
- Django signals for transaction status changes
- Placeholder for custom order update logic

### Migration Files

#### `payfast_billing/migrations/0001_initial.py`
- Initial database migration
- Creates `payfast_invoice_transactions` table
- Includes all necessary fields and indexes

### Management Commands

#### `payfast_billing/management/commands/check_payfast_invoices.py`
- Django management command
- Check status of pending invoices
- Usage: `python manage.py check_payfast_invoices --all-pending`

### Documentation Files

#### `README.md`
- Main package documentation
- Features, installation, usage examples
- API reference

#### `QUICKSTART.md`
- Quick start guide
- 5-minute setup instructions
- Basic usage examples

#### `INSTALLATION.md`
- Detailed installation guide
- Step-by-step setup
- Troubleshooting

#### `COMPARISON.md`
- Comparison with WooCommerce plugin
- Feature mapping
- Migration guide

### Configuration Files

#### `setup.py`
- Package setup for pip installation
- Metadata, dependencies, classifiers

#### `requirements.txt`
- Python package dependencies:
  - Django>=3.2,<5.0
  - requests>=2.28.0
  - python-dateutil>=2.8.0

#### `pyproject.toml`
- Modern Python project configuration
- Build system configuration

#### `MANIFEST.in`
- Files to include in package distribution

#### `LICENSE`
- MIT License

### Example Files

#### `examples/integration_example.py`
- Complete Django integration example
- View examples, template examples
- Usage patterns

#### `examples/settings_example.py`
- Example Django settings configuration
- All configuration options explained

## Key Classes and Functions

### PayFastBillingClient
- Location: `payfast_billing/client.py`
- Purpose: PayFast API communication
- Key methods:
  - `create_invoice()` - Create new invoice
  - `get_invoice()` - Get invoice details

### PayFastTransaction
- Location: `payfast_billing/models.py`
- Purpose: Database model for transactions
- Key methods:
  - `get_pending_for_order()` - Get pending transaction
  - `get_by_transaction_id()` - Get by transaction ID
  - `is_pending()`, `is_completed()`, `is_expired()` - Status checks

### PayFastCallbackView
- Location: `payfast_billing/views.py`
- Purpose: Handle payment callbacks
- Handles: Hash validation, status updates, order processing

### Helper Functions
- Location: `payfast_billing/helpers.py`
- Purpose: Easy integration functions
- Key functions:
  - `create_order_payment()` - One-line invoice creation
  - `get_order_payment_status()` - Check payment status

## Usage Flow

1. **Installation**: Install via pip
2. **Configuration**: Add to INSTALLED_APPS and configure settings
3. **Migration**: Run database migrations
4. **Integration**: Use helper functions in your views
5. **Callbacks**: Automatic handling via callback view
6. **Monitoring**: Use admin interface or management commands

## Dependencies

- **Django**: Web framework
- **requests**: HTTP library for API calls
- **python-dateutil**: Date utilities (if needed)

## Database Tables

- **payfast_invoice_transactions**: Stores all transaction records
  - Created via Django migrations
  - Managed through Django ORM

## API Endpoints

### Webhook Endpoint
- **POST /payfast/callback/**: Payment callback from PayFast
  - Handles payment notifications
  - Updates transaction status
  - Validates requests

### REST API Endpoints (for Frontend Frameworks)
- **POST /payfast/api/create/**: Create payment invoice
  - Accepts JSON request body
  - Returns transaction and invoice details
  - Used in checkout flows

- **GET /payfast/api/status/<order_id>/**: Get payment status
  - Returns current payment status
  - Includes transaction and invoice details
  - Used in status pages

- **GET /payfast/api/transaction/<transaction_id>/**: Get transaction details
  - Returns full transaction information
  - Used for transaction detail pages

- **POST /payfast/api/refresh/**: Refresh invoice status
  - Manually refresh status from PayFast
  - Updates local transaction if needed
  - Used for polling/refresh functionality

## Extension Points

- **Signals**: Customize order updates via Django signals
- **Templates**: Create custom payment page templates
- **Admin**: Extend admin interface as needed
- **Views**: Add custom views for payment status, etc.

