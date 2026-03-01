from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, JWTManager
import bcrypt
from db_config import db, cursor  # Koneksi database

auth_bp = Blueprint('auth', __name__)  # Blueprint untuk autentikasi

# ✅ REGISTER
@auth_bp.route('/register', methods=['POST'])
def register():
    try:
        data = request.json
        name = data["name"]
        email = data["email"]
        password = data["password"]

        # Cek apakah email sudah ada
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        if cursor.fetchone():
            return jsonify({"error": "Email sudah terdaftar!"}), 400

        # Hash password
        hashed_password = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())

        # Simpan ke database
        sql = "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)"
        cursor.execute(sql, (name, email, hashed_password))
        db.commit()

        return jsonify({"message": "Registrasi berhasil!"}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ✅ LOGIN
@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.json
        email = data["email"]
        password = data["password"]

        # Cek apakah email ada di database
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()

        if not user:
            return jsonify({"error": "Email tidak ditemukan!"}), 404

        user_id, name, email, hashed_password = user

        # Cek password
        if bcrypt.checkpw(password.encode("utf-8"), hashed_password.encode("utf-8")):
            # Buat token JWT
            access_token = create_access_token(identity=str(user_id)) 
            return jsonify({"message": "Login berhasil!", "token": access_token}), 200
        else:
            return jsonify({"error": "Password salah!"}), 401

    except Exception as e:
        return jsonify({"error": str(e)}), 500
