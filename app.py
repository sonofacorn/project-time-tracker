import os
from flask import Flask
from models import db

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'project_tracker_secret_key'

# 네트워크 공유 폴더 경로 설정 (테스트용 로컬 폴더)
app.config['NETWORK_PATH'] = r"./network_share"

db.init_app(app)

if not os.path.exists(app.config['NETWORK_PATH']):
    os.makedirs(app.config['NETWORK_PATH'])

# 라우트(주소)들을 연결해주는 부분
from routes.home import home_bp
from routes.dashboard import dashboard_bp
from routes.admin import admin_bp
from routes.export import export_bp

app.register_blueprint(home_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(export_bp)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    # 서버를 확실하게 구동하는 명령어
    app.run(debug=True, host='127.0.0.1', port=5000)