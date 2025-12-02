"""
Django admin configuration for PayFast Billing
"""
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from .models import PayFastTransaction


@admin.register(PayFastTransaction)
class PayFastTransactionAdmin(admin.ModelAdmin):
    """Admin interface for PayFast transactions"""
    
    list_display = [
        'transaction_id_short',
        'order_id',
        'invoice_number',
        'bill_number',
        'amount',
        'currency_code',
        'status_badge',
        'createdon',
        'expiry_date',
        'payment_date',
    ]
    
    list_filter = [
        'status',
        'currency_code',
        'createdon',
        'payment_channel',
    ]
    
    search_fields = [
        'transaction_id',
        'order_id',
        'invoice_number',
        'bill_number',
        'payment_transaction_id',
    ]
    
    readonly_fields = [
        'transaction_id',
        'order_id',
        'invoice_number',
        'bill_number',
        'amount',
        'currency_code',
        'createdon',
        'expiry_date',
        'transaction_date',
        'payment_date',
        'payment_channel',
        'payment_transaction_id',
        'payment_bank',
        'payment_auth_id',
        'payment_error_code',
        'payment_error_message',
    ]
    
    fieldsets = (
        ('Transaction Information', {
            'fields': (
                'transaction_id',
                'order_id',
                'status',
                'store_id',
            )
        }),
        ('Invoice Details', {
            'fields': (
                'invoice_number',
                'bill_number',
                'amount',
                'currency_code',
            )
        }),
        ('Dates', {
            'fields': (
                'createdon',
                'expiry_date',
                'transaction_date',
                'payment_date',
            )
        }),
        ('Payment Information', {
            'fields': (
                'payment_channel',
                'payment_transaction_id',
                'payment_bank',
                'payment_auth_id',
            )
        }),
        ('Error Information', {
            'fields': (
                'payment_error_code',
                'payment_error_message',
            ),
            'classes': ('collapse',)
        }),
    )
    
    def transaction_id_short(self, obj):
        """Display shortened transaction ID"""
        return obj.transaction_id[:8] + '...'
    transaction_id_short.short_description = 'Transaction ID'
    
    def status_badge(self, obj):
        """Display status with color badge"""
        colors = {
            'PENDING': 'orange',
            'COMPLETED': 'green',
            'EXPIRED': 'red',
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; '
            'border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def has_add_permission(self, request):
        """Disable manual addition of transactions"""
        return False
    
    def has_delete_permission(self, request, obj=None):
        """Allow deletion of transactions"""
        return True

