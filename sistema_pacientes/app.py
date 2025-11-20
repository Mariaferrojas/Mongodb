from flask import Flask, render_template, request, redirect, url_for, flash
from pymongo import MongoClient
from bson import ObjectId
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'clave_secreta_medica'


try:
    
    conexion_string = "mongodb+srv://Mafe:123456Mf@cluster0.ciwuryi.mongodb.net/?retryWrites=true&w=majority"
    client = MongoClient(conexion_string)
    
    client.admin.command('ping')
    print("✅ ¡Conectado a MongoDB Atlas!")
    
    db = client['sistema_medico']
    pacientes_collection = db['pacientes']
    
except Exception as e:
    print(f"❌ Error conectando a MongoDB Atlas: {e}")

@app.route('/')
def index():
    try:
        pacientes_count = pacientes_collection.count_documents({})
    except:
        pacientes_count = 0
    return render_template('index.html', pacientes_count=pacientes_count)

@app.route('/pacientes')
def listar_pacientes():
    try:
        pacientes = list(pacientes_collection.find())
        return render_template('pacientes.html', pacientes=pacientes)
    except Exception as e:
        flash(f'Error al cargar pacientes: {str(e)}', 'error')
        return render_template('pacientes.html', pacientes=[])

@app.route('/agregar_paciente', methods=['GET', 'POST'])
def agregar_paciente():
    if request.method == 'POST':
        try:
            paciente_data = {
                'nombre': request.form['nombre'],
                'apellido': request.form['apellido'],
                'edad': int(request.form['edad']),
                'genero': request.form['genero'],
                'telefono': request.form['telefono'],
                'email': request.form['email'],
                'direccion': request.form['direccion'],
                'historial_medico': request.form['historial_medico'],
                'alergias': request.form['alergias'],
                'medicamentos_actuales': request.form['medicamentos_actuales'],
                'fecha_registro': datetime.now()
            }
            
            resultado = pacientes_collection.insert_one(paciente_data)
            flash(f'Paciente {paciente_data["nombre"]} {paciente_data["apellido"]} agregado correctamente', 'success')
            return redirect(url_for('listar_pacientes'))
            
        except Exception as e:
            flash(f'Error al agregar paciente: {str(e)}', 'error')
    
    return render_template('agregar_paciente.html')

@app.route('/editar_paciente/<string:paciente_id>', methods=['GET', 'POST'])
def editar_paciente(paciente_id):
    try:
        if request.method == 'POST':
            datos_actualizados = {
                'nombre': request.form['nombre'],
                'apellido': request.form['apellido'],
                'edad': int(request.form['edad']),
                'genero': request.form['genero'],
                'telefono': request.form['telefono'],
                'email': request.form['email'],
                'direccion': request.form['direccion'],
                'historial_medico': request.form['historial_medico'],
                'alergias': request.form['alergias'],
                'medicamentos_actuales': request.form['medicamentos_actuales'],
                'fecha_actualizacion': datetime.now()
            }
            
            pacientes_collection.update_one(
                {'_id': ObjectId(paciente_id)},
                {'$set': datos_actualizados}
            )
            
            flash('Paciente actualizado correctamente', 'success')
            return redirect(url_for('listar_pacientes'))
        
        paciente = pacientes_collection.find_one({'_id': ObjectId(paciente_id)})
        if paciente:
            return render_template('editar_paciente.html', paciente=paciente)
        else:
            flash('Paciente no encontrado', 'error')
            return redirect(url_for('listar_pacientes'))
            
    except Exception as e:
        flash(f'Error al editar paciente: {str(e)}', 'error')
        return redirect(url_for('listar_pacientes'))

@app.route('/confirmar_eliminar/<string:paciente_id>')
def confirmar_eliminar(paciente_id):
    try:
        paciente = pacientes_collection.find_one({'_id': ObjectId(paciente_id)})
        if paciente:
            return render_template('confirmar_eliminar.html', paciente=paciente)
        else:
            flash('Paciente no encontrado', 'error')
            return redirect(url_for('listar_pacientes'))
    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('listar_pacientes'))

@app.route('/eliminar_paciente/<string:paciente_id>', methods=['POST'])
def eliminar_paciente(paciente_id):
    try:
        paciente = pacientes_collection.find_one({'_id': ObjectId(paciente_id)})
        
        if paciente:
            resultado = pacientes_collection.delete_one({'_id': ObjectId(paciente_id)})
            if resultado.deleted_count > 0:
                flash(f'Paciente {paciente["nombre"]} {paciente["apellido"]} eliminado correctamente', 'success')
            else:
                flash('Error al eliminar el paciente', 'error')
        else:
            flash('Paciente no encontrado', 'error')
            
    except Exception as e:
        flash(f'Error al eliminar paciente: {str(e)}', 'error')
    
    return redirect(url_for('listar_pacientes'))

@app.route('/buscar_paciente', methods=['POST'])
def buscar_paciente():
    try:
        termino_busqueda = request.form['termino_busqueda']
        query = {
            '$or': [
                {'nombre': {'$regex': termino_busqueda, '$options': 'i'}},
                {'apellido': {'$regex': termino_busqueda, '$options': 'i'}}
            ]
        }
        pacientes = list(pacientes_collection.find(query))
        return render_template('pacientes.html', pacientes=pacientes, termino_busqueda=termino_busqueda)
    except Exception as e:
        flash(f'Error en la búsqueda: {str(e)}', 'error')
        return redirect(url_for('listar_pacientes'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)