import os
import secrets
import string
from datetime import datetime, timedelta
from functools import wraps
from flask import session, redirect, url_for, flash, request
import json

def generate_random_password(length=12):
    """Generate a secure random password"""
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    return ''.join(secrets.choice(alphabet) for _ in range(length))

def format_file_size(size_bytes):
    """Format file size in human-readable format"""
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.2f} {size_names[i]}"

def validate_file_extension(filename, allowed_extensions):
    """Validate file extension against allowed list"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions

def calculate_age(birth_date):
    """Calculate age from birth date"""
    today = datetime.today()
    return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))

def format_date(date_value, format_string='%Y-%m-%d'):
    """Format date to string"""
    if isinstance(date_value, str):
        date_value = datetime.strptime(date_value, '%Y-%m-%d')
    return date_value.strftime(format_string)

def parse_date(date_string, format_string='%Y-%m-%d'):
    """Parse string to date"""
    return datetime.strptime(date_string, format_string)

def get_days_since(date_value):
    """Get number of days since given date"""
    if not date_value:
        return None
    return (datetime.now() - date_value).days

def is_within_days(date_value, days):
    """Check if date is within specified number of days"""
    if not date_value:
        return False
    return get_days_since(date_value) <= days

def generate_user_stats(users):
    """Generate user statistics"""
    stats = {
        'total_users': len(users),
        'active_this_month': 0,
        'new_registrations': 0,
        'average_age': 0,
        'by_location': {},
        'by_employment': {},
        'by_gender': {}
    }
    
    total_age = 0
    age_count = 0
    current_month = datetime.now().month
    current_year = datetime.now().year
    
    for user in users:
        # Count active users (logged in this month)
        if user.get('last_login'):
            if user['last_login'].month == current_month and user['last_login'].year == current_year:
                stats['active_this_month'] += 1
        
        # Count new registrations (this month)
        if user.get('registered_at'):
            if user['registered_at'].month == current_month and user['registered_at'].year == current_year:
                stats['new_registrations'] += 1
        
        # Calculate average age
        if user.get('age'):
            total_age += user['age']
            age_count += 1
        
        # Count by location
        location = user.get('location', 'Not specified')
        stats['by_location'][location] = stats['by_location'].get(location, 0) + 1
        
        # Count by employment status
        employment = user.get('employment_status', 'Not specified')
        stats['by_employment'][employment] = stats['by_employment'].get(employment, 0) + 1
        
        # Count by gender
        gender = user.get('gender', 'Not specified')
        stats['by_gender'][gender] = stats['by_gender'].get(gender, 0) + 1
    
    if age_count > 0:
        stats['average_age'] = round(total_age / age_count, 1)
    
    return stats

def generate_application_stats(applications):
    """Generate application statistics"""
    stats = {
        'total_applications': len(applications),
        'approved_applications': 0,
        'pending_applications': 0,
        'rejected_applications': 0,
        'completion_rate': 0,
        'by_program': {},
        'by_month': {}
    }
    
    for application in applications:
        # Count by status
        status = application.get('status', 'Pending')
        if status == 'Approved':
            stats['approved_applications'] += 1
        elif status == 'Pending':
            stats['pending_applications'] += 1
        elif status == 'Rejected':
            stats['rejected_applications'] += 1
        
        # Count by program
        program_name = application.get('program_name', 'Unknown')
        stats['by_program'][program_name] = stats['by_program'].get(program_name, 0) + 1
        
        # Count by month
        if application.get('applied_at'):
            month_key = application['applied_at'].strftime('%Y-%m')
            stats['by_month'][month_key] = stats['by_month'].get(month_key, 0) + 1
    
    # Calculate completion rate (approved vs total)
    if stats['total_applications'] > 0:
        stats['completion_rate'] = round((stats['approved_applications'] / stats['total_applications']) * 100, 1)
    
    return stats

def admin_required(f):
    """Decorator to require admin privileges"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('is_admin'):
            flash('Administrator access required.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def login_required(f):
    """Decorator to require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('loggedin'):
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

def generate_pagination(page, per_page, total_count):
    """Generate pagination information"""
    pages = total_count // per_page + (1 if total_count % per_page > 0 else 0)
    return {
        'page': page,
        'per_page': per_page,
        'total_count': total_count,
        'pages': pages,
        'has_prev': page > 1,
        'has_next': page < pages,
        'prev_num': page - 1 if page > 1 else None,
        'next_num': page + 1 if page < pages else None
    }

def sanitize_filename(filename):
    """Sanitize filename to remove potentially dangerous characters"""
    # Keep only alphanumeric, dots, hyphens, and underscores
    import re
    filename = re.sub(r'[^a-zA-Z0-9._-]', '_', filename)
    return filename

def validate_email(email):
    """Validate email format"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone):
    """Validate phone number format"""
    import re
    # Basic phone validation - adjust pattern as needed
    pattern = r'^[\+]?[0-9\s\-\(\)]{10,}$'
    return re.match(pattern, phone) is not None

def get_client_ip():
    """Get client IP address"""
    if request.environ.get('HTTP_X_FORWARDED_FOR'):
        return request.environ['HTTP_X_FORWARDED_FOR'].split(',')[0]
    else:
        return request.environ['REMOTE_ADDR']

def log_activity(user_id, activity_type, description, ip_address=None):
    """Log user activity"""
    # This would typically save to a database
    activity_log = {
        'user_id': user_id,
        'activity_type': activity_type,
        'description': description,
        'ip_address': ip_address or get_client_ip(),
        'timestamp': datetime.now()
    }
    # In a real application, you would save this to a database
    print(f"Activity Log: {activity_log}")  # For demonstration

def export_to_csv(data, filename):
    """Export data to CSV format"""
    import csv
    from io import StringIO
    
    if not data:
        return None
    
    output = StringIO()
    writer = csv.writer(output)
    
    # Write header
    if data:
        writer.writerow(data[0].keys())
    
    # Write data
    for row in data:
        writer.writerow(row.values())
    
    return output.getvalue()

def export_to_json(data, filename):
    """Export data to JSON format"""
    return json.dumps(data, indent=2, default=str)

def format_currency(amount, currency='ZAR'):
    """Format currency amount"""
    if currency == 'ZAR':
        return f"R {amount:,.2f}"
    else:
        return f"{amount:,.2f} {currency}"