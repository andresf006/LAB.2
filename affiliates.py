# =============================
# archivo: affiliates.py 
# uso de arcivos CSV: affiliates.csv, surveys.csv
# Gestiona:
#  A) Afiliados y encuestas en CSV 
#  B) Usuarios con roles/sesión en JSONL (users.txt)
# =============================
# =============================
# archivo: affiliates.py
# Estudiantes: COMPLETAR funciones indicadas con "ESTUDIANTES"
# Reglas:
# - Afiliados y encuestas en CSV (affiliates.csv, surveys.csv)
# - Usuarios (name, password, role, session) en JSON por línea (users.txt)
# - Formatos:
#     birth -> "dd/mm/yyyy"
#     plan  -> "A" | "B" | "C"
#     gender-> "M" | "F" | "X"
#     rating-> entero 1..5
# - Retornos de funciones: usar strings exactos indicados
# =============================

import os                      # módulo para operaciones del sistema (existencia de archivos, rutas, etc.)
import csv                     # módulo para leer/escribir archivos CSV
import json                    # módulo para leer/escribir JSON (usuarios en JSONL)
from datetime import datetime, date  # importamos datetime y date para parseo y cálculos de fecha

# ---------- Archivos de datos ----------
AFF_FILE = "affiliates.csv"     # nombre del archivo CSV que contiene afiliados
SURV_FILE = "surveys.csv"       # nombre del archivo CSV que contiene encuestas
USERS_FILE = "users.txt"        # archivo con usuarios en formato JSON por línea (JSONL)

# ---------- Utilidades sugeridas (opcionales para el estudiante) ----------
def _ensure_aff_files():
    """Crea los CSV si no existen (con sus cabeceras)."""
    # Si no existe el archivo de afiliados, lo crea con sus columnas
    if not os.path.exists(AFF_FILE):
        # Abrimos el archivo en modo escritura (crea el archivo) y usamos csv.DictWriter para la cabecera
        with open(AFF_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["id", "names", "surnames", "birth", "plan", "gender", "email"])
            writer.writeheader()  # escribe la fila de cabecera con los nombres de campo

    # Si no existe el archivo de encuestas, lo crea con sus columnas
    if not os.path.exists(SURV_FILE):
        # Igual que arriba, creamos el archivo y escribimos la cabecera
        with open(SURV_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["id", "rating"])
            writer.writeheader()  # cabecera para el CSV de encuestas


def _read_affiliates():
    """Lee los afiliados del CSV y retorna lista de dicts."""
    rows = []  # inicializa la lista que contendrá los registros leídos
    try:
        # intenta abrir el archivo AFF_FILE en modo lectura
        with open(AFF_FILE, newline="") as f:
            reader = csv.DictReader(f)  # usa DictReader para devolver cada fila como dict
            for r in reader:
                rows.append(r)  # agrega cada fila (diccionario) a la lista
    except FileNotFoundError:
        # si el archivo no existe, se captura la excepción y se devuelve la lista vacía
        pass
    return rows  # retorna la lista de afiliados (posiblemente vacía)


def _write_affiliates(rows):
    """Sobrescribe el CSV de afiliados con la lista 'rows'."""
    # abre el archivo en modo escritura, lo que sobrescribe el contenido actual
    with open(AFF_FILE, "w", newline="") as f:
        # configuramos el DictWriter con las cabeceras esperadas
        writer = csv.DictWriter(f, fieldnames=["id", "names", "surnames", "birth", "plan", "gender", "email"])
        writer.writeheader()       # escribe la fila de encabezado
        writer.writerows(rows)     # escribe todas las filas (lista de dicts) al CSV


def _read_surveys():
    """Lee todas las encuestas del CSV y retorna lista de dicts."""
    rows = []  # lista donde almacenaremos las encuestas leídas
    try:
        # abrimos el archivo de encuestas y leemos con DictReader
        with open(SURV_FILE, newline="") as f:
            reader = csv.DictReader(f)
            for r in reader:
                rows.append(r)  # agregamos cada fila (diccionario) a la lista
    except FileNotFoundError:
        # si no existe el archivo, devolvemos lista vacía
        pass
    return rows  # retornamos las encuestas leídas


