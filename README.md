# ELIDZ Skills Development Portal

A comprehensive web application for skills development program management, user registration, and administrative reporting.

## Features

### User Features
- User registration and profile management
- Skills program browsing and applications
- Document upload functionality
- Password and email change capabilities
- News and updates viewing

### Admin Features
- User management and demographics
- Program management
- Application processing
- Comprehensive reporting system
- Login activity monitoring

## Installation

1. Clone the repository
2. Create a virtual environment: `python -m venv venv`
3. Activate virtual environment: `venv\Scripts\activate` (Windows) or `source venv/bin/activate` (Linux/Mac)
4. Install dependencies: `pip install -r requirements.txt`
5. Set up MySQL database and import `skills_portal.sql`
6. Configure environment variables in `.env` file
7. Run the application: `python app.py`

## Database Setup

1. Create MySQL database named `skills_portal`
2. Import the schema: `mysql -u username -p skills_portal < skills_portal.sql`

## Configuration

Update the following in `config.py` or `.env`:
- Database credentials
- Email settings
- Secret key
- Upload paths

## Usage

1. Access the application at `http://localhost:5000`
2. Register as a new user or use admin credentials:
   - Email: `admin@elidz.co.za`
   - Password: `admin123`

## File Structure

See the complete file structure in the project documentation.

## Support

For support, email: support@elidz-skills.co.za