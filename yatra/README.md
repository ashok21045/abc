# YATRA - Nepal Road Condition, Traffic Monitoring & Navigation System

**BCA Final Year Project** - A comprehensive web application for travelers in Nepal to check road conditions, traffic, landslide alerts, and navigate safely.

## 🌟 Features

- **Road Conditions**: Real-time status (Open, Congested, Under Construction, Closed, Landslide)
- **Traffic Monitoring**: Low/Moderate/Heavy traffic levels per road
- **Landslide Zones**: Track active landslide areas with severity levels
- **Navigation**: Route planning with OSRM, distance, duration, and road warnings
- **User Reports**: Community-submitted reports with photos and GPS location
- **Admin Alerts**: Official alerts with Info/Warning/Critical severity
- **Saved Routes**: Users can save frequent routes for quick access
- **Role-Based Access**: Travelers (users) and Administrators (admins)

## 🛠 Tech Stack

| Layer | Technology |
|-------|------------|
| **Frontend** | HTML5, CSS3, Vanilla JS, Bootstrap 5 (mobile-first) |
| **Backend** | Python 3.11+, Django 4.2 LTS (MVT architecture) |
| **Database** | SQLite (dev) / MySQL (production) |
| **Maps** | Leaflet.js + OpenStreetMap tiles |
| **Routing** | OSRM (Open Source Routing Machine) - no API key needed |
| **Geocoding** | Nominatim (OpenStreetMap) |

## 📁 Project Structure

```
yatra/
├── core/                    # Django project settings
│   ├── settings.py         # Main configuration
│   ├── urls.py             # Root URL routing
│   ├── views.py            # Error handlers (403, 404, 500)
│   ├── context_processors.py # Global template context
│   └── management/commands/seed_demo.py  # Demo data seeder
├── accounts/               # User management
│   ├── models.py           # Custom User model (email login, role field)
│   ├── forms.py            # Registration, login, profile, password forms
│   ├── views.py            # Auth views, dashboard, profile
│   ├── decorators.py       # @admin_required, @user_required
│   └── urls.py
├── roads/                  # Road & condition management
│   ├── models.py           # Road, RoadCondition, LandslideZone
│   ├── forms.py            # Road, condition, landslide, filter forms
│   ├── views.py            # Public list/detail + admin CRUD
│   └── urls.py
├── traffic/                # Traffic information
│   ├── models.py           # TrafficInfo (OneToOne with Road)
│   ├── forms.py
│   ├── views.py            # Admin traffic management
│   └── urls.py
├── navigation/             # Navigation & routing
│   ├── views.py            # Navigation page, geocode, route APIs
│   ├── urls.py
│   └── static/js/map.js    # Leaflet map module (swappable provider)
├── reports_alerts/         # Reports & alerts
│   ├── models.py           # Report, Alert, SavedRoute
│   ├── forms.py
│   ├── views.py            # User reports + admin review/alerts
│   └── urls.py
├── adminpanel/             # Custom admin dashboard
│   ├── views.py            # Dashboard, user management
│   └── urls.py
├── templates/              # All templates organized by app
│   ├── base/               # Base template, home, error pages
│   ├── accounts/           # Auth, dashboard, profile
│   ├── roads/              # Road list, detail with map
│   ├── navigation/         # Navigation page, saved routes
│   ├── reports_alerts/     # Alerts, reports, saved routes
│   └── adminpanel/         # Admin dashboard, CRUD pages
├── static/
│   ├── css/style.css       # Custom styles
│   └── js/
│       ├── main.js         # Global utilities
│       └── map.js          # Leaflet map module
└── media/                  # User uploads (reports photos)
```

## 🚀 Quick Start (Windows)

### Prerequisites

