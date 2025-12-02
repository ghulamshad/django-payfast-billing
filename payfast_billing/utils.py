"""
Utility functions for PayFast Billing
"""
import hashlib
import uuid
from typing import Optional


def generate_local_transaction_id() -> str:
    """
    Generate a local transaction ID (UUID)
    Equivalent to wp_generate_uuid4() in WordPress
    
    Returns:
        str: UUID4 string
    """
    return str(uuid.uuid4())


def validate_callback_hash(received_hash: str, order_id: str, 
                           invoice_number: str, api_client_id: str) -> bool:
    """
    Validate callback hash from PayFast
    Equivalent to valiadateHash() in the PHP plugin
    
    Args:
        received_hash: Hash received from PayFast callback
        order_id: Order ID
        invoice_number: Invoice number
        api_client_id: API Client ID
    
    Returns:
        bool: True if hash is valid, False otherwise
    """
    if not all([received_hash, order_id, invoice_number, api_client_id]):
        return False
    
    # Generate local hash
    local_hash_string = f"{order_id}|{invoice_number}|{api_client_id}"
    local_hash = hashlib.sha256(local_hash_string.encode('utf-8')).hexdigest()
    
    # Compare hashes (case-insensitive)
    return local_hash.lower() == received_hash.lower().strip()


def format_amount(amount: float, currency: str = 'PKR') -> str:
    """
    Format amount for display
    
    Args:
        amount: Amount to format
        currency: Currency code
    
    Returns:
        str: Formatted amount string
    """
    return f"{currency} {amount:,.2f}"


def get_callback_url(base_url: str, local_ref: str) -> str:
    """
    Generate callback URL for PayFast
    
    Args:
        base_url: Base URL of your site
        local_ref: Local transaction reference ID
    
    Returns:
        str: Full callback URL
    """
    base_url = base_url.rstrip('/')
    return f"{base_url}/payfast/callback/?_local_ref={local_ref}"

