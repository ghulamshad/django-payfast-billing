"""
URL configuration for PayFast Billing
"""
from django.urls import path
from . import views
from . import api_views

app_name = 'payfast_billing'

urlpatterns = [
    # Callback endpoint (for PayFast webhooks)
    path('callback/', views.PayFastCallbackView.as_view(), name='callback'),
    
    # REST API endpoints (for frontend frameworks like Next.js, React, Vue)
    path('api/create/', api_views.CreatePaymentAPIView.as_view(), name='api_create'),
    path('api/status/<str:order_id>/', api_views.PaymentStatusAPIView.as_view(), name='api_status'),
    path('api/transaction/<str:transaction_id>/', api_views.TransactionDetailAPIView.as_view(), name='api_transaction'),
    path('api/refresh/', api_views.RefreshInvoiceStatusAPIView.as_view(), name='api_refresh'),
]

