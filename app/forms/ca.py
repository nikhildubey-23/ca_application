from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, FileField
from wtforms.validators import DataRequired, Length, Optional
from flask_wtf.file import FileRequired, FileAllowed

class ClientForm(FlaskForm):
    name = StringField('Client Name', validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField('Email', validators=[DataRequired(), Length(max=120)])
    phone = StringField('Phone', validators=[Optional(), Length(max=20)])
    business_name = StringField('Business Name', validators=[Optional(), Length(max=200)])
    gst_number = StringField('GST Number', validators=[Optional(), Length(max=15)])
    pan_number = StringField('PAN Number', validators=[Optional(), Length(max=10)])

class DocumentForm(FlaskForm):
    client_id = SelectField('Client', coerce=int, validators=[DataRequired()])
    category = SelectField('Category', choices=[
        ('GST', 'GST Related'),
        ('ITR', 'Income Tax Return'),
        ('AUDIT', 'Audit Documents'),
        ('OTHER', 'Other')
    ], validators=[DataRequired()])
    file = FileField('Document', validators=[
        FileRequired(),
        FileAllowed(['pdf', 'png', 'jpg', 'jpeg'], 'PDF and image files only!')
    ])
    description = TextAreaField('Description', validators=[Optional(), Length(max=500)])