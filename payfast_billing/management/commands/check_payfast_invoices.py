"""
Django management command to check PayFast invoice statuses
"""
from django.core.management.base import BaseCommand
from django.conf import settings
from payfast_billing.models import PayFastTransaction
from payfast_billing.client import PayFastBillingClient
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Check status of pending PayFast invoices'

    def add_arguments(self, parser):
        parser.add_argument(
            '--order-id',
            type=str,
            help='Check specific order ID',
        )
        parser.add_argument(
            '--all-pending',
            action='store_true',
            help='Check all pending transactions',
        )

    def handle(self, *args, **options):
        payfast_settings = getattr(settings, 'PAYFAST_BILLING', {})
        api_client_id = payfast_settings.get('API_CLIENT_ID')
        api_client_secret = payfast_settings.get('API_CLIENT_SECRET')
        api_base_url = payfast_settings.get('API_BASE_URL',
                                           'https://invoice.apps.net.pk:7088/api/merchant')

        if not api_client_id or not api_client_secret:
            self.stdout.write(
                self.style.ERROR('PayFast API credentials not configured')
            )
            return

        client = PayFastBillingClient(
            api_client_id=api_client_id,
            api_client_secret=api_client_secret,
            api_base_url=api_base_url
        )

        if options['order_id']:
            transactions = PayFastTransaction.objects.filter(
                order_id=options['order_id'],
                status='PENDING'
            )
        elif options['all_pending']:
            transactions = PayFastTransaction.objects.filter(status='PENDING')
        else:
            self.stdout.write(
                self.style.WARNING('Please specify --order-id or --all-pending')
            )
            return

        if not transactions.exists():
            self.stdout.write(self.style.WARNING('No pending transactions found'))
            return

        self.stdout.write(f'Checking {transactions.count()} transaction(s)...')

        for txn in transactions:
            self.stdout.write(f'\nChecking transaction {txn.transaction_id}...')
            
            if client.get_invoice(txn.invoice_number):
                self.stdout.write(f'  Invoice Number: {txn.invoice_number}')
                self.stdout.write(f'  Status: {client.status}')
                self.stdout.write(f'  Amount: {client.total_amount}')
                
                if client.status == 'PAID':
                    txn.status = 'COMPLETED'
                    txn.payment_transaction_id = client.payment_transaction_id
                    txn.payment_channel = client.payment_channel
                    txn.payment_date = client.last_payment_date
                    txn.save()
                    self.stdout.write(
                        self.style.SUCCESS(f'  ✓ Transaction marked as COMPLETED')
                    )
                elif client.status == 'EXPIRED':
                    txn.status = 'EXPIRED'
                    txn.save()
                    self.stdout.write(
                        self.style.WARNING(f'  ⚠ Transaction marked as EXPIRED')
                    )
            else:
                self.stdout.write(
                    self.style.ERROR(f'  ✗ Error: {client.error}')
                )

        self.stdout.write(self.style.SUCCESS('\nDone!'))

