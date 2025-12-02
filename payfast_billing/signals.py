"""
Django signals for PayFast Billing
"""
import logging
from django.dispatch import receiver
from django.db.models.signals import post_save

logger = logging.getLogger(__name__)


# Example signal handlers - customize based on your order model
# Uncomment and modify these based on your application's order model

# @receiver(post_save, sender=PayFastTransaction)
# def handle_transaction_status_change(sender, instance, created, **kwargs):
#     """
#     Handle transaction status changes
#     Update your order model when transaction status changes
#     """
#     if not created and instance.status == 'COMPLETED':
#         # Update order status to processing/paid
#         # Example:
#         # from your_app.models import Order
#         # try:
#         #     order = Order.objects.get(id=instance.order_id)
#         #     order.status = 'processing'
#         #     order.payment_status = 'paid'
#         #     order.save()
#         # except Order.DoesNotExist:
#         #     logger.error(f'Order {instance.order_id} not found')
#         pass

