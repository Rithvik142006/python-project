from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os
from werkzeug.utils import secure_filename
from tensorflow.keras.models import load_model
from predict_utils import predict_image




app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['SECRET_KEY'] = 'nish'  # Replace with a strong key
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


# Load model and class indices
model = load_model(r'./models/model_transfer_mobilenet_ai_model.h5')
class_indices = {'cardboard':0,'glass': 1, 'metal': 2, 'paper': 3,'plastic':4,'trash':5} 



# A dictionary to store additional information for each class
class_info = {
    'cardboard': {
        'biodegradable': 'Biodegradable',
        'recyclable': 'Recyclable',
        'tips': 'Flatten cardboard boxes to save space in your recycling bin. Remove any plastic tape or packing materials.',
        'emoji': '📦'
    },
    'glass': {
        'biodegradable': 'Non-Biodegradable',
        'recyclable': 'Recyclable',
        'tips': 'Rinse glass bottles and jars to remove food residue. Check with your local facility for color sorting requirements.',
        'emoji': '🍾'
    },
    'metal': {
        'biodegradable': 'Non-Biodegradable',
        'recyclable': 'Recyclable',
        'tips': 'Aluminum and steel cans are highly recyclable. Make sure they are empty and clean before recycling.',
        'emoji': '🥫'
    },
    'paper': {
        'biodegradable': 'Biodegradable',
        'recyclable': 'Recyclable',
        'tips': 'Most paper is recyclable, but avoid recycling paper with food stains or wax coatings. Shredded paper should be bagged.',
        'emoji': '📄'
    },
    'plastic': {
        'biodegradable': 'Non-Biodegradable',
        'recyclable': 'Can be Recycled (Check local rules)',
        'tips': 'Look for the recycling number on the plastic item. Rinse containers. Plastic bags are often recycled separately at grocery stores.',
        'emoji': '🥤'
    },
    'trash': {
        'biodegradable': 'Mixed',
        'recyclable': 'Not Recyclable',
        'tips': 'These items are generally not recyclable or biodegradable and should be disposed of in the general waste bin.',
        'emoji': '🗑️'
    }
}

# DB and Login manager
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'


# User model
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)


# Load user
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))



@app.route('/predict', methods=['POST'])
@login_required
def prediction():
    if request.method == 'POST':
        if 'image' not in request.files:
            return "No file uploaded", 400

        file = request.files['image']
        if file.filename == '':
            return "No selected file", 400

        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        filepath = filepath.replace('\\', '/')

        # Run prediction
        predicted_class, confidence = predict_image(model, filepath, class_indices)
        info = class_info.get(predicted_class, {})

        # Store file path for displaying (before deleting)
        image_path = filepath  

        # Delete the image after prediction
        try:
            os.remove(filepath)
        except Exception as e:
            print(f"Error deleting file {filepath}: {e}")

        return render_template(
            'predict.html',
            prediction=predicted_class,
            confidence=round(confidence * 100, 2),
            biodegradable_status=info.get('biodegradable'),
            recycling_status=info.get('recyclable'),
            tips=info.get('tips'),
            image_path=image_path  # Note: This file is deleted, so won't display in HTML
        )




@app.route("/",methods=['GET'])
@login_required
def index():
    return render_template('index.html')


@app.route("/about",methods=['GET'])
def about():
    return render_template('about.html')

# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash('Logged in successfully!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid email or password', 'danger')

    return render_template('login.html')

# Logout
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))



# Register
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        # Check if user exists
        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email already registered.', 'warning')
            return redirect(url_for('register'))

        # Create new user
        new_user = User(email=email, password=generate_password_hash(password, method='pbkdf2:sha256'))

        db.session.add(new_user)
        db.session.commit()

        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route("/predict",methods=['GET'])
def predict():
    return render_template('predict.html')


 

@app.route("/methodology",methods=['GET'])
def methodology():
    return render_template('methodology.html')





if __name__ == '__main__':
    with app.app_context():
        if not os.path.exists('users.db'):
            db.create_all()
    app.run(debug=True,host='0.0.0.0',port=8000)

