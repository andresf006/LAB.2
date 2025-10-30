
import os
import json
from datetime import datetime, time
from affiliates import findUser  # usar usuarios con rol/sesión implementados por ustedes

# ==============================
# Archivos usados
# ==============================0
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
APPTS_FILE = os.path.join(BASE_DIR, "appointments.txt")
PRESC_FILE = os.path.join(BASE_DIR, "prescriptions.txt")
USERS_FILE = os.path.join(BASE_DIR, "users.txt")
# ==============================
# Asegurar archivos al iniciar
# ==============================


# ---------- Utilidades de archivo ----------

def _ensure(path):
    """Crea el archivo si no existe."""
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            pass
        print(f">>> Archivo creado: {path}")
    else:
        print(f">>> Archivo ya existe: {path}")



def _load_jsonl(path):
    """Lee JSON por línea y retorna lista de dicts (ignora líneas vacías o corruptas)."""
    rows = []
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue  # ← ignora líneas vacías
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    # ignora líneas que no sean JSON válido
                    continue
    except FileNotFoundError:
        pass
    return rows


def _rewrite_jsonl(path, rows):
    """Sobrescribe el archivo JSONL con 'rows'."""
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")



def _next_id(rows):
    """Retorna el siguiente id entero disponible."""
    if not rows:
        return 1
    return max(int(r["id"]) for r in rows) + 1


def _valid_slot(date_str, time_str):
    """
    Valida fecha/hora de la cita.
    Retorna ("ok", d, t) o ("out of range"/"invalid data", None, None)
    """
    try:
        d = datetime.strptime(date_str, "%d/%m/%Y").date()
        t = datetime.strptime(time_str, "%H:%M").time()
    except ValueError:
        return ("invalid data", None, None)

    if d.weekday() > 4:
        return ("out of range", None, None)

    if not (time(8, 0) <= t <= time(16, 0)):
        return ("out of range", None, None)

    if t.minute not in (0, 30):
        return ("out of range", None, None)

    return ("ok", d, t)

# --- Crear los archivos vacíos si no existen ---
for path in [APPTS_FILE, PRESC_FILE, USERS_FILE]:
    _ensure(path)

# ===============  API DE CITAS  =======================

def scheduleAppointment(patient_name, patient_password, doctor_name, date_str, time_str):
    """Crea una cita programada."""
    if not all([patient_name, patient_password, doctor_name, date_str, time_str]):
        return "invalid data"

    # Validar doctor
    doctor = findUser(doctor_name)
    if not doctor or doctor.get("role") != "doctor":
        return "doctor not found"

    # Validar paciente
    patient = findUser(patient_name)
    if not patient or patient.get("password") != patient_password:
        return "invalid data"
    if not patient.get("session", False):
        return "user not logged in"

    # Validar fecha/hora
    ok, d, t = _valid_slot(date_str, time_str)
    if ok != "ok":
        return ok

    # Cargar citas
    rows = _load_jsonl(APPTS_FILE)

    # Verificar si el doctor ya tiene cita en ese horario
    for r in rows:
        if (r["doctor"] == doctor_name and
            r["date"] == date_str and
            r["time"] == time_str and
            r["status"] == "scheduled"):
            return "slot taken"

    # Crear nueva cita
    new = {
        "id": _next_id(rows),
        "patient": patient_name,
        "doctor": doctor_name,
        "date": date_str,
        "time": time_str,
        "status": "scheduled"
    }

    rows.append(new)
    _rewrite_jsonl(APPTS_FILE, rows)
    return "ok"


def listAppointments(patient_name, patient_password):
    """Lista las citas del paciente autenticado."""
    if not patient_name or not patient_password:
        return "invalid data"

    user = findUser(patient_name)
    if not user or user.get("password") != patient_password:
        return "invalid data"
    if not user.get("session", False):
        return "user not logged in"

    rows = _load_jsonl(APPTS_FILE)
    return [r for r in rows if r["patient"] == patient_name]


def cancelAppointment(patient_name, patient_password, appointment_id):
    """Cancela una cita del paciente."""
    if not all([patient_name, patient_password, appointment_id]):
        return "invalid data"

    user = findUser(patient_name)
    if not user or user.get("password") != patient_password:
        return "invalid data"
    if not user.get("session", False):
        return "user not logged in"

    try:
        appointment_id = int(appointment_id)
    except ValueError:
        return "invalid data"

    rows = _load_jsonl(APPTS_FILE)
    found = False

    for r in rows:
        if r["id"] == appointment_id and r["patient"] == patient_name:
            if r["status"] == "scheduled":
                r["status"] = "cancelled"
                found = True
                break

    if not found:
        return "not found"

    _rewrite_jsonl(APPTS_FILE, rows)
    return "ok"

# ============  API DE PRESCRIPCIONES  =================

def createPrescription(doctor_name, doctor_password, patient_name, appt_id, text):
    """Crea una prescripción ligada a una cita existente."""
    if not all([doctor_name, doctor_password, patient_name, appt_id, text]):
        return "invalid data"

    doctor = findUser(doctor_name)
    if not doctor or doctor.get("password") != doctor_password:
        return "invalid data"
    if doctor.get("role") != "doctor" or not doctor.get("session", False):
        return "unauthorized"

    patient = findUser(patient_name)
    if not patient:
        return "invalid data"

    try:
        appt_id = int(appt_id)
    except ValueError:
        return "invalid data"

    appts = _load_jsonl(APPTS_FILE)
    appt = next((a for a in appts if a["id"] == appt_id and a["doctor"] == doctor_name and a["patient"] == patient_name), None)
    if not appt:
        return "not found"

    prescs = _load_jsonl(PRESC_FILE)
    new = {
        "id": _next_id(prescs),
        "appt_id": appt_id,
        "doctor": doctor_name,
        "patient": patient_name,
        "text": text
    }

    prescs.append(new)
    _rewrite_jsonl(PRESC_FILE, prescs)
    return "ok"


def listPrescriptions(role, name, password):
    """Lista prescripciones según rol."""
    if role not in ("patient", "doctor"):
        return "invalid data"

    user = findUser(name)
    if not user or user.get("password") != password:
        return "invalid data"
    if not user.get("session", False) or user.get("role") != role:
        return "unauthorized"

    prescs = _load_jsonl(PRESC_FILE)

    if role == "patient":
        return [p for p in prescs if p["patient"] == name]
    elif role == "doctor":
        return [p for p in prescs if p["doctor"] == name]
    else :
        return []
    
