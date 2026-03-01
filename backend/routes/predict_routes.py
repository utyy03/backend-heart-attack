from flask import Blueprint, request, jsonify
import numpy as np
import joblib
from flask_jwt_extended import jwt_required, get_jwt_identity
from db_config import db, cursor

predict_bp = Blueprint('predict', __name__)  # Blueprint untuk prediksi

# Load model & scaler
model = joblib.load("model/decision_tree_heart_attack_model.pkl")
scaler = joblib.load("model/scaler.pkl")

# Fitur yang digunakan dalam model
selected_features = [
    'age', 'gender_Male', 'hypertension', 'diabetes', 'obesity',
    'family_history', 'smoking_status_Never', 'smoking_status_Past',
    'alcohol_consumption_Moderate', 'dietary_habits_Unhealthy',
    'air_pollution_exposure', 'stress_level', 'sleep_hours',
    'blood_pressure_systolic', 'blood_pressure_diastolic',
    'cholesterol_hdl', 'cholesterol_ldl', 'previous_heart_disease'
]

# ✅ PREDIKSI
@predict_bp.route('/predict', methods=['POST'])
@jwt_required()
def predict():
    try:
        user_id = get_jwt_identity()  # ✅ Ambil user_id dari token

        data = request.json
        input_data = [data[feature] for feature in selected_features]  # Pastikan semua fitur ada

        # Normalisasi data
        input_data = np.array(input_data).reshape(1, -1)
        input_data = scaler.transform(input_data)

        # Prediksi dengan model
        prediction = model.predict(input_data)[0]
        risk = "High" if prediction == 1 else "Low"

        # Simpan ke database dengan user_id
        sql = """
        INSERT INTO predictions (user_id, age, gender_Male, hypertension, diabetes, obesity, 
                                 family_history, smoking_status_Never, smoking_status_Past, 
                                 alcohol_consumption_Moderate, dietary_habits_Unhealthy, 
                                 air_pollution_exposure, stress_level, sleep_hours, 
                                 blood_pressure_systolic, blood_pressure_diastolic, 
                                 cholesterol_hdl, cholesterol_ldl, previous_heart_disease, 
                                 prediction, risk_level)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        values = (user_id,) + tuple(input_data[0]) + (int(prediction), risk)

        cursor.execute(sql, values)
        db.commit()

        return jsonify({"prediction": int(prediction), "risk_level": risk})

    except Exception as e:
        return jsonify({"error": str(e)})


# ✅ HISTORY dengan FILTER
@predict_bp.route('/history', methods=['GET'])
@jwt_required()
def history():
    try:
        user_id = get_jwt_identity()  # ✅ Ambil user_id dari token

        # Ambil parameter filter dari request
        risk_level = request.args.get('risk_level')  # "High" atau "Low"
        start_date = request.args.get('start_date')  # Format: YYYY-MM-DD
        end_date = request.args.get('end_date')  # Format: YYYY-MM-DD

        # Query dasar
        sql = "SELECT * FROM predictions WHERE user_id = %s"
        values = [user_id]

        # Tambahkan filter berdasarkan risiko
        if risk_level:
            sql += " AND risk_level = %s"
            values.append(risk_level)

        # Tambahkan filter berdasarkan rentang tanggal
        if start_date and end_date:
            sql += " AND created_at BETWEEN %s AND %s"
            values.append(start_date)
            values.append(end_date)

        cursor.execute(sql, tuple(values))
        result = cursor.fetchall()

        column_names = [desc[0] for desc in cursor.description]
        history_data = [dict(zip(column_names, row)) for row in result]

        return jsonify({"history": history_data})

    except Exception as e:
        return jsonify({"error": str(e)})


# ✅ UPDATE HISTORY (EDIT DATA HISTORY)
@predict_bp.route('/history/<int:id_history>', methods=['PUT'])
@jwt_required()  # 🔐 Hanya bisa diakses oleh user yang login
def update_history(id_history):
    try:
        user_id = get_jwt_identity()  # Ambil user_id dari token
        data = request.json  # Ambil data yang dikirim oleh user

        # Pastikan history milik user yang sedang login
        cursor.execute("SELECT * FROM predictions WHERE id = %s AND user_id = %s", (id_history, user_id))
        history_entry = cursor.fetchone()
        
        if not history_entry:
            return jsonify({"error": "History not found or unauthorized"}), 404

        # Buat query untuk UPDATE hanya kolom yang dikirim di request
        update_fields = []
        update_values = []
        
        for key, value in data.items():
            update_fields.append(f"{key} = %s")
            update_values.append(value)

        # Jika tidak ada field yang diupdate, return error
        if not update_fields:
            return jsonify({"error": "No data provided for update"}), 400

        update_values.append(id_history)
        update_query = f"UPDATE predictions SET {', '.join(update_fields)} WHERE id = %s"

        cursor.execute(update_query, tuple(update_values))
        db.commit()

        return jsonify({"message": "History updated successfully"})

    except Exception as e:
        return jsonify({"error": str(e)})

# ✅ HAPUS HISTORY
@predict_bp.route('/history/<int:prediction_id>', methods=['DELETE'])
@jwt_required()
def delete_history(prediction_id):
    try:
        user_id = get_jwt_identity()

        # Hapus data berdasarkan ID & User yang sedang login
        sql = "DELETE FROM predictions WHERE id = %s AND user_id = %s"
        cursor.execute(sql, (prediction_id, user_id))
        db.commit()

        return jsonify({"message": "History deleted successfully!"})

    except Exception as e:
        return jsonify({"error": str(e)})
