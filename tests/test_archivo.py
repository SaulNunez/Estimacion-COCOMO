"""Guardar y cargar los datos capturados, a través de la ventana."""
import copy
import json
import os

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

import pytest
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication, QFileDialog, QMessageBox

from app import CocomoController
from cocomo import Cocomo

# Todos los campos difieren de su valor inicial
DATOS = {
    'version': 1,
    'tipo': 'EMPOTRADO',
    'modelo': 'INTERMEDIO',
    'lenguajes': ['Java', 'SQL'],
    'datos_sistema': {
        'entradas': {'cantidad': 1, 'complejidad': 'SIMPLE'},
        'salidas': {'cantidad': 2, 'complejidad': 'COMPLEJO'},
        'peticiones': {'cantidad': 3, 'complejidad': 'SIMPLE'},
        'archivos': {'cantidad': 9999, 'complejidad': 'COMPLEJO'},
        'interfaces': {'cantidad': 5, 'complejidad': 'SIMPLE'},
    },
    'grado_total_influencia': [1, 2, 3, 4, 5] * 2 + [1, 2, 3, 4],
    'conductores_coste': {
        nombre: list(valores)[-1]
        for nombre, valores in Cocomo.conductores_coste_fae.items()},
}


@pytest.fixture(scope='module')
def qapp():
    yield QApplication.instance() or QApplication([])


@pytest.fixture
def errores(monkeypatch):
    mensajes = []
    monkeypatch.setattr(QMessageBox, 'warning', lambda *args: mensajes.append(args[2]))
    return mensajes


@pytest.fixture
def crear_vista(qapp, errores):
    vistas = []

    def crear():
        vistas.append(CocomoController().view)
        return vistas[-1]
    yield crear
    for vista in vistas:
        vista.close()


def cargar(vista, ruta, monkeypatch):
    monkeypatch.setattr(QFileDialog, 'getOpenFileName', lambda *args: (str(ruta), ''))
    vista.load_button.click()


def salvar(vista, ruta, monkeypatch):
    monkeypatch.setattr(QFileDialog, 'exec', lambda self: bool(ruta))
    monkeypatch.setattr(QFileDialog, 'selectedFiles', lambda self: [str(ruta)])
    vista.save_button.click()


def resultados(vista):
    return [getattr(vista, n + '_label').text() for n in (
        'esfuerzo', 'tiempo_desarrollo', 'personal', 'pr', 'kloc', 'pf', 'di')]


def test_cargar_y_salvar_conserva_todos_los_datos(crear_vista, tmp_path, monkeypatch, errores):
    origen, copia = tmp_path / 'origen.json', tmp_path / 'copia.json'
    origen.write_text(json.dumps(DATOS), encoding='utf-8')
    vista = crear_vista()
    cargar(vista, origen, monkeypatch)
    salvar(vista, copia, monkeypatch)
    assert errores == []
    assert json.loads(copia.read_text(encoding='utf-8')) == DATOS


def test_cargar_recalcula_y_reemplaza_lo_capturado(crear_vista, tmp_path, monkeypatch):
    ruta = tmp_path / 'modelo.json'
    primera, segunda = crear_vista(), crear_vista()
    iniciales = resultados(primera)
    primera.archivos.setValue(10)
    primera.lenguajes_programacion_proyecto_listwidget.item(0).setCheckState(
        Qt.CheckState.Checked)
    salvar(primera, ruta, monkeypatch)
    segunda.aplicar_datos(DATOS)
    cargar(segunda, ruta, monkeypatch)
    assert resultados(segunda) == resultados(primera) != iniciales


def test_cancelar_los_dialogos_no_hace_nada(crear_vista, monkeypatch, errores):
    vista = crear_vista()
    antes = vista.obtener_datos()
    cargar(vista, '', monkeypatch)
    salvar(vista, '', monkeypatch)
    assert vista.obtener_datos() == antes
    assert errores == []


def con(*camino_y_valor):
    *camino, ultimo, valor = camino_y_valor
    datos = copy.deepcopy(DATOS)
    destino = datos
    for clave in camino:
        destino = destino[clave]
    destino[ultimo] = valor
    return json.dumps(datos)


@pytest.mark.parametrize('contenido', [
    '', 'no es json', '[]', '{}', b'\xff\xfe',
    con('version', 2),
    con('tipo', 'OTRO'),
    con('modelo', None),
    con('lenguajes', ['Klingon']),
    con('lenguajes', [[]]),
    con('datos_sistema', {}),
    con('datos_sistema', 'entradas', 3),
    con('datos_sistema', 'entradas', 'cantidad', -1),
    con('datos_sistema', 'entradas', 'cantidad', 10000),
    con('datos_sistema', 'entradas', 'cantidad', 1.5),
    con('datos_sistema', 'entradas', 'cantidad', True),
    con('datos_sistema', 'entradas', 'complejidad', 'ALTA'),
    con('grado_total_influencia', [0] * 13),
    con('grado_total_influencia', 0, 6),
    con('conductores_coste', {}),
    # Este conductor no tiene nivel "Muy Bajo"
    con('conductores_coste', 'Tamaño de la base de datos', 'Muy Bajo'),
])
def test_archivo_invalido_avisa_y_no_cambia_nada(
        crear_vista, tmp_path, monkeypatch, errores, contenido):
    ruta = tmp_path / 'malo.json'
    ruta.write_bytes(contenido if isinstance(contenido, bytes) else contenido.encode())
    vista = crear_vista()
    vista.archivos.setValue(7)
    antes = vista.obtener_datos()
    cargar(vista, ruta, monkeypatch)
    assert len(errores) == 1
    assert vista.obtener_datos() == antes


def test_rutas_inaccesibles_avisan(crear_vista, tmp_path, monkeypatch, errores):
    vista = crear_vista()
    cargar(vista, tmp_path / 'no_existe.json', monkeypatch)
    salvar(vista, tmp_path / 'sin_carpeta' / 'x.json', monkeypatch)
    assert len(errores) == 2
