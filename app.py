cat > app.py << 'EOF'
from flask import Flask, render_template, request, redirect, url_for
import json
import os
from datetime import datetime, timedelta

app = Flask(__name__)

def load_entries():
    if os.path.exists('entries.json'):
        with open('entries.json', 'r', encoding='utf-8') as file:
            return json.load(file)
    return []

def save_entries(entries):
    with open('entries.json', 'w', encoding='utf-8') as file:
        json.dump(entries, file, ensure_ascii=False, indent=2)

entries = load_entries()

@app.route('/')
def index():
    return render_template('index.html', entries=entries)

@app.route('/entry/<int:entry_id>')
def view_entry(entry_id):
    entry = next((e for e in entries if e['id'] == entry_id), None)
    if entry:
        return render_template('detail.html', entry=entry)
    return "Запись не найдена", 404

@app.route('/add', methods=['GET', 'POST'])
def add_entry():
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        new_id = max([e['id'] for e in entries], default=0) + 1
        new_entry = {
            'id': new_id,
            'title': title,
            'content': content,
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        entries.append(new_entry)
        save_entries(entries)
        return redirect(url_for('index'))
    return render_template('add.html')

@app.route('/edit/<int:entry_id>', methods=['GET', 'POST'])
def edit_entry(entry_id):
    entry = next((e for e in entries if e['id'] == entry_id), None)
    if not entry:
        return "Запись не найдена", 404
    if request.method == 'POST':
        entry['title'] = request.form.get('title')
        entry['content'] = request.form.get('content')
        entry['date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        save_entries(entries)
        return redirect(url_for('index'))
    return render_template('edit.html', entry=entry)

@app.route('/delete/<int:entry_id>', methods=['POST'])
def delete_entry(entry_id):
    global entries
    entries = [e for e in entries if e['id'] != entry_id]
    save_entries(entries)
    return redirect(url_for('index'))

@app.route('/search')
def search():
    query = request.args.get('q', '').lower()
    if query:
        filtered_entries = [e for e in entries if query in e['title'].lower()]
    else:
        filtered_entries = entries
    return render_template('index.html', entries=filtered_entries, search_query=query)

@app.route('/filter/week')
def filter_week():
    week_ago = datetime.now() - timedelta(days=7)
    filtered_entries = []
    for entry in entries:
        try:
            entry_date = datetime.strptime(entry['date'], '%Y-%m-%d %H:%M:%S')
            if entry_date >= week_ago:
                filtered_entries.append(entry)
        except:
            continue
    return render_template('index.html', entries=filtered_entries, filter_week=True)

if __name__ == '__main__':
    app.run(debug=True)
EOF