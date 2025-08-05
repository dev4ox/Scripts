# app.py
from flask import Flask, render_template, request, redirect, url_for, flash
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 1024 * 1024 * 1024  # 1GB max upload

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'mp4', 'mov', 'avi', 'webm'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    events = [name for name in os.listdir(app.config['UPLOAD_FOLDER'])
              if os.path.isdir(os.path.join(app.config['UPLOAD_FOLDER'], name))]
    return render_template('index.html', events=events)

@app.route('/upload/<event>', methods=['GET', 'POST'])
def upload(event):
    event_folder = os.path.join(app.config['UPLOAD_FOLDER'], event)
    if not os.path.isdir(event_folder):
        flash('Invalid event specified', 'danger')
        return redirect(url_for('index'))

    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part', 'danger')
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            flash('No selected file', 'danger')
            return redirect(request.url)
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(event_folder, filename))
            flash('File successfully uploaded', 'success')
            return redirect(request.url)
        else:
            flash('File type not allowed', 'danger')
            return redirect(request.url)
    return render_template('upload.html', event=event)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
