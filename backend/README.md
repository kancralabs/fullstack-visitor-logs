# Visitor Logs Backend API

Flask backend API untuk sistem pencatatan visitor kantor dengan fitur appointment booking untuk HRD.

## Features

### 🏢 Visitor Management
- Registrasi visitor baru
- Check-in/Check-out visitor
- History kunjungan visitor
- Search dan filter visitor

### 📅 Appointment System  
- HRD dapat membuat appointment untuk visitor
- Update status appointment (scheduled, confirmed, cancelled, completed)
- View appointment hari ini dan filter berdasarkan tanggal
- Reschedule appointment

### 📊 Reporting & Analytics
- Laporan harian visitor (siapa saja yang datang hari ini)
- Laporan bulanan dengan breakdown:
  - Total visitor dan appointment
  - Statistik berdasarkan keperluan kunjungan
  - Statistik berdasarkan perusahaan
  - Jumlah visitor per hari
- Laporan frequent visitors
- Currently active visitors (yang masih di dalam kantor)

## Quick Start with Docker

### Prerequisites
- Docker dan Docker Compose terinstall

### 1. Start the Application
```bash
cd backend
docker-compose up -d
```

### 2. Seed Sample Data (Optional)
```bash
docker-compose exec backend python seed_data.py
```

### 3. Access the API
API akan tersedia di: `http://localhost:5000`

Health check: `http://localhost:5000/health`

## API Endpoints

### Visitor Management
- `GET /api/visitors/` - Get all visitors (with pagination & search)
- `POST /api/visitors/` - Register new visitor
- `GET /api/visitors/{id}` - Get visitor details
- `GET /api/visitors/{id}/logs` - Get visitor's visit history

### Check-in/Check-out
- `POST /api/visitors/check-in` - Check in visitor
- `POST /api/visitors/check-out` - Check out visitor
- `GET /api/visitors/logs/today` - Today's visitor logs
- `GET /api/visitors/logs/active` - Currently checked-in visitors

### Appointment Management
- `GET /api/appointments/` - Get appointments (with filters)
- `POST /api/appointments/` - Create new appointment (HRD)
- `GET /api/appointments/{id}` - Get appointment details
- `PUT /api/appointments/{id}` - Update appointment
- `GET /api/appointments/today` - Today's appointments

### Reports
- `GET /api/reports/daily?date=YYYY-MM-DD` - Daily visitor report
- `GET /api/reports/monthly?year=YYYY&month=MM` - Monthly report
- `GET /api/reports/visitor-frequency?days=30` - Frequent visitors

## Database Schema

### Visitor
- Basic info: name, phone, email, company, ID number
- Timestamps: created_at

### VisitorLog  
- Visit details: purpose, host_name, host_department
- Timing: check_in_time, check_out_time
- Status: checked_in, checked_out
- Notes

### Appointment
- Scheduling: scheduled_date, scheduled_time, duration_minutes
- Details: purpose, host_name, host_department, host_email
- Status: scheduled, confirmed, cancelled, completed
- Meta: created_by (HRD), notes

### Department
- Company structure: name, description, manager info

## Development

### Local Development (without Docker)
```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env with your database settings

# Run migrations
python migrate.py db init
python migrate.py db migrate
python migrate.py db upgrade

# Seed sample data
python seed_data.py

# Run the app
python app.py
```

### Environment Variables
```bash
SECRET_KEY=your-secret-key
DATABASE_URL=postgresql://user:password@host:port/database
FLASK_ENV=development
```

## Usage Examples

### 1. Register New Visitor
```bash
curl -X POST http://localhost:5000/api/visitors/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "phone": "+6281234567890",
    "email": "john@email.com",
    "company": "ABC Corp",
    "id_number": "1234567890"
  }'
```

### 2. Check-in Visitor
```bash
curl -X POST http://localhost:5000/api/visitors/check-in \
  -H "Content-Type: application/json" \
  -d '{
    "visitor_id": 1,
    "purpose": "Meeting with HR",
    "host_name": "Sarah Johnson",
    "host_department": "Human Resources"
  }'
```

### 3. Create Appointment (HRD)
```bash
curl -X POST http://localhost:5000/api/appointments/ \
  -H "Content-Type: application/json" \
  -d '{
    "visitor_id": 1,
    "purpose": "Job Interview",
    "host_name": "Sarah Johnson",
    "host_department": "Human Resources",
    "scheduled_date": "2024-01-15",
    "scheduled_time": "09:00",
    "duration_minutes": 60,
    "created_by": "HRD Admin"
  }'
```

### 4. Get Today's Report
```bash
curl http://localhost:5000/api/reports/daily
```

## Docker Services
- **backend**: Flask API server (port 5000)
- **postgres**: PostgreSQL database (port 5432)

## Tech Stack
- **Backend**: Flask + SQLAlchemy
- **Database**: PostgreSQL 15
- **Containerization**: Docker + Docker Compose
- **Migrations**: Flask-Migrate
