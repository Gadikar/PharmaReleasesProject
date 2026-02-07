from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import mysql.connector

app = Flask(__name__)
CORS(app)

DB_CONFIG = {
    'host': 'localhost',
    'database': 'pressreleases',
    'user': 'root',
    'password': 'Raag@Lalat23',
    'port': 3306
}

def get_db():
    return mysql.connector.connect(**DB_CONFIG)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/press-releases/all', methods=['GET'])
def get_all():
    page = int(request.args.get('page', 1))
    size = int(request.args.get('size', 20))
    offset = (page - 1) * size
    
    try:
        conn = get_db()
        cur = conn.cursor(dictionary=True)
        
        cur.execute("SELECT COUNT(*) as total FROM pharma")
        total = cur.fetchone()['total']
        
        cur.execute("""
            SELECT id, company, title, category, published_date, url
            FROM pharma
            ORDER BY published_date DESC
            LIMIT %s OFFSET %s
        """, (size, offset))
        
        results = cur.fetchall()
        cur.close()
        conn.close()
        
        return jsonify({
            "results": results,
            "total": total,
            "page": page,
            "size": size
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/press-releases/search', methods=['POST'])
def search():
    data = request.json
    title_query = data.get('title', '')
    company = data.get('company', '')
    category = data.get('category', '')
    start_date = data.get('start_date', '')
    end_date = data.get('end_date', '')
    page = data.get('page', 1)
    size = data.get('size', 20)
    offset = (page - 1) * size
    
    try:
        conn = get_db()
        cur = conn.cursor(dictionary=True)
        
        where_clauses = []
        params = []
        
        if title_query:
            where_clauses.append("title LIKE %s")
            params.append(f"%{title_query}%")
        
        if company:
            where_clauses.append("company = %s")
            params.append(company)
        
        if category:
            where_clauses.append("category = %s")
            params.append(category)
        
        if start_date:
            where_clauses.append("published_date >= %s")
            params.append(start_date)
        
        if end_date:
            where_clauses.append("published_date <= %s")
            params.append(end_date)
        
        where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"
        
        cur.execute(f"SELECT COUNT(*) as total FROM pharma WHERE {where_sql}", params)
        total = cur.fetchone()['total']
        
        params.extend([size, offset])
        cur.execute(f"""
            SELECT id, company, title, category, published_date, url
            FROM pharma
            WHERE {where_sql}
            ORDER BY published_date DESC
            LIMIT %s OFFSET %s
        """, params)
        
        results = cur.fetchall()
        cur.close()
        conn.close()
        
        return jsonify({
            "results": results,
            "total": total,
            "page": page,
            "size": size
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/press-releases/filters', methods=['GET'])
def get_filters():
    try:
        conn = get_db()
        cur = conn.cursor()
        
        cur.execute("SELECT DISTINCT company FROM pharma ORDER BY company")
        companies = [row[0] for row in cur.fetchall()]
        
        cur.execute("SELECT DISTINCT category FROM pharma WHERE category IS NOT NULL ORDER BY category")
        categories = [row[0] for row in cur.fetchall()]
        
        cur.close()
        conn.close()
        
        return jsonify({
            "companies": companies,
            "categories": categories
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)