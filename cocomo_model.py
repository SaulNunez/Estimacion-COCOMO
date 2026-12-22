from cocomo import Cocomo


class CocomoModel():
    """Guarda los datos capturados y recalcula todo cada vez que uno cambia."""

    def __init__(self, controller, correr_al_calcular):
        self.correr_al_calcular = correr_al_calcular
        self.__inicializar()

    def __inicializar(self):
        self.__tipo = Cocomo.Tipo.ORGANICO
        self.__modelo = Cocomo.Modelo.BASICO
        self.__lenguajes = []
        self.__fae = 1
        self.__pf_sin_ajustar = 0
        self.di = 0
        self.pf = 0
        self.loc = 0

    def reset(self):
        self.__inicializar()
        self.calcularCocomo()

    @property
    def tipo(self):
        return self.__tipo

    def establecer_tipo(self, tipo):
        self.__tipo = tipo
        self.calcularCocomo()

    @property
    def modelo(self):
        return self.__modelo

    def establecer_modelo(self, modelo):
        self.__modelo = modelo
        self.calcularCocomo()

    @property
    def lenguajes(self):
        return self.__lenguajes

    def establecer_lenguajes(self, lenguajes):
        self.__lenguajes = lenguajes
        self.calcularCocomo()

    def calcular_loc(self):
        # Sin datos del porcentaje de cada lenguaje, se supone que los puntos
        # de función se reparten por igual entre los seleccionados
        if self.__lenguajes:
            indices = [Cocomo.indice_loc[l] for l in self.__lenguajes]
            self.loc = self.pf * sum(indices) / len(indices)
        else:
            self.loc = 0

    def calcularCocomo(self):
        self.pf = self.__pf_sin_ajustar * (0.65 + 0.01 * self.di)
        self.calcular_loc()

        constantes = Cocomo.constantes[self.__modelo][self.__tipo]
        esfuerzo = constantes['a'] * (self.loc / 1000) ** constantes['b']
        if self.__modelo != Cocomo.Modelo.BASICO:
            esfuerzo *= self.__fae
        tiempo_de_desarrollo = constantes['c'] * esfuerzo ** constantes['d']

        if esfuerzo != 0:
            personal = esfuerzo / tiempo_de_desarrollo
            pr = self.loc / esfuerzo
        else:
            personal = 0
            pr = 0

        self.correr_al_calcular(
            esfuerzo, tiempo_de_desarrollo, personal, pr, self.loc, self.pf, self.di)

    def calcularGti(self, valores):
        self.di = sum(valores)
        self.calcularCocomo()

    def calcularPf(self, entradas, salidas, peticiones, archivos, interfaces, complejidades=None):
        """complejidades: {componente: Cocomo.Complejidad}; MEDIO si se omite."""
        cantidades = {
            'entradas': entradas,
            'salidas': salidas,
            'peticiones': peticiones,
            'archivos': archivos,
            'interfaces': interfaces
        }
        complejidades = complejidades or {}
        self.__pf_sin_ajustar = sum(
            cantidad * Cocomo.pesos_pf[componente][
                complejidades.get(componente, Cocomo.Complejidad.MEDIO)]
            for componente, cantidad in cantidades.items())
        self.calcularCocomo()

    def calcularFae(self, valores):
        self.__fae = 1
        for val in valores:
            self.__fae *= val
        self.calcularCocomo()
