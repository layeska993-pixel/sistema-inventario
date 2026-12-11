import json
import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "clave_secreta_proyecto_inventario"
ARCHIVO_DATOS = "datos.json"

DATOS_INICIALES = {
    "usuarios": {
        "admin": generate_password_hash("admin123")
    },
    "productos": {
        "PROD001": {"nombre": "monitores", "cantidad": 15},
        "PROD002": {"nombre": "cpu funcionales", "cantidad": 8},
        "PROD003": {"nombre": "Teclados", "cantidad": 30},
        "PROD004": {"nombre": "laptos para repuestos", "cantidad": 5},
        "PROD005": {"nombre": "cpu para repuestos", "cantidad": 10},
        "PROD006": {"nombre": "mouse USB", "cantidad": 23},
        "PROD007": {"nombre": "cables de corriente", "cantidad": 25},
        "PROD008": {"nombre": "cable de entrada", "cantidad": 30},
        "PROD009": {"nombre": "servidor cisco", "cantidad": 1},
        "PROD010": {"nombre": "cable de video", "cantidad": 20},
        "PROD011": {"nombre": "cables ssd de repuesto 128gb", "cantidad": 8},
        "PROD012": {"nombre": "memoria ram", "cantidad": 30},
        "PROD013": {"nombre": "regletas de proteccion de voltaje", "cantidad": 4},
        "PROD014": {"nombre": "Fuentes de poder", "cantidad": 11},
        "PROD015": {"nombre": "Pilas de bios", "cantidad": 20},
        "PROD016": {"nombre": "Ventiladores y disipadores", "cantidad": 25},
        "PROD017": {"nombre": "Cables SATA", "cantidad": 28},
        "PROD018": {"nombre": "Adaptadores de audio usb", "cantidad": 5},
        "PROD019": {"nombre": "Conectores RJ45", "cantidad": 70},
        "PROD020": {"nombre": "cable de red", "cantidad": 2.50},
        "PROD021": {"nombre": "mouse Pad", "cantidad": 20},
        "PROD022": {"nombre": "Probador de cables de red", "cantidad": 3},
        "PROD023": {"nombre": "Ponchadora de cables RJ45", "cantidad": 4},
        "PROD024": {"nombre": "Generador de tonos", "cantidad": 1},
        "PROD025": {"nombre": "Pelacables", "cantidad": 13},
        "PROD026": {"nombre": "Cintas aislantes", "cantidad": 16},
        "PROD027": {"nombre": "alcohol isopropílico", "cantidad": 10},
        "PROD028": {"nombre": "mouse inalambrico", "cantidad": 9},
        "PROD029": {"nombre": "tarjetas madre", "cantidad": 11},
        "PROD030": {"nombre": "Enclosures", "cantidad": 9},
        "PROD031": {"nombre": "toner para impresora", "cantidad": 4},
        "PROD032": {"nombre": "sopladora", "cantidad": 1},
        "PROD033": {"nombre": "Tarjetas de video", "cantidad": 14},
        "PROD034": {"nombre": "pasta termica", "cantidad": 8},
        "PROD035": {"nombre": "cautin", "cantidad": 1},
        "PROD036": {"nombre": "routers", "cantidad": 2},
    }
}

def cargar_datos():
    if not os.path.exists(ARCHIVO_DATOS):
        guardar_datos(DATOS_INICIALES)
    with open(ARCHIVO_DATOS, "r", encoding="utf-8") as f:
        return json.load(f)

def guardar_datos(datos):
    with open(ARCHIVO_DATOS, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=4, ensure_ascii=False)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        datos = cargar_datos()

        hash_guardado = datos["usuarios"].get(username)
        if hash_guardado and check_password_hash(hash_guardado, password):
            session["usuario"] = username
            return redirect(url_for("index"))
        else:
            flash("Usuario o contraseña incorrectos.", "error")

    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        confirmar = request.form.get("confirmar", "").strip()

        if not username or not password:
            flash("Debes completar todos los campos.", "error")
            return render_template("register.html")

        if password != confirmar:
            flash("Las contraseñas no coinciden.", "error")
            return render_template("register.html")

        datos = cargar_datos()
        if username in datos["usuarios"]:
            flash("Ese nombre de usuario ya existe.", "error")
            return render_template("register.html")

        datos["usuarios"][username] = generate_password_hash(password)
        guardar_datos(datos)
        flash("Usuario registrado con éxito. Ahora puedes iniciar sesión.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")

@app.route("/logout")
def logout():
    session.pop("usuario", None)
    return redirect(url_for("login"))

@app.route("/")
def index():
    if "usuario" not in session:
        return redirect(url_for("login"))

    datos = cargar_datos()
    return render_template("index.html", productos=datos["productos"], usuario=session["usuario"])

@app.route("/agregar-producto", methods=["POST"])
def agregar_producto():
    if "usuario" not in session:
        return redirect(url_for("login"))

    codigo = request.form.get("codigo", "").strip().upper()
    nombre = request.form.get("nombre", "").strip()
    cantidad = request.form.get("cantidad", "").strip()

    if not codigo or not nombre or not cantidad:
        flash("Completa código, nombre y cantidad del producto.", "error")
        return redirect(url_for("index"))

    datos = cargar_datos()
    if codigo in datos["productos"]:
        flash(f"El código {codigo} ya existe en el inventario.", "error")
        return redirect(url_for("index"))

    try:
        cant_num = float(cantidad)
        if cant_num.is_integer():
            cant_num = int(cant_num)
    except ValueError:
        flash("La cantidad debe ser un número válido.", "error")
        return redirect(url_for("index"))

    datos["productos"][codigo] = {
        "nombre": nombre,
        "cantidad": cant_num
    }
    guardar_datos(datos)
    flash(f"Producto {codigo} ({nombre}) agregado correctamente.", "success")
    return redirect(url_for("index"))

@app.route("/actualizar-stock", methods=["POST"])
def actualizar_stock():
    if "usuario" not in session:
        return redirect(url_for("login"))

    codigo = request.form.get("codigo")
    nueva_cantidad = request.form.get("cantidad")
    datos = cargar_datos()

    if codigo in datos["productos"] and nueva_cantidad is not None:
        try:
            cant_num = float(nueva_cantidad)
            if cant_num.is_integer():
                cant_num = int(cant_num)
            datos["productos"][codigo]["cantidad"] = cant_num
            guardar_datos(datos)
            flash(f"Stock de {codigo} actualizado correctamente.", "success")
        except ValueError:
            flash("Cantidad inválida.", "error")

    return redirect(url_for("index"))

if __name__ == "__main__":
    cargar_datos()
    app.run(debug=True, host="0.0.0.0", port=5000)