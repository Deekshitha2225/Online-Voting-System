from flask import Flask, render_template, request, redirect, session
from functools import wraps
from models import *

app = Flask(__name__)
app.secret_key = "supersecretkey"

create_tables()

def admin_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if 'admin_id' not in session:
            return redirect('/admin/login')
        return f(*args, **kwargs)
    return wrap

def user_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if 'user_id' not in session:
            return redirect('/login')
        return f(*args, **kwargs)
    return wrap

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        if register_user(request.form['username'], request.form['password']):
            return redirect('/login')
        return render_template('register.html', error="Username exists")
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        user = login_user(request.form['username'], request.form['password'])
        if user:
            session['user_id'] = user[0]
            session['username'] = user[1]
            return redirect('/vote')
        return render_template('login.html', error="Invalid credentials")
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

@app.route('/vote', methods=['GET','POST'])
@user_required
def vote():
    if has_voted(session['user_id']):
        return redirect('/result')
    candidates = get_candidates()
    if request.method == 'POST':
        cid = request.form.get('candidate')
        if not cid:
            return render_template('vote.html', candidates=candidates, error="Select candidate")
        cast_vote(session['user_id'], cid)
        return redirect('/result')
    return render_template('vote.html', candidates=candidates)

@app.route('/result')
@user_required
def result():
    return render_template('result.html', results=get_vote_counts())

# ---------- ADMIN ----------
@app.route('/admin/login', methods=['GET','POST'])
def admin_login():
    if request.method == 'POST':
        admin = login_admin(request.form['username'], request.form['password'])
        if admin:
            session['admin_id'] = admin[0]
            return redirect('/admin/dashboard')
        return render_template('admin/login.html', error="Invalid")
    return render_template('admin/login.html')

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    return render_template('admin/dashboard.html', candidates=get_candidates())

@app.route('/admin/voters')
@admin_required
def admin_voters():
    return render_template('admin/voters.html', voters=get_voters())

@app.route('/admin/results')
@admin_required
def admin_results():
    return render_template('admin/results.html', results=get_vote_counts())

@app.route('/admin/add_candidate', methods=['GET','POST'])
@admin_required
def admin_add_candidate():
    if request.method == 'POST':
        add_candidate(request.form['name'], request.form['party'])
        return redirect('/admin/dashboard')
    return render_template('admin/add_candidate.html')

@app.route('/admin/edit_candidate/<int:id>', methods=['GET','POST'])
@admin_required
def admin_edit_candidate(id):
    if request.method == 'POST':
        update_candidate(id, request.form['name'], request.form['party'])
        return redirect('/admin/dashboard')
    return render_template('admin/edit_candidate.html', candidate=get_candidate_by_id(id))

@app.route('/admin/delete_candidate/<int:id>')
@admin_required
def admin_delete_candidate(id):
    delete_candidate(id)
    return redirect('/admin/dashboard')

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=10000)