def _write_surveys(rows):
    """Sobrescribe el CSV de encuestas con la lista 'rows'."""
    # abrimos SURV_FILE en modo escritura para sobrescribir todo
    with open(SURV_FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "rating"])  # cabeceras esperadas
        writer.writeheader()       # escribe la cabecera
        writer.writerows(rows)     # escribe cada fila de la lista


def _ensure_users():
    """Crea users.txt si no existe."""
    # si el archivo de usuarios no existe, lo creamos vacío
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, "w") as f:
            pass  # simplemente creamos el archivo vacío


def _load_users():
    """Lee users.txt (JSON por línea) y retorna lista de dicts."""
    users = []  # lista donde guardaremos los usuarios leídos
    try:
        # abrimos USERS_FILE en modo lectura
        with open(USERS_FILE, "r") as f:
            for line in f:
                line = line.strip()  # eliminamos espacios y saltos de línea
                if line:  # si la línea no está vacía
                    users.append(json.loads(line))  # parseamos la línea JSON y la agregamos
    except FileNotFoundError:
        # si el archivo no existe, devolvemos lista vacía
        pass
    return users  # retornamos la lista de usuarios


def _rewrite_users(rows):
    """Sobrescribe users.txt con una línea JSON por usuario."""
    # abrimos USERS_FILE en modo escritura para sobrescribir su contenido
    with open(USERS_FILE, "w") as f:
        for user in rows:
            # escribimos cada usuario como una línea JSON (json.dumps) seguida de un salto de línea
            f.write(json.dumps(user) + "\n")


def _find_user(rows, name):
    """Busca un usuario por name en la lista rows."""
    # recorremos la lista de usuarios (cada uno es un dict)
    for u in rows:
        if u["name"] == name:  # si el campo 'name' coincide con el buscado
            return u           # devolvemos el diccionario del usuario
    return None  # si no se encontró, devolvemos None


def _parse_date_ddmmyyyy(s):
    """Convierte 'dd/mm/yyyy' a objeto date. Levanta excepción si no cumple formato."""
    # utiliza datetime.strptime para convertir la cadena en un objeto date (lanza ValueError si falla)
    return datetime.strptime(s, "%d/%m/%Y").date()


def _age(birth_date):
    """Calcula edad (entero) dada una fecha de nacimiento."""
    today = date.today()  # fecha actual
    years = today.year - birth_date.year  # diferencia de años bruta
    # si hoy todavía no llegó el cumpleaños en el año actual, restamos 1
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        years -= 1
    return years  # devolvemos la edad en años completos


# ---------- Validaciones básicas ----------
def _valid_plan(p): return p in ("A", "B", "C")  # True si el plan es A, B o C
def _valid_gender(g): return g in ("M", "F", "X")  # True si el genero es M, F o X
def _valid_email(e):
    # Validación simple: debe ser str, contener '@' y después del @ debe contener un punto en el dominio
    return isinstance(e, str) and ("@" in e) and ("." in e.split("@")[-1])


# ===============  API DE AFILIADOS  ===================

def registerAffiliate(_id, names, surnames, birth, plan, gender, email):
    """Registra un nuevo afiliado en affiliates.csv"""
    # 1) Validar campos vacíos: strip() elimina espacios en los extremos
    if not all([_id.strip(), names.strip(), surnames.strip(), birth.strip(), plan.strip(), gender.strip(), email.strip()]):
        return "empty fields"  # si alguno está vacío, retornamos el string exacto pedido

    # 2) Validar formato de fecha: si parse falla, capturamos ValueError y devolvemos el error correspondiente
    try:
        _parse_date_ddmmyyyy(birth)
    except ValueError:
        return "invalid date format"

    # 3) Validar plan, género y correo con las funciones auxiliares
    if not (_valid_plan(plan) and _valid_gender(gender) and _valid_email(email)):
        return "invalid data"

    # 4) Leer afiliados y verificar duplicado de id
    afiliados = _read_affiliates()
    for a in afiliados:
        if a["id"] == _id:
            return "id already exists"  # si ya existe, retornamos este mensaje exacto

    # 5) Crear registro y guardar en el CSV
    nuevo = {"id": _id, "names": names, "surnames": surnames, "birth": birth,
             "plan": plan, "gender": gender, "email": email}
    afiliados.append(nuevo)  # agregamos a la lista en memoria
    _write_affiliates(afiliados)  # sobrescribimos el CSV con la lista actualizada
    return "ok"  # retorno de éxito


