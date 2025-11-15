from flask import Blueprint, request, jsonify
from datetime import datetime, date, timedelta
from sqlalchemy import func, and_, or_
from extensions import db
from models import Visitor, VisitorLog, Appointment, Department

# Create blueprints
visitor_bp = Blueprint('visitors', __name__)
appointment_bp = Blueprint('appointments', __name__)
report_bp = Blueprint('reports', __name__)

# ================== VISITOR ROUTES ==================

@visitor_bp.route('/', methods=['GET'])
def get_visitors():
    """Get all visitors with optional filtering"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        search = request.args.get('search', '')
        
        query = Visitor.query
        
        if search:
            query = query.filter(
                or_(
                    Visitor.name.ilike(f'%{search}%'),
                    Visitor.phone.ilike(f'%{search}%'),
                    Visitor.company.ilike(f'%{search}%')
                )
            )
        
        visitors = query.order_by(Visitor.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'visitors': [visitor.to_dict() for visitor in visitors.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': visitors.total,
                'pages': visitors.pages
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@visitor_bp.route('/', methods=['POST'])
def create_visitor():
    """Register a new visitor"""
    try:
        data = request.get_json()
        
        # Validation
        if not data.get('name') or not data.get('phone'):
            return jsonify({'error': 'Name and phone are required'}), 400
        
        # Check if visitor already exists
        existing_visitor = Visitor.query.filter_by(
            phone=data['phone']
        ).first()
        
        if existing_visitor:
            return jsonify({
                'message': 'Visitor already exists',
                'visitor': existing_visitor.to_dict()
            }), 200
        
        visitor = Visitor(
            name=data['name'],
            phone=data['phone'],
            email=data.get('email'),
            company=data.get('company'),
            id_number=data.get('id_number')
        )
        
        db.session.add(visitor)
        db.session.commit()
        
        return jsonify({
            'message': 'Visitor registered successfully',
            'visitor': visitor.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@visitor_bp.route('/<int:visitor_id>', methods=['GET'])
def get_visitor(visitor_id):
    """Get visitor details"""
    try:
        visitor = Visitor.query.get_or_404(visitor_id)
        return jsonify({'visitor': visitor.to_dict()})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@visitor_bp.route('/<int:visitor_id>/logs', methods=['GET'])
def get_visitor_logs(visitor_id):
    """Get visitor's visit history"""
    try:
        visitor = Visitor.query.get_or_404(visitor_id)
        logs = VisitorLog.query.filter_by(visitor_id=visitor_id).order_by(
            VisitorLog.check_in_time.desc()
        ).all()
        
        return jsonify({
            'visitor': visitor.to_dict(),
            'logs': [log.to_dict() for log in logs]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ================== VISITOR LOG ROUTES ==================

@visitor_bp.route('/check-in', methods=['POST'])
def check_in_visitor():
    """Check in a visitor"""
    try:
        data = request.get_json()
        
        # Validation
        required_fields = ['visitor_id', 'purpose', 'host_name']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Check if visitor exists
        visitor = Visitor.query.get_or_404(data['visitor_id'])
        
        # Check if visitor is already checked in
        existing_log = VisitorLog.query.filter_by(
            visitor_id=data['visitor_id'],
            status='checked_in'
        ).first()
        
        if existing_log:
            return jsonify({'error': 'Visitor is already checked in'}), 400
        
        visitor_log = VisitorLog(
            visitor_id=data['visitor_id'],
            purpose=data['purpose'],
            host_name=data['host_name'],
            host_department=data.get('host_department'),
            notes=data.get('notes'),
            status='checked_in'
        )
        
        db.session.add(visitor_log)
        db.session.commit()
        
        return jsonify({
            'message': 'Visitor checked in successfully',
            'log': visitor_log.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@visitor_bp.route('/check-out', methods=['POST'])
def check_out_visitor():
    """Check out a visitor"""
    try:
        data = request.get_json()
        
        if not data.get('visitor_id'):
            return jsonify({'error': 'visitor_id is required'}), 400
        
        # Find the active check-in log
        visitor_log = VisitorLog.query.filter_by(
            visitor_id=data['visitor_id'],
            status='checked_in'
        ).first()
        
        if not visitor_log:
            return jsonify({'error': 'No active check-in found for this visitor'}), 400
        
        visitor_log.check_out_time = datetime.utcnow()
        visitor_log.status = 'checked_out'
        if data.get('notes'):
            visitor_log.notes = data['notes']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Visitor checked out successfully',
            'log': visitor_log.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@visitor_bp.route('/logs/today', methods=['GET'])
def get_today_logs():
    """Get today's visitor logs"""
    try:
        today = date.today()
        logs = VisitorLog.query.filter(
            func.date(VisitorLog.check_in_time) == today
        ).order_by(VisitorLog.check_in_time.desc()).all()
        
        return jsonify({
            'date': today.isoformat(),
            'total_visitors': len(logs),
            'logs': [log.to_dict() for log in logs]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@visitor_bp.route('/logs/active', methods=['GET'])
def get_active_visitors():
    """Get currently checked-in visitors"""
    try:
        active_logs = VisitorLog.query.filter_by(
            status='checked_in'
        ).order_by(VisitorLog.check_in_time.desc()).all()
        
        return jsonify({
            'active_visitors': len(active_logs),
            'logs': [log.to_dict() for log in active_logs]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ================== APPOINTMENT ROUTES ==================

@appointment_bp.route('/', methods=['GET'])
def get_appointments():
    """Get all appointments with optional filtering"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        status = request.args.get('status')
        date_filter = request.args.get('date')
        
        query = Appointment.query
        
        if status:
            query = query.filter_by(status=status)
        
        if date_filter:
            target_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
            query = query.filter(func.date(Appointment.scheduled_date) == target_date)
        
        appointments = query.order_by(Appointment.scheduled_date.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'appointments': [appointment.to_dict() for appointment in appointments.items],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': appointments.total,
                'pages': appointments.pages
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@appointment_bp.route('/', methods=['POST'])
def create_appointment():
    """Create a new appointment (for HRD)"""
    try:
        data = request.get_json()
        
        # Validation
        required_fields = ['visitor_id', 'purpose', 'host_name', 'scheduled_date', 'scheduled_time']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Check if visitor exists
        visitor = Visitor.query.get_or_404(data['visitor_id'])
        
        # Parse datetime
        scheduled_date = datetime.strptime(data['scheduled_date'], '%Y-%m-%d').date()
        scheduled_time = datetime.strptime(data['scheduled_time'], '%H:%M').time()
        
        appointment = Appointment(
            visitor_id=data['visitor_id'],
            purpose=data['purpose'],
            host_name=data['host_name'],
            host_department=data.get('host_department'),
            host_email=data.get('host_email'),
            scheduled_date=scheduled_date,
            scheduled_time=scheduled_time,
            duration_minutes=data.get('duration_minutes', 60),
            notes=data.get('notes'),
            created_by=data.get('created_by'),
            status='scheduled'
        )
        
        db.session.add(appointment)
        db.session.commit()
        
        return jsonify({
            'message': 'Appointment created successfully',
            'appointment': appointment.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@appointment_bp.route('/<int:appointment_id>', methods=['GET'])
def get_appointment(appointment_id):
    """Get appointment details"""
    try:
        appointment = Appointment.query.get_or_404(appointment_id)
        return jsonify({'appointment': appointment.to_dict()})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@appointment_bp.route('/<int:appointment_id>', methods=['PUT'])
def update_appointment(appointment_id):
    """Update appointment (change status, reschedule, etc.)"""
    try:
        appointment = Appointment.query.get_or_404(appointment_id)
        data = request.get_json()
        
        # Update fields if provided
        if 'status' in data:
            appointment.status = data['status']
        if 'scheduled_date' in data:
            appointment.scheduled_date = datetime.strptime(data['scheduled_date'], '%Y-%m-%d').date()
        if 'scheduled_time' in data:
            appointment.scheduled_time = datetime.strptime(data['scheduled_time'], '%H:%M').time()
        if 'notes' in data:
            appointment.notes = data['notes']
        if 'host_name' in data:
            appointment.host_name = data['host_name']
        if 'host_department' in data:
            appointment.host_department = data['host_department']
        if 'duration_minutes' in data:
            appointment.duration_minutes = data['duration_minutes']
        
        appointment.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': 'Appointment updated successfully',
            'appointment': appointment.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@appointment_bp.route('/today', methods=['GET'])
def get_today_appointments():
    """Get today's appointments"""
    try:
        today = date.today()
        appointments = Appointment.query.filter(
            func.date(Appointment.scheduled_date) == today
        ).order_by(Appointment.scheduled_time.asc()).all()
        
        return jsonify({
            'date': today.isoformat(),
            'total_appointments': len(appointments),
            'appointments': [appointment.to_dict() for appointment in appointments]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ================== REPORT ROUTES ==================

@report_bp.route('/daily', methods=['GET'])
def daily_report():
    """Get daily visitor report"""
    try:
        target_date = request.args.get('date')
        if target_date:
            report_date = datetime.strptime(target_date, '%Y-%m-%d').date()
        else:
            report_date = date.today()
        
        # Visitor logs for the day
        logs = VisitorLog.query.filter(
            func.date(VisitorLog.check_in_time) == report_date
        ).all()
        
        # Appointments for the day
        appointments = Appointment.query.filter(
            func.date(Appointment.scheduled_date) == report_date
        ).all()
        
        # Statistics
        total_visitors = len(logs)
        checked_out = len([log for log in logs if log.status == 'checked_out'])
        still_inside = total_visitors - checked_out
        
        return jsonify({
            'date': report_date.isoformat(),
            'statistics': {
                'total_visitors': total_visitors,
                'checked_out': checked_out,
                'still_inside': still_inside,
                'total_appointments': len(appointments)
            },
            'visitor_logs': [log.to_dict() for log in logs],
            'appointments': [appointment.to_dict() for appointment in appointments]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@report_bp.route('/monthly', methods=['GET'])
def monthly_report():
    """Get monthly visitor report"""
    try:
        year = request.args.get('year', datetime.now().year, type=int)
        month = request.args.get('month', datetime.now().month, type=int)
        
        # First day of the month
        start_date = date(year, month, 1)
        
        # First day of next month
        if month == 12:
            end_date = date(year + 1, 1, 1)
        else:
            end_date = date(year, month + 1, 1)
        
        # Get logs for the month
        logs = VisitorLog.query.filter(
            and_(
                VisitorLog.check_in_time >= start_date,
                VisitorLog.check_in_time < end_date
            )
        ).all()
        
        # Get appointments for the month
        appointments = Appointment.query.filter(
            and_(
                Appointment.scheduled_date >= start_date,
                Appointment.scheduled_date < end_date
            )
        ).all()
        
        # Statistics by purpose
        purpose_stats = {}
        for log in logs:
            purpose = log.purpose
            if purpose not in purpose_stats:
                purpose_stats[purpose] = 0
            purpose_stats[purpose] += 1
        
        # Statistics by company
        company_stats = {}
        for log in logs:
            company = log.visitor.company or 'Individual'
            if company not in company_stats:
                company_stats[company] = 0
            company_stats[company] += 1
        
        # Daily visitor count
        daily_stats = {}
        for log in logs:
            day = log.check_in_time.date().isoformat()
            if day not in daily_stats:
                daily_stats[day] = 0
            daily_stats[day] += 1
        
        return jsonify({
            'period': f"{year}-{month:02d}",
            'start_date': start_date.isoformat(),
            'end_date': (end_date - timedelta(days=1)).isoformat(),
            'statistics': {
                'total_visitors': len(logs),
                'total_appointments': len(appointments),
                'unique_visitors': len(set(log.visitor_id for log in logs)),
                'avg_daily_visitors': len(logs) / (end_date - start_date).days if logs else 0
            },
            'purpose_breakdown': purpose_stats,
            'company_breakdown': company_stats,
            'daily_counts': daily_stats,
            'visitor_logs': [log.to_dict() for log in logs[:50]]  # Limit to 50 for performance
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@report_bp.route('/visitor-frequency', methods=['GET'])
def visitor_frequency_report():
    """Get frequent visitors report"""
    try:
        days = request.args.get('days', 30, type=int)
        start_date = date.today() - timedelta(days=days)
        
        # Query visitor frequency
        visitor_stats = db.session.query(
            Visitor.id,
            Visitor.name,
            Visitor.phone,
            Visitor.company,
            func.count(VisitorLog.id).label('visit_count'),
            func.max(VisitorLog.check_in_time).label('last_visit')
        ).join(VisitorLog).filter(
            VisitorLog.check_in_time >= start_date
        ).group_by(
            Visitor.id, Visitor.name, Visitor.phone, Visitor.company
        ).order_by(
            func.count(VisitorLog.id).desc()
        ).limit(20).all()
        
        frequent_visitors = []
        for stat in visitor_stats:
            frequent_visitors.append({
                'visitor_id': stat.id,
                'name': stat.name,
                'phone': stat.phone,
                'company': stat.company,
                'visit_count': stat.visit_count,
                'last_visit': stat.last_visit.isoformat() if stat.last_visit else None
            })
        
        return jsonify({
            'period_days': days,
            'start_date': start_date.isoformat(),
            'frequent_visitors': frequent_visitors
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
