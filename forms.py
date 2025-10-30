from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, PasswordField, BooleanField, SubmitField, SelectField
from wtforms.validators import DataRequired, Email, Length, EqualTo

from models import Petition


class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    remember = BooleanField("Remember me")
    submit = SubmitField("Login")


class SignupForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(min=2, max=150)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=4)])
    confirm = PasswordField("Confirm password", validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField("Sign up")


class PetitionForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(min=2, max=150)])
    text = TextAreaField("Text", validators=[DataRequired(), Length(min=2)])
    # status пока не показуємо тут — юзер створює тільки “open”
    submit = SubmitField("Save")


class AdminPetitionForm(FlaskForm):
    title = StringField("Title", validators=[DataRequired(), Length(min=2, max=150)])
    text = TextAreaField("Text", validators=[DataRequired(), Length(min=2)])
    status = SelectField("Status", choices=[("open", "Open"), ("closed", "Closed")], validators=[DataRequired()])
    tags = StringField("Tags (comma-separated)")
    submit = SubmitField("Save")


class SignatureForm(FlaskForm):
    comment = TextAreaField("Comment", validators=[Length(max=300)])
    submit = SubmitField("Sign")
