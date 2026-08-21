# 📧 Mailing Service

A Django-based web application for managing email mailings with full CRUD operations, user authentication, role-based access control, and statistics.

## 🚀 Features

### Core Features
- ✅ Recipient Management - Create, read, update, delete recipients
- ✅ Message Management - Create, read, update, delete messages
- ✅ Mailing Management - Create, read, update, delete mailings
- ✅ Dynamic Status - Auto-updating status (Created/Running/Completed/Paused)
- ✅ Email Sending - Manual sending with attempt tracking
- ✅ Dashboard - Statistics overview

### Extended Features
- ✅ User Authentication - Register, login, logout
- ✅ Role-Based Access - User and Manager roles
- ✅ Manager Panel - View all users and mailings
- ✅ User Management - Block/unblock users
- ✅ Mailing Control - Enable/disable mailings
- ✅ Caching - Server-side caching for performance
- ✅ Admin Panel - Full admin interface with colored badges

## 🛠️ Tech Stack

- **Backend**: Django 4.2.7
- **Database**: SQLite (development) / PostgreSQL (production)
- **Frontend**: Bootstrap 5, Font Awesome
- **Cache**: Django cache framework

## 📦 Installation

```bash
# Clone repository
git clone https://github.com/yourusername/mailing-service.git
cd mailing-service

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run server
python manage.py runserver 
```

## 👥 User Roles

User

Manage own recipients, messages, mailings  
View statistics for own mailings  
Manager  
  
View all recipients and mailings  
View user list   
Block/unblock users  
Enable/disable mailings  
## 📄 License

MIT License
