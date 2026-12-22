import sys
from PyQt5.QtWidgets import QApplication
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
        # with open(fileName, "w") as write_file:
        #    json.dump(model, write_file)
        pass

    def abrir(self, fileName):
        pass

    def definir_lenguaje_programacion(self, lenguajes):
        self.modelo.establecer_lenguajes(lenguajes)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ccm = CocomoController()
    sys.exit(app.exec_())
