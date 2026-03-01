from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from db_config import db, cursor

recommendation_bp = Blueprint('recommendation', __name__)

# ✅ Ambil semua rekomendasi makanan & olahraga (Manual)
@recommendation_bp.route('/recommendations', methods=['GET'])
def get_recommendations():
    try:
        cursor.execute("SELECT id, category, name, description FROM recommendations")
        result = cursor.fetchall()

        recommendations = [
            {"id": row[0], "category": row[1], "name": row[2], "description": row[3]}
            for row in result
        ]

        return jsonify({"recommendations": recommendations})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ✅ Tambah rekomendasi makanan / olahraga (Manual)
@recommendation_bp.route('/recommendations', methods=['POST'])
@jwt_required()
def add_recommendation():
    try:
        data = request.json
        category = data.get("category")  # "food" atau "exercise"
        name = data.get("name")
        description = data.get("description")

        if not category or not name or not description:
            return jsonify({"error": "Category, name, and description are required"}), 400

        sql = "INSERT INTO recommendations (category, name, description) VALUES (%s, %s, %s)"
        cursor.execute(sql, (category, name, description))
        db.commit()

        return jsonify({"message": "Recommendation added successfully!"}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ✅ Hapus rekomendasi makanan / olahraga
@recommendation_bp.route('/recommendations/<int:recommendation_id>', methods=['DELETE'])
@jwt_required()
def delete_recommendation(recommendation_id):
    try:
        cursor.execute("DELETE FROM recommendations WHERE id = %s", (recommendation_id,))
        db.commit()

        return jsonify({"message": "Recommendation deleted successfully!"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ✅ Rekomendasi otomatis berdasarkan hasil prediksi
@recommendation_bp.route('/recommendations/auto', methods=['POST'])
@jwt_required()
def get_auto_recommendations():
    try:
        data = request.json
        risk_level = data.get("risk_level")  # "low", "medium", "high"

        if not risk_level:
            return jsonify({"error": "Risk level is required"}), 400

        # Atur rekomendasi berdasarkan level risiko
        if risk_level == "low":
            food_query = "SELECT name, description FROM recommendations WHERE category = 'food' LIMIT 2"
            exercise_query = "SELECT name, description FROM recommendations WHERE category = 'exercise' LIMIT 2"
        elif risk_level == "medium":
            food_query = "SELECT name, description FROM recommendations WHERE category = 'food' LIMIT 3"
            exercise_query = "SELECT name, description FROM recommendations WHERE category = 'exercise' LIMIT 2"
        elif risk_level == "high":
            food_query = "SELECT name, description FROM recommendations WHERE category = 'food' LIMIT 4"
            exercise_query = "SELECT name, description FROM recommendations WHERE category = 'exercise' LIMIT 1"
        else:
            return jsonify({"error": "Invalid risk level"}), 400

        # Ambil rekomendasi makanan
        cursor.execute(food_query)
        food_recommendations = [{"name": row[0], "description": row[1]} for row in cursor.fetchall()]

        # Ambil rekomendasi olahraga
        cursor.execute(exercise_query)
        exercise_recommendations = [{"name": row[0], "description": row[1]} for row in cursor.fetchall()]

        return jsonify({
            "risk_level": risk_level,
            "food_recommendations": food_recommendations,
            "exercise_recommendations": exercise_recommendations
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500