def listAffiliates():
    """Lee afiliados y los retorna ordenados por apellido."""
    afiliados = _read_affiliates()  # leemos todos los afiliados del CSV
    # devolvemos la lista ordenada por el campo 'surnames' en minúsculas para orden consistente
    return sorted(afiliados, key=lambda x: x["surnames"].lower())


def searchById(_id):
    """Busca un afiliado por su ID."""
    afiliados = _read_affiliates()  # leemos los afiliados
    for a in afiliados:
        if a["id"] == _id:  # comparamos la cédula/id
            return a  # retornamos el diccionario del afiliado encontrado
    return None  # si no se encuentra, devolvemos None


def stats():
    """Calcula estadísticas de afiliados (por plan y promedio de edad por género)."""
    afiliados = _read_affiliates()  # leemos afiliados
    if not afiliados:
        # Si no hay afiliados retornamos estructuras vacías
        return {"plans": {}, "avg_age_by_gender": {}}

    # Contar afiliados por plan: inicializamos contadores para A, B, C
    plans = {"A": 0, "B": 0, "C": 0}
    for a in afiliados:
        if a["plan"] in plans:
            plans[a["plan"]] += 1  # incrementamos el contador del plan correspondiente

    # Preparar listas de edades por género para poder calcular promedios
    ages_by_gender = {"M": [], "F": [], "X": []}
    for a in afiliados:
        try:
            # parseamos la fecha de nacimiento y calculamos la edad
            birth_date = _parse_date_ddmmyyyy(a["birth"])
            age = _age(birth_date)
            if a["gender"] in ages_by_gender:
                ages_by_gender[a["gender"]].append(age)  # agregamos la edad a la lista del género correspondiente
        except Exception:
            # si falla el parseo o los datos no están bien formateados, ignoramos este registro
            pass

    # calcular promedio de edad para cada género; si no hay datos, poner 0.0
    avg_age_by_gender = {}
    for g, ages in ages_by_gender.items():
        avg_age_by_gender[g] = sum(ages) / len(ages) if ages else 0.0

    # retornamos un diccionario con el conteo por planes y el promedio de edades por género
    return {"plans": plans, "avg_age_by_gender": avg_age_by_gender}


def exportCsv():
    """Asegura que existan los CSV."""
    _ensure_aff_files()  # crea los archivos con cabeceras si no existen
    return "ok"  # retorno simple indicando éxito


def recordSurvey(_id, rating):
    """Registra una encuesta de satisfacción para un afiliado."""
    # Validar campos: id y rating no deben estar vacíos
    if not _id.strip() or not str(rating).strip():
        return "empty fields"

    # Validar que rating sea entero y esté en 1..5
    try:
        rating = int(rating)
        if rating < 1 or rating > 5:
            return "invalid rating"
    except ValueError:
        return "invalid rating"

    # Validar que el afiliado exista (por su id)
    afiliados = _read_affiliates()
    if not any(a["id"] == _id for a in afiliados):
        return "id not found"

    # Guardar la encuesta: leemos existentes, agregamos la nueva y sobrescribimos el CSV
    encuestas = _read_surveys()
    encuestas.append({"id": _id, "rating": str(rating)})
    _write_surveys(encuestas)
    return "ok"  # éxito


