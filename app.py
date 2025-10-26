from flask import Flask, session, redirect, url_for, flash, render_template
from routes.auth_routes import auth_bp
from routes.volunteer_routes import volunteer_bp
from routes.admin_routes import admin_bp
from routes.public_routes import public_bp
from routes.attendance_routes import attendance_bp

app = Flask(__name__)
app.secret_key = '***REMOVIDO***'

app.register_blueprint(public_bp)
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(volunteer_bp, url_prefix='/voluntario')
app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(attendance_bp, url_prefix='/registrar_ponto')

@app.route('/')
def index():
    if 'usuario_logado' in session:
        return redirect(url_for('attendance.home'))
    else:
        return redirect(url_for('auth.login'))


@app.route('/logout')
def logout():
    session.clear()
    flash('Você saiu com sucesso!', 'success')
    return redirect(url_for('auth.login'))


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)

