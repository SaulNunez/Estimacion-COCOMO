import sys
from PyQt6.QtWidgets import (QApplication, QDialog, QWidget, QPushButton, QDialogButtonBox, QLabel, QGroupBox,
                             QFormLayout, QSpinBox, QHBoxLayout, QComboBox, QListWidget, QVBoxLayout, QFileDialog, QListWidgetItem, QRadioButton, QButtonGroup, QGroupBox, QMessageBox)
from PyQt6.QtGui import QIcon, QFont
from PyQt6.QtCore import pyqtSlot, Qt
#from enum import Enum
from cocomo import Cocomo
from cocomo_model import CocomoModel


class CocomoView(QWidget):

    def __init__(self, controller):
        super(CocomoView, self).__init__()
        self.setWindowTitle('Modelo COCOMO')
        self.show()

        self.controller = controller
        self.formGroupBox = self.forma_grado_tot_influencia()
        self.forma_fae()
        self.forma_detalles_sistema()
        self.modelo_groupbox = self.crear_seleccion_modelo()
        self.tipo_groupbox = self.crear_seleccion_tipo()
        self.mainLayout = QVBoxLayout()
        self.secondary_bottom = QHBoxLayout()
        self.lenguajes_programacion_proyecto_listwidget = QListWidget()
        # self.lenguajes_programacion_proyecto_listwidget.state
        for key in Cocomo.indice_loc:
            item = QListWidgetItem(
                key, self.lenguajes_programacion_proyecto_listwidget)
            # item = QListWidgetItem()
            # item.setText(key)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Unchecked)
            # self.lenguajes_programacion_proyecto_listwidget.addItem(item)
        self.lenguajes_programacion_proyecto_listwidget.itemChanged.connect(
            self.definir_lenguaje_programacion)
        self.secondary_bottom.addWidget(
            self.lenguajes_programacion_proyecto_listwidget)
        self.secondary_bottom.addWidget(self.formGroupBox)
        self.secondary_bottom.addWidget(self.formGroupBox2)

        self.results_group = QVBoxLayout()
        self.results_group.addWidget(QLabel("Resultados"))
        self.results_group.addWidget(QLabel("Esfuerzo (persona x mes)"))
        self.esfuerzo_label = QLabel("0")
        self.results_group.addWidget(self.esfuerzo_label)
        self.results_group.addWidget(QLabel("Tiempo de desarrollo (meses)"))
        self.tiempo_desarrollo_label = QLabel("0")
        self.results_group.addWidget(self.tiempo_desarrollo_label)
        self.personal_label=QLabel("0")
        self.results_group.addWidget(QLabel("Personal"))
        self.results_group.addWidget(self.personal_label)
        self.results_group.addWidget(QLabel("PR(LDC/persona x mes)"))
        self.pr_label = QLabel("0")
        self.results_group.addWidget(self.pr_label)
        self.results_group.addWidget(QLabel("KLDC"))
        self.kloc_label = QLabel("0")
        self.results_group.addWidget(self.kloc_label)
        self.pf_label = QLabel("0")
        self.results_group.addWidget(QLabel("PF"))
        self.results_group.addWidget(self.pf_label)
        self.di_label = QLabel("0")
        self.results_group.addWidget(QLabel("Di"))
        self.results_group.addWidget(self.di_label)
        

        self.secondary_top = QHBoxLayout()
        self.secondary_top.addWidget(self.formGroupBox3)
        self.secondary_top.addWidget(self.tipo_groupbox)
        self.secondary_top.addWidget(self.modelo_groupbox)
        self.secondary_top.addLayout(self.results_group)

        self.mainLayout.addLayout(self.secondary_top)
        self.mainLayout.addLayout(self.secondary_bottom)

        self.button_row = QHBoxLayout()
        self.reset_button = QPushButton("Reestablecer", self)
        self.reset_button.clicked.connect(self.reset)
        self.button_row.addWidget(self.reset_button)
        self.load_button = QPushButton("Cargar", self)
        self.load_button.clicked.connect(self.abrir)
        self.button_row.addWidget(self.load_button)
        self.save_button = QPushButton("Salvar", self)
        self.save_button.clicked.connect(self.salvar)
        self.button_row.addWidget(self.save_button)
        self.mainLayout.addLayout(self.button_row)
        self.setLayout(self.mainLayout)

    def forma_grado_tot_influencia(self):
        formGroupBox = QGroupBox("Grado Total de Influencia")
        layout = QFormLayout()

        self.respuesta_spinbox = []

        for label in Cocomo.preguntas_grado_total_influencia:
            sb = QSpinBox()
            sb.setMinimum(0)
            sb.setMaximum(Cocomo.influencia_maxima)
            sb.valueChanged.connect(self.establecer_gti)
            layout.addRow(QLabel(label), sb)
            self.respuesta_spinbox.append(sb)

        formGroupBox.setLayout(layout)
        return formGroupBox

    def forma_fae(self):
        self.formGroupBox2 = QGroupBox("Conductores de costo")
        layout = QFormLayout()

        self.fae_combobox = {}

        for label in Cocomo.conductores_coste_fae:
            cb = QComboBox()
            for value in Cocomo.conductores_coste_fae[label]:
                cb.addItem(value)
            # Aesthetics, hacer que la primera opción estándar para todos y más importante, sana
            index = cb.findText('Nominal', Qt.MatchFlag.MatchFixedString)
            if index >= 0:
                cb.setCurrentIndex(index)
            # Conectar al final, durante la construcción todavía no hay modelo
            cb.currentIndexChanged.connect(self.establecer_valor_fae)
            layout.addRow(QLabel(label), cb)
            self.fae_combobox[label] = cb

        self.formGroupBox2.setLayout(layout)

    def modelo_seleccionado(self):
        pass

    def tipo_seleccionado(self):
        pass

    def forma_detalles_sistema(self):
        self.formGroupBox3 = QGroupBox("Datos sistema")

        layout = QFormLayout()

        self.entradas = QSpinBox()
        self.salidas = QSpinBox()
        self.peticiones = QSpinBox()
        self.archivos = QSpinBox()
        self.interfaces = QSpinBox()
        self.complejidad_combobox = {}

        for componente in Cocomo.pesos_pf:
            sb = getattr(self, componente)
            sb.setRange(0, Cocomo.cantidad_maxima)
            sb.valueChanged.connect(self.cambio_datos_sistema)
            cb = QComboBox()
            for complejidad in Cocomo.Complejidad:
                cb.addItem(complejidad.name)
            cb.setCurrentText(Cocomo.Complejidad.MEDIO.name)
            cb.currentIndexChanged.connect(self.cambio_datos_sistema)
            self.complejidad_combobox[componente] = cb
            fila = QHBoxLayout()
            fila.addWidget(sb)
            fila.addWidget(cb)
            layout.addRow(QLabel(componente.capitalize()), fila)

        self.formGroupBox3.setLayout(layout)

    def crear_seleccion_modelo(self):
        modelo_groupbox = QGroupBox("Modelo")
        modelo_layout = QVBoxLayout()
        for label in Cocomo.Modelo:
            item = QRadioButton(label.name)
            if label == Cocomo.Modelo.BASICO:
                item.setChecked(True)
            item.toggled.connect(self.establecer_modelo)
            modelo_layout.addWidget(item)
        modelo_groupbox.setLayout(modelo_layout)
        return modelo_groupbox

    def crear_seleccion_tipo(self):
        modelo_groupbox = QGroupBox("Tipo")
        modelo_layout = QVBoxLayout()
        for label in Cocomo.Tipo:
            item = QRadioButton(label.name)
            if label == Cocomo.Tipo.ORGANICO:
                item.setChecked(True)
            item.toggled.connect(self.establecer_tipo)    
            modelo_layout.addWidget(item)
        modelo_groupbox.setLayout(modelo_layout)
        return modelo_groupbox

    @pyqtSlot(bool)
    def establecer_modelo(self, bool):
        for radio in self.modelo_groupbox.findChildren(QRadioButton):
            if radio.isChecked():
                #print(Cocomo.Modelo[radio.text()])
                self.controller.definir_modelo(Cocomo.Modelo[radio.text()])

    @pyqtSlot(bool)
    def establecer_tipo(self, bool):
        for radio in self.tipo_groupbox.findChildren(QRadioButton):
            if radio.isChecked():
                #print(Cocomo.Tipo[radio.text()])
                self.controller.definir_tipo(Cocomo.Tipo[radio.text()])

    def reset(self):
        for sp in self.respuesta_spinbox:
            sp.setValue(0)
        for comboboxes_dict in self.fae_combobox:
            index = self.fae_combobox[comboboxes_dict].findText(
                'Nominal', Qt.MatchFlag.MatchFixedString)
            if index >= 0:
                self.fae_combobox[comboboxes_dict].setCurrentIndex(index)
        self.entradas.setValue(0)
        self.salidas.setValue(0)
        self.peticiones.setValue(0)
        self.archivos.setValue(0)
        self.interfaces.setValue(0)
        for cb in self.complejidad_combobox.values():
            cb.setCurrentText(Cocomo.Complejidad.MEDIO.name)
        self.seleccionar_radio(self.modelo_groupbox, Cocomo.Modelo.BASICO.name)
        self.seleccionar_radio(self.tipo_groupbox, Cocomo.Tipo.ORGANICO.name)

        for index in range(self.lenguajes_programacion_proyecto_listwidget.count()):
            self.lenguajes_programacion_proyecto_listwidget.item(
                index).setCheckState(Qt.CheckState.Unchecked)

        self.controller.reestablecer_modelo()

    @pyqtSlot(int)
    def establecer_valor_fae(self, i):
        self.calculo_fae()

    @pyqtSlot(int)
    def establecer_gti(self, i):
        self.calculo_gti()

    def calculo_fae(self):
        valores = []
        for key in self.fae_combobox:
            combobox = self.fae_combobox[key]
            value = Cocomo.conductores_coste_fae[key][str(
                combobox.currentText())]
            valores.append(value)
        self.controller.fae_cambiado(valores)

    def calculo_gti(self):
        valores = []
        for sp in self.respuesta_spinbox:
            valores.append(sp.value())
        self.controller.gti_cambiado(valores)

    @pyqtSlot(int)
    def cambio_datos_sistema(self, i):
        self.calcular_pf()

    def calcular_pf(self):
        self.controller.calcularPf(self.entradas.value(), self.salidas.value(
        ), self.peticiones.value(), self.archivos.value(), self.interfaces.value(),
            {componente: Cocomo.Complejidad[cb.currentText()]
             for componente, cb in self.complejidad_combobox.items()})

    def salvar(self):
        dialogo = QFileDialog(
            self, "Salvar modelo actual", "", "JSON Files (*.json);;All Files (*)")
        dialogo.setAcceptMode(QFileDialog.AcceptMode.AcceptSave)
        # El diálogo agrega la extensión antes de preguntar si se sobrescribe
        dialogo.setDefaultSuffix("json")
        if dialogo.exec():
            self.controller.salvar(dialogo.selectedFiles()[0])

    def seleccionar_radio(self, groupbox, nombre):
        for radio in groupbox.findChildren(QRadioButton):
            if radio.text() == nombre:
                radio.setChecked(True)

    def radio_seleccionado(self, groupbox):
        for radio in groupbox.findChildren(QRadioButton):
            if radio.isChecked():
                return radio.text()

    def obtener_datos(self):
        """Datos capturados, en el formato de cocomo_archivo."""
        return {
            'tipo': self.radio_seleccionado(self.tipo_groupbox),
            'modelo': self.radio_seleccionado(self.modelo_groupbox),
            'lenguajes': self.lenguajes_seleccionados(),
            'datos_sistema': {
                componente: {
                    'cantidad': getattr(self, componente).value(),
                    'complejidad': cb.currentText()
                } for componente, cb in self.complejidad_combobox.items()
            },
            'grado_total_influencia': [sb.value() for sb in self.respuesta_spinbox],
            'conductores_coste': {
                conductor: cb.currentText() for conductor, cb in self.fae_combobox.items()
            }
        }

    def aplicar_datos(self, datos):
        """Los datos deben estar validados. Cada cambio recalcula el modelo."""
        self.seleccionar_radio(self.tipo_groupbox, datos['tipo'])
        self.seleccionar_radio(self.modelo_groupbox, datos['modelo'])
        for index in range(self.lenguajes_programacion_proyecto_listwidget.count()):
            item = self.lenguajes_programacion_proyecto_listwidget.item(index)
            item.setCheckState(Qt.CheckState.Checked if item.text() in datos['lenguajes']
                               else Qt.CheckState.Unchecked)
        for componente, valores in datos['datos_sistema'].items():
            getattr(self, componente).setValue(valores['cantidad'])
            self.complejidad_combobox[componente].setCurrentText(valores['complejidad'])
        for sb, valor in zip(self.respuesta_spinbox, datos['grado_total_influencia']):
            sb.setValue(valor)
        for conductor, valor in datos['conductores_coste'].items():
            self.fae_combobox[conductor].setCurrentText(valor)

    def mostrar_error(self, mensaje, detalle):
        QMessageBox.warning(self, self.windowTitle(), f'{mensaje}:\n{detalle}')

    def mostrar_calculos_cocomo(self, esfuerzo, tiempo_desarrollo, personal, pr, loc, pf, di):
        self.esfuerzo_label.setText(str(esfuerzo))
        self.tiempo_desarrollo_label.setText(str(tiempo_desarrollo))
        self.pr_label.setText(str(pr))
        self.kloc_label.setText(str(loc / 1000))
        self.personal_label.setText(str(personal))
        self.pf_label.setText(str(pf))
        self.di_label.setText(str(di))

    def lenguajes_seleccionados(self):
        lenguajes = []

        for index in range(self.lenguajes_programacion_proyecto_listwidget.count()):
            if self.lenguajes_programacion_proyecto_listwidget.item(index).checkState() == Qt.CheckState.Checked:
                lenguajes.append(
                    self.lenguajes_programacion_proyecto_listwidget.item(index).text())
        return lenguajes

    def definir_lenguaje_programacion(self, item):
        self.controller.definir_lenguaje_programacion(self.lenguajes_seleccionados())

    def cambiar_tipo(self, tipo):
        pass

    def cambiar_modelo(self, modelo):
        pass

    def abrir(self):
        fileName, _ = QFileDialog.getOpenFileName(
            self, "Cargar modelo", "", "JSON Files (*.json);;All Files (*)")
        if fileName:
            self.controller.abrir(fileName)
