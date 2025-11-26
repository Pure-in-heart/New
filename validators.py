import re
from datetime import datetime
from flask import flash

class Validators:
    """Collection of validation methods for the application"""
    
    @staticmethod
    def validate_email(email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            return False, "Please enter a valid email address."
        return True, "Email is valid."
    
    @staticmethod
    def validate_password(password):
        """Validate password strength"""
        if len(password) < 8:
            return False, "Password must be at least 8 characters long."
        
        if not re.search(r'[A-Z]', password):
            return False, "Password must contain at least one uppercase letter."
        
        if not re.search(r'[a-z]', password):
            return False, "Password must contain at least one lowercase letter."
        
        if not re.search(r'\d', password):
            return False, "Password must contain at least one number."
        
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            return False, "Password must contain at least one special character."
        
        return True, "Password is strong."
    
    @staticmethod
    def validate_phone(phone):
        """Validate phone number (South African format)"""
        # Remove any non-digit characters
        clean_phone = re.sub(r'\D', '', phone)
        
        # South African phone numbers are 10 digits starting with 0
        if len(clean_phone) == 10 and clean_phone.startswith('0'):
            return True, "Phone number is valid."
        else:
            return False, "Please enter a valid South African phone number."
    
    @staticmethod
    def validate_id_number(id_number):
        """Validate South African ID number"""
        # Remove any non-digit characters
        clean_id = re.sub(r'\D', '', id_number)
        
        # South African ID numbers are 13 digits
        if len(clean_id) != 13:
            return False, "ID number must be 13 digits."
        
        # Basic format validation (you might want to add more sophisticated validation)
        try:
            # Extract date parts
            year = int(clean_id[0:2])
            month = int(clean_id[2:4])
            day = int(clean_id[4:6])
            
            # Convert year to full year (assuming 1900s for now)
            full_year = 1900 + year if year >= 0 else 2000 + year
            
            # Validate date
            datetime(full_year, month, day)
            
        except ValueError:
            return False, "Invalid date in ID number."
        
        return True, "ID number appears valid."
    
    @staticmethod
    def validate_age(age, min_age=16, max_age=100):
        """Validate age range"""
        try:
            age_int = int(age)
            if min_age <= age_int <= max_age:
                return True, "Age is valid."
            else:
                return False, f"Age must be between {min_age} and {max_age}."
        except (ValueError, TypeError):
            return False, "Please enter a valid age."
    
    @staticmethod
    def validate_name(name):
        """Validate person's name"""
        if not name or len(name.strip()) < 2:
            return False, "Name must be at least 2 characters long."
        
        if len(name) > 50:
            return False, "Name cannot exceed 50 characters."
        
        # Allow letters, spaces, hyphens, and apostrophes
        if not re.match(r'^[a-zA-Z\s\-\'\.]+$', name):
            return False, "Name can only contain letters, spaces, hyphens, and apostrophes."
        
        return True, "Name is valid."
    
    @staticmethod
    def validate_location(location):
        """Validate location name"""
        if not location or len(location.strip()) < 2:
            return False, "Location must be at least 2 characters long."
        
        if len(location) > 100:
            return False, "Location cannot exceed 100 characters."
        
        return True, "Location is valid."
    
    @staticmethod
    def validate_file_upload(file, allowed_extensions=None, max_size_mb=16):
        """Validate file upload"""
        if not file or file.filename == '':
            return False, "No file selected."
        
        if allowed_extensions:
            if not Validators.validate_file_extension(file.filename, allowed_extensions):
                return False, f"File type not allowed. Allowed types: {', '.join(allowed_extensions)}"
        
        # Check file size
        file.seek(0, 2)  # Seek to end
        file_size = file.tell()
        file.seek(0)  # Reset file pointer
        
        max_size_bytes = max_size_mb * 1024 * 1024
        if file_size > max_size_bytes:
            return False, f"File size exceeds maximum allowed size of {max_size_mb}MB."
        
        if file_size == 0:
            return False, "File is empty."
        
        return True, "File is valid."
    
    @staticmethod
    def validate_file_extension(filename, allowed_extensions):
        """Validate file extension"""
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in allowed_extensions
    
    @staticmethod
    def validate_date(date_string, format='%Y-%m-%d', min_date=None, max_date=None):
        """Validate date string"""
        try:
            date_obj = datetime.strptime(date_string, format)
            
            if min_date and date_obj < min_date:
                return False, f"Date cannot be before {min_date.strftime(format)}."
            
            if max_date and date_obj > max_date:
                return False, f"Date cannot be after {max_date.strftime(format)}."
            
            return True, "Date is valid."
        
        except ValueError:
            return False, f"Invalid date format. Please use {format}."
    
    @staticmethod
    def validate_employment_status(status):
        """Validate employment status"""
        valid_statuses = ['Employed', 'Unemployed', 'Student', 'Self-Employed', 'Other']
        if status in valid_statuses:
            return True, "Employment status is valid."
        else:
            return False, f"Invalid employment status. Must be one of: {', '.join(valid_statuses)}"
    
    @staticmethod
    def validate_gender(gender):
        """Validate gender selection"""
        valid_genders = ['Male', 'Female', 'Other']
        if gender in valid_genders:
            return True, "Gender is valid."
        else:
            return False, f"Invalid gender. Must be one of: {', '.join(valid_genders)}"
    
    @staticmethod
    def validate_qualifications(qualifications):
        """Validate qualifications text"""
        if not qualifications:
            return True, "Qualifications field is optional."
        
        if len(qualifications) > 1000:
            return False, "Qualifications cannot exceed 1000 characters."
        
        return True, "Qualifications are valid."
    
    @staticmethod
    def validate_skills(skills):
        """Validate skills text"""
        if not skills:
            return True, "Skills field is optional."
        
        if len(skills) > 1000:
            return False, "Skills cannot exceed 1000 characters."
        
        return True, "Skills are valid."
    
    @staticmethod
    def validate_program_name(name):
        """Validate program name"""
        if not name or len(name.strip()) < 5:
            return False, "Program name must be at least 5 characters long."
        
        if len(name) > 200:
            return False, "Program name cannot exceed 200 characters."
        
        return True, "Program name is valid."
    
    @staticmethod
    def validate_program_description(description):
        """Validate program description"""
        if not description or len(description.strip()) < 10:
            return False, "Program description must be at least 10 characters long."
        
        if len(description) > 2000:
            return False, "Program description cannot exceed 2000 characters."
        
        return True, "Program description is valid."
    
    @staticmethod
    def validate_news_title(title):
        """Validate news title"""
        if not title or len(title.strip()) < 5:
            return False, "News title must be at least 5 characters long."
        
        if len(title) > 200:
            return False, "News title cannot exceed 200 characters."
        
        return True, "News title is valid."
    
    @staticmethod
    def validate_news_content(content):
        """Validate news content"""
        if not content or len(content.strip()) < 10:
            return False, "News content must be at least 10 characters long."
        
        if len(content) > 5000:
            return False, "News content cannot exceed 5000 characters."
        
        return True, "News content is valid."

class FormValidator:
    """Form validation helper class"""
    
    def __init__(self, form_data):
        self.form_data = form_data
        self.errors = {}
        self.validated_data = {}
    
    def validate_field(self, field_name, validator_method, *args, **kwargs):
        """Validate a single field"""
        value = self.form_data.get(field_name)
        
        if 'required' in kwargs and kwargs.pop('required') and not value:
            self.errors[field_name] = "This field is required."
            return self
        
        if value:  # Only validate if value is provided
            is_valid, message = validator_method(value, *args, **kwargs)
            if not is_valid:
                self.errors[field_name] = message
            else:
                self.validated_data[field_name] = value
        
        return self
    
    def validate_custom(self, field_name, validation_func, error_message):
        """Custom validation for a field"""
        value = self.form_data.get(field_name)
        if value and not validation_func(value):
            self.errors[field_name] = error_message
        elif value:
            self.validated_data[field_name] = value
        
        return self
    
    def validate_password_match(self, password_field, confirm_field):
        """Validate that password and confirm password match"""
        password = self.form_data.get(password_field)
        confirm_password = self.form_data.get(confirm_field)
        
        if password and confirm_password and password != confirm_password:
            self.errors[confirm_field] = "Passwords do not match."
        
        return self
    
    def is_valid(self):
        """Check if form is valid"""
        return len(self.errors) == 0
    
    def get_errors(self):
        """Get validation errors"""
        return self.errors
    
    def get_validated_data(self):
        """Get validated data"""
        return self.validated_data
    
    def flash_errors(self):
        """Flash validation errors"""
        for field, error in self.errors.items():
            flash(f"{field.replace('_', ' ').title()}: {error}", 'error')