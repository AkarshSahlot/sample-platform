from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired

class BisectForm(FlaskForm):
    good_commit = StringField("Good Commit Hash", validators=[DataRequired()])
    bad_commit = StringField("Bad Commit Hash", validators=[DataRequired()])
    submit = SubmitField("Start Bisect")
