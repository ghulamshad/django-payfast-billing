/**
 * Next.js Integration Example for PayFast Billing
 * 
 * This file demonstrates how to integrate PayFast Billing REST API
 * with a Next.js application.
 */

// ============================================
// 1. API Service Layer
// ============================================

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface CreatePaymentRequest {
  order_id: string;
  customer_email: string;
  total_amount: number;
  description?: string;
  expiry_days?: number;
  store_id?: string;
}

export interface Transaction {
  transaction_id: string;
  order_id: string;
  invoice_number: string;
  bill_number: string;
  amount: string;
  currency_code: string;
  status: 'PENDING' | 'COMPLETED' | 'EXPIRED';
  expiry_date: string | null;
  payment_date: string | null;
  payment_channel: string | null;
  payment_transaction_id: string | null;
  created_at: string | null;
}

export interface Invoice {
  invoice_number: string;
  bill_consumer_number: string;
  total_amount: number;
  payment_link: string;
  due_date: string | null;
  expiry_date: string | null;
  invoice_key: string | null;
  status?: string;
  last_payment_date?: string | null;
  payment_channel?: string | null;
  payment_transaction_id?: string | null;
}

export interface PaymentResponse {
  success: boolean;
  transaction?: Transaction;
  invoice?: Invoice;
  error?: string;
}

export interface StatusResponse {
  success: boolean;
  order_id: string;
  status: string;
  transaction?: Transaction;
  invoice?: Invoice;
  error?: string;
}

/**
 * Create a PayFast payment invoice
 */
export async function createPayment(
  data: CreatePaymentRequest
): Promise<PaymentResponse> {
  try {
    const response = await fetch(`${API_BASE_URL}/payfast/api/create/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(data),
    });

    if (!response.ok) {
      const error = await response.json();
      return {
        success: false,
        error: error.error || 'Failed to create payment',
      };
    }

    return await response.json();
  } catch (error) {
    return {
      success: false,
      error: error instanceof Error ? error.message : 'Network error',
    };
  }
}

/**
 * Get payment status for an order
 */
export async function getPaymentStatus(
  orderId: string
): Promise<StatusResponse> {
  try {
    const response = await fetch(
      `${API_BASE_URL}/payfast/api/status/${orderId}/`
    );

    if (!response.ok) {
      const error = await response.json();
      return {
        success: false,
        order_id: orderId,
        status: 'NOT_FOUND',
        error: error.error || 'Failed to get payment status',
      };
    }

    return await response.json();
  } catch (error) {
    return {
      success: false,
      order_id: orderId,
      status: 'NOT_FOUND',
      error: error instanceof Error ? error.message : 'Network error',
    };
  }
}

/**
 * Get transaction details
 */
export async function getTransaction(
  transactionId: string
): Promise<PaymentResponse> {
  try {
    const response = await fetch(
      `${API_BASE_URL}/payfast/api/transaction/${transactionId}/`
    );

    if (!response.ok) {
      const error = await response.json();
      return {
        success: false,
        error: error.error || 'Transaction not found',
      };
    }

    const data = await response.json();
    return {
      success: true,
      transaction: data.transaction,
    };
  } catch (error) {
    return {
      success: false,
      error: error instanceof Error ? error.message : 'Network error',
    };
  }
}

/**
 * Refresh invoice status from PayFast
 */
export async function refreshPaymentStatus(
  orderId: string
): Promise<PaymentResponse> {
  try {
    const response = await fetch(`${API_BASE_URL}/payfast/api/refresh/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ order_id: orderId }),
    });

    if (!response.ok) {
      const error = await response.json();
      return {
        success: false,
        error: error.error || 'Failed to refresh status',
      };
    }

    const data = await response.json();
    return {
      success: true,
      invoice: data.invoice,
    };
  } catch (error) {
    return {
      success: false,
      error: error instanceof Error ? error.message : 'Network error',
    };
  }
}

// ============================================
// 2. React Hook for Payment Status Polling
// ============================================

import { useState, useEffect } from 'react';

