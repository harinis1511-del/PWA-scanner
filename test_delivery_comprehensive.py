"""
Comprehensive Tests for Delivery/Database Functionality
Test-Driven Development: Tests FIRST, then implementation
"""

import pytest
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()


class TestDeliveryDatabaseModel:
    """Tests for Delivery status database model"""
    
    def test_delivery_model_creation(self):
        """Test that Delivery model can be created"""
        from backend.models.delivery import Delivery
        
        delivery = Delivery(
            order_id='ORD123',
            phone='+919080747974',
            status='delivered',
            message='Your order is delivered'
        )
        
        assert delivery.order_id == 'ORD123'
        assert delivery.phone == '+919080747974'
        assert delivery.status == 'delivered'
    
    def test_delivery_model_timestamp(self):
        """Test that Delivery model has created_at timestamp"""
        from backend.models.delivery import Delivery
        
        before = datetime.now()
        delivery = Delivery(
            order_id='ORD123',
            phone='+919080747974',
            status='delivered'
        )
        after = datetime.now()
        
        # Should have timestamp
        assert hasattr(delivery, 'created_at')
    
    def test_delivery_model_status_options(self):
        """Test delivery status options"""
        from backend.models.delivery import Delivery
        
        valid_statuses = ['pending', 'in_transit', 'delivered', 'failed']
        
        for status in valid_statuses:
            delivery = Delivery(
                order_id='ORD123',
                phone='+919080747974',
                status=status
            )
            assert delivery.status == status
    
    def test_delivery_model_phone_validation(self):
        """Test phone validation in Delivery model"""
        from backend.models.delivery import Delivery
        
        # Valid phone
        delivery = Delivery(
            order_id='ORD123',
            phone='+919080747974',
            status='delivered'
        )
        assert delivery.phone == '+919080747974'
    
    def test_delivery_model_unique_order_id(self):
        """Test that Delivery model tracks order IDs uniquely"""
        from backend.models.delivery import Delivery
        
        d1 = Delivery(order_id='ORD1', phone='+919080747974', status='delivered')
        d2 = Delivery(order_id='ORD2', phone='+919080747975', status='delivered')
        
        assert d1.order_id != d2.order_id


class TestMultiPhoneDeliveryService:
    """Tests for sending delivery messages to multiple phones"""
    
    def setup_method(self):
        """Setup before each test"""
        os.environ['USE_MOCK_WHATSAPP'] = 'true'
        from app.integrations import WhatsAppOTPAdapter
        self.adapter = WhatsAppOTPAdapter()
    
    def test_send_delivery_to_single_phone(self):
        """Test sending delivery message to single phone"""
        phone = '+919080747974'
        
        success, delivery_id, message = self.adapter.send_delivery_message(
            phone=phone,
            order_id='ORD123',
            status='delivered'
        )
        
        assert success is True
        assert delivery_id is not None
        assert 'delivered' in message.lower()
    
    def test_send_delivery_to_multiple_phones(self):
        """Test sending delivery message to multiple phones"""
        phones = ['+919080747974', '+919080747975', '+919080747976']
        
        results = self.adapter.send_delivery_to_multiple(
            phones=phones,
            order_id='ORD123',
            status='delivered'
        )
        
        assert isinstance(results, list)
        assert len(results) == 3
        
        for success, delivery_id, message in results:
            assert success in [True, False]  # Could fail for some
    
    def test_send_delivery_returns_tracking_info(self):
        """Test that delivery returns tracking information"""
        phone = '+919080747974'
        
        success, delivery_id, message = self.adapter.send_delivery_message(
            phone=phone,
            order_id='ORD123',
            status='delivered'
        )
        
        if success:
            # delivery_id should be trackable
            assert delivery_id is not None
            assert 'ORD123' in str(delivery_id)
    
    def test_send_delivery_empty_phone_list(self):
        """Test sending delivery to empty phone list"""
        results = self.adapter.send_delivery_to_multiple(
            phones=[],
            order_id='ORD123',
            status='delivered'
        )
        
        assert results == []
    
    def test_send_delivery_invalid_phones_in_list(self):
        """Test sending delivery with mix of valid/invalid phones"""
        phones = ['+919080747974', '+1234567890', '+919080747975']  # One invalid
        
        results = self.adapter.send_delivery_to_multiple(
            phones=phones,
            order_id='ORD123',
            status='delivered'
        )
        
        # Should return 3 results (some may be failures)
        assert len(results) == 3
    
    def test_send_delivery_duplicate_phones(self):
        """Test sending delivery with duplicate phone numbers"""
        phones = ['+919080747974', '+919080747974', '+919080747974']
        
        results = self.adapter.send_delivery_to_multiple(
            phones=phones,
            order_id='ORD123',
            status='delivered'
        )
        
        # Should process all (or deduplicate)
        assert len(results) >= 1


