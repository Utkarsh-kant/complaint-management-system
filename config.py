import os

class Config:
    """Base configuration class."""
    # CSRF and Session Security
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-1298471903847')
    
    # Database Settings
    DB_USER = os.environ.get('DB_USER', 'root')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', 'rootpassword')
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_PORT = os.environ.get('DB_PORT', '3306')
    DB_NAME = os.environ.get('DB_NAME', 'complaint_system')

    # Construct MySQL URI if DB_HOST is explicitly defined or if running inside docker
    # Fallback to a local SQLite database for easy development and quick setup
    mysql_uri = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    
    # We check if environment dictates to force SQLite, or default to SQLite on localhost
    # unless DB_TYPE is set to 'mysql'
    db_type = os.environ.get('DB_TYPE', 'sqlite')
    if db_type == 'mysql':
        SQLALCHEMY_DATABASE_URI = mysql_uri
    else:
        # Resolve path to ensure SQLite DB resides inside the app container/folder
        base_dir = os.path.abspath(os.path.dirname(__file__))
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(base_dir, 'complaints.db')}"

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # PDF report store
    UPLOAD_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'app', 'static', 'reports')
    
    # Mail Config (Mock / Ready for SMTP integration)
    MAIL_SERVER = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.environ.get('MAIL_PORT', 587))
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'true').lower() == 'true'
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME', 'mock-sender@gmail.com')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD', 'mock-password')
