# DMMS REST API Reference

Base URL: `http://localhost:5000/api`
Authentication: JWT bearer token (`Authorization: Bearer <token>`). Access is restricted by role.

| Method | Endpoint | Role | Description |
|---|---|---|---|
| POST | `/auth/register` | Public | Register a buyer / seller / delivery partner |
| POST | `/auth/login` | Public | Login, returns JWT and role |
| GET | `/products?q=` | Public | Search active products |
| POST | `/products` | Seller (approved) | List a new product |
| PUT | `/sellers/{id}/approve` | Admin | Approve a seller |
| POST | `/orders` | Buyer | Place order (stock is checked) |
| POST | `/orders/{id}/pay` | Buyer | Record payment (online / COD) |
| POST | `/orders/{id}/cancel` | Buyer | Cancel order, initiate refund |
| GET | `/seller/orders` | Seller | View **paid** orders only |
| PUT | `/orders/{id}/confirm` | Seller | Confirm a paid order |
| PUT | `/deliveries/{order_id}/status` | Delivery Partner | Update shipment status |
| POST | `/products/{id}/reviews` | Buyer | Rate and review a product |

## Examples

**Login**
```http
POST /api/auth/login
{ "email": "buyer@example.com", "password": "secret123" }
→ 200 { "access_token": "<jwt>", "role": "buyer" }
→ 401 { "error": "Invalid email or password" }
```

**Place order**
```http
POST /api/orders
{ "address": "Guntur", "items": [ { "product_id": 1, "quantity": 2 } ] }
→ 201 { "order_id": 10, "total": 1998.0 }
→ 400 { "error": "Insufficient stock for ..." }
```

**Pay**
```http
POST /api/orders/10/pay
{ "method": "online", "transaction_id": "TXN123" }
→ 200 { "payment_status": "success" }
```

## Third-party APIs (planned)
- Razorpay / Stripe – payment gateway (transaction verification)
- Email / SMS notification service – order, payment and delivery updates
