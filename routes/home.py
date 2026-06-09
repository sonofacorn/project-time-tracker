from flask import Blueprint, render_template, request, redirect, flash, url_for
from models import db, Employee, Project, WorkLog
from datetime import datetime

home_bp = Blueprint('home', __name__)

# 1. 업무 입력 화면
@home_bp.route('/', methods=['GET', 'POST'])
def index():
    user_ip = request.remote_addr
    current_user = Employee.query.filter_by(ip_address=user_ip).first()

    if request.method == 'POST':
        employee_id = current_user.id if current_user else request.form.get('employee_id')
        project_id = request.form.get('project_id')
        work_date = datetime.strptime(request.form.get('work_date'), '%Y-%m-%d').date()
        hours = float(request.form.get('hours'))
        memo = request.form.get('memo')
        
        if not employee_id:
            flash('인식된 직원이 없습니다. 관리자 창에서 IP를 등록해주세요.', 'danger')
            return redirect(url_for('home.index'))

        log = WorkLog(employee_id=employee_id, project_id=project_id, work_date=work_date, hours=hours, memo=memo)
        db.session.add(log)
        db.session.commit()
        
        flash('업무가 성공적으로 저장되었습니다.', 'success')
        return redirect(url_for('home.index'))
        
    employees = Employee.query.order_by(Employee.name).all()
    projects = Project.query.order_by(Project.name).all()
    today = datetime.today().strftime('%Y-%m-%d')
    
    return render_template('home.html', employees=employees, projects=projects, today=today, current_user=current_user, user_ip=user_ip)


# 2. 업무 조회 화면
@home_bp.route('/worklogs')
def worklogs():
    page = request.args.get('page', 1, type=int)
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    emp_id = request.args.get('employee_id')
    proj_id = request.args.get('project_id')
    
    query = WorkLog.query
    
    if start_date:
        query = query.filter(WorkLog.work_date >= datetime.strptime(start_date, '%Y-%m-%d').date())
    if end_date:
        query = query.filter(WorkLog.work_date <= datetime.strptime(end_date, '%Y-%m-%d').date())
    if emp_id:
        query = query.filter(WorkLog.employee_id == emp_id)
    if proj_id:
        query = query.filter(WorkLog.project_id == proj_id)
        
    pagination = query.order_by(WorkLog.work_date.desc(), WorkLog.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    
    employees = Employee.query.order_by(Employee.name).all()
    projects = Project.query.order_by(Project.name).all()
    
    return render_template('worklogs.html', pagination=pagination, employees=employees, projects=projects, search_args=request.args)


# 🛠️ 업무 기록 수정 기능 (단 하나만 깨끗하게 존재하도록 정리했습니다!)
@home_bp.route('/worklogs/edit/<int:id>', methods=['POST'])
def edit_worklog(id):
    log = WorkLog.query.get_or_404(id)
    
    log.project_id = int(request.form.get('project_id'))
    log.work_date = datetime.strptime(request.form.get('work_date'), '%Y-%m-%d').date()
    log.hours = float(request.form.get('hours'))
    log.memo = request.form.get('memo')
    
    db.session.commit()
    
    flash('업무 기록이 성공적으로 수정되었습니다.', 'success')
    return redirect(url_for('home.worklogs'))


# ❌ 업무 기록 삭제 기능
@home_bp.route('/worklogs/delete/<int:id>')
def delete_worklog(id):
    log = WorkLog.query.get_or_404(id)
    db.session.delete(log)
    db.session.commit()
    flash('업무 기록이 삭제되었습니다.', 'warning')
    return redirect(request.referrer or url_for('home.worklogs'))