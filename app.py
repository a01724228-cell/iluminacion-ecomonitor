from flask import Flask, jsonify, request
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG

app = Flask(__name__)
CORS(app)


@app.route('/lectura_luz/activacion_led', methods=['GET'])
def datos_lectura_activacion():
    conexion = mysql.connector.connect(**DB_CONFIG)
    cursor = conexion.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT l.id_lectura_luz, l.id_node_mcu, l.valor_adc, l.fecha_hora, "
            "a.brillo_pct, a.color, a.modo "
            "FROM Lectura_luz l "
            "LEFT JOIN Activacion_led a ON l.id_lectura_luz = a.id_lectura_luz "
            "ORDER BY l.id_lectura_luz"
        )
        registros = cursor.fetchall()
    finally:
        cursor.close()
        conexion.close()
    return jsonify(registros)


@app.route('/lectura_luz/activacion_led', methods=['POST'])
def guardar_datos():
    datos = request.get_json()
    conexion = mysql.connector.connect(**DB_CONFIG)
    cursor = conexion.cursor()
    try:
        cursor.execute(
            "INSERT INTO Lectura_luz (id_node_mcu, id_lectura_luz, valor_adc, fecha_hora) "
            "VALUES (%s, %s, %s, NOW())",
            (datos['id_node_mcu'], datos['id_lectura_luz'], datos['valor_adc'])
        )
        cursor.execute(
            "INSERT INTO Activacion_led (id_node_mcu, id_lectura_luz, brillo_pct, color, modo, fecha_hora) "
            "VALUES (%s, %s, %s, %s, %s, NOW())",
            (
                datos['id_node_mcu'],
                datos['id_lectura_luz'],
                datos['brillo_pct'],
                datos['color'],
                datos['modo']
            )
        )
        conexion.commit()
    finally:
        cursor.close()
        conexion.close()
    return jsonify({"mensaje": "Datos guardados"}), 200


@app.route('/ultimo_id_lectura', methods=['GET'])
def obtener_ultimo_id():
    conexion = mysql.connector.connect(**DB_CONFIG)
    cursor = conexion.cursor(dictionary=True)
    try:
        cursor.execute("SELECT MAX(id_lectura_luz) AS ultimo_id FROM Lectura_luz")
        registros = cursor.fetchall()
    finally:
        cursor.close()
        conexion.close()
    return str(registros[0]['ultimo_id'])


@app.route('/estado_alarma', methods=['GET'])
def obtener_estado_alarma():
    conexion = mysql.connector.connect(**DB_CONFIG)
    cursor = conexion.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT flama_detectada FROM Lectura_flama "
            "ORDER BY id_lectura_flama DESC LIMIT 1"
        )
        registro = cursor.fetchone()
    finally:
        cursor.close()
        conexion.close()

    if registro and registro['flama_detectada']:
        return "1"
    return "0"


@app.route('/estado_nodo', methods=['GET'])
def obtener_estado_nodo():
    """Respuesta corta para el NodeMCU: solo el último comando y el estado de la alarma.

    Formato (texto plano): id;modo;color;brillo;alarma
    Ejemplo: 57;Onda;0,255,80;80;0
    """
    id_node = request.args.get('id_node_mcu', 2, type=int)
    conexion = mysql.connector.connect(**DB_CONFIG)
    cursor = conexion.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT l.id_lectura_luz, a.modo, a.color, a.brillo_pct "
            "FROM Lectura_luz l "
            "JOIN Activacion_led a ON l.id_lectura_luz = a.id_lectura_luz "
            "WHERE l.id_node_mcu = %s "
            "ORDER BY l.id_lectura_luz DESC LIMIT 1",
            (id_node,)
        )
        comando = cursor.fetchone()
        cursor.execute(
            "SELECT flama_detectada FROM Lectura_flama "
            "ORDER BY id_lectura_flama DESC LIMIT 1"
        )
        flama = cursor.fetchone()
    finally:
        cursor.close()
        conexion.close()

    alarma = "1" if flama and flama['flama_detectada'] else "0"
    if not comando:
        texto = f"0;Normal;0,0,0;0;{alarma}"
    else:
        texto = (
            f"{comando['id_lectura_luz']};{comando['modo'] or ''};"
            f"{comando['color'] or ''};{comando['brillo_pct'] or 0};{alarma}"
        )
    return texto, 200, {'Content-Type': 'text/plain; charset=utf-8'}


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8001, debug=False)
