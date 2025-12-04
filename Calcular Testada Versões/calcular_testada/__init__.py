# __init__.py
def classFactory(iface):
    from .Calcular_Testada import CalcularTestada
    return CalcularTestada(iface)
