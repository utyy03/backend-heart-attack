from flask import Blueprint, jsonify
from db_config import cursor  # Import koneksi database

dashboard_bp = Blueprint('dashboard', __name__)  # Blueprint untuk dashboard

@dashboard_bp.route('/dashboard', methods=['GET'])
def dashboard():
    try:
        #  Hitung jumlah total pengguna
        cursor.execute("SELECT COUNT(*) FROM users")
        total_users = cursor.fetchone()[0]

        #  Hitung jumlah total prediksi
        cursor.execute("SELECT COUNT(*) FROM predictions")
        total_predictions = cursor.fetchone()[0]

        #  Hitung jumlah High Risk & Low Risk
        cursor.execute("SELECT COUNT(*) FROM predictions WHERE risk_level = 'High'")
        high_risk_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM predictions WHERE risk_level = 'Low'")
        low_risk_count = cursor.fetchone()[0]

        #  Return hasil dalam bentuk JSON
        return jsonify({
            "total_users": total_users,
            "total_predictions": total_predictions,
            "high_risk_count": high_risk_count,
            "low_risk_count": low_risk_count
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500
