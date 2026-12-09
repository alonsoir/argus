#!/usr/bin/env python3
# [CLANG-TIDY-D351] DEBT-AUDIT-CLANG-TIDY-001: quita el DeadStore que el analyzer de clang-tidy 14 marca en
# crypto-transport/tests/test_integration.cpp:201 (original_size, sin leer en test_conditional_compression).
# sha256 de partida comprobado, ancla exacta una vez, nada escrito si algo falla, conserva el modo, sha256 de llegada.
# Uso, desde la raíz del repo: python3 scripts/etcd_ha/d351_deadstore_integration.py
import hashlib, os, sys, tempfile

RUTA = "crypto-transport/tests/test_integration.cpp"
SHA_PARTIDA = "9cbdf4a826c9f890a17e2279f8e60aa5f9704698b3459af244f9389afc3913b4"
ANCLA = (
    '    std::vector<uint8_t> data(small_data.begin(), small_data.end());\n'
    '    size_t original_size = data.size();\n'
    '\n'
    '    auto key = generate_key();\n'
)
NUEVO = (
    '    std::vector<uint8_t> data(small_data.begin(), small_data.end());\n'
    '\n'
    '    auto key = generate_key();\n'
)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if not os.path.isfile(RUTA):
        sys.exit("ERROR: no existe %s (¿estás en la raíz del repo?)" % RUTA)
    with open(RUTA, "rb") as f:
        datos = f.read()
    s = sha(datos)
    if s != SHA_PARTIDA:
        sys.exit("ERROR: sha256 de partida %s, se esperaba %s; nada escrito" % (s, SHA_PARTIDA))
    texto = datos.decode("utf-8")
    n = texto.count(ANCLA)
    if n != 1:
        sys.exit("ERROR: el ancla aparece %d veces, se esperaba 1; nada escrito" % n)
    nuevo = texto.replace(ANCLA, NUEVO, 1).encode("utf-8")
    if nuevo.count(b"original_size = data.size();") != 2:
        sys.exit("ERROR: tras el cambio no quedan exactamente 2 'original_size = data.size();'; nada escrito")
    modo = os.stat(RUTA).st_mode & 0o7777
    d = os.path.dirname(RUTA)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".d351_")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(nuevo)
        os.chmod(tmp, modo)
        os.replace(tmp, RUTA)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    print("OK %s %s (modo %o)" % (RUTA, sha(nuevo), modo))


if __name__ == "__main__":
    main()