export function usePaymentStatus(orderId: string | null, pollInterval = 5000) {
  const [status, setStatus] = useState<StatusResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!orderId) return;

    const fetchStatus = async () => {
      setLoading(true);
      setError(null);
      try {
        const result = await getPaymentStatus(orderId);
        setStatus(result);
        if (result.error) {
          setError(result.error);
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Unknown error');
      } finally {
        setLoading(false);
      }
    };

    // Initial fetch
    fetchStatus();

    // Poll for status updates if payment is pending
    const interval = setInterval(() => {
      if (status?.status === 'PENDING') {
        fetchStatus();
      }
    }, pollInterval);

    return () => clearInterval(interval);
  }, [orderId, pollInterval]);

  return { status, loading, error };
}

// ============================================
// 3. Example Checkout Page Component
// ============================================

import { useState } from 'react';
import { useRouter } from 'next/router';

export default function CheckoutPage() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [orderId, setOrderId] = useState<string | null>(null);

  const handleCheckout = async () => {
    setLoading(true);
    setError(null);

    try {
      // Create payment invoice
      const result = await createPayment({
        order_id: `ORDER-${Date.now()}`,
        customer_email: 'customer@example.com',
        total_amount: 1000.00,
        description: 'Order payment',
      });

      if (result.success && result.invoice) {
        setOrderId(result.transaction?.order_id || null);
        // Redirect to PayFast payment page
        window.location.href = result.invoice.payment_link;
      } else {
        setError(result.error || 'Failed to create payment');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="checkout-container">
      <h1>Checkout</h1>
      {error && <div className="error">{error}</div>}
      <button onClick={handleCheckout} disabled={loading}>
        {loading ? 'Processing...' : 'Pay with PayFast'}
      </button>
    </div>
  );
}

// ============================================
// 4. Example Payment Status Page
// ============================================

export function PaymentStatusPage({ orderId }: { orderId: string }) {
  const { status, loading, error } = usePaymentStatus(orderId);

  if (loading) {
    return <div>Loading payment status...</div>;
  }

  if (error) {
    return <div className="error">Error: {error}</div>;
  }

  if (!status) {
    return <div>No payment found</div>;
  }

  return (
    <div className="payment-status">
      <h2>Payment Status</h2>
      <div className="status-badge status-{status.status}">
        {status.status}
      </div>
      
      {status.transaction && (
        <div className="transaction-details">
          <p>Order ID: {status.transaction.order_id}</p>
          <p>Invoice Number: {status.transaction.invoice_number}</p>
          <p>Bill Number: {status.transaction.bill_number}</p>
          <p>Amount: {status.transaction.amount} {status.transaction.currency_code}</p>
          {status.transaction.expiry_date && (
            <p>Expires: {new Date(status.transaction.expiry_date).toLocaleString()}</p>
          )}
        </div>
      )}

      {status.invoice && status.status === 'PENDING' && (
        <div className="payment-actions">
          <a
            href={status.invoice.payment_link}
            target="_blank"
            rel="noopener noreferrer"
            className="btn btn-primary"
          >
            Pay Now
          </a>
        </div>
      )}

      {status.status === 'COMPLETED' && (
        <div className="success-message">
          ✅ Payment completed successfully!
        </div>
      )}

      {status.status === 'EXPIRED' && (
        <div className="error-message">
          ⚠️ Payment link has expired. Please create a new payment.
        </div>
      )}
    </div>
  );
}

// ============================================
// 5. Example API Route (Next.js API Routes)
// ============================================

// pages/api/payfast/create.ts or app/api/payfast/create/route.ts
import type { NextApiRequest, NextApiResponse } from 'next';

export default async function handler(
  req: NextApiRequest,
  res: NextApiResponse
) {
  if (req.method !== 'POST') {
    return res.status(405).json({ error: 'Method not allowed' });
  }

  try {
    const response = await fetch(
      `${process.env.DJANGO_API_URL}/payfast/api/create/`,
      {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(req.body),
      }
    );

    const data = await response.json();
    res.status(response.status).json(data);
  } catch (error) {
    res.status(500).json({ error: 'Internal server error' });
  }
}

// ============================================
// 6. Environment Variables (.env.local)
// ============================================

/*
NEXT_PUBLIC_API_URL=https://yourdomain.com
DJANGO_API_URL=https://yourdomain.com
*/

