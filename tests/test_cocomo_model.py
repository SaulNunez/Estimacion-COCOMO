"""Pruebas de la lógica de estimación.

Los valores esperados provienen de las tablas de COCOMO 81 (Boehm, 1981) y de
los pesos de puntos de función de Albrecht/IFPUG, no de la salida del programa.
Las tolerancias cubren el redondeo de los ejemplos publicados.
"""
from types import SimpleNamespace

import pytest

from cocomo import Cocomo
from cocomo_model import CocomoModel

Tipo = Cocomo.Tipo
Modelo = Cocomo.Modelo

# Con 35 puntos de influencia el factor de ajuste es 0.65 + 0.35 = 1
GTI_NEUTRO = [5] * 7 + [0] * 7
CAMPOS = ('esfuerzo', 'tiempo', 'personal', 'pr', 'loc', 'pf', 'di')


class Estimacion:
    """Modelo junto con el último resultado notificado a la vista."""

    def __init__(self):
        self.ultimo = None
        self.modelo = CocomoModel(None, self._guardar)

    def _guardar(self, *valores):
        self.ultimo = SimpleNamespace(**dict(zip(CAMPOS, valores, strict=True)))

    def con_kloc(self, kloc):
        """10 archivos medios = 100 PF; 100 PF de ensamblador = 32 KLOC."""
        self.modelo.calcularGti(GTI_NEUTRO)
        self.modelo.establecer_lenguajes(['Ensamblador'])
        archivos = kloc * 10 / 32
        assert archivos == int(archivos)
        self.modelo.calcularPf(0, 0, 0, int(archivos), 0)
        assert self.ultimo.loc == pytest.approx(kloc * 1000)


@pytest.fixture
def est():
    return Estimacion()


# --- Constantes -----------------------------------------------------------

@pytest.mark.parametrize('modelo, tipo, esperado', [
    (Modelo.BASICO, Tipo.ORGANICO, (2.4, 1.05, 2.5, 0.38)),
    (Modelo.BASICO, Tipo.SEMI_ACOPLADO, (3.0, 1.12, 2.5, 0.35)),
    (Modelo.BASICO, Tipo.EMPOTRADO, (3.6, 1.20, 2.5, 0.32)),
    (Modelo.INTERMEDIO, Tipo.ORGANICO, (3.2, 1.05, 2.5, 0.38)),
    (Modelo.INTERMEDIO, Tipo.SEMI_ACOPLADO, (3.0, 1.12, 2.5, 0.35)),
    (Modelo.INTERMEDIO, Tipo.EMPOTRADO, (2.8, 1.20, 2.5, 0.32)),
])
def test_constantes_de_boehm(modelo, tipo, esperado):
    constantes = Cocomo.constantes[modelo][tipo]
    assert tuple(constantes[k] for k in 'abcd') == esperado


def test_hay_15_conductores_de_coste_con_nominal_neutro():
    assert len(Cocomo.conductores_coste_fae) == 15
    assert all(v['Nominal'] == 1 for v in Cocomo.conductores_coste_fae.values())


# --- Esfuerzo, tiempo, personal y productividad ---------------------------

def test_ejemplo_publicado_organico_32_kloc(est):
    """Boehm: 32 KLOC orgánico = 91 PM, 14 meses, 6.5 personas, 352 LOC/PM."""
    est.con_kloc(32)
    assert est.ultimo.esfuerzo == pytest.approx(91, abs=0.5)
    assert est.ultimo.tiempo == pytest.approx(14, abs=0.5)
    assert est.ultimo.personal == pytest.approx(6.5, rel=0.02)
    assert est.ultimo.pr == pytest.approx(352, rel=0.01)


def test_ejemplo_publicado_empotrado_128_kloc(est):
    """Boehm: 128 KLOC empotrado = 1216 PM, 24 meses, 51 personas, 105 LOC/PM."""
    est.con_kloc(128)
    est.modelo.establecer_tipo(Tipo.EMPOTRADO)
    assert est.ultimo.esfuerzo == pytest.approx(1216, abs=1)
    assert est.ultimo.tiempo == pytest.approx(24, abs=0.5)
    assert est.ultimo.personal == pytest.approx(51, rel=0.02)
    assert est.ultimo.pr == pytest.approx(105, rel=0.01)


def test_personal_no_se_trunca(est):
    est.con_kloc(32)
    assert est.ultimo.personal == pytest.approx(
        est.ultimo.esfuerzo / est.ultimo.tiempo)


def test_proyecto_vacio_da_cero(est):
    est.modelo.calcularCocomo()
    assert vars(est.ultimo) == dict.fromkeys(CAMPOS, 0)


