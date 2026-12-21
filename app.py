import logging

from flask import Flask

import config
import mqtt_rfid
from routes.admin_routes import admin_bp
from routes.attendance_routes import attendance_bp
from routes.auth_routes import auth_bp
from routes.public_routes import public_bp
from routes.support_routes import registrar_contexto, support_bp
from routes.volunteer_routes import volunteer_bp

app = Flask(__name__)
app.secret_key = config.SECRET_KEY

app.register_blueprint(public_bp)
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(volunteer_bp, url_prefix='/voluntario')
app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(attendance_bp, url_prefix='/registrar_ponto')
app.register_blueprint(support_bp, url_prefix='/suporte')
registrar_contexto(app)

# Leitor de crachá: só conecta se MQTT_BROKER estiver no .env
logging.basicConfig(level=logging.INFO, format="%(message)s")
mqtt_rfid.iniciar()


if __name__ == "__main__":
    # host 0.0.0.0 deixa o celular na mesma rede abrir o link do QR Code
    app.run(host="0.0.0.0", debug=config.DEBUG)
