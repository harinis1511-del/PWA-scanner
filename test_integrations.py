"""
Integration Testing Script
Test all OTP and Payment endpoints locally
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:5000"
TEST_PHONE = "+919876543210"
TEST_EMAIL = "student@example.com"

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_section(title):
    """Print section header"""
    print(f"\n{Colors.BLUE}{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}{Colors.END}\n")

def print_success(msg):
    """Print success message"""
    print(f"{Colors.GREEN}✓ {msg}{Colors.END}")

def print_error(msg):
    """Print error message"""
    print(f"{Colors.RED}✗ {msg}{Colors.END}")

def print_info(msg):
    """Print info message"""
    print(f"{Colors.YELLOW}ℹ {msg}{Colors.END}")

def test_health_check():
    """Test API health"""
    print_section("Testing Health Check")
    try:
        response = requests.get(f"{BASE_URL}/api/health")
        if response.status_code == 200:
            print_success(f"Health: {response.json()}")
            return True
        else:
            print_error(f"Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Connection failed: {str(e)}")
        return False

def test_sms_otp_send():
    """Test SMS OTP sending"""
    print_section("Testing SMS OTP - Send")
    try:
        payload = {"phone": TEST_PHONE}
        response = requests.post(f"{BASE_URL}/api/otp/sms/send", json=payload)
        
        if response.status_code == 200:
            data = response.json()
            print_success(f"OTP sent successfully")
            print(f"  OTP ID: {data.get('otp_id')}")
            print(f"  Message: {data.get('message')}")
            print(f"  Expires in: {data.get('expires_in')} seconds")
            return data.get('otp_id')
        else:
            print_error(f"Failed to send OTP: {response.status_code}")
            print(f"  Response: {response.json()}")
            return None
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return None

def test_sms_otp_verify(otp_id):
    """Test SMS OTP verification"""
    print_section("Testing SMS OTP - Verify")
    
    if not otp_id:
        print_error("No OTP ID provided")
        return False
    
    try:
        # Test with mock code (in real scenario, use actual OTP from SMS)
        payload = {
            "otp_id": otp_id,
            "code": "123456"  # Mock code
        }
        response = requests.post(f"{BASE_URL}/api/otp/sms/verify", json=payload)
        
        if response.status_code in [200, 400]:
            data = response.json()
            if response.status_code == 200:
                print_success(f"OTP verified: {data.get('message')}")
            else:
                print_info(f"OTP verification expected failure (mock code): {data.get('message')}")
            return response.status_code == 200
        else:
            print_error(f"Verification failed: {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def test_sms_otp_resend():
    """Test SMS OTP resend"""
    print_section("Testing SMS OTP - Resend")
    try:
        payload = {"phone": TEST_PHONE}
        response = requests.post(f"{BASE_URL}/api/otp/sms/resend", json=payload)
        
        if response.status_code == 200:
            data = response.json()
            print_success(f"OTP resent successfully")
            print(f"  New OTP ID: {data.get('otp_id')}")
            return True
        else:
            print_error(f"Resend failed: {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def test_whatsapp_otp_send():
    """Test WhatsApp OTP sending"""
    print_section("Testing WhatsApp OTP - Send")
    try:
        payload = {"phone": TEST_PHONE}
        response = requests.post(f"{BASE_URL}/api/otp/whatsapp/send", json=payload)
        
        if response.status_code == 200:
            data = response.json()
            print_success(f"WhatsApp OTP sent successfully")
            print(f"  OTP ID: {data.get('otp_id')}")
            print(f"  Channel: {data.get('channel')}")
            return data.get('otp_id')
        else:
            print_error(f"Failed to send WhatsApp OTP: {response.status_code}")
            print(f"  Response: {response.json()}")
            return None
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return None

def test_whatsapp_confirmation():
    """Test WhatsApp delivery confirmation"""
    print_section("Testing WhatsApp - Delivery Confirmation")
    try:
        payload = {
            "phone": TEST_PHONE,
            "delivery_id": "DEL_TEST_12345",
            "status": "delivered"
        }
        response = requests.post(f"{BASE_URL}/api/otp/whatsapp/confirm", json=payload)
        
        if response.status_code == 200:
            data = response.json()
            print_success(f"Confirmation sent: {data.get('message')}")
            return True
        else:
            print_error(f"Failed to send confirmation: {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def test_payment_initiate():
    """Test payment initiation"""
    print_section("Testing Payment - Initiate")
    try:
        payload = {
            "amount": 500,
            "phone": TEST_PHONE,
            "email": TEST_EMAIL,
            "description": "Test delivery payment",
            "notes": {
                "test": True,
                "timestamp": datetime.now().isoformat()
            }
        }
        response = requests.post(f"{BASE_URL}/api/payment/initiate", json=payload)
        
        if response.status_code == 200:
            data = response.json()
            print_success(f"Payment order created")
            print(f"  Order ID: {data.get('order_id')}")
            print(f"  Amount: ₹{data.get('amount')}")
            print(f"  Currency: {data.get('currency')}")
            print(f"  Razorpay Key: {data.get('key_id')}")
            return data.get('order_id')
        else:
            print_error(f"Failed to create order: {response.status_code}")
            print(f"  Response: {response.json()}")
            return None
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return None

def test_payment_verify(order_id):
    """Test payment verification"""
    print_section("Testing Payment - Verify")
    
    if not order_id:
        print_error("No Order ID provided")
        return False
    
    try:
        payload = {
            "order_id": order_id,
            "payment_id": "pay_test_12345",
            "signature": "test_signature"
        }
        response = requests.post(f"{BASE_URL}/api/payment/verify", json=payload)
        
        if response.status_code in [200, 400]:
            data = response.json()
            print_info(f"Verification result: {data.get('message')}")
            return True
        else:
            print_error(f"Verification failed: {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def test_payment_status(order_id):
    """Test payment status check"""
    print_section("Testing Payment - Status")
    
    if not order_id:
        print_error("No Order ID provided")
        return False
    
    try:
        response = requests.get(f"{BASE_URL}/api/payment/status/{order_id}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get('found'):
                print_success(f"Payment status retrieved")
                print(f"  Order ID: {data.get('order_id')}")
                print(f"  Amount: ₹{data.get('amount')}")
                print(f"  Status: {data.get('status')}")
            else:
                print_info("Order not found in system")
            return True
        else:
            print_error(f"Failed to get status: {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def test_payment_health():
    """Test payment service health"""
    print_section("Testing Payment - Health Check")
    try:
        response = requests.get(f"{BASE_URL}/api/payment/health")
        
        if response.status_code == 200:
            data = response.json()
            print_success(f"Payment service: {data.get('status')}")
            print(f"  Message: {data.get('message')}")
            return True
        else:
            print_error(f"Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def run_all_tests():
    """Run all tests"""
    print(f"\n{Colors.BLUE}")
    print("╔" + "="*58 + "╗")
    print("║" + " "*10 + "LASTMILE SCANNER - INTEGRATION TESTS" + " "*12 + "║")
    print("╚" + "="*58 + "╝")
    print(f"{Colors.END}")
    
    print_info(f"Test Phone: {TEST_PHONE}")
    print_info(f"Test Email: {TEST_EMAIL}")
    print_info(f"Base URL: {BASE_URL}")
    
    results = {}
    
    # Health Check
    results['health'] = test_health_check()
    
    if not results['health']:
        print_error("Cannot proceed - Backend not running!")
        return results
    
    # SMS OTP Tests
    sms_otp_id = test_sms_otp_send()
    results['sms_send'] = sms_otp_id is not None
    
    if sms_otp_id:
        results['sms_verify'] = test_sms_otp_verify(sms_otp_id)
    
    results['sms_resend'] = test_sms_otp_resend()
    
    # WhatsApp OTP Tests
    wa_otp_id = test_whatsapp_otp_send()
    results['whatsapp_send'] = wa_otp_id is not None
    results['whatsapp_confirm'] = test_whatsapp_confirmation()
    
    # Payment Tests
    order_id = test_payment_initiate()
    results['payment_initiate'] = order_id is not None
    
    if order_id:
        results['payment_verify'] = test_payment_verify(order_id)
        results['payment_status'] = test_payment_status(order_id)
    
    results['payment_health'] = test_payment_health()
    
    # Summary
    print_section("Test Summary")
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    print(f"Tests Passed: {Colors.GREEN}{passed}/{total}{Colors.END}")
    
    for test_name, result in results.items():
        status = f"{Colors.GREEN}✓ PASS{Colors.END}" if result else f"{Colors.RED}✗ FAIL{Colors.END}"
        print(f"  {test_name:25} {status}")
    
    print(f"\n{Colors.YELLOW}Run this script after starting the backend:{Colors.END}")
    print(f"  python app.py  (in backend directory)")
    print(f"  python test_integrations.py  (in another terminal)")

if __name__ == "__main__":
    try:
        run_all_tests()
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Tests interrupted by user{Colors.END}")
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
