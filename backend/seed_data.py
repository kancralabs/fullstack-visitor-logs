"""
Seed script for populating database with sample data
Run this script after creating the database tables
"""

from datetime import datetime, date, time, timedelta
from app import app
from extensions import db
from models import Visitor, VisitorLog, Appointment, Department

def seed_departments():
    """Create sample departments"""
    departments_data = [
        {
            'name': 'Human Resources',
            'description': 'HR Department - Employee relations and recruitment',
            'manager_name': 'Sarah Johnson',
            'manager_email': 'sarah.johnson@company.com'
        },
        {
            'name': 'Information Technology',
            'description': 'IT Department - Technology infrastructure and support',
            'manager_name': 'John Smith',
            'manager_email': 'john.smith@company.com'
        },
        {
            'name': 'Marketing',
            'description': 'Marketing Department - Brand and customer engagement',
            'manager_name': 'Lisa Davis',
            'manager_email': 'lisa.davis@company.com'
        },
        {
            'name': 'Finance',
            'description': 'Finance Department - Financial planning and accounting',
            'manager_name': 'Michael Brown',
            'manager_email': 'michael.brown@company.com'
        },
        {
            'name': 'Operations',
            'description': 'Operations Department - Daily business operations',
            'manager_name': 'Emma Wilson',
            'manager_email': 'emma.wilson@company.com'
        }
    ]
    
    for dept_data in departments_data:
        existing = Department.query.filter_by(name=dept_data['name']).first()
        if not existing:
            dept = Department(**dept_data)
            db.session.add(dept)
    
    db.session.commit()
    print("Departments seeded successfully!")

def seed_sample_visitors():
    """Create sample visitors"""
    visitors_data = [
        {
            'name': 'Ahmad Budi Santoso',
            'phone': '+6281234567890',
            'email': 'ahmad.budi@email.com',
            'company': 'PT. Technology Solutions',
            'id_number': '1234567890123456'
        },
        {
            'name': 'Siti Nurhaliza',
            'phone': '+6281234567891',
            'email': 'siti.nurhaliza@email.com',
            'company': 'CV. Digital Marketing',
            'id_number': '1234567890123457'
        },
        {
            'name': 'Rudi Hermawan',
            'phone': '+6281234567892',
            'email': 'rudi.hermawan@email.com',
            'company': 'Individual',
            'id_number': '1234567890123458'
        },
        {
            'name': 'Maria Gonzales',
            'phone': '+6281234567893',
            'email': 'maria.gonzales@email.com',
            'company': 'Consulting Firm Ltd',
            'id_number': '1234567890123459'
        }
    ]
    
    for visitor_data in visitors_data:
        existing = Visitor.query.filter_by(phone=visitor_data['phone']).first()
        if not existing:
            visitor = Visitor(**visitor_data)
            db.session.add(visitor)
    
    db.session.commit()
    print("Sample visitors seeded successfully!")

def seed_sample_appointments():
    """Create sample appointments"""
    visitors = Visitor.query.all()
    if not visitors:
        print("No visitors found. Please seed visitors first.")
        return
    
    today = date.today()
    tomorrow = today + timedelta(days=1)
    
    appointments_data = [
        {
            'visitor_id': visitors[0].id,
            'purpose': 'Meeting with HR for job interview',
            'host_name': 'Sarah Johnson',
            'host_department': 'Human Resources',
            'host_email': 'sarah.johnson@company.com',
            'scheduled_date': tomorrow,
            'scheduled_time': time(9, 0),
            'duration_minutes': 60,
            'created_by': 'HRD Admin',
            'status': 'scheduled'
        },
        {
            'visitor_id': visitors[1].id if len(visitors) > 1 else visitors[0].id,
            'purpose': 'Business presentation and partnership discussion',
            'host_name': 'Lisa Davis',
            'host_department': 'Marketing',
            'host_email': 'lisa.davis@company.com',
            'scheduled_date': today,
            'scheduled_time': time(14, 30),
            'duration_minutes': 90,
            'created_by': 'HRD Admin',
            'status': 'confirmed'
        }
    ]
    
    for appointment_data in appointments_data:
        appointment = Appointment(**appointment_data)
        db.session.add(appointment)
    
    db.session.commit()
    print("Sample appointments seeded successfully!")

def seed_sample_visitor_logs():
    """Create sample visitor logs"""
    visitors = Visitor.query.all()
    if not visitors:
        print("No visitors found. Please seed visitors first.")
        return
    
    today = datetime.now()
    yesterday = today - timedelta(days=1)
    
    logs_data = [
        {
            'visitor_id': visitors[0].id,
            'purpose': 'Meeting with HR team',
            'host_name': 'Sarah Johnson',
            'host_department': 'Human Resources',
            'check_in_time': yesterday.replace(hour=9, minute=0),
            'check_out_time': yesterday.replace(hour=10, minute=30),
            'status': 'checked_out',
            'notes': 'Completed interview session'
        },
        {
            'visitor_id': visitors[1].id if len(visitors) > 1 else visitors[0].id,
            'purpose': 'Technical consultation',
            'host_name': 'John Smith',
            'host_department': 'Information Technology',
            'check_in_time': today.replace(hour=8, minute=30),
            'status': 'checked_in',
            'notes': 'Currently in meeting room B'
        }
    ]
    
    for log_data in logs_data:
        log = VisitorLog(**log_data)
        db.session.add(log)
    
    db.session.commit()
    print("Sample visitor logs seeded successfully!")

def seed_all():
    """Seed all sample data"""
    with app.app_context():
        print("Starting database seeding...")
        
        # Create all tables first
        db.create_all()
        print("Database tables created!")
        
        # Seed data in order
        seed_departments()
        seed_sample_visitors()
        seed_sample_appointments()
        seed_sample_visitor_logs()
        
        print("All sample data seeded successfully!")
        print("\nSample API endpoints to test:")
        print("GET /api/visitors/logs/today - Today's visitor logs")
        print("GET /api/visitors/logs/active - Currently checked-in visitors")
        print("GET /api/appointments/today - Today's appointments")
        print("GET /api/reports/daily - Daily visitor report")

if __name__ == '__main__':
    seed_all()
