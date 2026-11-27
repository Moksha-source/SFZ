from flask import Flask, render_template, url_for, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
import os

app=Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] ='sqlite:///store.db'
app.secret_key = os.environ.get("ADMIN_SECRET_KEY", "change-this-admin-secret-key")
app.config["UPLOAD_FOLDER"] = os.path.join(app.root_path, "static", "images")
db = SQLAlchemy(app)


class Product(db.Model):
  id = db.Column(db.Integer, primary_key =True)
  name = db.Column(db.String(120), nullable=False)
  price = db.Column(db.Integer, nullable=False)
  image = db.Column(db.String(200), nullable=False)
  category = db.Column(db.String(50),nullable=False)
  description =db.Column(db.String(300))

@app.route('/')
@app.route('/index')
def index():
  return render_template('index.html')

@app.route('/shirts')
def shirts():
  products = Product.query.filter_by(category='shirts').all()
  return render_template('shirts.html', products=products)

@app.route('/collections')
def collections():
  return render_template('collections.html')

@app.route('/pant')
def pant():
  products = Product.query.filter_by(category='pant').all()
  return render_template('pant.html',products=products)

@app.route('/nightpant')
def nightpant():
  products = Product.query.filter_by(category='nightpant').all()
  return render_template('nightpant.html',products=products)

@app.route('/wishlist')
def wishlist():
    return render_template('wishlist.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'admin' in session:
        return redirect(url_for('admin'))

    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        admin_username = os.environ.get('ADMIN_USERNAME', 'admin')
        admin_password = os.environ.get('ADMIN_PASSWORD', '1234')

        if username == admin_username and password == admin_password:
            session['admin'] = username
            return redirect(url_for('admin'))

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('admin', None)
    return redirect(url_for('index'))

@app.route('/admin')
def admin():
    if 'admin' not in session:
        return redirect(url_for('login'))

    products = Product.query.all()
    return render_template('admin.html', products=products)

@app.route('/admin/add', methods=['GET', 'POST'])
def admin_add():
    if 'admin' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        name = request.form['name'].strip()
        price = int(request.form['price'])
        category = request.form['category']
        description = request.form.get('description', '')

        file = request.files.get('image')
        filename = ''
        if file and file.filename:
            filename = secure_filename(file.filename)
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        product = Product(
            name=name,
            price=price,
            image=filename,
            category=category,
            description=description
        )
        db.session.add(product)
        db.session.commit()
        return redirect(url_for('admin'))

    return render_template('admin_add.html')

@app.route('/admin/edit/<int:id>', methods=['GET', 'POST'])
def admin_edit(id):
    if 'admin' not in session:
        return redirect(url_for('login'))

    product = db.get_or_404(Product, id)
    if request.method == 'POST':
        product.name = request.form['name'].strip()
        product.price = int(request.form['price'])
        product.category = request.form['category']
        product.description = request.form.get('description', '')

        file = request.files.get('image')
        if file and file.filename:
            product.image = secure_filename(file.filename)
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], product.image))

        db.session.commit()
        return redirect(url_for('admin'))

    return render_template('admin_edit.html', product=product)

@app.route('/admin/delete/<int:id>')
def admin_delete(id):
    if 'admin' not in session:
        return redirect(url_for('login'))

    product = db.get_or_404(Product, id)
    db.session.delete(product)
    db.session.commit()
    return redirect(url_for('admin'))

with app.app_context():
    db.create_all()

if __name__ == "__main__":
  app.run(debug=True)