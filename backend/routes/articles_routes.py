import json
import os
import requests
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from db_config import db, cursor

articles_bp = Blueprint('articles', __name__)

# 🔹 Path ke file JSON
ARTICLES_FILE = "data/articles.json"

# 🔹 API Key dari NewsAPI
NEWS_API_KEY = "163fd688d0fd48bda899900c8823307f"
NEWS_API_URL = "https://newsapi.org/v2/everything?q=health&language=en&sortBy=publishedAt&apiKey=" + NEWS_API_KEY

# 🔹 Fungsi untuk membaca artikel dari JSON
def load_articles():
    if not os.path.exists(ARTICLES_FILE):
        return []
    with open(ARTICLES_FILE, "r", encoding="utf-8") as file:
        return json.load(file)

# 🔹 Fungsi untuk menyimpan artikel ke JSON
def save_articles(articles):
    with open(ARTICLES_FILE, "w", encoding="utf-8") as file:
        json.dump(articles, file, indent=4)

# ✅ Ambil Semua Artikel (Manual + Auto-Generate dari JSON + NewsAPI)
@articles_bp.route('/articles', methods=['GET'])
def get_articles():
    try:
        # 1️⃣ Ambil artikel dari database (manual)
        cursor.execute("SELECT id, title, content, created_at FROM articles ORDER BY created_at DESC")
        db_articles = [
            {
                "id": row[0],
                "title": row[1],
                "content": row[2],
                "published_at": row[3],
                "source": "Manual"
            }
            for row in cursor.fetchall()
        ]

        # 2️⃣ Ambil artikel dari JSON (Auto-Generate dari file lokal)
        json_articles = load_articles()
        for article in json_articles:
            article["source"] = "JSON"

        # 3️⃣ Ambil artikel dari NewsAPI (Auto-Generate dari internet)
        response = requests.get(NEWS_API_URL)
        news_data = response.json()

        if news_data.get("status") != "ok":
            return jsonify({"error": "Failed to fetch articles from NewsAPI"}), 500

        auto_articles = [
            {
                "title": article["title"],
                "content": article["description"],
                "url": article["url"],
                "image": article["urlToImage"],
                "published_at": article["publishedAt"],
                "source": "NewsAPI"
            }
            for article in news_data.get("articles", [])[:10]  # Ambil 10 artikel terbaru
        ]

        # 4️⃣ Gabungkan semua artikel
        all_articles = db_articles + json_articles + auto_articles

        return jsonify({"articles": all_articles})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ✅ Tambah Artikel (Manual)
@articles_bp.route('/articles', methods=['POST'])
@jwt_required()
def add_article():
    try:
        data = request.json
        title = data.get("title")
        content = data.get("content")

        if not title or not content:
            return jsonify({"error": "Title and content are required"}), 400

        sql = "INSERT INTO articles (title, content) VALUES (%s, %s)"
        cursor.execute(sql, (title, content))
        db.commit()

        return jsonify({"message": "Article added successfully!"}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ✅ Edit Artikel (Manual)
@articles_bp.route('/articles/<int:article_id>', methods=['PUT'])
@jwt_required()
def update_article(article_id):
    try:
        data = request.json
        title = data.get("title")
        content = data.get("content")

        cursor.execute("SELECT * FROM articles WHERE id = %s", (article_id,))
        article = cursor.fetchone()
        if not article:
            return jsonify({"error": "Article not found"}), 404

        sql = "UPDATE articles SET title = %s, content = %s WHERE id = %s"
        cursor.execute(sql, (title, content, article_id))
        db.commit()

        return jsonify({"message": "Article updated successfully!"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ✅ Hapus Artikel (Manual)
@articles_bp.route('/articles/<int:article_id>', methods=['DELETE'])
@jwt_required()
def delete_article(article_id):
    try:
        cursor.execute("DELETE FROM articles WHERE id = %s", (article_id,))
        db.commit()

        return jsonify({"message": "Article deleted successfully!"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500
