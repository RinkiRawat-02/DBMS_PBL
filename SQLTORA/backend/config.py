class Config:
    HOST = '127.0.0.1'
    PORT = 5000
    DEBUG = True
    CORS_ORIGINS = '*'
    SAMPLE_SCHEMA = {
        'employees': ['id', 'name', 'department_id', 'salary', 'hire_date'],
        'departments': ['id', 'name', 'location'],
        'projects': ['id', 'name', 'budget', 'department_id'],
        'managers': ['id', 'name'],
        'contractors': ['id', 'name', 'rate']
    }
    LOG_LEVEL = 'INFO'
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'