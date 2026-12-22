import sys
from PyQt6.QtWidgets import QApplication
import cocomo_archivo
from cocomo_model import CocomoModel
from cocomo_view import CocomoView

# Hecho por Saúl Núñez Castruita

class CocomoController():
    def __init__(self):
        self.view = CocomoView(self)
        self.modelo = CocomoModel(self, lambda esfuerzo, tiempo_desarrollo, personal, pr,
                                  loc, pf, di: self.view.mostrar_calculos_cocomo(esfuerzo, tiempo_desarrollo, personal, pr, loc, pf, di))

    def reestablecer_modelo(self):
        self.modelo.reset()

    def definir_modelo(self, modelo):
        self.modelo.establecer_modelo(modelo)

    def establecer_modelo_vista(self, modelo):
        self.view.cambiar_modelo(modelo)

    def definir_tipo(self, tipo):
        self.modelo.establecer_tipo(tipo)

    def establecer_tipo_vista(self, tipo):
        self.view.cambiar_tipo(tipo)

    def gti_cambiado(self, valores):
        self.modelo.calcularGti(valores)

    def fae_cambiado(self, valores):
        self.modelo.calcularFae(valores)

    def cocomo_calculado(self, esfuerzo, tiempo_desarrollo, personal, pr, loc, pf, di):
        self.view.mostrar_calculos_cocomo(
            esfuerzo, tiempo_desarrollo, personal, pr, loc, pf, di)

    def calcularPf(self, entradas, salidas, peticiones, archivos, interfaces, complejidades):
        self.modelo.calcularPf(
            entradas, salidas, peticiones, archivos, interfaces, complejidades)

    def salvar(self, fileName):
        try:
            cocomo_archivo.guardar(fileName, self.view.obtener_datos())
        except OSError as error:
            self.view.mostrar_error('No se pudo guardar el archivo', error)

    def abrir(self, fileName):
        try:
            datos = cocomo_archivo.cargar(fileName)
        except (OSError, ValueError) as error:
            self.view.mostrar_error('No se pudo cargar el archivo', error)
        else:
            self.view.aplicar_datos(datos)

    def definir_lenguaje_programacion(self, lenguajes):
        self.modelo.establecer_lenguajes(lenguajes)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ccm = CocomoController()
    sys.exit(app.exec())
