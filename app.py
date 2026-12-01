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
            "LEFT JOIN Activacion_led a ON l.id_lectura_luz = a.id_lectura_luz"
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


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8001, debug=False)