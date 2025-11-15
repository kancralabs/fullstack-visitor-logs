from datetime import datetime
from extensions import db

class Visitor(db.Model):
    """Model for visitors"""
    __tablename__ = 'visitors'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120), nullable=True)
    company = db.Column(db.String(100), nullable=True)
    id_number = db.Column(db.String(50), nullable=True)  # KTP/ID Number
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    visitor_logs = db.relationship('VisitorLog', backref='visitor', lazy=True)
    appointments = db.relationship('Appointment', backref='visitor', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'phone': self.phone,
            'email': self.email,
            'company': self.company,
            'id_number': self.id_number,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class VisitorLog(db.Model):
    """Model for visitor check-in/check-out logs"""
    __tablename__ = 'visitor_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    visitor_id = db.Column(db.Integer, db.ForeignKey('visitors.id'), nullable=False)
    purpose = db.Column(db.String(255), nullable=False)  # Keperluan kunjungan
    host_name = db.Column(db.String(100), nullable=False)  # Orang yang dikunjungi
    host_department = db.Column(db.String(100), nullable=True)  # Departemen yang dikunjungi
    check_in_time = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    check_out_time = db.Column(db.DateTime, nullable=True)
    notes = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='checked_in')  # checked_in, checked_out
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'visitor_id': self.visitor_id,
            'visitor_name': self.visitor.name if self.visitor else None,
            'purpose': self.purpose,
            'host_name': self.host_name,
            'host_department': self.host_department,
            'check_in_time': self.check_in_time.isoformat() if self.check_in_time else None,
            'check_out_time': self.check_out_time.isoformat() if self.check_out_time else None,
            'notes': self.notes,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Appointment(db.Model):
    """Model for appointment bookings"""
    __tablename__ = 'appointments'
    
    id = db.Column(db.Integer, primary_key=True)
    visitor_id = db.Column(db.Integer, db.ForeignKey('visitors.id'), nullable=False)
    purpose = db.Column(db.String(255), nullable=False)
    host_name = db.Column(db.String(100), nullable=False)
    host_department = db.Column(db.String(100), nullable=True)
    host_email = db.Column(db.String(120), nullable=True)
    scheduled_date = db.Column(db.DateTime, nullable=False)
    scheduled_time = db.Column(db.Time, nullable=False)
    duration_minutes = db.Column(db.Integer, default=60)  # Default 1 hour
    status = db.Column(db.String(20), default='scheduled')  # scheduled, confirmed, cancelled, completed
    notes = db.Column(db.Text, nullable=True)
    created_by = db.Column(db.String(100), nullable=True)  # HRD who created the appointment
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'visitor_id': self.visitor_id,
            'visitor_name': self.visitor.name if self.visitor else None,
            'visitor_phone': self.visitor.phone if self.visitor else None,
            'purpose': self.purpose,
            'host_name': self.host_name,
            'host_department': self.host_department,
            'host_email': self.host_email,
            'scheduled_date': self.scheduled_date.isoformat() if self.scheduled_date else None,
            'scheduled_time': self.scheduled_time.isoformat() if self.scheduled_time else None,
            'duration_minutes': self.duration_minutes,
            'status': self.status,
            'notes': self.notes,
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class Department(db.Model):
    """Model for company departments"""
    __tablename__ = 'departments'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=True)
    manager_name = db.Column(db.String(100), nullable=True)
    manager_email = db.Column(db.String(120), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'manager_name': self.manager_name,
            'manager_email': self.manager_email,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
