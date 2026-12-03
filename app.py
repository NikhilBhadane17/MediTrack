
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

app = Flask(__name__)
app.secret_key = "change-this-secret-before-deployment"

# Demo login accounts
USERS = {
    "admin@meditrack.com": {
        "password": generate_password_hash("admin123"),
        "role": "admin",
        "name": "Admin"
    },
    "hospital@meditrack.com": {
        "password": generate_password_hash("hospital123"),
        "role": "hospital",
        "name": "City Care Hospital"
    },
    "patient@meditrack.com": {
        "password": generate_password_hash("patient123"),
        "role": "patient",
        "name": "Priya Sharma"
    }
}

# Sample patient records
PATIENTS = [
    {
        "id": "P00123",
        "name": "Priya Sharma",
        "age": 28,
        "gender": "Female",
        "blood": "B+",
        "phone": "9876543210",
        "allergies": "None",
        "last_visit": "21 April 2025"
    },
    {
        "id": "P00124",
        "name": "Rahul Mehta",
        "age": 32,
        "gender": "Male",
        "blood": "O+",
        "phone": "9876543211",
        "allergies": "Dust",
        "last_visit": "22 April 2025"
    },
    {
        "id": "P00125",
        "name": "Amit Verma",
        "age": 45,
        "gender": "Male",
        "blood": "A+",
        "phone": "9876543212",
        "allergies": "None",
        "last_visit": "20 April 2025"
    }
]

APPOINTMENTS = [
    {"name": "Neha Gupta", "doctor": "Dr. Sharma",
     "time": "10:00 AM", "status": "Confirmed"},
    {"name": "Rohan Das", "doctor": "Dr. Verma",
     "time": "11:30 AM", "status": "Confirmed"},
    {"name": "Sneha Patel", "doctor": "Dr. Khan",
     "time": "01:00 PM", "status": "Pending"}
]

HOSPITALS = [
    {"name": "Sunrise Hospital", "location": "Delhi", "status": "Pending"},
    {"name": "Health Plus Care", "location": "Mumbai", "status": "Pending"},
    {"name": "Life Care Hospital", "location": "Bangalore", "status": "Pending"}
]


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "role" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapper



def role_required(role):
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if session.get("role") != role:
                return redirect(url_for("login"))
            return view(*args, **kwargs)

        return wrapper

    return decorator



@app.route("/")
def home():
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = USERS.get(email)

        if user and check_password_hash(user["password"], password):
            session.clear()
            session["role"] = user["role"]
            session["name"] = user["name"]
            return redirect(url_for("dashboard"))

        error = "Invalid email or password."

    return render_template("login.html", error=error)


@app.route("/dashboard")
@login_required
def dashboard():
    role = session["role"]

    if role == "hospital":
        return redirect(url_for("hospital"))

    if role == "patient":
        return redirect(url_for("patient"))

    if role == "admin":
        return redirect(url_for("admin"))

    return redirect(url_for("login"))


@app.route("/hospital")
@role_required("hospital")
def hospital():
    return render_template(
        "hospital.html",
        name=session["name"],
        patients=PATIENTS,
        appointments=APPOINTMENTS
    )


@app.route("/patient")
@role_required("patient")
def patient():
    return render_template(
        "patient.html",
        name=session["name"],
        patient=PATIENTS[0],
        appointments=APPOINTMENTS[:1]
    )


@app.route("/admin")
@role_required("admin")
def admin():
    return render_template(
        "admin.html",
        name=session["name"],
        hospitals=HOSPITALS,
        total_users=248
    )


@app.route("/api/patient/<patient_id>")
@role_required("hospital")
def search_patient(patient_id):
    for p in PATIENTS:
        if p["id"].lower() == patient_id.lower():
            return jsonify(p)

    return jsonify({"error": "Patient not found"}), 404


@app.route("/api/aadhaar-lookup", methods=["POST"])
@role_required("hospital")
def aadhaar_lookup():
    # Integration placeholder only.
    # Do not accept, store, or log raw Aadhaar numbers here.
    # Connect an authorized verification provider and consent workflow.
    return jsonify({
        "error": "Aadhaar verification is not configured.",
        "message": "Use Patient ID search in this demo. Aadhaar lookup requires an authorized provider and patient consent."
    }), 501


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
