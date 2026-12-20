"""
Income and Spending Survey - Flask web application.

Shows a form that collects Age, Gender, Total Income and Expenses
(checkboxes for each category, each with an amount box) and stores every
response in MongoDB.

Run locally:   python application.py      -> http://127.0.0.1:5000
On AWS Elastic Beanstalk the `application` object below is served by gunicorn.
"""
import hmac
import io
import os

from flask import (Flask, Response, abort, redirect, render_template, request,
                   url_for)

from database import get_collection
from user import EXPENSE_CATEGORIES, GENDERS, SurveyError, User

# Elastic Beanstalk looks for a WSGI callable named "application"
application = Flask(__name__)
app = application


@application.route("/", methods=["GET", "POST"])
def survey():
    error = None
    if request.method == "POST":
        try:
            user = User.from_form(request.form)
            get_collection().insert_one(user.to_document())
            return redirect(url_for("thank_you"))
        except SurveyError as err:
            error = str(err)
    return render_template("index.html", categories=EXPENSE_CATEGORIES,
                           genders=GENDERS, error=error, form=request.form)


@application.route("/thank-you")
def thank_you():
    return render_template("thanks.html")


@application.route("/export.csv")
def export_csv():
    """Download every response as a CSV file (for the analyst only).

    Loops through all MongoDB records with the User class, the same way as
    export_to_csv.py. Protected by the EXPORT_KEY environment variable:
    /export.csv?key=<EXPORT_KEY>. Without EXPORT_KEY set, the page does not exist.
    """
    expected = os.environ.get("EXPORT_KEY")
    given = request.args.get("key", "")
    if not expected or not hmac.compare_digest(given, expected):
        abort(404)
    users = [User.from_document(doc) for doc in get_collection().find()]
    buffer = io.StringIO()
    User.write_csv(users, buffer)
    return Response(buffer.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition":
                             "attachment; filename=survey_data.csv"})


@application.route("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    application.run(debug=os.environ.get("FLASK_DEBUG") == "1")
