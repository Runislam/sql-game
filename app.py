from flask import Flask, render_template, request, redirect, url_for, session
from datetime import date, datetime
import psycopg2
import psycopg2.extras
from config import DB_CONFIG

app = Flask(__name__)
app.secret_key = "очень_секретный_ключ"  # любой, просто нужен для session


def run_sql(query):
    query = query.strip()
    if not query.lower().startswith("select"):
        return None, None, "Разрешены только SELECT-запросы."

    try:
        with psycopg2.connect(**DB_CONFIG) as conn:
            with conn.cursor() as cur:
                cur.execute(query)
                raw_rows = cur.fetchall()
                colnames = [desc[0] for desc in cur.description]

                # Преобразуем каждую строку: если значение — дата/время, форматируем
                rows = []
                for row in raw_rows:
                    formatted_row = []
                    for value in row:
                        if isinstance(value, (date, datetime)):
                            formatted_row.append(value.strftime("%Y-%m-%d"))
                        else:
                            formatted_row.append(value)
                    rows.append(formatted_row)

                return colnames, rows, None
    except Exception as e:
        return None, None, str(e)


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        query = request.form.get("query")
        headers, rows, error = run_sql(query)

        # Сохраняем результат во временную сессию
        session['result'] = {'headers': headers, 'rows': rows, 'error': error}

        return redirect(url_for('home'))  # Перенаправление — ключ

    # При GET: достаём результат из session и удаляем
    result = session.pop('result', None)

    headers = result['headers'] if result else None
    rows = result['rows'] if result else None
    error = result['error'] if result else None

    return render_template("home.html", headers=headers, rows=rows, error=error)

@app.route("/run_query", methods=["POST"])
def run_query():
    query = request.form.get("query")
    headers, rows, error = run_sql(query)
    return render_template("tables.html", headers=headers, rows=rows, error=error)

@app.route("/about")
def about():
    stats = [
        {'surname': 'Иванов И.', 'Время прохождения': '00:12:35', 'Баллы': 95},
        {'surname': 'Петров П.', 'Время прохождения': '00:15:10', 'Баллы': 88},
        {'surname': 'Васнецов И.', 'Время прохождения': '00:16:32', 'Баллы': 86},
        {'surname': 'Шерлок Х.', 'Время прохождения': '00:16:59', 'Баллы': 85}
    ]
    return render_template('about.html', stats=stats)



if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0')
