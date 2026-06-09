from flask import Blueprint, render_template, request, redirect, url_for, flash
from models import db, Employee, Project

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add_project':
            name = request.form.get('project_name')
            if name:
                db.session.add(Project(name=name))
                db.session.commit()
                flash('프로젝트가 등록되었습니다.', 'success')
        elif action == 'add_employee':
            name = request.form.get('employee_name')
            ip = request.form.get('employee_ip') # 💻 IP 주소 가져오기
            if name and ip:
                db.session.add(Employee(name=name, ip_address=ip))
                db.session.commit()
                flash('직원과 컴퓨터 IP가 등록되었습니다.', 'success')
        return redirect(url_for('admin.admin'))

    projects = Project.query.order_by(Project.created_at.desc()).all()
    employees = Employee.query.order_by(Employee.created_at.desc()).all()
    return render_template('admin.html', projects=projects, employees=employees)

@admin_bp.route('/admin/delete/<string:type>/<int:id>')
def delete_item(type, id):
    if type == 'project':
        item = Project.query.get_or_404(id)
    elif type == 'employee':
        item = Employee.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    flash('삭제가 완료되었습니다.', 'success')
    return redirect(url_for('admin.admin'))