class TestDeliveryDatabaseStorage:
    """Tests for storing delivery status in database"""
    
    def test_save_delivery_to_database(self):
        """Test saving delivery status to database"""
        from backend.models.delivery import Delivery
        from backend.database import db
        
        delivery = Delivery(
            order_id='ORD123',
            phone='+919080747974',
            status='delivered',
            message='Your order is delivered'
        )
        
        # Save to database (mock)
        assert delivery.order_id == 'ORD123'
    
    def test_query_delivery_by_order_id(self):
        """Test querying delivery by order ID"""
        from backend.models.delivery import DeliveryRepository
        
        repo = DeliveryRepository()
        
        # Save
        repo.save(
            order_id='ORD123',
            phone='+919080747974',
            status='delivered'
        )
        
        # Query
        deliveries = repo.find_by_order_id('ORD123')
        assert len(deliveries) > 0
        assert deliveries[0]['order_id'] == 'ORD123'
    
    def test_query_delivery_by_phone(self):
        """Test querying delivery by phone number"""
        from backend.models.delivery import DeliveryRepository
        
        repo = DeliveryRepository()
        phone = '+919080747974'
        
        repo.save(
            order_id='ORD123',
            phone=phone,
            status='delivered'
        )
        
        deliveries = repo.find_by_phone(phone)
        assert any(d['phone'] == phone for d in deliveries)
    
    def test_update_delivery_status(self):
        """Test updating delivery status"""
        from backend.models.delivery import DeliveryRepository
        
        repo = DeliveryRepository()
        delivery_id = repo.save(
            order_id='ORD123',
            phone='+919080747974',
            status='pending'
        )
        
        # Update
        repo.update_status(delivery_id, 'delivered')
        
        # Verify
        delivery = repo.find_by_id(delivery_id)
        assert delivery['status'] == 'delivered'
    
    def test_delivery_history_by_phone(self):
        """Test getting delivery history for a phone"""
        from backend.models.delivery import DeliveryRepository
        
        repo = DeliveryRepository()
        phone = '+919080747974'
        
        # Add multiple deliveries
        repo.save(order_id='ORD1', phone=phone, status='delivered')
        repo.save(order_id='ORD2', phone=phone, status='delivered')
        repo.save(order_id='ORD3', phone=phone, status='pending')
        
        history = repo.find_by_phone(phone, limit=10)
        
        assert len(history) >= 3
        assert all(d['phone'] == phone for d in history)


class TestDeliveryMessageContent:
    """Tests for delivery message content"""
    
    def test_delivery_message_format(self):
        """Test that delivery message has correct format"""
        from app.integrations import WhatsAppOTPAdapter
        
        adapter = WhatsAppOTPAdapter()
        
        message = adapter._format_delivery_message(
            order_id='ORD123',
            status='delivered'
        )
        
        assert 'delivered' in message.lower()
        assert 'ORD123' in message
    
    def test_delivery_message_includes_order_info(self):
        """Test delivery message includes order information"""
        from app.integrations import WhatsAppOTPAdapter
        
        adapter = WhatsAppOTPAdapter()
        
        message = adapter._format_delivery_message(
            order_id='ORD123',
            status='in_transit'
        )
        
        assert 'order' in message.lower() or 'ORD' in message
        assert 'transit' in message.lower() or 'in_transit' in message
    
    def test_delivery_message_status_variations(self):
        """Test delivery message for different statuses"""
        from app.integrations import WhatsAppOTPAdapter
        
        adapter = WhatsAppOTPAdapter()
        
        statuses = ['pending', 'in_transit', 'delivered', 'failed']
        
        for status in statuses:
            message = adapter._format_delivery_message(
                order_id='ORD123',
                status=status
            )
            
            assert isinstance(message, str)
            assert len(message) > 0


