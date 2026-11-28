# File Location: labs/lab_05_microservices_demo/user-service/gunicorn.conf.py

# Loaded automatically by gunicorn from the working directory.
import os
import shutil

from prometheus_client import multiprocess


def on_starting(server):
    # Start each container with an empty prometheus_client multiprocess dir
    path = os.environ.get('PROMETHEUS_MULTIPROC_DIR')
    if path:
        shutil.rmtree(path, ignore_errors=True)
        os.makedirs(path, exist_ok=True)


def child_exit(server, worker):
    if os.environ.get('PROMETHEUS_MULTIPROC_DIR'):
        multiprocess.mark_process_dead(worker.pid)
