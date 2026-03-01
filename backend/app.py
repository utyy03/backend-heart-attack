from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from routes.auth_routes import auth_bp  # Import auth_routes
from routes.predict_routes import predict_bp  # Import predict_routes
from routes.dashboard_routes import dashboard_bp  # ✅ Import dashboard_routes
from routes.articles_routes import articles_bp  # ✅ Tambah articles_routes
from routes.recommendation_routes import recommendation_bp  # ✅ Tambah recommendation_routes
from db_config import db  # Pastikan koneksi database tetap dipakai

app = Flask(__name__)
CORS(app)

# Konfigurasi JWT
app.config["JWT_SECRET_KEY"] = "secret-key-ini-diganti-ya"
jwt = JWTManager(app)

# Registrasi Blueprint
app.register_blueprint(auth_bp)  # Untuk register & login
app.register_blueprint(predict_bp)  # Untuk prediksi & history
app.register_blueprint(dashboard_bp)  # ✅ Tambahkan ini untuk dashboard
app.register_blueprint(articles_bp)  # ✅ Tambahkan ini untuk artikel
app.register_blueprint(recommendation_bp)  # ✅ Tambahkan ini untuk rekomendasi makanan/olahraga

@app.route('/')
def home():
    return jsonify({"message": "API Heart Attack Prediction is running!"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
