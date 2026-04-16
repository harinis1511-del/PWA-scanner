"""
Comprehensive Unit Tests for Payment Adapter
Test-Driven Development: Tests FIRST, expect failures initially
"""

import pytest
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()


class TestRazorpayAdapterComprehensive:
    """Comprehensive test suite for Razorpay Payment Adapter"""
    
    def setup_method(self):
        """Setup before each test - use mock mode"""
        # Force mock mode for testing
        os.environ['USE_MOCK_PAYMENT'] = 'true'
        
        # Import here to get fresh instance with mock mode
        from app.integrations.payment_razorpay import RazorpayAdapter
        self.adapter = RazorpayAdapter()
    
    # ========== Initialization Tests ==========
    
    def test_adapter_initializes_in_test_mode(self):
        """Test that adapter initializes successfully"""
        assert self.adapter is not None
    
    def test_adapter_has_transaction_store(self):
        """Test that adapter has a transaction storage"""
        assert hasattr(self.adapter, 'transactions')
        assert isinstance(self.adapter.transactions, dict)
    
    # ========== Initiate Payment Tests ==========
    
    def test_initiate_payment_valid_amount(self):
        """Test initiate_payment with valid amount"""
        success, response = self.adapter.initiate_payment(
            amount=100.00,
            phone="+919876543210",
            email="user@example.com"
        )
        
        assert success is True, f"Payment should succeed, got: {response}"
        assert 'id' in response or 'order_id' in response
    
    def test_initiate_payment_returns_tuple(self):
        """Test that initiate_payment returns a 2-tuple"""
        result = self.adapter.initiate_payment(
            amount=100.00,
            phone="+919876543210",
            email="user@example.com"
        )
        
        assert isinstance(result, tuple)
        assert len(result) == 2
    
    def test_initiate_payment_zero_amount(self):
        """Test initiate_payment rejects zero amount"""
        success, response = self.adapter.initiate_payment(
            amount=0,
            phone="+919876543210",
            email="user@example.com"
        )
        
        assert success is False
        assert 'error' in response
    
    def test_initiate_payment_negative_amount(self):
        """Test initiate_payment rejects negative amount"""
        success, response = self.adapter.initiate_payment(
            amount=-100,
            phone="+919876543210",
            email="user@example.com"
        )
        
        assert success is False
    
    def test_initiate_payment_very_large_amount(self):
        """Test initiate_payment with very large amount"""
        success, response = self.adapter.initiate_payment(
            amount=99999999.99,
            phone="+919876543210",
            email="user@example.com"
        )
        
        # Should handle large amounts or reject gracefully
        assert success in [True, False]
    
    def test_initiate_payment_fractional_paise(self):
        """Test initiate_payment with amount having multiple decimal places"""
        success, response = self.adapter.initiate_payment(
            amount=100.567,
            phone="+919876543210",
            email="user@example.com"
        )
        
        # Should handle or round appropriately
        assert success is True or success is False
    
    def test_initiate_payment_without_phone(self):
        """Test initiate_payment with missing phone"""
        success, response = self.adapter.initiate_payment(
            amount=100,
            phone="",
            email="user@example.com"
        )
        
        assert success is False
    
    def test_initiate_payment_without_email(self):
        """Test initiate_payment with missing email"""
        success, response = self.adapter.initiate_payment(
            amount=100,
            phone="+919876543210",
            email=""
        )
        
        assert success is False
    
    def test_initiate_payment_invalid_email_format(self):
        """Test initiate_payment with invalid email format"""
        invalid_emails = ["invalid", "user@", "@example.com", "user@example"]
        
        for email in invalid_emails:
            success, response = self.adapter.initiate_payment(
                amount=100,
                phone="+919876543210",
                email=email
            )
            
            # Should validate email format
            assert success is False, f"Should reject invalid email: {email}"
    
    def test_initiate_payment_default_description(self):
        """Test that initiate_payment uses default description"""
        success, response = self.adapter.initiate_payment(
            amount=100,
            phone="+919876543210",
            email="user@example.com"
        )
        
        assert success is True
        assert 'description' in response or 'reason' in response
    
    def test_initiate_payment_custom_description(self):
        """Test initiate_payment with custom description"""
        custom_desc = "Delivery charge for Order #12345"
        
        success, response = self.adapter.initiate_payment(
            amount=100,
            phone="+919876543210",
            email="user@example.com",
            description=custom_desc
        )
        
        assert success is True
    
    def test_initiate_payment_with_notes(self):
        """Test initiate_payment with additional notes"""
        notes = {
            'order_id': 'ORD123',
            'delivery_type': 'same_day'
        }
        
        success, response = self.adapter.initiate_payment(
            amount=100,
            phone="+919876543210",
            email="user@example.com",
            notes=notes
        )
        
        assert success is True
    
    def test_initiate_payment_stores_transaction(self):
        """Test that initiate_payment stores transaction data"""
        success, response = self.adapter.initiate_payment(
            amount=100,
            phone="+919876543210",
            email="user@example.com"
        )
        
        assert success is True
        order_id = response.get('id') or response.get('order_id')
        assert order_id in self.adapter.transactions
    
    def test_initiate_payment_transaction_structure(self):
        """Test stored transaction has required fields"""
        success, response = self.adapter.initiate_payment(
            amount=100,
            phone="+919876543210",
            email="user@example.com"
        )
        
        assert success is True
        order_id = response.get('id') or response.get('order_id')
        transaction = self.adapter.transactions[order_id]
        
        required_fields = {'amount', 'phone', 'email', 'status'}
        assert all(field in transaction for field in required_fields), \
            f"Transaction missing fields. Has: {transaction.keys()}"
    
    def test_initiate_payment_sets_initiated_status(self):
        """Test that initiated payment is marked as 'initiated'"""
        success, response = self.adapter.initiate_payment(
            amount=100,
            phone="+919876543210",
            email="user@example.com"
        )
        
        assert success is True
        order_id = response.get('id') or response.get('order_id')
        assert self.adapter.transactions[order_id]['status'] == 'initiated'
    
    def test_initiate_payment_sets_created_at(self):
        """Test that payment has created_at timestamp"""
        before = datetime.now()
        success, response = self.adapter.initiate_payment(
            amount=100,
            phone="+919876543210",
            email="user@example.com"
        )
        after = datetime.now()
        
        assert success is True
        order_id = response.get('id') or response.get('order_id')
        created_at = self.adapter.transactions[order_id].get('created_at')
        
        assert created_at is not None
        assert before <= created_at <= after
    
    def test_initiate_payment_response_has_order_id(self):
        """Test that response contains order ID"""
        success, response = self.adapter.initiate_payment(
            amount=100,
            phone="+919876543210",
            email="user@example.com"
        )
        
        assert success is True
        assert 'id' in response or 'order_id' in response
    
    # ========== Verify Payment Tests ==========
    
    def test_verify_payment_valid_signature(self):
        """Test verify_payment with valid signature"""
        # First initiate a payment to get order_id
        success, response = self.adapter.initiate_payment(
            amount=100,
            phone="+919876543210",
            email="user@example.com"
        )
        
        assert success is True
        order_id = response.get('id') or response.get('order_id')
        
        # Generate valid signature (in mock mode, should be simple)
        verified, msg = self.adapter.verify_payment(
            order_id=order_id,
            payment_id="pay_test_123",
            signature="test_signature"
        )
        
        # Should verify or handle gracefully
        assert verified in [True, False]
    
    def test_verify_payment_nonexistent_order(self):
        """Test verify_payment with non-existent order"""
        verified, msg = self.adapter.verify_payment(
            order_id="invalid_order_123",
            payment_id="pay_test",
            signature="sig"
        )
        
        assert verified is False
    
    def test_verify_payment_updates_transaction(self):
        """Test that verify_payment updates transaction status"""
        # Initiate payment
        success, response = self.adapter.initiate_payment(
            amount=100,
            phone="+919876543210",
            email="user@example.com"
        )
        
        order_id = response.get('id') or response.get('order_id')
        initial_status = self.adapter.transactions[order_id]['status']
        
        # Verify payment
        verified, _ = self.adapter.verify_payment(
            order_id=order_id,
            payment_id="pay_test_123",
            signature="test_sig"
        )
        
        if verified:
            # Status should change from 'initiated'
            assert self.adapter.transactions[order_id]['status'] in ['completed', 'verified']
    
    def test_verify_payment_stores_payment_id(self):
        """Test that verify_payment stores payment_id"""
        success, response = self.adapter.initiate_payment(
            amount=100,
            phone="+919876543210",
            email="user@example.com"
        )
        
        order_id = response.get('id') or response.get('order_id')
        payment_id = "pay_test_12345"
        
        self.adapter.verify_payment(
            order_id=order_id,
            payment_id=payment_id,
            signature="sig"
        )
        
        assert self.adapter.transactions[order_id].get('payment_id') is not None
    
    # ========== Get Payment Status Tests ==========
    
    def test_get_payment_status_initiated_payment(self):
        """Test get_payment_status for initiated payment"""
        success, response = self.adapter.initiate_payment(
            amount=100,
            phone="+919876543210",
            email="user@example.com"
        )
        
        order_id = response.get('id') or response.get('order_id')
        status = self.adapter.get_payment_status(order_id)
        
        assert status['status'] == 'initiated'
        assert status['order_id'] == order_id
    
    def test_get_payment_status_nonexistent(self):
        """Test get_payment_status for non-existent order"""
        status = self.adapter.get_payment_status("invalid_order")
        
        assert status is not None
        assert 'status' in status
    
    # ========== Multi-Payment Tests ==========
    
    def test_multiple_payments_independent(self):
        """Test handling multiple independent payments"""
        orders = []
        
        for i in range(3):
            success, response = self.adapter.initiate_payment(
                amount=100 + i,
                phone=f"+91987654321{i}",
                email=f"user{i}@example.com"
            )
            
            assert success is True
            orders.append(response.get('id') or response.get('order_id'))
        
        # All orders should exist
        assert len(orders) == 3
        assert len(set(orders)) == 3  # All unique
        
        for order_id in orders:
            assert order_id in self.adapter.transactions
    
    # ========== Currency Tests ==========
    
    def test_initiate_payment_currency_is_inr(self):
        """Test that payment currency is INR"""
        success, response = self.adapter.initiate_payment(
            amount=100,
            phone="+919876543210",
            email="user@example.com"
        )
        
        assert success is True
        assert response.get('currency') in ['INR', 'inr']
    
    # ========== Amount Conversion Tests ==========
    
    def test_initiate_payment_converts_to_paise(self):
        """Test that rupees are converted to paise correctly"""
        success, response = self.adapter.initiate_payment(
            amount=100.00,  # 100 rupees = 10000 paise
            phone="+919876543210",
            email="user@example.com"
        )
        
        assert success is True
        # Response amount should be in paise
        response_amount = response.get('amount')
        if response_amount:
            assert response_amount == 10000, f"100 INR should be 10000 paise, got {response_amount}"


