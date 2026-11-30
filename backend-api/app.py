import os
import socket
import pymysql
from flask import Flask, jsonify

app = Flask(__name__)

def get_db_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "appdb"),
        cursorclass=pymysql.cursors.DictCursor
    )

@app.route('/api/v1/info')
def info():
    return jsonify({
        "service": "backend-api",
        "version": "v2",
        "environment": os.getenv("APP_ENV", "development"),
        "container_id": socket.gethostname()
    })

@app.route('/api/v1/visits')
def visits():
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            cursor.execute("CREATE TABLE IF NOT EXISTS visits (id INT AUTO_INCREMENT PRIMARY KEY, container_id VARCHAR(50))")
            cursor.execute("INSERT INTO visits (container_id) VALUES (%s)", (socket.gethostname(),))
            conn.commit()
            cursor.execute("SELECT COUNT(*) as total_visits FROM visits")
            result = cursor.fetchone()
        conn.close()
        return jsonify({
            "status": "connected to MySQL successfully",
            "total_visits": result["total_visits"],
            "served_by_container": socket.gethostname()
        })
    except Exception as e:
        return jsonify({"status": "database connection failed", "error": str(e)}), 500

@app.route('/healthz')
def health():
    return jsonify({"status": "healthy"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)

