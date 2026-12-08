
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, TextAreaField, PasswordField
from wtforms.validators import DataRequired, Email, Length, EqualTo

class MyForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email(message= 'invalid email')])
    bio = TextAreaField('Bio', validators=[DataRequired()])
    submit = SubmitField('Submit')

class RegisterationFrom(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email(message= 'invalid email')])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password', message = 'password is not matched')])
    submit = SubmitField('Sign up')


class LoginFrom(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email(message= 'invalid email')])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    submit = SubmitField('Login')