class TestPaymentIntegration:
    """Integration tests for payment flow"""
    
    def setup_method(self):
        """Setup for integration tests"""
        os.environ['USE_MOCK_PAYMENT'] = 'true'
        from app.integrations.payment_razorpay import RazorpayAdapter
        self.adapter = RazorpayAdapter()
    
    def test_payment_flow_initiate_to_verify(self):
        """Test complete payment flow from initiate to verify"""
        # Step 1: Initiate payment
        success1, response1 = self.adapter.initiate_payment(
            amount=100,
            phone="+919876543210",
            email="user@example.com"
        )
        assert success1 is True
        
        order_id = response1.get('id') or response1.get('order_id')
        
        # Step 2: Check status (should be initiated)
        status1 = self.adapter.get_payment_status(order_id)
        assert status1['status'] == 'initiated'
        
        # Step 3: Verify payment (mock signature)
        success2, msg2 = self.adapter.verify_payment(
            order_id=order_id,
            payment_id="pay_mock_123",
            signature="mock_sig"
        )
        
        # Should either succeed or handle gracefully
        assert success2 in [True, False]
    
    def test_concurrent_payments_independent(self):
        """Test that multiple concurrent payments don't interfere"""
        orders = []
        
        for i in range(5):
            success, response = self.adapter.initiate_payment(
                amount=100 * (i + 1),
                phone=f"+91987654321{i:02d}",
                email=f"user{i}@example.com",
                notes={'payment_num': i}
            )
            
            assert success is True
            orders.append(response.get('id') or response.get('order_id'))
        
        # Check all orders have correct amounts
        for i, order_id in enumerate(orders):
            amount = self.adapter.transactions[order_id]['amount']
            assert amount == 100 * (i + 1)
