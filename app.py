from flask import Flask, render_template, request, redirect, url_for, session, flash
from routes.auth_routes import auth_bp
from routes.volunteer_routes import volunteer_bp
from routes.admin_routes import admin_bp
from routes.public_routes import public_bp

app = Flask(__name__)
app.secret_key = '***REMOVIDO***'

# Registrar as rotas
app.register_blueprint(public_bp)
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(volunteer_bp, url_prefix='/voluntario')
app.register_blueprint(admin_bp, url_prefix='/admin')

if __name__ == '__main__':
    app.run(debug=True)