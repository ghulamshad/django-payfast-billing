"""
PayFast Billing API Client
Python equivalent of the PHP PayFast_BillingAPIClient
"""
import json
import logging
import requests
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from urllib.parse import urljoin


logger = logging.getLogger(__name__)


class PayFastBillingClient:
    """
    PayFast Billing API Client
    
    This class handles communication with the PayFast Billing API,
    similar to the PHP PayFast_BillingAPIClient class.
    """
    
    # API endpoints
    ENDPOINTS = {
        'CREATE_INVOICE': '/invoice/create',
        'INVOICE_INQUIRY': '/invoice',
    }
    
    def __init__(self, api_client_id: str, api_client_secret: str, 
                 api_base_url: str = 'https://invoice.apps.net.pk:7088/api/merchant'):
        """
        Initialize PayFast Billing API client
        
        Args:
            api_client_id: PayFast API Client ID
            api_client_secret: PayFast API Client Secret
            api_base_url: Base URL for PayFast API (default: production URL)
        """
        self.api_client_id = api_client_id
        self.api_client_secret = api_client_secret
        self.api_base_url = api_base_url.rstrip('/')
        
        # Response properties (set after API calls)
        self.invoice_ref_id: Optional[str] = None
        self.bill_consumer_number: Optional[str] = None
        self.customer_email: Optional[str] = None
        self.total_amount: Optional[float] = None
        self.bill_category: str = 'Bill'
        self.reference_date: Optional[str] = None
        self.invoice_location: Optional[str] = None
        self.billing_month: Optional[str] = None
        self.due_in_days: Optional[int] = None
        self.expires_in_days: Optional[int] = None
        self.description: Optional[str] = None
        self.invoice_key: Optional[str] = None
        self.due_date: Optional[str] = None
        self.expiry_date: Optional[str] = None
        self.payment_link: Optional[str] = None
        self.error: Optional[str] = None
        self.invoice_number: Optional[str] = None
        self.status: Optional[str] = None
        self.last_payment_date: Optional[str] = None
        self.payment_channel: Optional[str] = None
        self.payment_transaction_id: Optional[str] = None
        self.callback_url: Optional[str] = None
        
        # Logger
        self.logger = logger
    
    def create_invoice(self, invoice_ref_id: str, customer_email: str, 
                      total_amount: float, description: str = None,
                      callback_url: str = None, expiry_days: int = 2,
                      due_days: int = None, invoice_location: str = None,
                      billing_month: str = None, recipient_email: str = None) -> bool:
        """
        Generate a new invoice via PayFast API
        
        Args:
            invoice_ref_id: Your order/reference ID
            customer_email: Customer email address
            total_amount: Total amount to charge
            description: Invoice description
            callback_url: Callback URL for payment notifications
            expiry_days: Number of days until invoice expires
            due_days: Number of days until payment is due (defaults to expiry_days)
            invoice_location: Location/store name
            billing_month: Billing month in YYYY-MM format
            recipient_email: Recipient email (defaults to customer_email)
        
        Returns:
            bool: True if invoice created successfully, False otherwise
        """
        # Set instance properties
        self.invoice_ref_id = invoice_ref_id
        self.customer_email = customer_email
        self.total_amount = total_amount
        self.description = description or f"Payment for Order ID: {invoice_ref_id}"
        self.callback_url = callback_url
        self.due_in_days = due_days or expiry_days
        self.expires_in_days = expiry_days
        self.reference_date = datetime.now().strftime('%Y-%m-%d')
        self.invoice_location = invoice_location or 'Online Store'
        self.billing_month = billing_month or datetime.now().strftime('%Y-%m')
        
        # Prepare request parameters
        request_params = {
            'invoice_ref_id': invoice_ref_id,
            'customer_email': customer_email,
            'total_amount': total_amount,
            'bill_category': self.bill_category,
            'reference_date': self.reference_date,
            'invoice_location': self.invoice_location,
            'billing_month': self.billing_month,
            'due_in_days': self.due_in_days,
            'expires_in_days': self.expires_in_days,
            'description': self.description,
            'callback_url': callback_url,
            'recipient_email': recipient_email or customer_email,
        }
        
        try:
            response = self._call_api_request('CREATE_INVOICE', request_params, 'POST')
            return self._parse_invoice_response(response)
        except Exception as e:
            self.error = str(e)
            self.logger.error(f"Error creating invoice: {e}", exc_info=True)
            raise
    
    def get_invoice(self, invoice_number: str) -> bool:
        """
        Get invoice inquiry/details by invoice number
        
        Args:
            invoice_number: PayFast invoice number
        
        Returns:
            bool: True if invoice retrieved successfully, False otherwise
        """
        try:
            response = self._call_api_request('INVOICE_INQUIRY', {
                'invoice_number': invoice_number
            }, 'GET')
            return self._parse_invoice_response(response)
        except Exception as e:
            self.error = str(e)
            self.logger.error(f"Error getting invoice: {e}", exc_info=True)
            raise
    
    def _call_api_request(self, api_code: str, params: Dict[str, Any], method: str) -> Dict:
        """
        Create API request to PayFast
        
        Args:
            api_code: API endpoint code (CREATE_INVOICE, INVOICE_INQUIRY)
            params: Request parameters
            method: HTTP method (GET, POST)
        
        Returns:
            dict: Response data with 'response' and 'http_status_code'
        """
        api_url = self._get_api_endpoint(api_code)
        self.logger.info(f'API URL: {api_url}')
        
        try:
            response = self._http_request(api_url, params, method)
            return response
        except Exception as e:
            self.error = str(e)
            self.logger.error(f"API request failed: {e}", exc_info=True)
            raise Exception('Payment gateway could not be contacted')
    
    def _http_request(self, url: str, body_payload: Dict[str, Any], method: str) -> Dict:
        """
        Make HTTP request to PayFast API
        
        Args:
            url: Full API URL
            body_payload: Request payload
            method: HTTP method
        
        Returns:
            dict: Response with 'response' (text) and 'http_status_code'
        """
        bearer_token = self._generate_bearer_token()
        
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Basic {bearer_token}',
            'User-Agent': 'Python-Django PayFast Billing Client'
        }
        
        try:
            if method == 'POST':
                response = requests.post(
                    url,
                    json=body_payload,
                    headers=headers,
                    timeout=30
                )
            elif method == 'GET':
                # For GET requests, add params as query string
                response = requests.get(
                    url,
                    params=body_payload,
                    headers=headers,
                    timeout=30
                )
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            return {
                'response': response.text,
                'http_status_code': response.status_code
            }
        except requests.exceptions.RequestException as e:
            self.logger.error(f"HTTP request error: {e}", exc_info=True)
            raise Exception(f"Payment gateway connection error: {str(e)}")
    
    def _generate_bearer_token(self) -> str:
        """
        Generate bearer token for API authentication
        
        Returns:
            str: Base64 encoded credentials
        """
        import base64
        raw_credentials = f"{self.api_client_id}:{self.api_client_secret}"
        token = base64.b64encode(raw_credentials.encode('utf-8')).decode('utf-8')
        return token
    
    def _get_api_endpoint(self, api_code: str) -> str:
        """
        Get full API endpoint URL
        
        Args:
            api_code: API endpoint code
        
        Returns:
            str: Full API URL
        """
        endpoint = self.ENDPOINTS.get(api_code)
        if not endpoint:
            raise ValueError(f"Unknown API code: {api_code}")
        
        return urljoin(self.api_base_url + '/', endpoint.lstrip('/'))
    
    def _parse_invoice_response(self, response: Dict) -> bool:
        """
        Parse invoice response from PayFast API
        
        Args:
            response: Response dict with 'response' and 'http_status_code'
        
        Returns:
            bool: True if successful, False otherwise
        """
        if response['http_status_code'] != 200:
            self.error = (
                f"Error while calling PayFast billing API -> "
                f"http_status_code ({response['http_status_code']}): {response['response']}"
            )
            self.logger.error(self.error)
            return False
        
        try:
            response_json = json.loads(response['response'])
            
            # Set instance properties from response
            self.invoice_key = response_json.get('invoice_key')
            self.invoice_number = response_json.get('invoice_number')
            self.invoice_ref_id = response_json.get('invoice_ref_id')
            self.due_date = response_json.get('due_date')
            self.expiry_date = response_json.get('expiry_date')
            self.bill_consumer_number = response_json.get('bill_consumer_number')
            self.status = response_json.get('status')
            self.last_payment_date = response_json.get('last_payment_date')
            self.payment_channel = response_json.get('payment_channel')
            self.payment_transaction_id = response_json.get('payment_transaction_id')
            self.total_amount = response_json.get('total_amount')
            self.payment_link = response_json.get('payment_link')
            
            return True
        except (json.JSONDecodeError, KeyError) as e:
            self.error = f"Error parsing API response: {e}"
            self.logger.error(f"{self.error} - Response: {response['response']}")
            return False

