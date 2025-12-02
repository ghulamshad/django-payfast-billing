# REST API Documentation

This document describes the REST API endpoints for integrating PayFast Billing with frontend frameworks like Next.js, React, Vue, Angular, etc.

## Base URL

All API endpoints are prefixed with `/payfast/`:

```
https://yourdomain.com/payfast/api/
```

## Authentication

Currently, the API endpoints are open (no authentication required). For production use, you should implement authentication middleware in your Django project.

**Recommended:** Use Django REST Framework with token authentication or JWT authentication.

## Endpoints

### 1. Create Payment Invoice

Create a new PayFast payment invoice for an order.

**Endpoint:** `POST /payfast/api/create/`

**Request Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
  "order_id": "12345",
  "customer_email": "customer@example.com",
  "total_amount": 1000.00,
  "description": "Payment for Order #12345",
  "expiry_days": 2,
  "store_id": "optional_store_id"
}
```

**Required Fields:**
- `order_id` (string): Your order/reference ID
- `customer_email` (string): Customer email address
- `total_amount` (number): Total amount to charge

**Optional Fields:**
- `description` (string): Invoice description (defaults to "Payment for Order ID: {order_id}")
- `expiry_days` (integer): Days until invoice expires (defaults to settings value)
- `store_id` (string): Store/Terminal ID (optional)

**Success Response (201 Created):**
```json
{
  "success": true,
  "transaction": {
    "transaction_id": "550e8400-e29b-41d4-a716-446655440000",
    "order_id": "12345",
    "invoice_number": "INV123456",
    "bill_number": "BILL123456",
    "amount": "1000.00",
    "currency_code": "PKR",
    "status": "PENDING",
    "expiry_date": "2024-01-15",
    "created_at": "2024-01-13T10:30:00Z"
  },
  "invoice": {
    "invoice_number": "INV123456",
    "bill_consumer_number": "BILL123456",
    "total_amount": 1000.0,
    "payment_link": "https://invoice.apps.net.pk/...",
    "due_date": "2024-01-15",
    "expiry_date": "2024-01-15",
    "invoice_key": "key123"
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "success": false,
  "error": "Missing required field: customer_email"
}
```

**Error Response (500 Internal Server Error):**
```json
{
  "success": false,
  "error": "Failed to create payment invoice"
}
```

### 2. Get Payment Status

Get the payment status for an order.

**Endpoint:** `GET /payfast/api/status/<order_id>/`

**URL Parameters:**
- `order_id` (string): Your order ID

**Success Response (200 OK):**
```json
{
  "success": true,
  "order_id": "12345",
  "status": "PENDING",
  "transaction": {
    "transaction_id": "550e8400-e29b-41d4-a716-446655440000",
    "invoice_number": "INV123456",
    "bill_number": "BILL123456",
    "amount": "1000.00",
    "currency_code": "PKR",
    "status": "PENDING",
    "expiry_date": "2024-01-15",
    "payment_date": null,
    "payment_channel": null,
    "payment_transaction_id": null,
    "created_at": "2024-01-13T10:30:00Z"
  },
  "invoice": {
    "invoice_number": "INV123456",
    "bill_consumer_number": "BILL123456",
    "status": "PENDING",
    "total_amount": 1000.0,
    "payment_link": "https://invoice.apps.net.pk/...",
    "due_date": "2024-01-15",
    "expiry_date": "2024-01-15",
    "last_payment_date": null,
    "payment_channel": null,
    "payment_transaction_id": null
  }
}
```

**Status Values:**
- `PENDING`: Payment is pending
- `COMPLETED`: Payment has been completed
- `EXPIRED`: Invoice has expired
- `NOT_FOUND`: No transaction found for this order

**Error Response (404 Not Found):**
```json
{
  "success": false,
  "error": "No transaction found for this order"
}
```

### 3. Get Transaction Details

Get detailed information about a specific transaction.

**Endpoint:** `GET /payfast/api/transaction/<transaction_id>/`

**URL Parameters:**
- `transaction_id` (string): Transaction UUID

**Success Response (200 OK):**
```json
{
  "success": true,
  "transaction": {
    "transaction_id": "550e8400-e29b-41d4-a716-446655440000",
    "order_id": "12345",
    "invoice_number": "INV123456",
    "bill_number": "BILL123456",
    "amount": "1000.00",
    "currency_code": "PKR",
    "status": "COMPLETED",
    "store_id": "STORE001",
    "expiry_date": "2024-01-15",
    "transaction_date": "2024-01-13",
    "payment_date": "2024-01-14T15:30:00",
    "payment_channel": "MOBILE_APP",
    "payment_transaction_id": "TXN789",
    "payment_bank": "HBL",
    "payment_auth_id": "AUTH123",
    "created_at": "2024-01-13T10:30:00Z"
  }
}
```

**Error Response (404 Not Found):**
```json
{
  "success": false,
  "error": "Transaction not found"
}
```

### 4. Refresh Invoice Status

Manually refresh the invoice status from PayFast API.

**Endpoint:** `POST /payfast/api/refresh/`

**Request Body:**
```json
{
  "order_id": "12345"
}
```

OR

```json
{
  "invoice_number": "INV123456"
}
```

**Success Response (200 OK):**
```json
{
  "success": true,
  "status": "PAID",
  "invoice": {
    "invoice_number": "INV123456",
    "bill_consumer_number": "BILL123456",
    "status": "PAID",
    "total_amount": 1000.0,
    "payment_link": "https://invoice.apps.net.pk/...",
    "due_date": "2024-01-15",
    "expiry_date": "2024-01-15",
    "last_payment_date": "2024-01-14T15:30:00",
    "payment_channel": "MOBILE_APP",
    "payment_transaction_id": "TXN789"
  }
}
```

**Error Response (400 Bad Request):**
```json
{
  "success": false,
  "error": "Either order_id or invoice_number is required"
}
```

## Frontend Integration Examples

### Next.js Example

```typescript
// lib/payfast.ts
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface CreatePaymentRequest {
  order_id: string;
  customer_email: string;
  total_amount: number;
  description?: string;
  expiry_days?: number;
  store_id?: string;
}

export interface PaymentResponse {
  success: boolean;
  transaction?: {
    transaction_id: string;
    invoice_number: string;
    bill_number: string;
    amount: string;
    status: string;
    payment_link: string;
  };
  invoice?: {
    invoice_number: string;
    payment_link: string;
    total_amount: number;
  };
  error?: string;
}

export async function createPayment(data: CreatePaymentRequest): Promise<PaymentResponse> {
  const response = await fetch(`${API_BASE_URL}/payfast/api/create/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(data),
  });
  
  return response.json();
}

export async function getPaymentStatus(orderId: string): Promise<PaymentResponse> {
  const response = await fetch(`${API_BASE_URL}/payfast/api/status/${orderId}/`);
  return response.json();
}

export async function refreshPaymentStatus(orderId: string): Promise<PaymentResponse> {
  const response = await fetch(`${API_BASE_URL}/payfast/api/refresh/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ order_id: orderId }),
  });
  
  return response.json();
}
```

```typescript
// pages/checkout.tsx or app/checkout/page.tsx
import { useState } from 'react';
import { createPayment, getPaymentStatus } from '../lib/payfast';

