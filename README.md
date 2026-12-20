# Income & Spending Survey Tool

**Student:** Ugochukwu Osuji
**Lecturer:** Felix Hernandez
**Course:** Final Project – Development Frameworks in Python and R
**Date:** December 2026

A survey tool for a Washington, DC data analysis company. Participants fill in
a web form (Flask), their answers are stored in MongoDB, a `User` class exports
them to CSV, and a Jupyter notebook analyses income and spending for the
client's healthcare product launch. The web app is hosted on AWS Elastic
Beanstalk.

**Live survey:** http://ugo-income-survey.eu-north-1.elasticbeanstalk.com

## How the parts fit together

```
Participant ──► Flask web form (AWS Elastic Beanstalk)
                     │  User.from_form() validates the answers
                     ▼
               MongoDB Atlas  (database: survey_db, collection: users)
                     │  export_to_csv.py loops through every record with the User class
                     ▼
               data/survey_data.csv
                     │
                     ▼
               notebook/survey_analysis.ipynb ──► charts/*.png + Survey_Insights.pptx
```

## Folder structure

| Path | What it is |
|---|---|
| `app/application.py` | Flask web app: the survey form, thank-you page, protected `/export.csv` download and `/health` check |
| `app/user.py` | The **`User` class**: validation, MongoDB documents, CSV rows, `write_csv()` and `save_to_csv()` |
| `app/database.py` | MongoDB connection (reads `MONGO_URI` and `MONGO_PASSWORD`) |
| `app/templates/`, `app/static/` | Form pages and styling |
| `app/export_to_csv.py` | Loops through all MongoDB records and writes `data/survey_data.csv` |
| `app/seed_sample_data.py` | Submits sample responses through the form, for testing |
| `app/requirements.txt`, `app/Procfile` | Packages and start command used on AWS |
| `data/survey_data.csv` | Exported survey data |
| `notebook/survey_analysis.ipynb` | Analysis and visualisations |
| `charts/` | Exported charts (PNG) and `Survey_Insights.pptx` for the client |
| `deploy/survey-app-aws.zip` | The bundle uploaded to AWS Elastic Beanstalk |
| `screenshots/` | Evidence: the app running on AWS, the live form, a saved response, and the data in MongoDB |

## The survey form

The form collects **Age**, **Gender** (Male / Female / Other) and **Total monthly
income**. For expenses, each category has a **checkbox** with its own **amount
box**: Utilities, Entertainment, School Fees, Shopping and Healthcare. An amount
box is only enabled when its category is ticked.

Each response is saved in MongoDB as one document:

```json
{
  "age": 34, "gender": "Female", "total_income": 5200.0,
  "expenses": {"utilities": 300.0, "entertainment": 0.0, "school_fees": 0.0,
               "shopping": 0.0, "healthcare": 150.0}
}
```

The `User` class checks every answer before it is saved: age 1–120, a listed
gender, no negative amounts, and an amount for every ticked category. A broken
rule raises `SurveyError` (a custom exception). The app catches it and shows
its message on the form, keeping what was typed. Text that is not a number is
reported as "Please fill in every field with a valid number." 

## 1. Run the web app locally

Requires Python 3.10 or later and a MongoDB connection string (MongoDB Atlas
free tier, or a local MongoDB).

```bash
cd app
pip install -r requirements.txt

# Windows
set MONGO_URI=mongodb+srv://<user>:<db_password>@<cluster>.mongodb.net/
set MONGO_PASSWORD=<your database password>
# Mac / Linux
export MONGO_URI="mongodb+srv://<user>:<db_password>@<cluster>.mongodb.net/"
export MONGO_PASSWORD="<your database password>"

python application.py
```

Open http://127.0.0.1:5000 and submit the form.

The password is kept separate from the connection string, so it never has to
be written into the code. The app replaces `<db_password>` with
`MONGO_PASSWORD` when it connects. To try the app without any database, use
`MONGO_URI=mongomock://`, which needs `pip install mongomock`.

## 2. Export the data to CSV

There are two ways to export. Both read every document from MongoDB, turn each
one into a `User` object, and loop through the users to write one CSV row per
participant (`User.write_csv()`).

**From your computer:**

```bash
cd app
python export_to_csv.py          # writes ../data/survey_data.csv
```

**From the live site, with no install needed:** open
`http://ugo-income-survey.eu-north-1.elasticbeanstalk.com/export.csv?key=<EXPORT_KEY>`.
The page only works with the secret `EXPORT_KEY` set in the Elastic Beanstalk
environment properties. Without it, the page answers "404 Not Found", so the
public cannot download the data. `data/survey_data.csv` in this submission was
downloaded this way from the live database.

The columns are `age, gender, total_income, utilities, entertainment,
school_fees, shopping, healthcare, total_expenses`.

## 3. Run the analysis notebook

```bash
pip install pandas matplotlib python-pptx jupyter
cd notebook
jupyter notebook survey_analysis.ipynb
```

Run all cells. The notebook:

1. Loads `data/survey_data.csv`, and rebuilds `User` objects from it.
2. **Ages with the highest income:** average income by age group, and the top 10
   individual ages.
3. **Gender distribution across spending categories:** how many participants of
   each gender spend in each category, and their average spend.
4. **Exports the charts** to `charts/` as PNG files, and builds
   `charts/Survey_Insights.pptx`, a ready-made deck for the client.
5. Prints the key findings, calculated from the data.

## 4. Deployment on AWS

The Flask app runs on **AWS Elastic Beanstalk**, which runs it on an Amazon EC2
server. The database is **MongoDB Atlas**, which runs on AWS.

| Setting | Value |
|---|---|
| Application / environment | `survey-app` / `Survey-app-env` |
| Region | Europe (Stockholm) `eu-north-1` |
| Platform | Python 3.12 on Amazon Linux 2023 |
| Environment type | Single instance (free-tier eligible) |
| Environment properties | `MONGO_URI` (connection string with `<db_password>`), `MONGO_PASSWORD`, `EXPORT_KEY` |
| Start command (`Procfile`) | `gunicorn --bind :8000 --workers 2 application:application` |

To redeploy after a change:

1. Zip the **contents** of `app/` (not the folder itself): `application.py`,
   `user.py`, `database.py`, `requirements.txt`, `Procfile`, `templates/`,
   `static/`. `deploy/survey-app-aws.zip` is this bundle.
2. In the Elastic Beanstalk console, open **Survey-app-env**, click **Upload
   and deploy**, and choose the zip.

   Or deploy from AWS CloudShell, which is how the current version
   (`v3-survey-error`) was deployed:

   ```bash
   B=elasticbeanstalk-eu-north-1-<account-id>
   aws s3 cp survey-app-aws.zip s3://$B/survey-app/v2.zip
   aws elasticbeanstalk create-application-version --application-name survey-app \
       --version-label v2 --source-bundle S3Bucket=$B,S3Key=survey-app/v2.zip
   aws elasticbeanstalk update-environment --environment-name Survey-app-env --version-label v2
   ```

In MongoDB Atlas, **Network Access** must allow the Elastic Beanstalk server.
This project allows `0.0.0.0/0`, and the database is protected by its
password.

## Notes

- `data/survey_data.csv` was exported from the **live** database and has 100
  responses: 99 sample responses submitted through the live form for
  demonstration, plus 1 manual test. The charts are labelled "Sample data".
  Once real participants have responded, export the CSV again, re-run the
  notebook, and set `SAMPLE_DATA = False`.
- For local testing, `app/seed_sample_data.py` submits sample responses
  through the form in the same way.
- No passwords or keys are stored in this project's code. They are only set
  as environment properties in AWS.
