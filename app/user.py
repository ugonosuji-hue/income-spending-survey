"""
User class for the income and spending survey.

A User holds one participant's answers (age, gender, total income and the
amount spent in each expense category). It converts between the web form,
MongoDB documents and CSV rows, so the same class is used by the Flask app,
the CSV export and the Jupyter notebook.
"""
import csv

EXPENSE_CATEGORIES = ["utilities", "entertainment", "school_fees",
                      "shopping", "healthcare"]
GENDERS = ["Male", "Female", "Other"]


class SurveyError(ValueError):
    """An answer that breaks a survey rule; its message is shown to the participant."""


class User:
    """One survey participant."""

    def __init__(self, age, gender, total_income, expenses=None):
        self.age = int(age)
        self.gender = gender
        self.total_income = float(total_income)
        # Every category is present; categories not ticked are 0
        self.expenses = {cat: float((expenses or {}).get(cat, 0) or 0)
                         for cat in EXPENSE_CATEGORIES}
        self.validate()

    def validate(self):
        """Check the survey rules; raise SurveyError with a readable message."""
        if not 1 <= self.age <= 120:
            raise SurveyError("Age must be between 1 and 120.")
        if self.gender not in GENDERS:
            raise SurveyError(f"Gender must be one of {', '.join(GENDERS)}.")
        if self.total_income < 0:
            raise SurveyError("Total income cannot be negative.")
        if any(amount < 0 for amount in self.expenses.values()):
            raise SurveyError("Expense amounts cannot be negative.")

    @property
    def total_expenses(self):
        return round(sum(self.expenses.values()), 2)

    # ---------- Conversions ----------
    @classmethod
    def from_form(cls, form):
        """Build a User from the submitted web form.

        Only ticked categories are counted; each needs an amount.
        """
        expenses = {}
        for cat in EXPENSE_CATEGORIES:
            if form.get(f"{cat}_check"):
                amount = form.get(f"{cat}_amount", "").strip()
                if amount == "":
                    label = cat.replace("_", " ")
                    raise SurveyError(f"Please enter an amount for {label}.")
                expenses[cat] = amount
        try:
            return cls(age=form.get("age"), gender=form.get("gender"),
                       total_income=form.get("total_income"),
                       expenses=expenses)
        except SurveyError:
            raise
        except (TypeError, ValueError):
            # Empty or non-numeric text that int()/float() could not convert
            raise SurveyError("Please fill in every field with a valid number.")

    @classmethod
    def from_document(cls, doc):
        """Build a User from a MongoDB document."""
        return cls(doc["age"], doc["gender"], doc["total_income"],
                   doc.get("expenses", {}))

    def to_document(self):
        """Dictionary stored in MongoDB."""
        return {"age": self.age, "gender": self.gender,
                "total_income": self.total_income, "expenses": self.expenses}

    def to_csv_row(self):
        """Flat dictionary for one CSV row."""
        row = {"age": self.age, "gender": self.gender,
               "total_income": self.total_income}
        row.update(self.expenses)
        row["total_expenses"] = self.total_expenses
        return row

    @staticmethod
    def csv_columns():
        return (["age", "gender", "total_income"] + EXPENSE_CATEGORIES
                + ["total_expenses"])

    @staticmethod
    def write_csv(users, stream):
        """Loop through the users and write one CSV row for each."""
        writer = csv.DictWriter(stream, fieldnames=User.csv_columns())
        writer.writeheader()
        for user in users:
            writer.writerow(user.to_csv_row())

    @staticmethod
    def save_to_csv(users, path):
        """Write the users to a CSV file on disk."""
        with open(path, "w", newline="", encoding="utf-8") as f:
            User.write_csv(users, f)
        return path

    def __repr__(self):
        return (f"User(age={self.age}, gender={self.gender!r}, "
                f"total_income={self.total_income:.2f}, "
                f"total_expenses={self.total_expenses:.2f})")