export default function CheckoutPage() {
  const [loading, setLoading] = useState(false);
  const [payment, setPayment] = useState(null);

  const handleCreatePayment = async () => {
    setLoading(true);
    try {
      const result = await createPayment({
        order_id: '12345',
        customer_email: 'customer@example.com',
        total_amount: 1000.00,
        description: 'Order #12345',
      });

      if (result.success) {
        setPayment(result);
        // Redirect to payment link
        window.location.href = result.invoice.payment_link;
      } else {
        alert(`Error: ${result.error}`);
      }
    } catch (error) {
      alert('Failed to create payment');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <button onClick={handleCreatePayment} disabled={loading}>
        {loading ? 'Processing...' : 'Pay with PayFast'}
      </button>
    </div>
  );
}
```

### React Example

```javascript
// services/payfastService.js
const API_BASE_URL = 'https://yourdomain.com';

export const payfastService = {
  createPayment: async (orderData) => {
    const response = await fetch(`${API_BASE_URL}/payfast/api/create/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(orderData),
    });
    return response.json();
  },

  getStatus: async (orderId) => {
    const response = await fetch(`${API_BASE_URL}/payfast/api/status/${orderId}/`);
    return response.json();
  },

  refreshStatus: async (orderId) => {
    const response = await fetch(`${API_BASE_URL}/payfast/api/refresh/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ order_id: orderId }),
    });
    return response.json();
  },
};
```

### Vue.js Example

```javascript
// services/payfast.js
import axios from 'axios';