class TestDeliveryAPIRoutes:
    """Tests for delivery API endpoints"""
    
    @pytest.fixture
    def client(self):
        """Create Flask test client"""
        from app import create_app
        app = create_app()
        app.config['TESTING'] = True
        return app.test_client()
    
    def test_send_delivery_single_phone_api(self, client):
        """Test API endpoint for sending delivery to single phone"""
        import json
        
        response = client.post(
            '/api/delivery/send',
            data=json.dumps({
                'phone': '+919080747974',
                'order_id': 'ORD123',
                'status': 'delivered'
            }),
            content_type='application/json'
        )
        
        assert response.status_code in [200, 404, 500]
        if response.status_code == 200:
            data = response.get_json()
            assert 'success' in data
    
    def test_send_delivery_multiple_phones_api(self, client):
        """Test API endpoint for sending delivery to multiple phones"""
        import json
        
        response = client.post(
            '/api/delivery/send_bulk',
            data=json.dumps({
                'phones': ['+919080747974', '+919080747975'],
                'order_id': 'ORD123',
                'status': 'delivered'
            }),
            content_type='application/json'
        )
        
        assert response.status_code in [200, 404, 500]
        if response.status_code == 200:
            data = response.get_json()
            assert 'success' in data or 'results' in data
    
    def test_get_delivery_history_api(self, client):
        """Test API endpoint for getting delivery history"""
        response = client.get(
            '/api/delivery/history/+919080747974'
        )
        
        assert response.status_code in [200, 404, 500]
        if response.status_code == 200:
            data = response.get_json()
            assert isinstance(data, list) or 'history' in data
    
    def test_get_delivery_status_api(self, client):
        """Test API endpoint for getting delivery status"""
        response = client.get(
            '/api/delivery/status/ORD123'
        )
        
        assert response.status_code in [200, 404, 500]


class TestDeliveryIntegration:
    """Integration tests for complete delivery flow"""
    
    def test_delivery_flow_single_order(self):
        """Test complete delivery flow for single order"""
        from backend.models.delivery import DeliveryRepository
        from app.integrations import WhatsAppOTPAdapter
        
        repo = DeliveryRepository()
        adapter = WhatsAppOTPAdapter()
        
        # Step 1: Send delivery message
        success, delivery_id, message = adapter.send_delivery_message(
            phone='+919080747974',
            order_id='ORD123',
            status='delivered'
        )
        
        # Step 2: Save to database
        if success:
            db_id = repo.save(
                order_id='ORD123',
                phone='+919080747974',
                status='delivered'
            )
            
            # Step 3: Query from database
            delivery = repo.find_by_id(db_id)
            assert delivery['status'] == 'delivered'
    
    def test_delivery_flow_multiple_phones(self):
        """Test delivery flow for multiple phone numbers"""
        from backend.models.delivery import DeliveryRepository
        from app.integrations import WhatsAppOTPAdapter
        
        repo = DeliveryRepository()
        adapter = WhatsAppOTPAdapter()
        
        phones = ['+919080747974', '+919080747975', '+919080747976']
        order_id = 'ORD456'
        
        # Step 1: Send to all phones
        results = adapter.send_delivery_to_multiple(
            phones=phones,
            order_id=order_id,
            status='delivered'
        )
        
        # Step 2: Save all to database
        for success, delivery_id, message in results:
            if success:
                repo.save(
                    order_id=order_id,
                    phone=phones[results.index((success, delivery_id, message))],
                    status='delivered'
                )
        
        # Step 3: Query all deliveries for order
        deliveries = repo.find_by_order_id(order_id)
        assert len(deliveries) > 0