1. **Python 3.11+** - Download from [python.org](https://www.python.org/downloads/)
   - ✅ Check "Add Python to PATH" during installation
2. **Git** (optional) - For cloning
3. **Code Editor** - VS Code recommended

### Installation Steps

```cmd
# 1. Clone or extract the project
cd C:\Users\YourName\Documents
# If using git:
git clone <your-repo-url> yatra
cd yatra

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
venv\Scripts\activate

# 4. Upgrade pip
python -m pip install --upgrade pip

# 5. Install dependencies
pip install -r requirements.txt

# 6. Create .env file from example
copy .env.example .env

# 7. Run migrations
python manage.py migrate



ashok:
python manage.py makemigrations accounts

# 8. Seed demo data (creates admin, users, roads, conditions, etc.)
python manage.py seed_demo

# 9. Create superuser (optional - seed_demo creates admin@yatra.com)
# python manage.py createsuperuser

# 10. Run development server
python manage.py runserver
```


### Access the Application

Open your browser and go to: **http://127.0.0.1:8000/**

## 👤 Demo Accounts

After running `seed_demo`:

| Role | Email | Password |
|------|-------|----------|
| **Admin** | admin@yatra.com | admin123 |
| **User 1** | user1@yatra.com | user123 |
| **User 2** | user2@yatra.com | user123 |

## 🗄 Switching to MySQL (Production)

1. Install MySQL Server and create database:
```sql
CREATE DATABASE yatra_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'yatra_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON yatra_db.* TO 'yatra_user'@'localhost';
FLUSH PRIVILEGES;
```

2. Update `.env` file:
```env
DB_ENGINE=django.db.backends.mysql
DB_NAME=yatra_db
DB_USER=yatra_user
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=3306
```

3. Install MySQL client:
```cmd
pip install mysqlclient
```

4. Run migrations:
```cmd
python manage.py migrate
python manage.py seed_demo
```

## 📖 Module Explanations

### 1. Accounts (User Management)
- **Custom User Model**: Email-based authentication, role field (`user`/`admin`)
- **Registration**: Full name, email, optional phone, password with validation
- **Login/Logout**: Session-based authentication
- **Dashboard**: Personal stats, recent reports, saved routes, active alerts
- **Profile**: Edit name, phone, change password
- **Role Decorators**: `@admin_required`, `@user_required` for view protection

### 2. Roads (Road & Condition Management)
- **Road Model**: Highway sections with name, code, start/end points, district, length, coordinates
- **RoadCondition**: Status updates (Open/Congested/Construction/Closed/Landslide) with description, expected reopen, verification
- **LandslideZone**: Specific landslide locations with severity (Low/Medium/High/Critical) and status
- **Public Views**: Filterable road list, detailed road page with map, condition history, traffic, landslides
- **Admin CRUD**: Full management of roads, conditions, landslide zones

### 3. Traffic (Traffic Information)
- **TrafficInfo**: One-to-one with Road, level (Low/Moderate/Heavy), notes, updated by admin
- **Admin Management**: List, create, edit traffic levels per road
- **Display**: Color-coded badges on road detail and list pages

### 4. Navigation (Routing & Maps)
- **Leaflet.js Map**: OpenStreetMap tiles, custom markers for road conditions
- **OSRM Routing**: Free, no-API-key routing between origin/destination
- **Geocoding**: Nominatim for address → coordinates (Nepal-only)
- **Route Warnings**: Checks route against closed/landslide roads, shows warning banner
- **Saved Routes**: Users can save and quickly access frequent routes
- **Map Module**: Separated in `static/js/map.js` for easy provider swapping

### 5. Reports & Alerts
- **User Reports**: Submit with road, type, description, optional photo & GPS location
- **Report Status**: Pending → Verified/Rejected by admin
- **Admin Review**: List with filters, detail view, verify/reject with notes
- **Quick Verify & Update**: Admin can verify report AND update road condition in one action
- **Alerts**: Admin-published alerts (Info/Warning/Critical) for specific roads
- **Saved Routes**: Users save favorite routes with names

### 6. Admin Panel (Custom Dashboard)
- **Dashboard**: Stats cards (roads, users, pending reports, alerts, closed roads, landslides, heavy traffic)
- **Quick Navigation**: Cards linking to all management sections
- **Recent Activity**: Latest reports, alerts, condition updates, problem roads
- **User Management**: List all users, toggle active status, view details with reports/routes
- **Section Management**: Roads, Conditions, Landslides, Traffic, Reports, Alerts

## 🎨 UI/UX Features

- **Color Coding**:
  - 🟢 Open / Low Traffic
  - 🟠 Congested / Moderate Traffic
  - 🔵 Under Construction
  - 🔴 Closed / Heavy Traffic
  - 🟤 Landslide / Critical
- **Responsive Design**: Mobile-first Bootstrap 5
- **Interactive Map**: Click to set origin/destination, road markers with popups
- **Toast Notifications**: Auto-dismissing success/error messages
- **Form Validation**: Client + server-side with friendly messages
- **Loading States**: Spinners on buttons during AJAX calls
- **Legend**: Always visible on map pages

## 🧪 Running Tests

```cmd
# Run all tests
python manage.py test

# Run specific test class
python manage.py test core.tests.UserAuthenticationTests

# Run with verbose output
python manage.py test --verbosity=2
```

### Test Coverage
- ✅ User registration (empty fields, duplicate email, valid)
- ✅ User login (wrong email, wrong password, correct)
- ✅ Report submission (no road, no description, valid)
- ✅ Road condition update (no status, valid, normal user denied)
- ✅ System flow: User submits report → Admin verifies → Road condition updated
- ✅ Role-based access control
- ✅ Public page accessibility
- ✅ Saved routes CRUD
- ✅ Navigation API endpoints

## 📋 All Page URLs

### Public Pages
| Page | URL | Description |
|------|-----|-------------|
| Home | `/` | Landing page with map, stats, features |
| Road List | `/roads/` | Filterable list of all roads |
| Road Detail | `/roads/<id>/` | Detailed view with map, conditions, traffic, landslides, history |
| Navigation | `/navigation/` | Route planner with map, geocoding, warnings |
| Alerts List | `/reports/alerts/` | All active alerts with filters |
| Alert Detail | `/reports/alerts/<id>/` | Full alert details with map |
| Login | `/accounts/login/` | Email/password login |
| Register | `/accounts/register/` | New user registration |

### User Pages (Login Required)
| Page | URL | Description |
|------|-----|-------------|
| Dashboard | `/accounts/dashboard/` | Personal stats, recent reports, saved routes, alerts |
| Submit Report | `/reports/submit/` | Submit new road report with photo/location |
| My Reports | `/reports/my-reports/` | List of user's reports with status filter |
| Report Detail | `/reports/my-reports/<id>/` | View own report details |
| Saved Routes | `/reports/saved-routes/` | Manage saved routes |
| Profile | `/accounts/profile/` | Edit name, phone |
| Change Password | `/accounts/change-password/` | Update password |
| Logout | `/accounts/logout/` | Sign out |

### Admin Pages (Admin Role Required)
| Page | URL | Description |
|------|-----|-------------|
| Admin Dashboard | `/adminpanel/` | Overview stats, quick nav, recent activity |
| Manage Users | `/adminpanel/users/` | List users, toggle active, view details |
| User Detail | `/adminpanel/users/<id>/` | User's reports and saved routes |
| Manage Roads | `/adminpanel/roads/` | List, create, edit, delete roads |
| Road Conditions | `/adminpanel/conditions/` | List, create, edit, verify conditions |
| Landslide Zones | `/adminpanel/landslides/` | List, create, edit, delete zones |
| Traffic Info | `/adminpanel/traffic/` | List, create, edit traffic levels |
| Review Reports | `/adminpanel/reports/` | List all reports with filters |
| Report Detail | `/adminpanel/reports/<id>/` | Review, verify/reject, quick verify & update road |
| Manage Alerts | `/adminpanel/alerts/` | List, create, edit, toggle, delete alerts |
| Django Admin | `/django-admin/` | Full Django admin interface |

### API Endpoints
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/roads/map/data/` | GET | GeoJSON road data for map |
| `/navigation/geocode/` | GET | Address → coordinates (q=query) |
| `/navigation/reverse-geocode/` | GET | Coordinates → address (lat, lon) |
| `/navigation/route/` | GET | OSRM route (origin_lat, origin_lon, dest_lat, dest_lon) |
| `/navigation/saved-routes/` | GET | User's saved routes |
| `/reports/save-route/` | POST | Save route (AJAX) |
| `/adminpanel/users/<id>/toggle/` | POST | Toggle user active status |
| `/adminpanel/alerts/<id>/toggle/` | POST | Toggle alert active status |
| `/adminpanel/reports/<id>/verify-update/` | POST | Verify report + update road condition |

## 🔧 Development Commands

```cmd
# Create new migrations after model changes
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser manually
python manage.py createsuperuser

# Seed demo data (idempotent - safe to run multiple times)
python manage.py seed_demo

# Clear and re-seed
python manage.py seed_demo --clear

# Collect static files for production
python manage.py collectstatic

# Check for deployment issues
python manage.py check --deploy

# Shell for debugging
python manage.py shell
```

## 📝 Environment Variables (.env)

```env
# Django Settings
SECRET_KEY=your-super-secret-key-min-50-chars
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database (SQLite by default)
# DB_ENGINE=django.db.backends.mysql
# DB_NAME=yatra_db
# DB_USER=yatra_user
# DB_PASSWORD=your_password
# DB_HOST=localhost
# DB_PORT=3306

# Media Files
MEDIA_URL=/media/
MEDIA_ROOT=media/

# Email (console backend for dev)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend

# Map Settings
OSRM_BASE_URL=https://router.project-osrm.org
LEAFLET_TILE_URL=https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png
```

## 🗺 Map Provider Swapping

The map code is isolated in `static/js/map.js` as `YATRA_MAP` module. To swap providers:

1. **Change Tile Layer**: Update `CONFIG.tileUrl` in map.js
2. **Change Routing**: Update `CONFIG.osmrmUrl` and `calculateRoute()` function
3. **Change Geocoding**: Update `geocode()` and `reverseGeocode()` functions in navigation views

No other code changes needed!

## 🔒 Security Features

- **Password Hashing**: Django's PBKDF2 with SHA-256
- **CSRF Protection**: All forms protected
- **SQL Injection Prevention**: Django ORM parameterized queries
- **XSS Protection**: Template auto-escaping
- **File Upload Validation**: Type (JPG/PNG/WebP) and size (5MB) limits
- **Role-Based Access**: Custom decorators for admin/user routes
- **Environment Secrets**: `.env` file, never committed
- **Secure Headers**: HTTPS, HSTS, XSS, content-type sniffing protection (production)

## 📦 Production Deployment Checklist

- [ ] Set `DEBUG=False` in `.env`
- [ ] Generate strong `SECRET_KEY`
- [ ] Configure `ALLOWED_HOSTS` with your domain
- [ ] Use MySQL/PostgreSQL instead of SQLite
- [ ] Set up SSL/HTTPS
- [ ] Configure email backend (SMTP)
- [ ] Run `collectstatic`
- [ ] Set up reverse proxy (Nginx + Gunicorn)
- [ ] Configure logging
- [ ] Set up backups
- [ ] Enable `SECURE_SSL_REDIRECT=True`

## 🤝 Contributing

This is a BCA final year project. For educational purposes only.

## 📄 License

Educational project - not for commercial use.

## 🙏 Acknowledgments

- **OpenStreetMap** - Map tiles and geocoding
- **OSRM** - Free routing engine
- **Nominatim** - Geocoding service
- **Leaflet.js** - Interactive maps
- **Bootstrap 5** - UI framework
- **Django** - Web framework
- **Nepal's Department of Roads** - Highway reference data

## 📞 Support

For questions about this project:
- Check the code comments (written for viva explanations)
- Review the test cases for expected behavior
- Refer to Django documentation for framework questions

---

**Built with ❤️ for safer travels in Nepal** 🇳🇵