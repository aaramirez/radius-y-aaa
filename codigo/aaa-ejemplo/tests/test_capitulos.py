"""Cada solución de capítulo corre de punta a punta (con la salida capturada).

Escriben en salida/ dentro de una carpeta temporal, para no ensuciar el proyecto.
"""
from __future__ import annotations

import contextlib
import importlib
import io

import pytest

CAPITULOS = ["cap01", "cap02", "cap03", "cap04", "cap05", "cap06", "cap07", "cap08", "cap09", "cap10",
             "cap11", "cap12", "cap13", "cap14", "cap16"]
ESPERADO = {
    "cap02": "verano2026", "cap03": "pyrad también verifica la firma de la respuesta: True",
    "cap05": "lo rechaza", "cap06": "Session-Context-Not-Found", "cap07": "CON Status-Server",
    "cap09": "no se conecta", "cap10": "VLAN 999", "cap11": "Operator-Name «1fibraejemplo.example»",
    "cap12": "03:07:41", "cap13": "4012", "cap14": "VLAN en la sede 120", "cap16": "10:30",
}


@pytest.mark.parametrize("capitulo", CAPITULOS)
def test_solucion(capitulo, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    modulo = importlib.import_module(f"{capitulo}.solucion")
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida):
        if capitulo in ("cap14", "cap16"):
            modulo.main([])
        else:
            modulo.main()
    texto = salida.getvalue()
    assert "Traceback" not in texto
    if capitulo in ESPERADO:
        assert ESPERADO[capitulo] in texto
