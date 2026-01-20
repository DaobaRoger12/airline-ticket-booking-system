# ✈️ Airline Ticket Booking System

A full-stack web application for airline ticket reservation, built with **Flask** and **MySQL**. This project supports multiple user roles including customers, booking agents, and airline staff with different permissions.

## 📋 Features

### 🧑‍💼 Customer Features
- **User Registration & Login** - Secure authentication with MD5 password hashing
- **Search Flights** - Search by source/destination city or airport, date range
- **Purchase Tickets** - Book available flights directly
- **View My Flights** - See upcoming and past flights
- **Track Spending** - Monthly spending analysis with visual reports

### 🤝 Booking Agent Features
- **Commission Dashboard** - View total commission, average commission per ticket
- **Purchase on Behalf** - Book tickets for customers
- **Top Customers Analysis** - View top 5 customers by tickets and commission
- **Personal Flight History** - Track all booked flights

### 👨‍✈️ Airline Staff Features
- **Flight Management** - Create new flights, change flight status
- **Airplane Management** - Add new airplanes to the fleet
- **Airport Management** - Add new airports to the system
- **View Reports** - Ticket sales reports by date range
- **Revenue Comparison** - Compare direct vs indirect sales revenue
- **Top Destinations** - Analyze popular destinations
- **Agent Management** - View agent sales and commissions
- **Customer Insights** - View frequent flyers and their flights
- **Permission System** - Admin can grant permissions (Admin/Operator)
- **Booking Agent Authorization** - Add booking agents to work for the airline

## 🗄️ Database Schema

The system uses the following main tables:
- `airline` - Airline information
- `airline_staff` - Staff accounts with airline association
- `permission` - Staff permission management (Admin/Operator)
- `airplane` - Airplane fleet with seat capacity
- `airport` - Airport names and cities
- `customer` - Customer accounts with passport info
- `booking_agent` - Agent accounts
- `booking_agent_work_for` - Agent-airline relationships
- `flight` - Flight schedules and pricing
- `ticket` - Ticket records
- `purchases` - Purchase transactions

## 🛠️ Tech Stack

- **Backend**: Python Flask
- **Database**: MySQL
- **Frontend**: HTML, CSS (Jinja2 Templates)
- **Authentication**: MD5 Password Hashing (for coursework demonstration; not recommended for production)
- **Session Management**: Flask Sessions

## 📁 Project Structure

```
├── app.py                              # Main Flask application
├── config.py                           # Database configuration
├── Solution_ProjectPart2_create_tables.sql  # Database schema
├── insert.sql                          # Sample data
├── static/
│   └── airplane.jpg                    # Static assets
└── templates/
    ├── index.html                      # Homepage
    ├── login.html                      # Login page
    ├── register.html                   # Registration page
    ├── home_customer.html              # Customer dashboard
    ├── home_agent.html                 # Agent dashboard
    ├── staff.html                      # Staff dashboard
    ├── search_flights.html             # Flight search
    ├── purchaseAgent.html              # Ticket purchase
    ├── track_spending.html             # Spending tracker
    ├── createFlight.html               # Create flight (staff)
    ├── changeFlight.html               # Change flight status
    ├── viewReports.html                # Sales reports
    └── ...                             # Other templates
```

## 🚀 Getting Started

### Prerequisites

- Python 3.7+
- MySQL Server
- pip (Python package manager)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/airline-booking-system.git
   cd airline-booking-system
   ```

2. **Install dependencies**
   ```bash
   pip install flask mysql-connector-python python-dateutil
   ```

3. **Set up the database**
   ```bash
   # Login to MySQL
   mysql -u root -p
   
   # Create database
   CREATE DATABASE `dbproject_check`;
   USE `dbproject_check`;
   
   # Run schema script
   SOURCE Solution_ProjectPart2_create_tables.sql;
   
   # Load sample data (optional)
   SOURCE insert.sql;
   ```

4. **Configure database connection**
   
   Edit `config.py` with your MySQL credentials:
   ```python
   DB_CONFIG = {
       'host': 'localhost',
       'user': 'root',
       'password': 'your_password',
       'database': 'dbproject_check'
   }
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Access the application**
   
   Open your browser and navigate to: `http://127.0.0.1:5000`

## 👥 Demo Accounts

| Role | Username/Email | Password |
|------|---------------|----------|
| Customer | bob.henderson@gmail.com | 123 |
| Customer | marie.henderson@gmail.com | 123 |
| Booking Agent | xl5199@nyu.edu (ID: 123) | 123 |
| Airline Staff | simon | 123 |

## 📊 ER Diagram

The database follows a normalized relational design with:
- One-to-Many: Airline → Flights, Airline → Airplanes
- Many-to-Many: Booking Agents ↔ Airlines (via booking_agent_work_for)
- Purchase tracking with optional agent association

## 🔐 Permission System

Airline staff have role-based access control:
- **Admin**: Can create flights, add airplanes/airports, grant permissions, add booking agents
- **Operator**: Can change flight status