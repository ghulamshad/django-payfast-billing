"""
Django models for PayFast Billing transactions
Equivalent to the WordPress database table structure
"""
from django.db import models
from django.core.validators import MinValueValidator


class PayFastTransaction(models.Model):
    """
    PayFast Invoice Transaction Model
    
    Stores local transaction records for PayFast billing invoices.
    Equivalent to the WordPress payfast_invoice_transactions table.
    """
    
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('EXPIRED', 'Expired'),
    ]
    
    # Primary key
    id = models.BigAutoField(primary_key=True)
    
    # Transaction identifiers
    transaction_id = models.CharField(
        max_length=36,
        unique=True,
        help_text="Local transaction UUID"
    )
    order_id = models.CharField(
        max_length=128,
        db_index=True,
        help_text="Order/Reference ID from your system"
    )
    invoice_number = models.CharField(
        max_length=64,
        db_index=True,
        help_text="PayFast invoice number"
    )
    bill_number = models.CharField(
        max_length=24,
        help_text="Bill consumer number from PayFast"
    )
    
    # Status and amounts
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING',
        db_index=True,
        help_text="Transaction status"
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text="Transaction amount"
    )
    currency_code = models.CharField(
        max_length=64,
        default='PKR',
        help_text="Currency code"
    )
    
    # Store information
    store_id = models.CharField(
        max_length=64,
        blank=True,
        null=True,
        help_text="Store/Terminal/Outlet ID (optional)"
    )
    
    # Dates
    createdon = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
        help_text="Transaction creation timestamp"
    )
    expiry_date = models.CharField(
        max_length=24,
        blank=True,
        null=True,
        help_text="Invoice expiry date"
    )
    transaction_date = models.CharField(
        max_length=48,
        blank=True,
        null=True,
        help_text="Transaction date from PayFast"
    )
    payment_date = models.CharField(
        max_length=32,
        blank=True,
        null=True,
        help_text="Payment received date"
    )
    
    # Payment details
    payment_channel = models.CharField(
        max_length=32,
        blank=True,
        null=True,
        help_text="Payment channel used"
    )
    payment_transaction_id = models.CharField(
        max_length=48,
        blank=True,
        null=True,
        help_text="PayFast payment transaction ID"
    )
    payment_bank = models.CharField(
        max_length=8,
        blank=True,
        null=True,
        help_text="Payment bank code"
    )
    payment_auth_id = models.CharField(
        max_length=32,
        blank=True,
        null=True,
        help_text="Payment authorization ID"
    )
    
    # Error information
    payment_error_code = models.CharField(
        max_length=16,
        blank=True,
        null=True,
        help_text="Payment error code if any"
    )
    payment_error_message = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Payment error message if any"
    )
    
    class Meta:
        db_table = 'payfast_invoice_transactions'
        verbose_name = 'PayFast Transaction'
        verbose_name_plural = 'PayFast Transactions'
        ordering = ['-createdon']
        indexes = [
            models.Index(fields=['order_id', 'status']),
            models.Index(fields=['invoice_number']),
            models.Index(fields=['transaction_id']),
        ]
    
    def __str__(self):
        return f"Transaction {self.transaction_id} - Order {self.order_id} - {self.status}"
    
    def is_pending(self):
        """Check if transaction is pending"""
        return self.status == 'PENDING'
    
    def is_completed(self):
        """Check if transaction is completed"""
        return self.status == 'COMPLETED'
    
    def is_expired(self):
        """Check if transaction is expired"""
        return self.status == 'EXPIRED'
    
    @classmethod
    def get_pending_for_order(cls, order_id):
        """Get pending transaction for an order"""
        return cls.objects.filter(
            order_id=str(order_id),
            status='PENDING'
        ).order_by('-createdon').first()
    
    @classmethod
    def get_by_transaction_id(cls, transaction_id, order_id, invoice_number):
        """Get transaction by transaction ID, order ID, and invoice number"""
        return cls.objects.filter(
            transaction_id=transaction_id,
            order_id=str(order_id),
            invoice_number=invoice_number
        ).order_by('-createdon').first()

