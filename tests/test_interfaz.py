"""Comprueba que la ventana entrega los datos al modelo y muestra el resultado."""
import os

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

import pytest
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication, QRadioButton

from app import CocomoController


@pytest.fixture(scope='session')
def qapp():
    yield QApplication.instance() or QApplication([])


@pytest.fixture
def vista(qapp):
    controlador = CocomoController()
    yield controlador.view
    controlador.view.close()


def marcar_lenguaje(vista, nombre):
    lista = vista.lenguajes_programacion_proyecto_listwidget
    item, = lista.findItems(nombre, Qt.MatchFlag.MatchExactly)
    item.setCheckState(Qt.CheckState.Checked)


def elegir(groupbox, nombre):
    radio, = [r for r in groupbox.findChildren(QRadioButton) if r.text() == nombre]
    radio.setChecked(True)


def capturar_32_kloc(vista):
    marcar_lenguaje(vista, 'Ensamblador')
    vista.archivos.setValue(10)
    for spinbox in vista.respuesta_spinbox[:7]:
        spinbox.setValue(5)


def valor(label):
    return float(label.text())


def test_muestra_cada_resultado_en_su_etiqueta(vista):
    capturar_32_kloc(vista)
    assert valor(vista.kloc_label) == pytest.approx(32)
    assert valor(vista.pf_label) == pytest.approx(100)
    assert valor(vista.di_label) == 35
    assert valor(vista.esfuerzo_label) == pytest.approx(91, abs=0.5)
    assert valor(vista.tiempo_desarrollo_label) == pytest.approx(14, abs=0.5)
    assert valor(vista.personal_label) == pytest.approx(6.5, rel=0.02)
    assert valor(vista.pr_label) == pytest.approx(352, rel=0.01)


def test_la_complejidad_elegida_cambia_los_puntos_de_funcion(vista):
    capturar_32_kloc(vista)
    vista.complejidad_combobox['archivos'].setCurrentText('COMPLEJO')
    assert valor(vista.pf_label) == pytest.approx(150)


def test_modelo_tipo_y_conductores(vista):
    capturar_32_kloc(vista)
    elegir(vista.modelo_groupbox, 'INTERMEDIO')
    elegir(vista.tipo_groupbox, 'EMPOTRADO')
    vista.fae_combobox['Complejidad del producto'].setCurrentText('Muy Alto')
    assert valor(vista.esfuerzo_label) == pytest.approx(2.8 * 32 ** 1.20 * 1.30)


def test_reestablecer_limpia_todo_y_permite_volver_a_calcular(vista):
    capturar_32_kloc(vista)
    esfuerzo = vista.esfuerzo_label.text()
    elegir(vista.modelo_groupbox, 'INTERMEDIO')
    elegir(vista.tipo_groupbox, 'EMPOTRADO')
    vista.complejidad_combobox['archivos'].setCurrentText('COMPLEJO')
    vista.reset_button.click()
    assert valor(vista.esfuerzo_label) == 0
    assert valor(vista.kloc_label) == 0
    capturar_32_kloc(vista)
    assert vista.isAncestorOf(vista.esfuerzo_label)
    assert vista.esfuerzo_label.text() == esfuerzo
