#!/usr/bin/env python3
# scripts/etcd_ha/d350_assert_crypto.py — [ASSERT-CRYPTO-D350] regla DAY144 en crypto-transport: -UNDEBUG en la macro
# add_crypto_transport_test (crypto-transport/tests/CMakeLists.txt), un #ifdef NDEBUG/#error en test_crypto,
# test_compression y test_integration, y en test-libs (Makefile) $(MAKE) crypto-transport-test en vez de
# «ctest || echo». Se ejecuta desde la raíz del repo: sha256 de partida de cada fichero, cada ancla una vez, nada se
# escribe si algo falla, sha256 de llegada, conserva el modo.
import hashlib, os, sys
EDICIONES = [('crypto-transport/tests/test_crypto.cpp', '#include <cassert>\n', '// [ASSERT-CRYPTO-D350] regla DAY144: assert() vivo en todo test. El build de crypto-transport es Release\n// (-DNDEBUG); la macro add_crypto_transport_test pone -UNDEBUG. Sin él, este test no compila en vez de no probar nada.\n#ifdef NDEBUG\n#error "assert muerto: falta -UNDEBUG (regla DAY144)"\n#endif\n#include <cassert>\n'), ('crypto-transport/tests/test_compression.cpp', '#include <cassert>\n', '// [ASSERT-CRYPTO-D350] regla DAY144: assert() vivo en todo test. El build de crypto-transport es Release\n// (-DNDEBUG); la macro add_crypto_transport_test pone -UNDEBUG. Sin él, este test no compila en vez de no probar nada.\n#ifdef NDEBUG\n#error "assert muerto: falta -UNDEBUG (regla DAY144)"\n#endif\n#include <cassert>\n'), ('crypto-transport/tests/test_integration.cpp', '#include <cassert>\n', '// [ASSERT-CRYPTO-D350] regla DAY144: assert() vivo en todo test. El build de crypto-transport es Release\n// (-DNDEBUG); la macro add_crypto_transport_test pone -UNDEBUG. Sin él, este test no compila en vez de no probar nada.\n#ifdef NDEBUG\n#error "assert muerto: falta -UNDEBUG (regla DAY144)"\n#endif\n#include <cassert>\n'), ('crypto-transport/tests/CMakeLists.txt', '    if(GTest_FOUND)\n        target_link_libraries(${test_name} PRIVATE GTest::GTest GTest::Main)\n    endif()\n\n    add_test(NAME ${test_name} COMMAND ${test_name})\nendmacro()', '    if(GTest_FOUND)\n        target_link_libraries(${test_name} PRIVATE GTest::GTest GTest::Main)\n    endif()\n\n    # [ASSERT-CRYPTO-D350] -UNDEBUG: assert() vivo en production (regla DAY144). crypto-transport se configura en\n    # Release (-DNDEBUG): sin esto, los 48 assert de test_crypto, test_compression y test_integration no existían en\n    # el binario (medido DAY350: 0 textos de assert en los tres; con -UNDEBUG, los tres pasan). Cada test lleva un\n    # #ifdef NDEBUG / #error que rompe el compilado si esto falta.\n    target_compile_options(${test_name} PRIVATE -UNDEBUG)\n\n    add_test(NAME ${test_name} COMMAND ${test_name})\nendmacro()'), ('Makefile', '\t@vagrant ssh -c "cd /vagrant/crypto-transport/build && ctest" || echo "⚠️  crypto-transport has known LZ4 issues"\n', '\t@$(MAKE) crypto-transport-test  # [ASSERT-CRYPTO-D350] sin «|| echo»: tapaba cualquier fallo (los 5 pasan, DAY350)\n')]
PARTIDA = {'crypto-transport/tests/test_crypto.cpp': 'a046067c0f42668b78f3cf6399f1052e3d88ea093cae8fcc9e73f6d74ec23219', 'crypto-transport/tests/test_compression.cpp': '734c2652039dbcff544eb07961857ee3bfb6dc0807d32c7849d1ce6076e4e1c3', 'crypto-transport/tests/test_integration.cpp': '3014be10b05207dfbbbbaeff2680dc35a60f966f0f345c72a24e861c9a3f279f', 'crypto-transport/tests/CMakeLists.txt': '96716efb584631aab5b18f9a80a43ea3443d9d5757e30e1a8ec1b75fb8583cf2', 'Makefile': 'af1cc8c4b443fc404a097a887b5ee57367c6fd685a5a8d71ad710a9ccff133bb'}
LLEGADA = {'crypto-transport/tests/test_crypto.cpp': '152dad8e4a274617c7d6f5c71d46af9f6927182fddc3d21209a53a2710cb940b', 'crypto-transport/tests/test_compression.cpp': 'dd449fa119dce1bf360030bff0f6d868b54e6b914ccd2ed3f6eeab93cbdaa02c', 'crypto-transport/tests/test_integration.cpp': '9cbdf4a826c9f890a17e2279f8e60aa5f9704698b3459af244f9389afc3913b4', 'crypto-transport/tests/CMakeLists.txt': '04b8df33377ec409a2eef84b6454118199930fb3d74321d39a1cef416fa8069a', 'Makefile': '50a527b7470e4cd1af48c5cd81270d25e4fa44566748403f94e94d2a6d39b1df'}
h = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()
def fallo(m): print("FALLA: " + m); sys.exit(1)
if not os.path.isfile("Makefile") or not os.path.isdir("crypto-transport/tests"): fallo("ejecutar desde la raíz del repo")
salida = {}
for f, a, b in EDICIONES:
    s = open(f, encoding="utf-8").read()
    if h(s) != PARTIDA[f]: fallo(f + ": sha256 de partida " + h(s) + ", se espera " + PARTIDA[f])
    n = s.count(a)
    if n != 1: fallo(f + ": ancla " + repr(a[:50]) + " aparece " + str(n) + " veces")
    s = s.replace(a, b)
    if h(s) != LLEGADA[f]: fallo(f + ": sha256 de llegada " + h(s) + ", se espera " + LLEGADA[f])
    salida[f] = s
for f, s in salida.items():
    modo = os.stat(f).st_mode & 0o7777
    with open(f + ".d350tmp", "w", encoding="utf-8") as o: o.write(s)
    os.chmod(f + ".d350tmp", modo); os.replace(f + ".d350tmp", f)
for f in salida: print("OK " + f + " " + LLEGADA[f])
