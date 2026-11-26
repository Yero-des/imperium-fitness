"""Punto de entrada de Imperium Fitness.

Ejecutar con: python main.py
"""

from ui.app import App


def main():
    aplicacion = App()
    aplicacion.mainloop()


if __name__ == "__main__":
    main()
