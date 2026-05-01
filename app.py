from flask import Flask, render_template, request, redirect, flash, g
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"
DB = "database.db"

# ---------------- DATABASE CONNECTION ----------------

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()

# ---------------- INIT DATABASE ----------------

def init_db():
    with sqlite3.connect(DB) as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                completed INTEGER DEFAULT 0
            )
        ''')

init_db()

# ---------------- HOME + SEARCH ----------------

@app.route('/')
def home():
    search = request.args.get('search', '')
    db = get_db()

    if search:
        tasks = db.execute(
            "SELECT * FROM tasks WHERE title LIKE ? ORDER BY id DESC",
            ('%' + search + '%',)
        ).fetchall()
    else:
        tasks = db.execute(
            "SELECT * FROM tasks ORDER BY id DESC"
        ).fetchall()

    return render_template("index.html", tasks=tasks, search=search)

# ---------------- ADD TASK ----------------

@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        title = request.form['title'].strip()
        desc = request.form['description'].strip()

        if not title:
            flash("Title cannot be empty")
            return redirect('/add')

        db = get_db()
        db.execute(
            "INSERT INTO tasks (title, description) VALUES (?, ?)",
            (title, desc)
        )
        db.commit()

        flash("Task added successfully!")
        return redirect('/')

    return render_template("add.html")

# ---------------- EDIT TASK ----------------

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    db = get_db()
    task = db.execute("SELECT * FROM tasks WHERE id=?", (id,)).fetchone()

    if request.method == 'POST':
        title = request.form['title'].strip()
        desc = request.form['description'].strip()

        db.execute(
            "UPDATE tasks SET title=?, description=? WHERE id=?",
            (title, desc, id)
        )
        db.commit()

        flash("Task updated successfully!")
        return redirect('/')

    return render_template("edit.html", task=task)

# ---------------- DELETE TASK ----------------

@app.route('/delete/<int:id>')
def delete(id):
    db = get_db()
    db.execute("DELETE FROM tasks WHERE id=?", (id,))
    db.commit()

    flash("Task deleted successfully!")
    return redirect('/')

# ---------------- COMPLETE TASK ----------------

@app.route('/complete/<int:id>')
def complete(id):
    db = get_db()
    db.execute("UPDATE tasks SET completed=1 WHERE id=?", (id,))
    db.commit()

    flash("Task marked as completed!")
    return redirect('/')

# ---------------- UNDO TASK ----------------

@app.route('/undo/<int:id>')
def undo(id):
    db = get_db()
    db.execute("UPDATE tasks SET completed=0 WHERE id=?", (id,))
    db.commit()

    flash("Task marked as pending!")
    return redirect('/')

# ---------------- RUN APP ----------------

if __name__ == '__main__':
    app.run(debug=True)