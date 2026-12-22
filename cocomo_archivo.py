"""Guarda y carga en JSON los datos capturados por el usuario."""
import json

from cocomo import Cocomo

VERSION = 1


def guardar(ruta, datos):
    contenido = json.dumps({'version': VERSION, **datos}, ensure_ascii=False, indent=4)
    with open(ruta, 'w', encoding='utf-8') as archivo:
        archivo.write(contenido + '\n')


def cargar(ruta):
    """Devuelve los datos ya validados; ValueError si el archivo no es válido."""
    with open(ruta, encoding='utf-8') as archivo:
        datos = json.load(archivo)
    validar(datos)
    return datos


def validar(datos):
    _exigir(isinstance(datos, dict), 'el contenido no es un objeto')
    _exigir(datos.get('version') == VERSION, 'versión de archivo no reconocida')
    _opcion(datos.get('tipo'), Cocomo.Tipo.__members__, 'tipo')
    _opcion(datos.get('modelo'), Cocomo.Modelo.__members__, 'modelo')

    lenguajes = datos.get('lenguajes')
    _exigir(isinstance(lenguajes, list), 'falta la lista "lenguajes"')
    for lenguaje in lenguajes:
        _opcion(lenguaje, Cocomo.indice_loc, 'lenguajes')

    sistema = _seccion(datos, 'datos_sistema', Cocomo.pesos_pf)
    for componente, valores in sistema.items():
        _exigir(isinstance(valores, dict), f'"{componente}" no es un objeto')
        _entero(valores.get('cantidad'), Cocomo.cantidad_maxima, componente)
        _opcion(valores.get('complejidad'), Cocomo.Complejidad.__members__, componente)

    influencia = datos.get('grado_total_influencia')
    total = len(Cocomo.preguntas_grado_total_influencia)
    _exigir(isinstance(influencia, list) and len(influencia) == total,
            f'"grado_total_influencia" debe tener {total} valores')
    for valor in influencia:
        _entero(valor, Cocomo.influencia_maxima, 'grado_total_influencia')

    conductores = _seccion(datos, 'conductores_coste', Cocomo.conductores_coste_fae)
    for conductor, valor in conductores.items():
        _opcion(valor, Cocomo.conductores_coste_fae[conductor], conductor)


def _exigir(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def _seccion(datos, nombre, claves):
    seccion = datos.get(nombre)
    _exigir(isinstance(seccion, dict) and seccion.keys() == claves.keys(),
            f'"{nombre}" falta o no tiene los campos esperados')
    return seccion


def _opcion(valor, opciones, campo):
    _exigir(isinstance(valor, str) and valor in opciones,
            f'valor no válido en "{campo}": {valor!r}')


def _entero(valor, maximo, campo):
    # type() y no isinstance(): en Python True también es un int
    _exigir(type(valor) is int and 0 <= valor <= maximo,
            f'"{campo}" debe ser un entero entre 0 y {maximo}')
