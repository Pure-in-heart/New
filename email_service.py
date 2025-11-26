import smtplib
from email.mime.text import MimeText
from email.mime.multipart import MimeMultipart
from email.mime.application import MimeApplication
import os
from datetime import datetime
from flask import render_template_string

class EmailService:
    """Email service for sending various types of emails"""
    
    def __init__(self, app=None):
        self.app = app
        self.smtp_host = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.environ.get('MAIL_PORT', 587))
        self.smtp_username = os.environ.get('MAIL_USERNAME')
        self.smtp_password = os.environ.get('MAIL_PASSWORD')
        self.from_email = os.environ.get('MAIL_FROM', 'noreply@elidz-skills.co.za')
    
    def init_app(self, app):
        """Initialize with Flask app"""
        self.app = app
    
    def send_email(self, to_email, subject, html_content, text_content=None, attachments=None):
        """Send email with HTML content"""
        try:
            # Create message
            msg = MimeMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.from_email
            msg['To'] = to_email
            
            # Create text version
            if text_content:
                text_part = MimeText(text_content, 'plain')
                msg.attach(text_part)
            
            # Create HTML version
            html_part = MimeText(html_content, 'html')
            msg.attach(html_part)
            
            # Add attachments
            if attachments:
                for attachment in attachments:
                    with open(attachment['path'], 'rb') as file:
                        part = MimeApplication(file.read(), Name=attachment['filename'])
                    part['Content-Disposition'] = f'attachment; filename="{attachment["filename"]}"'
                    msg.attach(part)
            
            # Send email
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)
            
            self._log_email_sent(to_email, subject)
            return True
            
        except Exception as e:
            self._log_email_error(to_email, subject, str(e))
            return False
    
    def send_welcome_email(self, user_email, user_name):
        """Send welcome email to new user"""
        subject = "Welcome to ELIDZ Skills Development Portal"
        
        html_content = render_template_string('''
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
                .container { max-width: 600px; margin: 0 auto; padding: 20px; }
                .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; }
                .content { padding: 30px; background: #f8f9fa; }
                .footer { padding: 20px; text-align: center; color: #666; font-size: 14px; }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Welcome to ELIDZ Skills Development Portal</h1>
                </div>
                <div class="content">
                    <h2>Hello {{ user_name }},</h2>
                    <p>Welcome to the ELIDZ Skills Development Portal! Your account has been successfully created.</p>
                    
                    <h3>What you can do:</h3>
                    <ul>
                        <li>Browse and apply for skills development programs</li>
                        <li>Track your application status</li>
                        <li>Update your profile information</li>
                        <li>Receive updates on new opportunities</li>
                    </ul>
                    
                    <p>Get started by exploring our available programs and begin your skills development journey today!</p>
                    
                    <p style="text-align: center; margin: 30px 0;">
                        <a href="{{ site_url }}/skills-programs" style="background: #667eea; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block;">
                            Browse Programs
                        </a>
                    </p>
                    
                    <p>If you have any questions, please don't hesitate to contact our support team.</p>
                </div>
                <div class="footer">
                    <p>ELIDZ Skills Development Portal<br>
                    East London Industrial Development Zone<br>
                    Email: support@elidz-skills.co.za | Phone: +27 41 123 4567</p>
                    <p>&copy; {{ current_year }} ELIDZ. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        ''', user_name=user_name, site_url="https://skills.elidz.co.za", current_year=datetime.now().year)
        
        text_content = f"""
        Welcome to ELIDZ Skills Development Portal!
        
        Hello {user_name},
        
        Welcome to the ELIDZ Skills Development Portal! Your account has been successfully created.
        
        What you can do:
        - Browse and apply for skills development programs
        - Track your application status
        - Update your profile information
        - Receive updates on new opportunities
        
        Get started by exploring our available programs at: https://skills.elidz.co.za/skills-programs
        
        If you have any questions, please contact our support team at support@elidz-skills.co.za
        
        ELIDZ Skills Development Portal
        East London Industrial Development Zone
        Email: support@elidz-skills.co.za | Phone: +27 41 123 4567
        
        © {datetime.now().year} ELIDZ. All rights reserved.
        """
        
        return self.send_email(user_email, subject, html_content, text_content)
    
    def send_password_reset_email(self, user_email, reset_token, user_name):
        """Send password reset email"""
        subject = "Password Reset Request - ELIDZ Skills Development Portal"
        reset_url = f"https://skills.elidz.co.za/reset-password/{reset_token}"
        
        html_content = render_template_string('''
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
                .container { max-width: 600px; margin: 0 auto; padding: 20px; }
                .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; }
                .content { padding: 30px; background: #f8f9fa; }
                .footer { padding: 20px; text-align: center; color: #666; font-size: 14px; }
                .warning { background: #fff3cd; border: 1px solid #ffeaa7; padding: 15px; border-radius: 5px; margin: 20px 0; }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Password Reset Request</h1>
                </div>
                <div class="content">
                    <h2>Hello {{ user_name }},</h2>
                    <p>We received a request to reset your password for your ELIDZ Skills Development Portal account.</p>
                    
                    <div class="warning">
                        <p><strong>Important:</strong> This password reset link will expire in 24 hours.</p>
                    </div>
                    
                    <p style="text-align: center; margin: 30px 0;">
                        <a href="{{ reset_url }}" style="background: #667eea; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block;">
                            Reset Your Password
                        </a>
                    </p>
                    
                    <p>If the button above doesn't work, copy and paste this link into your browser:</p>
                    <p style="word-break: break-all; background: white; padding: 10px; border-radius: 5px; border: 1px solid #ddd;">
                        {{ reset_url }}
                    </p>
                    
                    <p>If you didn't request a password reset, please ignore this email. Your account remains secure.</p>
                </div>
                <div class="footer">
                    <p>ELIDZ Skills Development Portal<br>
                    East London Industrial Development Zone<br>
                    Email: support@elidz-skills.co.za | Phone: +27 41 123 4567</p>
                    <p>&copy; {{ current_year }} ELIDZ. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        ''', user_name=user_name, reset_url=reset_url, current_year=datetime.now().year)
        
        text_content = f"""
        Password Reset Request - ELIDZ Skills Development Portal
        
        Hello {user_name},
        
        We received a request to reset your password for your ELIDZ Skills Development Portal account.
        
        Important: This password reset link will expire in 24 hours.
        
        To reset your password, click the following link:
        {reset_url}
        
        If the link doesn't work, copy and paste it into your browser.
        
        If you didn't request a password reset, please ignore this email. Your account remains secure.
        
        ELIDZ Skills Development Portal
        East London Industrial Development Zone
        Email: support@elidz-skills.co.za | Phone: +27 41 123 4567
        
        © {datetime.now().year} ELIDZ. All rights reserved.
        """
        
        return self.send_email(user_email, subject, html_content, text_content)
    
    def send_application_submission_email(self, user_email, user_name, program_name, application_id):
        """Send email confirming application submission"""
        subject = f"Application Submitted - {program_name}"
        
        html_content = render_template_string('''
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
                .container { max-width: 600px; margin: 0 auto; padding: 20px; }
                .header { background: linear-gradient(135deg, #28a745 0%, #20c997 100%); color: white; padding: 30px; text-align: center; }
                .content { padding: 30px; background: #f8f9fa; }
                .footer { padding: 20px; text-align: center; color: #666; font-size: 14px; }
                .info-box { background: white; padding: 20px; border-radius: 5px; border-left: 4px solid #28a745; margin: 20px 0; }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Application Submitted Successfully!</h1>
                </div>
                <div class="content">
                    <h2>Hello {{ user_name }},</h2>
                    <p>Thank you for applying to the <strong>{{ program_name }}</strong> program.</p>
                    
                    <div class="info-box">
                        <h3>Application Details</h3>
                        <p><strong>Program:</strong> {{ program_name }}</p>
                        <p><strong>Application ID:</strong> APP-{{ application_id }}</p>
                        <p><strong>Submission Date:</strong> {{ submission_date }}</p>
                    </div>
                    
                    <h3>What Happens Next?</h3>
                    <ol>
                        <li>Your application will be reviewed by our selection committee</li>
                        <li>You may be contacted for additional information or an interview</li>
                        <li>You will receive a decision via email within 2-3 weeks</li>
                        <li>Check your profile for application status updates</li>
                    </ol>
                    
                    <p>You can track your application status by logging into your account.</p>
                    
                    <p style="text-align: center; margin: 30px 0;">
                        <a href="{{ site_url }}/profile" style="background: #667eea; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block;">
                            View My Profile
                        </a>
                    </p>
                    
                    <p>If you have any questions about your application, please contact our support team.</p>
                </div>
                <div class="footer">
                    <p>ELIDZ Skills Development Portal<br>
                    East London Industrial Development Zone<br>
                    Email: support@elidz-skills.co.za | Phone: +27 41 123 4567</p>
                    <p>&copy; {{ current_year }} ELIDZ. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        ''', user_name=user_name, program_name=program_name, application_id=application_id,
             submission_date=datetime.now().strftime('%Y-%m-%d'), site_url="https://skills.elidz.co.za",
             current_year=datetime.now().year)
        
        text_content = f"""
        Application Submitted - {program_name}
        
        Hello {user_name},
        
        Thank you for applying to the {program_name} program.
        
        Application Details:
        - Program: {program_name}
        - Application ID: APP-{application_id}
        - Submission Date: {datetime.now().strftime('%Y-%m-%d')}
        
        What Happens Next?
        1. Your application will be reviewed by our selection committee
        2. You may be contacted for additional information or an interview
        3. You will receive a decision via email within 2-3 weeks
        4. Check your profile for application status updates
        
        You can track your application status by logging into your account at: https://skills.elidz.co.za/profile
        
        If you have any questions about your application, please contact our support team at support@elidz-skills.co.za
        
        ELIDZ Skills Development Portal
        East London Industrial Development Zone
        Email: support@elidz-skills.co.za | Phone: +27 41 123 4567
        
        © {datetime.now().year} ELIDZ. All rights reserved.
        """
        
        return self.send_email(user_email, subject, html_content, text_content)
    
    def send_application_status_update(self, user_email, user_name, program_name, application_id, new_status, notes=None):
        """Send email notification for application status update"""
        subject = f"Application Update - {program_name}"
        
        status_colors = {
            'Approved': '#28a745',
            'Rejected': '#dc3545',
            'Under Review': '#ffc107'
        }
        
        status_color = status_colors.get(new_status, '#6c757d')
        
        html_content = render_template_string('''
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
                .container { max-width: 600px; margin: 0 auto; padding: 20px; }
                .header { background: linear-gradient(135deg, {{ status_color }} 0%, #20c997 100%); color: white; padding: 30px; text-align: center; }
                .content { padding: 30px; background: #f8f9fa; }
                .footer { padding: 20px; text-align: center; color: #666; font-size: 14px; }
                .status-box { background: white; padding: 20px; border-radius: 5px; border-left: 4px solid {{ status_color }}; margin: 20px 0; }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Application Status Update</h1>
                </div>
                <div class="content">
                    <h2>Hello {{ user_name }},</h2>
                    <p>There has been an update to your application for the <strong>{{ program_name }}</strong> program.</p>
                    
                    <div class="status-box">
                        <h3>Current Status: <span style="color: {{ status_color }};">{{ new_status }}</span></h3>
                        <p><strong>Program:</strong> {{ program_name }}</p>
                        <p><strong>Application ID:</strong> APP-{{ application_id }}</p>
                        <p><strong>Update Date:</strong> {{ update_date }}</p>
                        {% if notes %}
                        <p><strong>Notes:</strong> {{ notes }}</p>
                        {% endif %}
                    </div>
                    
                    {% if new_status == 'Approved' %}
                    <p>Congratulations! Your application has been approved. You will receive further instructions soon.</p>
                    {% elif new_status == 'Rejected' %}
                    <p>We appreciate your interest in our program. While your application was not successful at this time, we encourage you to apply for other programs that may match your skills and interests.</p>
                    {% elif new_status == 'Under Review' %}
                    <p>Your application is currently under review. We may contact you for additional information if needed.</p>
                    {% endif %}
                    
                    <p style="text-align: center; margin: 30px 0;">
                        <a href="{{ site_url }}/profile" style="background: #667eea; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block;">
                            View Application Details
                        </a>
                    </p>
                    
                    <p>If you have any questions, please contact our support team.</p>
                </div>
                <div class="footer">
                    <p>ELIDZ Skills Development Portal<br>
                    East London Industrial Development Zone<br>
                    Email: support@elidz-skills.co.za | Phone: +27 41 123 4567</p>
                    <p>&copy; {{ current_year }} ELIDZ. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        ''', user_name=user_name, program_name=program_name, application_id=application_id,
             new_status=new_status, status_color=status_color, notes=notes,
             update_date=datetime.now().strftime('%Y-%m-%d'), site_url="https://skills.elidz.co.za",
             current_year=datetime.now().year)
        
        text_content = f"""
        Application Update - {program_name}
        
        Hello {user_name},
        
        There has been an update to your application for the {program_name} program.
        
        Application Details:
        - Program: {program_name}
        - Application ID: APP-{application_id}
        - New Status: {new_status}
        - Update Date: {datetime.now().strftime('%Y-%m-%d')}
        {f"- Notes: {notes}" if notes else ""}
        
        {f"Congratulations! Your application has been approved. You will receive further instructions soon." if new_status == 'Approved' else ""}
        {f"We appreciate your interest in our program. While your application was not successful at this time, we encourage you to apply for other programs." if new_status == 'Rejected' else ""}
        {f"Your application is currently under review. We may contact you for additional information if needed." if new_status == 'Under Review' else ""}
        
        View your application details at: https://skills.elidz.co.za/profile
        
        If you have any questions, please contact our support team at support@elidz-skills.co.za
        
        ELIDZ Skills Development Portal
        East London Industrial Development Zone
        Email: support@elidz-skills.co.za | Phone: +27 41 123 4567
        
        © {datetime.now().year} ELIDZ. All rights reserved.
        """
        
        return self.send_email(user_email, subject, html_content, text_content)
    
    def send_news_notification(self, user_email, user_name, news_title, news_content, news_url):
        """Send news notification email"""
        subject = f"News Update: {news_title}"
        
        html_content = render_template_string('''
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
                .container { max-width: 600px; margin: 0 auto; padding: 20px; }
                .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; }
                .content { padding: 30px; background: #f8f9fa; }
                .footer { padding: 20px; text-align: center; color: #666; font-size: 14px; }
                .news-preview { background: white; padding: 20px; border-radius: 5px; border: 1px solid #ddd; margin: 20px 0; }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Latest News Update</h1>
                </div>
                <div class="content">
                    <h2>Hello {{ user_name }},</h2>
                    <p>We have an important update from ELIDZ Skills Development Portal that we think you'll find interesting.</p>
                    
                    <div class="news-preview">
                        <h3>{{ news_title }}</h3>
                        <p>{{ news_preview }}...</p>
                    </div>
                    
                    <p style="text-align: center; margin: 30px 0;">
                        <a href="{{ news_url }}" style="background: #667eea; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block;">
                            Read Full Article
                        </a>
                    </p>
                    
                    <p>Stay updated with the latest skills development opportunities and news by regularly visiting our portal.</p>
                </div>
                <div class="footer">
                    <p>ELIDZ Skills Development Portal<br>
                    East London Industrial Development Zone<br>
                    Email: support@elidz-skills.co.za | Phone: +27 41 123 4567</p>
                    <p>&copy; {{ current_year }} ELIDZ. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        ''', user_name=user_name, news_title=news_title, news_preview=news_content[:200],
             news_url=news_url, current_year=datetime.now().year)
        
        text_content = f"""
        News Update: {news_title}
        
        Hello {user_name},
        
        We have an important update from ELIDZ Skills Development Portal that we think you'll find interesting.
        
        {news_title}
        {news_content[:200]}...
        
        Read the full article at: {news_url}
        
        Stay updated with the latest skills development opportunities and news by regularly visiting our portal.
        
        ELIDZ Skills Development Portal
        East London Industrial Development Zone
        Email: support@elidz-skills.co.za | Phone: +27 41 123 4567
        
        © {datetime.now().year} ELIDZ. All rights reserved.
        """
        
        return self.send_email(user_email, subject, html_content, text_content)
    
    def _log_email_sent(self, to_email, subject):
        """Log successful email sending"""
        print(f"Email sent to {to_email}: {subject}")
        # In production, you might want to log to a database or file
    
    def _log_email_error(self, to_email, subject, error):
        """Log email sending errors"""
        print(f"Failed to send email to {to_email}: {subject} - Error: {error}")
        # In production, you might want to log to a database or file

# Create a global instance
email_service = EmailService()