const API_BASE_URL = 'https://yourdomain.com';

export default {
  async createPayment(orderData) {
    const response = await axios.post(
      `${API_BASE_URL}/payfast/api/create/`,
      orderData
    );
    return response.data;
  },

  async getStatus(orderId) {
    const response = await axios.get(
      `${API_BASE_URL}/payfast/api/status/${orderId}/`
    );
    return response.data;
  },

  async refreshStatus(orderId) {
    const response = await axios.post(
      `${API_BASE_URL}/payfast/api/refresh/`,
      { order_id: orderId }
    );
    return response.data;
  },
};
```

## CORS Configuration

If your frontend is on a different domain, you need to configure CORS in Django.

### Option 1: Using django-cors-headers (Recommended)

1. Install django-cors-headers:
```bash
pip install django-cors-headers
```

2. Add to `INSTALLED_APPS`:
```python
INSTALLED_APPS = [
    # ...
    'corsheaders',
]
```

3. Add middleware:
```python
MIDDLEWARE = [
    # ...
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    # ...
]
```

4. Configure CORS:
```python
# Allow all origins (for development)
CORS_ALLOW_ALL_ORIGINS = True

# Or specify allowed origins (for production)
CORS_ALLOWED_ORIGINS = [
    "https://yourfrontend.com",
    "http://localhost:3000",
]
```

### Option 2: Manual CORS Headers

Add to your Django settings:
```python
CORS_ALLOW_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
]
```

## Error Handling

All endpoints return a consistent error format:

```json
{
  "success": false,
  "error": "Error message here"
}
```

Common HTTP status codes:
- `200 OK`: Request successful
- `201 Created`: Resource created successfully
- `400 Bad Request`: Invalid request data
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server error

## Rate Limiting

Consider implementing rate limiting for production use. You can use Django's built-in caching or packages like `django-ratelimit`.

## Security Recommendations

1. **Implement Authentication**: Add authentication middleware to protect API endpoints
2. **Use HTTPS**: Always use HTTPS in production
3. **Validate Input**: The API validates input, but add additional validation in your frontend
4. **Rate Limiting**: Implement rate limiting to prevent abuse
5. **CORS**: Configure CORS properly for production
6. **Error Messages**: Don't expose sensitive information in error messages

## Testing

You can test the API using curl:

```bash
# Create payment
curl -X POST https://yourdomain.com/payfast/api/create/ \
  -H "Content-Type: application/json" \
  -d '{
    "order_id": "12345",
    "customer_email": "test@example.com",
    "total_amount": 1000.00
  }'

# Get status
curl https://yourdomain.com/payfast/api/status/12345/

# Refresh status
curl -X POST https://yourdomain.com/payfast/api/refresh/ \
  -H "Content-Type: application/json" \
  -d '{"order_id": "12345"}'
```

## Support

For issues and questions:
- GitHub: [https://github.com/ghulamshad/django-payfast-billing](https://github.com/ghulamshad/django-payfast-billing)
- Website: [https://zeeshad.com](https://zeeshad.com)

