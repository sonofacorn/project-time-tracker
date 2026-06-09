from flask import Blueprint, render_template
from models import Employee, Project, WorkLog, db
from sqlalchemy import func
from datetime import datetime
import json

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/dashboard')
def dashboard():
    total_projects = Project.query.count()
    total_employees = Employee.query.count()
    
    # 이번 달 총 업무시간 계산
    today = datetime.today()
    this_month_hours = db.session.query(func.sum(WorkLog.hours)).filter(
        func.strftime('%Y-%m', WorkLog.work_date) == today.strftime('%Y-%m')
    ).scalar() or 0.0

    # 1. 프로젝트별 통계
    proj_stats = db.session.query(Project.name, func.sum(WorkLog.hours)).join(WorkLog).group_by(Project.id).all()
    proj_labels = [p[0] for p in proj_stats]
    proj_data = [p[1] for p in proj_stats]

    # 2. 직원별 통계
    emp_stats = db.session.query(Employee.name, func.sum(WorkLog.hours)).join(WorkLog).group_by(Employee.id).all()
    emp_labels = [e[0] for e in emp_stats]
    emp_data = [e[1] for e in emp_stats]

    # 3. 분기별 통계 (에러가 나던 부분을 가장 안전하고 순수한 파이썬 방식으로 수정했습니다)
    all_logs = db.session.query(WorkLog.work_date, WorkLog.hours).all()
    
    q_data = {'2026 Q1': 0, '2026 Q2': 0, '2026 Q3': 0, '2026 Q4': 0}
    for log in all_logs:
        if log.work_date.year == 2026:
            quarter = (log.work_date.month - 1) // 3 + 1
            q_data[f'2026 Q{quarter}'] += log.hours

    return render_template('dashboard.html', 
                           total_projects=total_projects, 
                           total_employees=total_employees, 
                           this_month_hours=this_month_hours,
                           proj_labels=json.dumps(proj_labels), proj_data=json.dumps(proj_data),
                           emp_labels=json.dumps(emp_labels), emp_data=json.dumps(emp_data),
                           q_labels=json.dumps(list(q_data.keys())), q_data=json.dumps(list(q_data.values())))