# --- FAE ------------------------------------------------------------------

@pytest.mark.parametrize('modelo, factor', [
    (Modelo.BASICO, 1), (Modelo.INTERMEDIO, 1.5), (Modelo.AVANZADO, 1.5)])
def test_fae_multiplica_el_esfuerzo_salvo_en_basico(est, modelo, factor):
    est.con_kloc(32)
    est.modelo.establecer_modelo(modelo)
    nominal = est.ultimo.esfuerzo
    est.modelo.calcularFae([1.25, 1.2])
    assert est.ultimo.esfuerzo == pytest.approx(nominal * factor)


# --- Puntos de función ----------------------------------------------------

PESOS = {
    'entradas': (3, 4, 6),
    'salidas': (4, 5, 7),
    'peticiones': (3, 4, 6),
    'archivos': (7, 10, 15),
    'interfaces': (5, 7, 10),
}


@pytest.mark.parametrize('cantidad', [1, 5, 20])
@pytest.mark.parametrize('nivel', ['SIMPLE', 'MEDIO', 'COMPLEJO'])
@pytest.mark.parametrize('componente', PESOS)
def test_peso_depende_de_la_complejidad_y_no_de_la_cantidad(
        est, componente, nivel, cantidad):
    cantidades = dict.fromkeys(PESOS, 0) | {componente: cantidad}
    complejidad = Cocomo.Complejidad[nivel]
    est.modelo.calcularGti(GTI_NEUTRO)
    est.modelo.calcularPf(**cantidades, complejidades={componente: complejidad})
    peso = PESOS[componente][['SIMPLE', 'MEDIO', 'COMPLEJO'].index(nivel)]
    assert est.ultimo.pf == pytest.approx(cantidad * peso)


def test_complejidad_media_por_defecto(est):
    est.modelo.calcularGti(GTI_NEUTRO)
    est.modelo.calcularPf(1, 1, 1, 1, 1)
    assert est.ultimo.pf == pytest.approx(4 + 5 + 4 + 10 + 7)


@pytest.mark.parametrize('respuestas, factor', [
    ([0] * 14, 0.65), (GTI_NEUTRO, 1.0), ([5] * 14, 1.35)])
def test_factor_de_ajuste(est, respuestas, factor):
    est.modelo.calcularGti(respuestas)
    est.modelo.calcularPf(0, 0, 0, 10, 0)
    assert est.ultimo.di == sum(respuestas)
    assert est.ultimo.pf == pytest.approx(100 * factor)


# --- Líneas de código -----------------------------------------------------

def test_varios_lenguajes_reparten_los_puntos_de_funcion(est):
    """El mismo sistema no se escribe entero una vez por lenguaje."""
    est.modelo.calcularGti(GTI_NEUTRO)
    est.modelo.calcularPf(0, 0, 0, 10, 0)
    est.modelo.establecer_lenguajes(['Java', 'SQL'])
    assert est.ultimo.loc == pytest.approx(100 * (53 + 12) / 2)


# --- Los resultados no dependen del orden de captura ----------------------

@pytest.mark.parametrize('orden', [
    ('gti', 'pf', 'lenguajes'), ('gti', 'lenguajes', 'pf'),
    ('pf', 'gti', 'lenguajes'), ('pf', 'lenguajes', 'gti'),
    ('lenguajes', 'gti', 'pf'), ('lenguajes', 'pf', 'gti')])
def test_resultado_independiente_del_orden(est, orden):
    pasos = {
        'gti': lambda: est.modelo.calcularGti(GTI_NEUTRO),
        'pf': lambda: est.modelo.calcularPf(0, 0, 0, 10, 0),
        'lenguajes': lambda: est.modelo.establecer_lenguajes(['Ensamblador']),
    }
    for paso in orden:
        pasos[paso]()
    assert est.ultimo.loc == pytest.approx(32000)
    assert est.ultimo.esfuerzo == pytest.approx(2.4 * 32 ** 1.05)


def test_reset_vuelve_al_estado_inicial_y_notifica(est):
    est.con_kloc(32)
    est.modelo.establecer_tipo(Tipo.EMPOTRADO)
    est.modelo.establecer_modelo(Modelo.INTERMEDIO)
    est.modelo.calcularFae([2])
    est.modelo.reset()
    assert vars(est.ultimo) == dict.fromkeys(CAMPOS, 0)
    est.con_kloc(32)
    assert est.ultimo.esfuerzo == pytest.approx(2.4 * 32 ** 1.05)
