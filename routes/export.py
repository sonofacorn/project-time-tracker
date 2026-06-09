from flask import Blueprint, redirect, url_for, flash
from models import WorkLog
import openpyxl
from datetime import datetime
import os

export_bp = Blueprint('export', __name__)

@export_bp.route('/export')
def export_excel():
    logs = WorkLog.query.all()
    
    if not logs:
        flash('내보낼 데이터가 없습니다.', 'warning')
        return redirect(url_for('admin.admin'))
        
    # 엑셀 파일 생성
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "업무시간"
    
    headers = ['날짜', '직원', '프로젝트', '시간', '비고']
    ws.append(headers)
    
    for log in logs:
        ws.append([
            log.work_date.strftime('%Y-%m-%d'),
            log.employee.name,
            log.project.name,
            log.hours,
            log.memo or ''
        ])
    
    # 📝 파일명 정의 (예: 업무시간_20260610.xlsx)
    filename = f"업무시간_{datetime.now().strftime('%Y%m%d')}.xlsx"
    
    # ⭐ [핵심 변경 부분] 내 PC의 진짜 '다운로드' 폴더 경로를 컴퓨터가 알아서 찾아내도록 설정합니다.
    user_home = os.path.expanduser('~')  # 예: C:\Users\김민준
    download_folder = os.path.join(user_home, 'Downloads')  # 예: C:\Users\김민준\Downloads
    full_path = os.path.join(download_folder, filename)
    
    # 해당 폴더에 저장하기
    wb.save(full_path)
    
    flash(f'엑셀 파일이 내 PC 다운로드 폴더에 성공적으로 저장되었습니다!', 'success')
    return redirect(url_for('admin.admin'))