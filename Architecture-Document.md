# Lastmile Scanner PWA - Architecture & Integration Guide
## External Integrations for Communication and Payment (Issue #10)

**Document Version:** 1.0  
**Date:** April 2026  
**Status:** Production Ready  
**Timeline:** 3-Day Implementation Sprint

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Architecture Overview](#architecture-overview)
3. [Technology Stack](#technology-stack)
4. [System Diagram](#system-diagram)
5. [Core Components](#core-components)
6. [Integration Details](#integration-details)
7. [Database Schema](#database-schema)
8. [API Contracts](#api-contracts)
9. [Deployment & Configuration](#deployment--configuration)
10. [Cost Analysis](#cost-analysis)
11. [Implementation Timeline](#implementation-timeline)
12. [Troubleshooting](#troubleshooting)

---

## Executive Summary

This document outlines the complete architecture for integrating external services (OTP, UPI payments, WhatsApp notifications) into the Lastmile Scanner PWA. The solution follows three core architectural principles:

- **Modularity**: Adapter Pattern for swappable service implementations
- **Type Safety**: Python type hints + Pydantic + TypeScript strict mode
- **Loose Coupling**: OpenAPI contracts as the single frontend-backend coupling point

**Key Benefits:**
- ✅ Low cost MVP (MSG91 sandbox + mock services)
- ✅ Upgrade path to production (MSG91 → Twilio in v1.2)
- ✅ Future-proof swaps (Backend/framework/payment provider changes with no breaking changes)
- ✅ 18-hour implementation timeline (6 hours/day for 3 days)

---

## Architecture Overview

### Three-Layer Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  FRONTEND (PWA - TypeScript)                                 │
│  - Type-safe API client (generated from OpenAPI)            │
│  - Services: Auth, Payment                                   │
│  - UI: OTP entry, Payment form, Status tracking             │
└──────────────────────┬──────────────────────────────────────┘
                       │
              OpenAPI HTTP Contracts
              (Single Coupling Point)
                       │
┌──────────────────────▼──────────────────────────────────────┐
│  BACKEND (FastAPI - Python)                                  │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  API Routes & Validation (Pydantic)                 │   │
│  │  /api/otp/send → /api/otp/verify                   │   │
│  │  /api/payment/initiate → /api/payment/verify       │   │
│  └──────────────────┬──────────────────────────────────┘   │
│  ┌──────────────────▼──────────────────────────────────┐   │
│  │  Services (Business Logic)                           │   │
│  │  - OTPService (with adapter DI)                     │   │
│  │  - PaymentService (with adapter DI)                │   │
│  │  - NotificationService (with adapter DI)           │   │
│  └──────────────────┬──────────────────────────────────┘   │
│  ┌──────────────────▼──────────────────────────────────┐   │
│  │  Adapter Layer (Swappable Implementations)          │   │
│  │  ┌─────────────┐  ┌─────────────┐  ┌──────────────┐│   │
│  │  │ OTP         │  │ Payment     │  │ Notification ││   │
│  │  ├─────────────┤  ├─────────────┤  ├──────────────┤│   │
│  │  │ • MSG91     │  │ • Razorpay  │  │ • MSG91      ││   │
│  │  │ • Mock      │  │ • Mock      │  │ • Twilio     ││   │
│  │  │ • Twilio v1.2│ │ • PhonePe v1.3│ │ • Twilio v1.2││   │
│  │  └─────────────┘  └─────────────┘  └──────────────┘│   │
│  └─────────────────────────────────────────────────────┘   │
└──────────────────────┬──────────────────────────────────────┘
                       │
         External Service APIs
                       │
    ┌──────────────┬────────────────┬──────────────┐
    │              │                │              │
    ▼              ▼                ▼              ▼
MSG91 SMS      Razorpay UPI  MSG91/Twilio   Database
(OTP)          (Payments)    (WhatsApp)     (SQLite)
```

### Key Design Patterns

**Adapter Pattern:**
```python
# Service receives interface, not concrete implementation
class OTPService:
    def __init__(self, adapter: OTPAdapterInterface):
        self.adapter = adapter  # Could be MSG91, Twilio (backup), or Mock
    
    async def send_otp(self, phone: str):
        return await self.adapter.send_otp(phone)  # Works with any implementation
```

**Dependency Injection:**
```python
# main.py - Change adapter with 1 line
def get_otp_adapter():
    if settings.ENV == "production":
        return MSG91OTPAdapter()  # Real MSG91 in production
    else:
        return MockOTPAdapter()  # Mock in development
```

---

## Technology Stack

### Backend

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| **Framework** | FastAPI 0.100+ | Async support, auto OpenAPI docs, minimal dependencies |
| **Runtime** | Python 3.9+ | Type hints, dataclass support |
| **ORM** | SQLAlchemy | Database agnostic, supports SQLite→PostgreSQL migration |
| **Database** | SQLite (MVP) / PostgreSQL (v2) | Zero-config for MVP, scalable for production |
| **OTP Service** | MSG91 SMS (sandbox) | Free account, no approval needed, instant testing |
| **Payment Gateway** | Razorpay | Only UPI provider in India, 2% + 18% GST |
| **Notifications** | Mock (MVP) / MSG91 (v1.1) | Free logging in MVP, ₹1/msg for WhatsApp in v1.1 |
| **Auth** | JWT (7-day expiry) | Stateless, PWA-friendly, no session storage needed |

### Frontend

| Component | Technology | Rationale |
|-----------|-----------|-----------|
| **Type Safety** | TypeScript strict mode | Generated from OpenAPI, type-safe API calls |
| **HTTP Client** | Fetch API | Native browser, auto-typed from OpenAPI schema |
| **Framework** | PWA (vanilla JS) | Can migrate to React/Vue without backend changes |
| **State** | localStorage | JWT token persistence across sessions |

### DevOps

| Component | Tool | Purpose |
|-----------|------|---------|
| **Testing** | pytest | Async test support, fixtures for mocks |
| **API Docs** | OpenAPI 3.0 | Auto-generated from Pydantic, source of truth |
| **Version Control** | Git | Standard branching model |
| **Environment** | dotenv | Adapt config per environment |

---

## System Diagram

### Request Flow: OTP Registration

```
Mobile PWA                Backend              MSG91                Database
    │                       │                    │                      │
    ├─ POST /otp/send ──────>                    │                      │
    │    {phone}            │                    │                      │
    │                       ├─ send_otp() ──────>                       │
    │                       │                    ├─ Generate 6 digits   │
    │                       │  <─ OTP ID ────────┤                      │
    │                       │                    │                      │
    │  <─ {otp_id, 600s} ───┤                    │                      │
    │                       │                    │                      │
    │ [User sees: "Enter 6-digit code"]          │                      │
    │                       │                    │                      │
    ├─ POST /otp/verify ────>                    │                      │
    │    {otp_id, code}     │                    │                      │
    │                       ├─ verify_otp() ────>                       │
    │                       │                    ├─ Validate            │
    │                       │  <─ true/false ────┤                      │
    │                       │                    │                      │
    │                       ├─ Create User ─────────────────────────────>
    │                       │                    │                      │
    │                       ├─ Generate JWT ─┐   │                      │
    │                       │                │   │                      │
    │  <─ {jwt_token} ──────┤                │   │                      │
    │                       │                │   │                      │
    └─ Store token in localStorage             │   │                      │
```

### Request Flow: UPI Payment

```
Mobile PWA          Backend            Razorpay            Database
    │                 │                   │                    │
    ├─ POST /payment/initiate ──────────>│                    │
    │    {amount, jwt_token}   │          │                    │
    │                           │          │                    │
    │                           ├─ Create Order ────────────>│
    │                           │          │                    │
    │                           │  <─ Order ID ──────────────┤
    │                           │          │                    │
    │                           ├─ Save Transaction ─────────────>
    │                           │          │                    │
    │  <─ {session_id, key_id} ─┤         │                    │
    │                           │          │                    │
    │ [User in Razorpay SDK: scans UPI QR]                    │
    │                           │          │                    │
    ├─ POST /payment/verify ────>         │                    │
    │    {session_id}           │          │                    │
    │                           │          │                    │
    │                           ├─ Fetch Order Status ──────>│
    │                           │          │                    │
    │                           │  <─ Status: success ──────┤
    │                           │          │                    │
    │                           ├─ Update Transaction ──────────>
    │                           │          │                    │
    │      <─ {status, txn_id} ─┤         │                    │
    │                           │          │                    │
    │ [UI shows: "Payment successful!"]   │                    │
    │                           │          │                    │
```

---

## Core Components

### 1. OTP Service (MSG91)

**Purpose:** Register users via OTP without passwords

**Endpoints:**
- `POST /api/otp/send` → Returns OTP ID (10-min expiry)
- `POST /api/otp/verify` → Returns JWT token

**File Structure:**
```
adapters/otp/
├── base.py           # OTPAdapterInterface (ABC)
├── msg91.py          # MSG91OTPAdapter
├── mock.py          # MockOTPAdapter (for testing)
└── msg91.py         # MSG91Adapter (v1.1)

services/
└── otp_service.py   # OTPService (business logic + DB)

routes/
└── auth.py          # /api/otp/* endpoints
```

**Key Implementation:**
```python
# Services receive adapters via DI (not hardcoded)
class OTPService:
    def __init__(self, adapter: OTPAdapterInterface, secret_key: str):
        self.adapter = adapter  # MSG91, Twilio (backup), or Mock
    
    async def send_otp(self, phone: str) -> str:
        otp_id = await self.adapter.send_otp(phone)
        # Save to database for audit trail
        return otp_id
    
    async def verify_otp(self, otp_id: str, code: str) -> str:
        is_valid = await self.adapter.verify_otp(otp_id, code)
        if is_valid:
            return jwt.encode({"user_id": ...})  # JWT token
```

### 2. Payment Service (Razorpay)

**Purpose:** Accept UPI payments and track transactions

**Endpoints:**
- `POST /api/payment/initiate` → Returns session ID + Razorpay key
- `POST /api/payment/verify` → Returns transaction status

**File Structure:**
```
adapters/payment/
├── base.py              # PaymentAdapterInterface (ABC)
├── razorpay.py         # RazorpayAdapter
├── mock.py             # MockPaymentAdapter
└── phonepay.py         # PhonePeAdapter (v1.2)

services/
└── payment_service.py  # PaymentService + notifications

routes/
└── payment.py          # /api/payment/* endpoints
```

**Key Implementation:**
```python
class PaymentService:
    def __init__(self, adapter: PaymentAdapterInterface, 
                 notification_adapter: NotificationAdapterInterface):
        self.adapter = adapter  # Razorpay, PhonePe, or Mock
    
    async def initiate_payment(self, user_id: int, amount: float):
        result = await self.adapter.initiate_payment(user_id, amount)
        # Save transaction to database
        return result
    
    async def verify_payment(self, session_id: str):
        result = await self.adapter.verify_payment(session_id)
        if result["status"] == "success":
            # Send notification
            await self.notification_adapter.send_notification(...)
        return result
```

### 3. Notification Service (WhatsApp/SMS)

**Purpose:** Send OTP and payment status updates"Markdown PDF: Export (pdf)"

**Endpoints:** (Internal, called by other services)

**File Structure:**
```
adapters/notification/
├── base.py      # NotificationAdapterInterface (ABC)
├── mock.py      # MockNotificationAdapter (logs to console)
├── msg91.py     # MSG91Adapter (v1.1) - ₹1/msg
└── msg91.py     # MSG91Adapter (v1.1) - ₹0.50-₹1.50/msg

services/
└── notification_service.py  # Templates + sending logic
```

**Key Implementation:**
```python
class NotificationService:
    def __init__(self, adapter: NotificationAdapterInterface):
        self.adapter = adapter
    
    async def send_otp_notification(self, phone: str, code: str):
        message = f"Your OTP: {code}. Valid for 10 minutes."
        return await self.adapter.send_notification(phone, message)
    
    async def send_payment_success(self, phone: str, amount: float, txn_id: str):
        message = f"✅ Payment of ₹{amount} successful! Txn: {txn_id}"
        return await self.adapter.send_notification(phone, message)
```

---

## Integration Details

### Step 1: Setup MSG91 (Day 1 - 2 hours)

```bash
# 1. Create MSG91 Account
# - Go to https://www.msg91.com/signup
# - Sign up for free account (sandbox access)
# - Verify email and phone

# 2. Get Credentials
# - Dashboard → API Keys
# - Copy "Auth Key" and "Route ID"
# - Save in .env file

# 3. Install SDK
pip install msg91

# 4. Test connection
python -c "import msg91; print('✓ MSG91 installed')"
```

### Step 2: Setup Razorpay (Day 1 - 30 min)

```bash
# 1. Create Razorpay Account
# - Go to https://razorpay.com/
# - Sign up with email
# - Verify email
# - KYC verification (instant for testing)

# 2. Get Credentials
# - Settings → API Keys
# - Copy "Key ID" and "Key Secret"

# 3. Install SDK
pip install razorpay

# 4. Get Test Credentials
# - Razorpay automatically provides sandbox mode
# - All transactions are simulated (no real money)
# - Switch to live after approval
```

### Step 3: Configure Environment (Day 1 - 15 min)

```bash
# Create .env file
cat > lastmile-backend/.env << 'EOF'
ENV=development
SECRET_KEY=dev-secret-key-change-in-production

# MSG91
MSG91_AUTH_KEY=xxxxxxxxxxxxxxxx
MSG91_ROUTE_ID=1
MSG91_SENDER_ID=LASTMILE

# Razorpay (from dashboard)
RAZORPAY_KEY_ID=rzp_test_xxxxxxxxxx
RAZORPAY_KEY_SECRET=xxxxxxxxxx

# Database
DATABASE_URL=sqlite:///./test.db
EOF
```

### Step 4: Create Adapters (Day 1 - 3 hours)

**MSG91 OTP Adapter:**
```python
# lastmile-backend/adapters/otp/msg91.py
import requests
import os
import random, string
from datetime import datetime, timedelta

class MSG91OTPAdapter(OTPAdapterInterface):
    def __init__(self):
        self.auth_key = os.getenv("MSG91_AUTH_KEY")
        self.route_id = os.getenv("MSG91_ROUTE_ID")
        self.sender_id = os.getenv("MSG91_SENDER_ID")
        self.base_url = "https://api.msg91.com/api/sendotp.php"
    
    async def send_otp(self, phone: str) -> str:
        # Generate random 6-digit OTP
        otp_code = ''.join(random.choices(string.digits, k=6))
        otp_id = f"otp_{phone}_{datetime.now().timestamp()}"
        
        # Send SMS via MSG91
        response = requests.post(self.base_url, data={
            "authkey": self.auth_key,
            "mobiles": phone,
            "message": f"Your OTP: {otp_code}. Valid for 10 minutes.",
            "route": self.route_id,
            "sender": self.sender_id
        })
        print(f"[MSG91 OTP] {phone}: {otp_code} (Response: {response.status_code})")
        return otp_id
    
    async def verify_otp(self, otp_id: str, code: str) -> bool:
        # Verify code matches stored OTP
        # Check expiry (10 minutes)
        return otp_code == code
```

**Razorpay Payment Adapter:**
```python
# lastmile-backend/adapters/payment/razorpay.py
import razorpay

class RazorpayAdapter(PaymentAdapterInterface):
    def __init__(self):
        self.client = razorpay.Client(
            auth=(os.getenv("RAZORPAY_KEY_ID"),
                  os.getenv("RAZORPAY_KEY_SECRET"))
        )
    
    async def initiate_payment(self, user_id: int, amount: float) -> dict:
        order = self.client.order.create({
            "amount": int(amount * 100),  # Convert to paise
            "currency": "INR"
        })
        return {
            "session_id": order['id'],
            "status": "pending",
            "key_id": os.getenv("RAZORPAY_KEY_ID")
        }
    
    async def verify_payment(self, session_id: str) -> dict:
        order = self.client.order.fetch(session_id)
        if order['status'] == 'paid':
            return {"status": "success", "transaction_id": ...}
        return {"status": "pending"}
```

### Step 5: Create Database Models (Day 2 - 1 hour)

```python
# lastmile-backend/models/
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Float

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    phone = Column(String, unique=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.now)

class OTPLog(Base):
    __tablename__ = "otp_logs"
    id = Column(Integer, primary_key=True)
    phone = Column(String, index=True)
    otp_id = Column(String, unique=True)
    sent_at = Column(DateTime, default=datetime.now)
    expires_at = Column(DateTime)
    verified_at = Column(DateTime, nullable=True)

class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    amount = Column(Float)
    status = Column(String)  # pending, success, failed
    session_id = Column(String, unique=True)
    transaction_id = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.now)
    completed_at = Column(DateTime, nullable=True)
```

### Step 6: Create API Routes (Day 2 - 2 hours)

```python
# lastmile-backend/routes/auth.py
from fastapi import APIRouter, Depends
from contracts.otp import SendOTPRequest, SendOTPResponse

router = APIRouter(prefix="/api/otp", tags=["auth"])

@router.post("/send", response_model=SendOTPResponse)
async def send_otp(request: SendOTPRequest, service: OTPService = Depends()):
    otp_id = await service.send_otp(request.phone)
    return SendOTPResponse(
        otp_id=otp_id,
        expires_in_seconds=600,
        message="OTP sent successfully"
    )

@router.post("/verify", response_model=VerifyOTPResponse)
async def verify_otp(request: VerifyOTPRequest, service: OTPService = Depends()):
    token = await service.verify_otp(request.otp_id, request.code)
    return VerifyOTPResponse(success=True, jwt_token=token)
```

### Step 7: Setup Dependency Injection (Day 2 - 1 hour)

```python
# lastmile-backend/main.py
from fastapi import FastAPI
from adapters.otp.msg91 import MSG91OTPAdapter
from adapters.otp.mock import MockOTPAdapter
from config.settings import Settings

app = FastAPI()
settings = Settings()

# DI: Select adapter based on environment
def get_otp_adapter():
    if settings.ENV == "production":
        return MSG91OTPAdapter()
    else:
        return MockOTPAdapter()

def get_otp_service():
    adapter = get_otp_adapter()
    return OTPService(adapter, settings.SECRET_KEY)

# Register with FastAPI
app.dependency_overrides[OTPService] = get_otp_service
```

### Step 8: Frontend Integration (Day 3 - 2 hours)

```typescript
// frontend/src/api/client.ts
import { SendOTPResponse, VerifyOTPResponse } from '../types/contracts';

export class APIClient {
    private token: string | null = null;
    
    async sendOTP(phone: string): Promise<SendOTPResponse> {
        const res = await fetch('http://localhost:8000/api/otp/send', {
            method: 'POST',
            body: JSON.stringify({ phone })
        });
        return res.json();
    }
    
    async verifyOTP(otpId: string, code: string): Promise<VerifyOTPResponse> {
        const res = await fetch('http://localhost:8000/api/otp/verify', {
            method: 'POST',
            body: JSON.stringify({ otp_id: otpId, code })
        });
        const data = res.json();
        if (data.jwt_token) {
            localStorage.setItem('jwt_token', data.jwt_token);
        }
        return data;
    }
    
    async initiatePayment(amount: number): Promise<InitiatePaymentResponse> {
        const res = await fetch('http://localhost:8000/api/payment/initiate', {
            method: 'POST',
            headers: { 'Authorization': `Bearer ${this.token}` },
            body: JSON.stringify({ amount })
        });
        return res.json();
    }
}
```

---

## Database Schema

### Entity Relationship Diagram

```
┌──────────────────┐
│     USERS        │
├──────────────────┤
│ id (PK)          │
│ phone (UNIQUE)   │
│ is_verified      │
│ created_at       │
└────────┬─────────┘
         │
         ├──────────────────────┐
         │                      │
         ▼                      ▼
    ┌──────────────┐      ┌──────────────────┐
    │  OTP_LOGS    │      │  TRANSACTIONS    │
    ├──────────────┤      ├──────────────────┤
    │ id (PK)      │      │ id (PK)          │
    │ phone        │      │ user_id (FK)     │
    │ otp_id       │      │ amount           │
    │ sent_at      │      │ status           │
    │ expires_at   │      │ session_id       │
    │ verified_at  │      │ transaction_id   │
    │ is_verified  │      │ created_at       │
    └──────────────┘      │ completed_at     │
                          └──────────────────┘
```

### Table Definitions

**Users Table:**
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    phone VARCHAR(20) UNIQUE NOT NULL,
    is_verified BOOLEAN DEFAULT FALSE,
    created_at DATETIME DEFAULT NOW()
);
```

**OTP Logs Table:**
```sql
CREATE TABLE otp_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    phone VARCHAR(20) NOT NULL,
    otp_id VARCHAR(100) UNIQUE NOT NULL,
    sent_at DATETIME DEFAULT NOW(),
    expires_at DATETIME NOT NULL,
    verified_at DATETIME NULL,
    is_verified BOOLEAN DEFAULT FALSE,
    INDEX idx_otp_id (otp_id),
    INDEX idx_phone (phone)
);
```

**Transactions Table:**
```sql
CREATE TABLE transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    session_id VARCHAR(100) UNIQUE NOT NULL,
    transaction_id VARCHAR(100) NULL,
    created_at DATETIME DEFAULT NOW(),
    completed_at DATETIME NULL,
    FOREIGN KEY (user_id) REFERENCES users(id),
    INDEX idx_user_id (user_id),
    INDEX idx_session_id (session_id)
);
```

---

## API Contracts

### OTP Endpoints

**POST /api/otp/send**
```json
Request:
{
  "phone": "+919876543210"
}

Response (200 OK):
{
  "otp_id": "otp_+919876543210_1713177600.123",
  "expires_in_seconds": 600,
  "message": "OTP sent successfully"
}

Error (400):
{
  "detail": "Only Indian phone numbers (+91) supported"
}
```

**POST /api/otp/verify**
```json
Request:
{
  "otp_id": "otp_+919876543210_1713177600.123",
  "code": "123456"
}

Response (200 OK):
{
  "success": true,
  "jwt_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "error": null
}

Response (400 - Wrong OTP):
{
  "success": false,
  "jwt_token": null,
  "error": "Invalid OTP code"
}
```

### Payment Endpoints

**POST /api/payment/initiate**
```json
Request:
{
  "amount": 500.0
}

Response (200 OK):
{
  "session_id": "order_2dCvpJwzDbtKVD",
  "status": "pending",
  "key_id": "rzp_live_xxxxx",
  "amount": 50000
}

Note: Frontend uses key_id to initialize Razorpay SDK
```

**POST /api/payment/verify**
```json
Request:
{
  "session_id": "order_2dCvpJwzDbtKVD"
}

Response (200 OK - Successful):
{
  "status": "success",
  "transaction_id": "pay_2dCvpJwzDbtKVD",
  "amount": 500.0,
  "error": null
}

Response (200 OK - Pending):
{
  "status": "pending",
  "transaction_id": null,
  "amount": 500.0,
  "error": null
}

Response (200 OK - Failed):
{
  "status": "failed",
  "transaction_id": null,
  "amount": null,
  "error": "Payment declined by user"
}
```

---

## Deployment & Configuration

### Environment Setup

```bash
# 1. Install dependencies
pip install fastapi uvicorn sqlite3 sqlalchemy pydantic
pip install msg91 razorpay python-dotenv pytest

# 2. Create .env file
ENV=development
SECRET_KEY=your-secret-key-here
MSG91_AUTH_KEY=xxxxxxxxxxxxxxxx
MSG91_ROUTE_ID=1
MSG91_SENDER_ID=LASTMILE
RAZORPAY_KEY_ID=rzp_test_xxxxx
RAZORPAY_KEY_SECRET=xxxxx
DATABASE_URL=sqlite:///./lastmile.db

# 3. Create database
python -c "from database.db import Base, engine; Base.metadata.create_all(engine)"

# 4. Run server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Production Checklist

- [ ] Set `ENV=production` in .env
- [ ] Update `SECRET_KEY` to strong random value
- [ ] Obtain real MSG91 credentials
- [ ] Switch Razorpay from sandbox to live
- [ ] Migrate database to PostgreSQL
- [ ] Enable HTTPS/TLS
- [ ] Setup CORS properly (not "*")
- [ ] Rate limiting on OTP endpoint (max 5/min per phone)
- [ ] Rate limiting on payment endpoint (max 10/hour per user)
- [ ] Error logging and monitoring
- [ ] Database backups (daily)

---

## Cost Analysis

### MVP (Low Cost - MSG91 + Mock)

| Service | Cost | Notes |
|---------|------|-------|
| MSG91 OTP | ₹0 | Free sandbox account, real cost after production |
| Razorpay (sandbox) | ₹0 | Testing only, no real transactions |
| Notifications | ₹0 | Mock logs to console |
| Database | ₹0 | SQLite embedded |
| **Total** | **₹0** | Full feature testing with free sandbox |

### v1.1 (Production - With Real UPI/SMS)

| Service | Cost | Volume | Monthly |
|---------|------|--------|---------|
| MSG91 OTP | ₹0.50 | Per OTP | ₹500-1000 |
| Razorpay | 2% + 18% GST | Per transaction | ₹2.36 per ₹100 |
| MSG91 WhatsApp | ₹1 | Per message | ₹100-500 |
| Database | ₹300-500 | PostgreSQL cloud | ₹300-500 |
| **Total** | | 1000 txn/month | ₹3500-4500 |

### v1.2 (Optimized - With PhonePe Backup)

| Service | Cost | Savings |
|---------|------|---------|
| PhonePe | 1.5% + 18% GST | ₹0.36 per ₹500 (vs Razorpay) |
| Twilio WhatsApp | ₹1.25 | ₹0.25 more than MSG91 (for better reliability in v1.2) |
| Digital Rupee adapter | Build | Future-proof for 2027 mandate |

---

## Implementation Timeline

### Day 1: OTP Foundation (6 hours)
- [ ] 0:00-0:30: MSG91 setup + credentials
- [ ] 0:30-1:00: Razorpay setup + sandbox credentials
- [ ] 1:00-2:00: Create adapter interfaces (OTP, Payment, Notification)
- [ ] 2:00-3:00: Implement MSG91 OTP adapter
- [ ] 3:00-3:30: Implement Mock adapters (for testing)
- [ ] 3:30-4:30: Create OTPService + database models
- [ ] 4:30-5:30: Create OTP API routes
- [ ] 5:30-6:00: Test with mock (verify database records)

**Checklist:**
- [ ] `POST /api/otp/send` returns OTP ID
- [ ] `POST /api/otp/verify` returns JWT token
- [ ] User record created in database
- [ ] OTP log record created in database

### Day 2: Payment Integration (6 hours)
- [ ] 0:00-1:00: Implement Razorpay payment adapter
- [ ] 1:00-2:00: Create PaymentService + NotificationService
- [ ] 2:00-3:00: Create Transaction database models
- [ ] 3:00-4:00: Create Payment API routes
- [ ] 4:00-5:00: Test with mock + Razorpay sandbox
- [ ] 5:00-6:00: Test end-to-end OTP→Payment flow

**Checklist:**
- [ ] `POST /api/payment/initiate` returns session_id
- [ ] `POST /api/payment/verify` returns status + transaction_id
- [ ] Transaction record created/updated in database
- [ ] Full flow works: OTP→Payment→Notification

### Day 3: Frontend & Integration (6 hours)
- [ ] 0:00-1:00: Create TypeScript contract types
- [ ] 1:00-2:00: Create type-safe API client
- [ ] 2:00-3:00: Wire OTP flow in frontend
- [ ] 3:00-4:00: Wire payment flow in frontend
- [ ] 4:00-5:00: End-to-end testing
- [ ] 5:00-6:00: Documentation + code review + deployment prep

**Checklist:**
- [ ] Frontend can send OTP request
- [ ] Frontend can verify OTP + get token
- [ ] Frontend can initiate payment + get session
- [ ] Frontend can verify payment + show status
- [ ] All data persisted in database correctly

---

## Troubleshooting

### OTP Issues

**Issue:** OTP not being sent
```
Cause: MSG91 credentials not loaded
Fix: Verify MSG91_AUTH_KEY, MSG91_ROUTE_ID, and MSG91_SENDER_ID in .env
    export MSG91_AUTH_KEY=xxxxxxxxxxxxxxxx
    export MSG91_ROUTE_ID=1
    export MSG91_SENDER_ID=LASTMILE
```

**Issue:** OTP expires too quickly
```
Cause: Expiry set to very low value
Fix: Check OTPService.__init__ - set timedelta(minutes=10)
    expires_at = datetime.now() + timedelta(minutes=10)
```

### Payment Issues

**Issue:** Razorpay order creation fails
```
Cause: Invalid credentials or sandbox not activated
Fix: 1. Verify RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET in .env
     2. Check Razorpay dashboard for sandbox mode
     3. Test with: curl -X GET https://api.razorpay.com/v1/orders -u KEY_ID:KEY_SECRET
```

**Issue:** Payment status is always "pending"
```
Cause: verify_payment not fetching actual payment data
Fix: Check Razorpay order fetch response - look for "amount_paid" field
    if order['amount_paid'] == order['amount']: status = "success"
```

### Database Issues

**Issue:** Tables not created
```
Cause: Base.metadata.create_all() not called
Fix: In main.py, add:
    from database.db import Base, engine
    Base.metadata.create_all(bind=engine)
```

**Issue:** Foreign key constraint error
```
Cause: Transaction created before User record
Fix: Ensure user exists before payment:
    user = db.query(User).filter(User.id == user_id).first()
    if not user: raise ValueError("User not found")
```

### Frontend Issues

**Issue:** CORS errors when calling backend
```
Cause: CORS middleware not configured
Fix: Add to main.py:
    from fastapi.middleware.cors import CORSMiddleware
    app.add_middleware(CORSMiddleware, allow_origins=["*"])
```

**Issue:** JWT token not persisting between page reloads
```
Cause: localStorage not being used
Fix: In APIClient, add:
    constructor() {
        this.token = localStorage.getItem('jwt_token');
    }
```

---

## Quick Reference

### Key Files

```
lastmile-backend/
├── adapters/
│   ├── otp/
│   │   ├── base.py              # Interface
│   │   ├── msg91.py             # Real implementation
│   │   └── mock.py              # Testing
│   ├── payment/
│   │   ├── base.py
│   │   ├── razorpay.py
│   │   └── mock.py
│   └── notification/
│       ├── base.py
│       └── mock.py
├── services/
│   ├── otp_service.py           # Business logic
│   ├── payment_service.py
│   └── notification_service.py
├── models/
│   ├── user.py
│   ├── otp.py
│   └── transaction.py
├── routes/
│   ├── auth.py
│   └── payment.py
├── contracts/
│   ├── otp.py                   # Pydantic models
│   └── payment.py
├── config/
│   └── settings.py              # Environment config
├── main.py                      # FastAPI app + DI
└── .env                         # Credentials

frontend/
├── src/
│   ├── types/
│   │   └── contracts.ts         # Generated from OpenAPI
│   ├── api/
│   │   └── client.ts            # Type-safe HTTP client
│   └── services/
│       ├── auth.service.ts
│       └── payment.service.ts
```

### Common Commands

```bash
# Run backend with mock adapters
ENV=development uvicorn main:app --reload

# Run tests
pytest tests/ -v

# Generate OpenAPI schema
curl http://localhost:8000/openapi.json -o openapi.json

# Generate TypeScript types
npx openapi-typescript openapi.json -o frontend/src/types/api.ts

# Check database
sqlite3 lastmile.db ".tables"
sqlite3 lastmile.db "SELECT * FROM users;"
```

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | Apr 2026 | MSG91 OTP + Razorpay UPI + Mock notifications |
| 1.1 | May 2026 | MSG91 + MSG91 WhatsApp (production scale) |
| 1.2 | Jun 2026 | Twilio OTP backup + PhonePe + cost optimization |
| 2.0 | Sep 2026 | PostgreSQL + NestJS backend + React frontend + Twilio WhatsApp |

---

## Contact & Support

- **Technical Docs:** See integration guide in plan2.md
- **API Reference:** Generated automatically at `http://localhost:8000/docs`
- **Code Review:** See `SKILL.md` for architectural principles
- **Issues:** File on GitHub: lastmile-scanner-pwa/issues

---

## Appendix: Quick Start

```bash
# 1. Setup environment
git clone <repo>
cd lastmile-backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create .env
cp .env.example .env
# Edit .env with MSG91 + Razorpay credentials

# 4. Create database
python -c "from database.db import Base, engine; Base.metadata.create_all(engine)"

# 5. Run server
uvicorn main:app --reload

# 6. Test OTP
curl -X POST http://localhost:8000/api/otp/send \
  -H "Content-Type: application/json" \
  -d '{"phone": "+919876543210"}'

# 7. Verify OTP
curl -X POST http://localhost:8000/api/otp/verify \
  -H "Content-Type: application/json" \
  -d '{"otp_id": "otp_...", "code": "123456"}'
```

---

**Document Generated:** April 15, 2026  
**Last Updated:** April 15, 2026  
**Status:** Ready for Implementation  
**Estimated Implementation Time:** 18 hours (3 days × 6 hours)
