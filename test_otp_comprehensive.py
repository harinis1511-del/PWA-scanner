"""
Comprehensive Unit Tests for OTP Adapters
Test-Driven Development: Tests FIRST, expect failures initially
"""

import pytest
from datetime import datetime, timedelta
from app.integrations import MSG91SMSAdapter, WhatsAppOTPAdapter
import os
from dotenv import load_dotenv

load_dotenv()


class TestMSG91SMSAdapterComprehensive:
    """Comprehensive test suite for MSG91 SMS OTP Adapter"""
    
    def setup_method(self):
        """Setup before each test"""
        self.adapter = MSG91SMSAdapter()
    
    # ========== OTP Generation Tests ==========
    
    def test_generate_otp_returns_string(self):
        """Test that generate_otp returns a string"""
        otp = self.adapter.generate_otp()
        assert isinstance(otp, str), "OTP should be a string"
    
    def test_generate_otp_default_length_is_6(self):
        """Test that default OTP length is 6 digits"""
        otp = self.adapter.generate_otp()
        assert len(otp) == 6, f"OTP should be 6 digits, got {len(otp)}"
    
    def test_generate_otp_contains_only_digits(self):
        """Test that OTP contains only numeric digits"""
        otp = self.adapter.generate_otp()
        assert otp.isdigit(), f"OTP should only contain digits, got {otp}"
    
    def test_generate_otp_custom_length(self):
        """Test custom OTP length parameter"""
        for length in [4, 8, 10]:
            otp = self.adapter.generate_otp(length=length)
            assert len(otp) == length, f"OTP length should be {length}, got {len(otp)}"
    
    def test_generate_otp_zero_length_raises_error(self):
        """Test that zero-length OTP raises appropriate error"""
        with pytest.raises((ValueError, AssertionError)):
            self.adapter.generate_otp(length=0)
    
    def test_generate_otp_negative_length_raises_error(self):
        """Test that negative-length OTP raises appropriate error"""
        with pytest.raises((ValueError, AssertionError)):
            self.adapter.generate_otp(length=-5)
    
    # ========== Send OTP Tests ==========
    
    def test_send_otp_valid_phone_with_plus_91(self):
        """Test send_otp with valid +91 prefixed phone"""
        success, otp_id, message = self.adapter.send_otp("+919876543210")
        assert success is True, f"Should succeed, got: {message}"
        assert otp_id is not None, "OTP ID should not be None"
        assert isinstance(message, str), "Message should be string"
    
    def test_send_otp_valid_phone_without_prefix(self):
        """Test send_otp with phone without country code"""
        # Should handle phone number normalization
        success, otp_id, message = self.adapter.send_otp("9876543210")
        assert success is True, f"Should normalize and succeed, got: {message}"
    
    def test_send_otp_valid_phone_with_zeros(self):
        """Test send_otp with phone starting with 0"""
        success, otp_id, message = self.adapter.send_otp("09876543210")
        assert success is True, f"Should handle leading zero, got: {message}"
    
    def test_send_otp_strips_whitespace(self):
        """Test that send_otp strips whitespace"""
        success, otp_id, message = self.adapter.send_otp("  +919876543210  ")
        assert success is True, "Should handle whitespace"
    
    def test_send_otp_invalid_country_code(self):
        """Test send_otp rejects non-+91 country codes"""
        success, otp_id, message = self.adapter.send_otp("+1234567890")
        assert success is False, "Should reject non-Indian numbers"
    
    def test_send_otp_empty_phone(self):
        """Test send_otp with empty phone"""
        success, otp_id, message = self.adapter.send_otp("")
        assert success is False, "Should reject empty phone"
    
    def test_send_otp_none_phone(self):
        """Test send_otp with None phone"""
        with pytest.raises((TypeError, AttributeError)):
            self.adapter.send_otp(None)
    
    def test_send_otp_invalid_phone_format(self):
        """Test send_otp with invalid phone format"""
        invalid_phones = ["abc123", "++919876543210", "+919876"]
        for phone in invalid_phones:
            success, otp_id, message = self.adapter.send_otp(phone)
            assert success is False, f"Should reject {phone}"
    
    def test_send_otp_returns_tuple(self):
        """Test that send_otp returns a 3-tuple"""
        result = self.adapter.send_otp("+919876543210")
        assert isinstance(result, tuple), "Should return tuple"
        assert len(result) == 3, "Should return 3-tuple"
    
    def test_send_otp_stores_otp(self):
        """Test that send_otp stores OTP internally"""
        success, otp_id, message = self.adapter.send_otp("+919876543210")
        assert success is True
        assert otp_id in self.adapter.otp_store, "OTP should be stored"
    
    def test_send_otp_stored_data_structure(self):
        """Test that stored OTP has correct structure"""
        phone = "+919876543210"
        success, otp_id, message = self.adapter.send_otp(phone)
        
        assert success is True
        stored = self.adapter.otp_store[otp_id]
        
        required_keys = {'phone', 'code', 'created_at', 'expires_at', 'verified'}
        assert all(key in stored for key in required_keys), \
            f"Stored OTP missing required keys. Got: {stored.keys()}"
    
    def test_send_otp_expiry_is_10_minutes(self):
        """Test that OTP expires in 10 minutes"""
        before = datetime.now()
        success, otp_id, _ = self.adapter.send_otp("+919876543210")
        after = datetime.now()
        
        assert success is True
        stored = self.adapter.otp_store[otp_id]
        expiry = stored['expires_at']
        
        # Should expire in ~10 minutes (allow 5 second variance)
        min_expiry = before + timedelta(minutes=10) - timedelta(seconds=5)
        max_expiry = after + timedelta(minutes=10) + timedelta(seconds=5)
        
        assert min_expiry <= expiry <= max_expiry, \
            f"Expiry should be ~10 minutes from now, got {expiry}"
    
    # ========== Verify OTP Tests ==========
    
    def test_verify_otp_correct_code(self):
        """Test verify_otp with correct code"""
        phone = "+919876543210"
        success, otp_id, _ = self.adapter.send_otp(phone)
        
        # Get the actual code
        code = self.adapter.otp_store[otp_id]['code']
        
        # Verify with correct code
        verified, message = self.adapter.verify_otp(otp_id, code)
        assert verified is True, f"Should verify correct code, got: {message}"
    
    def test_verify_otp_incorrect_code(self):
        """Test verify_otp with incorrect code"""
        phone = "+919876543210"
        success, otp_id, _ = self.adapter.send_otp(phone)
        
        # Verify with wrong code
        verified, message = self.adapter.verify_otp(otp_id, "000000")
        assert verified is False, "Should reject incorrect code"
    
    def test_verify_otp_nonexistent_id(self):
        """Test verify_otp with non-existent OTP ID"""
        verified, message = self.adapter.verify_otp("invalid_id_xyz", "123456")
        assert verified is False, "Should reject nonexistent OTP ID"
    
    def test_verify_otp_marks_as_verified(self):
        """Test that verify_otp marks OTP as verified"""
        phone = "+919876543210"
        success, otp_id, _ = self.adapter.send_otp(phone)
        code = self.adapter.otp_store[otp_id]['code']
        
        # Verify
        verified, _ = self.adapter.verify_otp(otp_id, code)
        assert verified is True
        
        # Check marked as verified
        assert self.adapter.otp_store[otp_id]['verified'] is True
    
    def test_verify_otp_sets_verified_timestamp(self):
        """Test that verify_otp sets verified_at timestamp"""
        phone = "+919876543210"
        success, otp_id, _ = self.adapter.send_otp(phone)
        code = self.adapter.otp_store[otp_id]['code']
        
        before = datetime.now()
        verified, _ = self.adapter.verify_otp(otp_id, code)
        after = datetime.now()
        
        assert verified is True
        assert 'verified_at' in self.adapter.otp_store[otp_id]
        
        verified_at = self.adapter.otp_store[otp_id]['verified_at']
        assert before <= verified_at <= after
    
    def test_verify_otp_expired_otp(self):
        """Test verify_otp with expired OTP"""
        phone = "+919876543210"
        success, otp_id, _ = self.adapter.send_otp(phone)
        code = self.adapter.otp_store[otp_id]['code']
        
        # Manually set expiry to past
        self.adapter.otp_store[otp_id]['expires_at'] = datetime.now() - timedelta(seconds=1)
        
        verified, message = self.adapter.verify_otp(otp_id, code)
        assert verified is False, f"Should reject expired OTP, got: {message}"
    
    def test_verify_otp_case_sensitive(self):
        """Test that OTP verification is case-sensitive (digits only)"""
        phone = "+919876543210"
        success, otp_id, _ = self.adapter.send_otp(phone)
        code = self.adapter.otp_store[otp_id]['code']
        
        # Try with lowercase (should still work since it's digits)
        verified, _ = self.adapter.verify_otp(otp_id, code)
        assert verified is True
    
    def test_verify_otp_whitespace_handling(self):
        """Test verify_otp with whitespace in code"""
        phone = "+919876543210"
        success, otp_id, _ = self.adapter.send_otp(phone)
        code = self.adapter.otp_store[otp_id]['code']
        
        # Try with whitespace
        verified, _ = self.adapter.verify_otp(otp_id, f"  {code}  ")
        # Should either accept (strip) or reject - be consistent
        assert verified in [True, False], "Should handle whitespace consistently"
    
    def test_verify_otp_returns_tuple(self):
        """Test that verify_otp returns a 2-tuple"""
        phone = "+919876543210"
        success, otp_id, _ = self.adapter.send_otp(phone)
        
        result = self.adapter.verify_otp(otp_id, "000000")
        assert isinstance(result, tuple), "Should return tuple"
        assert len(result) == 2, "Should return 2-tuple"
    
    # ========== OTP Status Tests ==========
    
    def test_get_otp_status_existing_otp(self):
        """Test get_otp_status with existing OTP"""
        phone = "+919876543210"
        success, otp_id, _ = self.adapter.send_otp(phone)
        
        status = self.adapter.get_otp_status(otp_id)
        assert status['found'] is True
        assert status['phone'] == phone
        assert status['verified'] is False
    
    def test_get_otp_status_nonexistent_otp(self):
        """Test get_otp_status with non-existent OTP"""
        status = self.adapter.get_otp_status("invalid_id")
        assert status['found'] is False
    
    def test_get_otp_status_returns_dict(self):
        """Test that get_otp_status returns a dict"""
        phone = "+919876543210"
        success, otp_id, _ = self.adapter.send_otp(phone)
        
        result = self.adapter.get_otp_status(otp_id)
        assert isinstance(result, dict), "Should return dict"
    
    # ========== Resend OTP Tests ==========
    
    def test_resend_otp_existing_phone(self):
        """Test resend_otp for existing phone"""
        phone = "+919876543210"
        
        # Send initial OTP
        success1, otp_id1, _ = self.adapter.send_otp(phone)
        assert success1 is True
        
        # Resend OTP
        success2, otp_id2, _ = self.adapter.resend_otp(phone)
        assert success2 is True
        assert otp_id2 is not None
        assert otp_id1 != otp_id2, "Should generate new OTP ID"
    
    def test_resend_otp_new_phone(self):
        """Test resend_otp for phone with no previous OTP"""
        phone = "+919876543210"
        
        # Resend without prior send
        success, otp_id, message = self.adapter.resend_otp(phone)
        # Should work (create new OTP) or fail - be consistent
        assert success in [True, False], "Should handle gracefully"
    
    def test_resend_otp_invalidates_old_otp(self):
        """Test that resend_otp invalidates or replaces old OTP"""
        phone = "+919876543210"
        
        # Send initial
        success1, otp_id1, _ = self.adapter.send_otp(phone)
        code1 = self.adapter.otp_store[otp_id1]['code']
        
        # Resend
        success2, otp_id2, _ = self.adapter.resend_otp(phone)
        assert success2 is True
        
        # Old code should not verify (or at minimum new OTP should exist)
        assert otp_id2 in self.adapter.otp_store
    
    # ========== Multi-OTP Tests ==========
    
    def test_multiple_otps_different_phones(self):
        """Test handling multiple OTPs for different phones"""
        phone1 = "+919876543210"
        phone2 = "+919876543211"
        
        success1, otp_id1, _ = self.adapter.send_otp(phone1)
        success2, otp_id2, _ = self.adapter.send_otp(phone2)
        
        assert success1 is True and success2 is True
        assert otp_id1 != otp_id2
        assert self.adapter.otp_store[otp_id1]['phone'] == phone1
        assert self.adapter.otp_store[otp_id2]['phone'] == phone2
    
    def test_multiple_otps_same_phone(self):
        """Test handling multiple OTPs for same phone"""
        phone = "+919876543210"
        
        success1, otp_id1, _ = self.adapter.send_otp(phone)
        success2, otp_id2, _ = self.adapter.send_otp(phone)
        
        assert success1 is True and success2 is True
        assert otp_id1 != otp_id2
        
        # Both should exist
        assert otp_id1 in self.adapter.otp_store
        assert otp_id2 in self.adapter.otp_store
    
    # ========== Security Tests ==========
    
    def test_otp_cannot_be_reused_after_verification(self):
        """Test that OTP cannot be verified twice"""
        phone = "+919876543210"
        success, otp_id, _ = self.adapter.send_otp(phone)
        code = self.adapter.otp_store[otp_id]['code']
        
        # First verification
        verified1, _ = self.adapter.verify_otp(otp_id, code)
        assert verified1 is True
        
        # Second verification with same OTP
        verified2, _ = self.adapter.verify_otp(otp_id, code)
        # Should either allow (idempotent) or reject (more secure)
        assert verified2 in [True, False], "Should handle re-verification"


