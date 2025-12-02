# Generated migration for PayFast Billing

from django.db import migrations, models
import django.core.validators


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='PayFastTransaction',
            fields=[
                ('id', models.BigAutoField(primary_key=True, serialize=False)),
                ('transaction_id', models.CharField(help_text='Local transaction UUID', max_length=36, unique=True)),
                ('order_id', models.CharField(db_index=True, help_text='Order/Reference ID from your system', max_length=128)),
                ('invoice_number', models.CharField(db_index=True, help_text='PayFast invoice number', max_length=64)),
                ('bill_number', models.CharField(help_text='Bill consumer number from PayFast', max_length=24)),
                ('status', models.CharField(choices=[('PENDING', 'Pending'), ('COMPLETED', 'Completed'), ('EXPIRED', 'Expired')], db_index=True, default='PENDING', help_text='Transaction status', max_length=20)),
                ('amount', models.DecimalField(decimal_places=2, help_text='Transaction amount', max_digits=10, validators=[django.core.validators.MinValueValidator(0)])),
                ('currency_code', models.CharField(default='PKR', help_text='Currency code', max_length=64)),
                ('store_id', models.CharField(blank=True, help_text='Store/Terminal/Outlet ID (optional)', max_length=64, null=True)),
                ('createdon', models.DateTimeField(auto_now_add=True, db_index=True, help_text='Transaction creation timestamp')),
                ('expiry_date', models.CharField(blank=True, help_text='Invoice expiry date', max_length=24, null=True)),
                ('transaction_date', models.CharField(blank=True, help_text='Transaction date from PayFast', max_length=48, null=True)),
                ('payment_date', models.CharField(blank=True, help_text='Payment received date', max_length=32, null=True)),
                ('payment_channel', models.CharField(blank=True, help_text='Payment channel used', max_length=32, null=True)),
                ('payment_transaction_id', models.CharField(blank=True, help_text='PayFast payment transaction ID', max_length=48, null=True)),
                ('payment_bank', models.CharField(blank=True, help_text='Payment bank code', max_length=8, null=True)),
                ('payment_auth_id', models.CharField(blank=True, help_text='Payment authorization ID', max_length=32, null=True)),
                ('payment_error_code', models.CharField(blank=True, help_text='Payment error code if any', max_length=16, null=True)),
                ('payment_error_message', models.CharField(blank=True, help_text='Payment error message if any', max_length=255, null=True)),
            ],
            options={
                'verbose_name': 'PayFast Transaction',
                'verbose_name_plural': 'PayFast Transactions',
                'db_table': 'payfast_invoice_transactions',
                'ordering': ['-createdon'],
            },
        ),
        migrations.AddIndex(
            model_name='payfasttransaction',
            index=models.Index(fields=['order_id', 'status'], name='payfast_inv_order_i_idx'),
        ),
        migrations.AddIndex(
            model_name='payfasttransaction',
            index=models.Index(fields=['invoice_number'], name='payfast_inv_invoice_idx'),
        ),
        migrations.AddIndex(
            model_name='payfasttransaction',
            index=models.Index(fields=['transaction_id'], name='payfast_inv_transac_idx'),
        ),
    ]

