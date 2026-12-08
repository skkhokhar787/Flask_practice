from flask import Flask, request, render_template, redirect, url_for, flash
from form import MyForm, RegisterationFrom, LoginFrom
from flask_sqlalchemy import SQLAlchemy 
from datetime import datetime
import os
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin, LoginManager, login_user,logout_user, current_user, login_required


app = Flask(__name__)

app.config['SECRET_KEY'] = 'arsavyauixisap'

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'

app.config['UPLOAD_FOLDER'] = os.path.join(os.getcwd(), 'static/images')
app.config['ALLOWED_EXTENTIONS'] = set(['png', 'jpg', 'jpeg', 'gif'])

login_manager = LoginManager(app)
login_manager.login_view = 'login'


db = SQLAlchemy(app)

class User(db.Model, UserMixin):
   id = db.Column(db.Integer,primary_key = True)
   name = db.Column(db.String(100))
   email = db.Column(db.String(100))
   password = db.Column(db.String(32))
   password = db.Column(db.String(32))
   
   profile = db.relationship('Profile', backref = 'user', uselist = False)

   def __repr__(self):
      return f"user('{self.name} , {self.email}')"
   

@login_manager.user_loader
def load_user(user_id):
   return User.query.get(int(user_id))


   
class Profile(db.Model) :
   __tablename__ = 'profiles'
   id = db.Column(db.Integer,primary_key = True)
   bio = db.Column(db.Text)
   user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique = True)


@app.route('/')
def index() :
   langs = ['HTML','CSS', 'JS', 'Python']
   return render_template('index.html', langs = langs)

@app.route('/users')
def users() :
   users = User.query.all()
   form = MyForm()
   return render_template('users/index.html', users=users, form = form)


@app.route("/new-user", methods=["GET", "POST"])
def new_user():
   form = MyForm()
   if form.validate_on_submit():
      new_user = User(name = form.name.data, email = form.email.data)
      db.session.add(new_user)
      db.session.commit()     
      
      new_profile = Profile(bio = form.bio.data, user = new_user)
      db.session.add(new_profile)
      db.session.commit()
       
      flash("Form submited successfully")
      return redirect(url_for('users'))
   else:
      return render_template("/users/create.html", form = form)


@app.route("/users/<int:id>")
def show(id):
   user = User.query.get_or_404(id)
   return render_template('users/user.html', user = user)


@app.route('/users/<int:id>/edit', methods=["GET","POST"])
def edit(id) :
   user = User.query.get(id)
   form = MyForm(obj=user)
   if form.validate_on_submit():
      user.name = form.name.data
      user.email = form.email.data
      db.session.commit()
      flash("User updated successfully..")
      return redirect(url_for('users'))   
   return render_template('users/edit.html',form = form, user = user)


@app.route('/users/<int:id>/delete', methods=["POST"])
def delete_user(id) :
   user = User.query.get(id)
   db.session.delete(user)
   db.session.commit()
   flash("User deleted successfully...") 
   return redirect(url_for('users'))


@app.route("/contact", methods=["GET", "POST"])
def contact():
   form = MyForm()
   if form.validate_on_submit():
      new_user = User(name = form.name.data, email = form.email.data)
      db.session.add(new_user)
      db.session.commit()      
      flash("Form submited successfully")
      return redirect(url_for('contact'))
   else:
      return render_template("form.html", form = form)
   
# ====================================================== 
# =================== Bolgs ============================
# ======================================================

class Blog(db.Model) :
   __tablename__ = 'blogs'
   id = db.Column(db.Integer, primary_key = True)
   title = db.Column(db.String(200))
   des = db.Column(db.Text)
   image_file = db.Column(db.String(200), default = 'default.jpg')
   posted_date = db.Column(db.DateTime, default = datetime.utcnow)
   
   def __repr__(self):
      return f"Blog('{self.title}','{self.posted_date}')"

with app.app_context():
   db.create_all()

def allowed_files(filename) :
   return '.' in filename and filename.rsplit('.',1)[1].lower() in app.config["ALLOWED_EXTENTIONS"]

@app.route('/blogs')
def blogs() :
   blogs = Blog.query.order_by(Blog.posted_date.desc()).all()
   return render_template('blogs/index.html', blogs = blogs)


@app.route('/blogs/create', methods = ["GET", "POST"])
def create_blog() :
   if request.method == "POST":
      title = request.form['title']
      content = request.form['content']
      uploaded_file = request.files.get('image_file')
      filename = 'default.jpg'
      if uploaded_file and uploaded_file.filename:
         safe_filename = secure_filename(uploaded_file.filename)
         if safe_filename and allowed_files(safe_filename):
            uploaded_file.save(os.path.join(app.config["UPLOAD_FOLDER"], safe_filename))
            filename = safe_filename
      new_blog = Blog(title = title, des = content, image_file = filename)
      db.session.add(new_blog)
      db.session.commit()
      return redirect(url_for('blogs'))
   return render_template('/blogs/create.html')



@app.route('/register', methods = ['GET', 'POST'])
def register() :
   form = RegisterationFrom()
   if form.validate_on_submit() :
      hashed_password = generate_password_hash(form.password.data)
      new_user = User(
         name = form.name.data,
         email = form.email.data,
         password = hashed_password
      )
      db.session.add(new_user)
      db.session.commit()
      return redirect(url_for('login'))
   return render_template('auth/register.html', form = form)

@app.route('/login', methods = ['GET', 'POST'])
def login() :
   form = LoginFrom()
   if form.validate_on_submit():
      user = User.query.filter_by(email = form.email.data).first()
      if user and user.password and check_password_hash(user.password, form.password.data) :
         login_user(user)
         return redirect(url_for('dashboard'))
      else :
         flash("Login failed.. | Check password")
   return render_template('auth/login.html', form = form)


@app.route('/dashboard')
@login_required
def dashboard () :
   user = current_user
   return render_template('/dashboard.html',user = user)


@app.route('/logout')
@login_required
def logout() :
   logout_user()
   return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug = True)