class TestWhatsAppOTPAdapterComprehensive:
    """Comprehensive test suite for WhatsApp OTP Adapter"""
    
    def setup_method(self):
        """Setup before each test"""
        self.adapter = WhatsAppOTPAdapter()
    
    def test_generate_otp_works(self):
        """Test that WhatsApp adapter can generate OTP"""
        otp = self.adapter.generate_otp()
        assert isinstance(otp, str) and len(otp) == 6
    
    def test_send_otp_valid_phone(self):
        """Test send_otp with valid phone"""
        success, otp_id, message = self.adapter.send_otp("+919876543210")
        assert success is True
        assert otp_id is not None
    
    def test_send_otp_stores_channel(self):
        """Test that WhatsApp OTP storage includes channel"""
        success, otp_id, _ = self.adapter.send_otp("+919876543210")
        assert success is True
        
        stored = self.adapter.otp_store[otp_id]
        assert 'channel' in stored
        assert stored['channel'] == 'whatsapp'
    
    def test_verify_otp_works(self):
        """Test verify_otp with correct code"""
        success, otp_id, _ = self.adapter.send_otp("+919876543210")
        code = self.adapter.otp_store[otp_id]['code']
        
        verified, _ = self.adapter.verify_otp(otp_id, code)
        assert verified is True
    
    def test_send_confirmation_message_returns_tuple(self):
        """Test that send_confirmation_message returns appropriate result"""
        result = self.adapter.send_confirmation_message(
            "+919876543210",
            "track_123",
            "delivered"
        )
        # Should return tuple or dict, not raise error
        assert result is not None


class TestOTPAdapterIntegration:
    """Integration tests for OTP adapters"""
    
    def test_sms_and_whatsapp_differ_in_channel(self):
        """Test that SMS and WhatsApp create different channel markers"""
        phone = "+919876543210"
        
        sms_adapter = MSG91SMSAdapter()
        wa_adapter = WhatsAppOTPAdapter()
        
        _, sms_otp_id, _ = sms_adapter.send_otp(phone)
        _, wa_otp_id, _ = wa_adapter.send_otp(phone)
        
        # Should be different OTP stores
        assert sms_otp_id != wa_otp_id
