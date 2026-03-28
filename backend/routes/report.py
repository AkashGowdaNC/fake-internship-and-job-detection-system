from flask import Blueprint

report_bp = Blueprint("report", __name__)

_store = {}

def store_result(job_id, job_data, result):
    _store[job_id] = {"job": job_data, "result": result}

def get_result(job_id):
    return _store.get(job_id)