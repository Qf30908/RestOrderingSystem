# FastFood LAN/Wi-Fi Ordering System

A complete local FastFood ordering system built with Flask, designed to run on a local network without internet access.

## Features

- **Admin/Cashier Dashboard**: Manage waiters, tables, ingredients, menu items, and view live orders
- **Waiter Interface**: Create orders from mobile devices/tablets
- **Real-time Updates**: WebSocket-based live order notifications
- **Order Management**: Track orders through PENDING → PREPARING → READY → PAID workflow
- **Receipt Generation**: Automatic receipt creation when orders are marked as PAID

## Tech Stack

- Flask 3.0.0
- Flask-SQLAlchemy (SQLite)
- Flask-Login (Authentication)
- Flask-SocketIO + eventlet (Real-time WebSockets)
- Bootstrap 5 (UI)

## Installation & Setup

### 1. Prerequisites

- Python 3.8 or higher
- Windows/Linux/Mac with network access

### 2. Install Dependencies

```bash
# Navigate to project directory
cd "C:\Users\Admin\OrderingSystem"

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

### 3. Run the Application

```bash
python app.py
```

The server will start on `http://0.0.0.0:5000` (accessible from all network interfaces).

### 4. Find Your LAN IP Address

**Windows:**
```bash
ipconfig
```
Look for "IPv4 Address" under your active network adapter (usually something like `192.168.1.100`).

**Linux/Mac:**
```bash
ifconfig
# or
ip addr show
```

### 5. Access from Other Devices

1. **On the server laptop**: Open `http://localhost:5000` or `http://127.0.0.1:5000`
2. **On waiter devices** (phones/tablets/laptops on same Wi-Fi): Open `http://<YOUR_IP>:5000`
   - Example: `http://192.168.1.100:5000`

### 6. Firewall Configuration

**Windows Firewall:**
1. Open Windows Defender Firewall
2. Click "Advanced settings"
3. Click "Inbound Rules" → "New Rule"
4. Select "Port" → Next
5. Select "TCP" and enter port `5000`
6. Allow the connection
7. Apply to all profiles

**Linux (ufw):**
```bash
sudo ufw allow 5000/tcp
```

## Default Login Credentials

- **Admin**: username=`admin`, password=`admin123`
- **Waiter**: username=`waiter1`, password=`waiter123`

**⚠️ IMPORTANT**: Change these passwords immediately after first login!

## Project Structure

```
OrderingSystem/
├── app.py                 # Main application file
├── config.py              # Configuration
├── requirements.txt       # Python dependencies
├── seed.py               # Database seeding script
├── models/               # Database models
│   ├── user.py
│   ├── menu.py
│   └── orders.py
├── routes/               # Route handlers
│   ├── auth.py
│   ├── admin.py
│   ├── waiter.py
│   └── cashier.py
├── templates/            # HTML templates
│   ├── base.html
│   ├── login.html
│   ├── admin/
│   ├── waiter/
│   └── cashier/
├── static/               # Static files
│   ├── css/
│   └── js/
└── instance/             # Database (auto-created)
    └── app.db
```

## Usage Guide

### Admin/Cashier Workflow

1. **Login** as admin
2. **Manage Resources**:
   - Create waiter accounts (`/admin/waiters`)
   - Create tables (`/admin/tables`)
   - Add ingredients (`/admin/ingredients`)
   - Create menu items (`/admin/menu`)
3. **Monitor Orders**:
   - View live orders in real-time (`/cashier/live`)
   - View all orders by table (`/cashier/tables`)
   - Update order status (PENDING → PREPARING → READY → PAID)
   - Print receipts when orders are paid

### Waiter Workflow

1. **Login** as waiter
2. **Select Table** from dashboard
3. **Add Items** to cart
4. **Submit Order** (appears instantly on cashier screen)
5. **View Status** of open orders for the table

## Order Status Flow

1. **PENDING**: Order just submitted by waiter
2. **PREPARING**: Kitchen is preparing the order
3. **READY**: Order is ready for pickup
4. **PAID**: Order is paid (receipt generated)
5. **CANCELLED**: Order cancelled

## Database

- SQLite database is automatically created in `instance/app.db`
- Sample data (tables, menu items, ingredients) is seeded on first run
- Database schema is auto-created on first request

## Troubleshooting

### Cannot connect from other devices

1. **Check IP address**: Ensure you're using the correct LAN IP
2. **Check firewall**: Port 5000 must be open
3. **Check network**: All devices must be on the same Wi-Fi/LAN
4. **Check server**: Ensure server is running and shows `Running on http://0.0.0.0:5000`

### Permission Errors

If you get permission errors when creating files:
- Run terminal/editor as Administrator, OR
- Use a user-writable location (like `C:\Users\YourName\OrderingSystem`)

### Port Already in Use

If port 5000 is already in use:
- Change port in `app.py`: `socketio.run(app, host='0.0.0.0', port=5001)`
- Update firewall rules accordingly

## Security Notes

- Change default admin password immediately
- Use strong passwords for production
- Consider adding HTTPS for production (requires SSL certificate)
- Database is local-only (SQLite file)

## License

This project is provided as-is for local network use.

