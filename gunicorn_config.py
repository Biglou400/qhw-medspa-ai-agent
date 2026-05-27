"""Gunicorn configuration for production deployment"""
import multiprocessing

# Server socket
bind = "0.0.0.0:8000"
backlog = 2048

# Worker processes
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
worker_connections = 1000
timeout = 120
keepalive = 5

# Restart workers after this many requests to prevent memory leaks
max_requests = 1000
max_requests_jitter = 50

# Logging
accesslog = "/home/ubuntu/qhw_medspa_ai_agent/logs/access.log"
errorlog = "/home/ubuntu/qhw_medspa_ai_agent/logs/error.log"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s"'

# Process naming
proc_name = "qhw_medspa_ai_agent"

# Server mechanics
daemon = False
pidfile = "/home/ubuntu/qhw_medspa_ai_agent/gunicorn.pid"
user = None
group = None
tmp_upload_dir = None

# SSL (if needed in future)
# keyfile = None
# certfile = None

