import os

DB_CONFIG = {
    'host': os.getenv('MYSQL_HOST'),
    'port': int(os.getenv('MYSQL_PORT', 26816)),
    'database': os.getenv('MYSQL_DATABASE', 'EcoMonitor'),
    'user': os.getenv('MYSQL_USER'),
    'password': os.getenv('DB_PASSWORD'),
    'time_zone': '-06:00',
}