def surveyStats(segment_by=None):
    """Calcula promedio de calificaciones, opcionalmente segmentado por plan o género."""
    afiliados = _read_affiliates()  # leemos afiliados para poder segmentar
    encuestas = _read_surveys()     # leemos todas las encuestas

    # Convertir ratings válidos a números y filtrar entradas inválidas
    ratings = []
    for e in encuestas:
        try:
            r = int(e["rating"])
            if 1 <= r <= 5:
                ratings.append(e)  # solo añadimos si el rating está en el rango 1..5
        except ValueError:
            continue  # si no se puede convertir, ignoramos la entrada

    if not ratings:
        return {}  # si no hay ratings válidos devolvemos dict vacío

    # Si no se solicita segmentación por 'plan' o 'gender', devolvemos el promedio global
    if segment_by not in {"plan", "gender"}:
        vals = [int(e["rating"]) for e in ratings]
        return {"global_avg": sum(vals) / len(vals)}

    # Si se pide segmentación, agrupamos los ratings por el atributo solicitado del afiliado
    grupos = {}
    for e in ratings:
        # buscar el afiliado correspondiente a la encuesta (por id)
        af = next((a for a in afiliados if a["id"] == e["id"]), None)
        if af:
            key = af[segment_by]  # valor del grupo (por ejemplo 'A' si segment_by == 'plan')
            grupos.setdefault(key, []).append(int(e["rating"]))  # añadimos el rating al grupo

    # Calcular promedio por cada grupo y si un grupo queda vacío devolver 0.0
    promedios = {}
    for k, vals in grupos.items():
        promedios[k] = sum(vals) / len(vals) if vals else 0.0

    return promedios  # retornamos el diccionario con promedios por grupo


# ===============  API DE USUARIOS  ====================

def registerUser(name, password, role):
    """Registra un nuevo usuario."""
    # Validación de campos no vacíos
    if not all([name.strip(), password.strip(), role.strip()]):
        return "empty fields"

    # Validar que el rol esté dentro de los permitidos
    if role not in ("admin", "assistant", "doctor", "patient"):
        return "invalid role"


    # Cargar usuarios existentes y verificar que el nombre no exista ya
    users = _load_users()
    if _find_user(users, name):
        return "user exists"

    # Crear el nuevo usuario con session False por defecto
    nuevo = {"name": name, "password": password, "role": role, "session": False}
    users.append(nuevo)        # añadir a la lista
    _rewrite_users(users)      # sobrescribir el archivo users.txt con la lista actualizada
    return "ok"                # retorno exitoso


def openCloseSession(name, password, flag):
    """Abre o cierra sesión según flag (True para abrir, False para cerrar)."""
    # Validar que los campos necesarios no estén vacíos
    if not all([name.strip(), password.strip()]):
        return "empty fields"

    users = _load_users()            # cargar usuarios del archivo
    user = _find_user(users, name)   # buscar el usuario por nombre
    if not user:
        return "user not found"      # usuario inexistente

    if user["password"] != password:
        return "wrong password"      # contraseña incorrecta

    user["session"] = bool(flag)     # actualizar el campo session según el flag
    _rewrite_users(users)            # guardar cambios en el archivo
    return "ok"                      # retorno exitoso


def findUser(name):
    """Busca un usuario por nombre."""
    users = _load_users()            # cargar usuarios
    return _find_user(users, name)   # devolver el dict del usuario o None


def calcular_bonificacion(afiliados):
    """
    Calcula la bonificación basada en el número de afiliados.
    """
    # Validación de entrada: debe ser entero no negativo
    if not isinstance(afiliados, int) or afiliados < 0:
        # Esto es vital para que las pruebas de error pasen
        raise ValueError("El número de afiliados debe ser un entero no negativo.")
    
    # RANGOS DE BONIFICACIÓN: según el número de afiliados se retorna una cantidad fija
    if 0 <= afiliados <= 5:
        bonificacion = 100
    elif 6 <= afiliados <= 10:
        bonificacion = 200
    elif 11 <= afiliados <= 20:
        bonificacion = 500
    elif afiliados > 20:
        bonificacion = 1000
    else:
        bonificacion = 0  # caso teórico, pero por seguridad devolvemos 0
        
    return bonificacion  # devolvemos el valor calculado
