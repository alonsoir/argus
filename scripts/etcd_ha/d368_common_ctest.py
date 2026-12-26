#!/usr/bin/env python3
"""d368_common_ctest.py — rama fix/d368-common-ctest [COMMON-CTEST-D368] (DEBT-COMMON-CTEST-SIN-LANZAR-001)

Uso (Mac, raíz del repo):  python3 scripts/etcd_ha/d368_common_ctest.py 1|2|3
  1  test_alert_client pasa al etcd-server, que es quien usa alert_client.hpp
  2  los tests de common/ entran en test-libs, con el de NTP, y ninguno puede quedar sin registrar
  3  las llamadas de dos tests salen del assert
Cada pieza es un commit y parte de la anterior. Si un sha256 o un ancla no cuadran, no escribe nada.
"""
import hashlib, os, stat, sys

MOVER = ('common/tests/test_alert_client.cpp', 'etcd-server/tests/test_alert_client.cpp', '1eae401bd3bb7e175f8c3b53c41853b52fc63f072931510eedd5d92135cb8287')
PIEZAS = {1: [('Makefile',
      '1cb4deed52a23f007c9c3c16db88a0d9526722a226d96f1bd377224ed0487db7',
      '1969f55e013af41324e7d51b1ee163110202ed372e00078ca9f11ef7171f3851',
      [(1,
        '\t@echo "Testing alert-client..."\n\t@vagrant ssh -c "cd /vagrant/common/build && ctest --output-on-failure"\n',
        '\t@echo "Testing alert-client..."  # [COMMON-CTEST-D368] va en el etcd-server; antes lanzaba el ctest de common, sin '
        'él\n'
        '\t@vagrant ssh -c "cd $(ETCD_SERVER_BUILD_DIR) && ctest --no-tests=error -R \'^test_alert_client$$\' '
        '--output-on-failure"\n')]),
     ('etcd-server/CMakeLists.txt',
      '3ff0888435b6b4cc4fb1194c695c97f3c52ab04bae74cecc9137a7a4acce2100',
      'cb759e329d5bfbc9619379dde5408cd9b932a3651b5683015f4d263b76aac6d4',
      [(1,
        '    add_test(NAME test_vigia_vault COMMAND test_vigia_vault)\n',
        '    add_test(NAME test_vigia_vault COMMAND test_vigia_vault)\n'
        '    # [COMMON-CTEST-D368] common/include/alert_client.hpp, el SOS a Discord y Telegram. Aquí porque el etcd-server es '
        'su único\n'
        '    # usuario; en common/tests no lo compilaba nadie desde 40f1b75f. No sale a la red (medido: ningún connect)\n'
        '    add_executable(test_alert_client tests/test_alert_client.cpp)\n'
        '    target_include_directories(test_alert_client PRIVATE /usr/local/include)\n'
        '    target_link_libraries(test_alert_client PRIVATE GTest::gtest_main Threads::Threads OpenSSL::SSL OpenSSL::Crypto)\n'
        '    add_test(NAME test_alert_client COMMAND test_alert_client)\n'
        '    set_tests_properties(test_alert_client PROPERTIES TIMEOUT 30)\n')])],
 2: [('Makefile',
      '1969f55e013af41324e7d51b1ee163110202ed372e00078ca9f11ef7171f3851',
      '184a2c7b40ed281ce06b95b4add7c2b80476c3455eca5586d1f34a9fdffc367b',
      [(1,
        '\t@echo "Testing plugin-loader..."\n\t@$(MAKE) plugin-loader-test\n\t@echo "Testing correlation-v1..."\n',
        '\t@echo "Testing common (vault-client, crypto_provider, autonomía, NTP)..."\n'
        '\t@$(MAKE) vault-client-test  # [COMMON-CTEST-D368] existían y el EMECAS no los lanzaba\n'
        '\t@echo "Testing plugin-loader..."\n'
        '\t@$(MAKE) plugin-loader-test\n'
        '\t@echo "Testing correlation-v1..."\n'),
       (1,
        "\t@vagrant ssh -c 'cd /vagrant/common/build && ctest --output-on-failure'\n",
        "\t@vagrant ssh -c 'cd /vagrant/common/build && ctest --no-tests=error --output-on-failure'\n"),
       (1,
        '\t@echo "── correlation-engine: test_ntp_gate ──"\n',
        '\t@echo "── correlation-engine: ctest (el de NTP, en vault-client-test) ──"\n')]),
     ('common/CMakeLists.txt',
      '3fcc73878320b0fc12ead839efccbd5c580a3f2123360989d580cc1c27ff8d97',
      'a57ebefad28d52d7844092c148f72af780416587fdb78b978a2999120a49d439',
      [(1,
        '    list(APPEND CRYPTO_PROVIDER_SOURCES vault_provider.cpp)\n'
        '\n'
        '    # NTP-1/2/3 — DEBT-ARGUSPP-NTP-001 (DAY 167)\n'
        '    add_executable(test_ntp_health_check\n'
        '            tests/test_ntp_health_check.cpp\n'
        '            ntp_health_check.cpp\n'
        '    )\n'
        '    target_include_directories(test_ntp_health_check PRIVATE\n'
        '            ${CMAKE_CURRENT_SOURCE_DIR}\n'
        '    )\n'
        '    target_link_libraries(test_ntp_health_check PRIVATE\n'
        '            ntp_utils\n'
        '    )\n'
        '    add_test(NAME test_ntp_health_check COMMAND test_ntp_health_check)\n'
        '    set_tests_properties(test_ntp_health_check PROPERTIES TIMEOUT 10)\n'
        'endif()\n',
        '    list(APPEND CRYPTO_PROVIDER_SOURCES vault_provider.cpp)\nendif()\n'),
       (1,
        '                COMMAND test_crypto_provider_enterprise)\n        # NTP-1/2/3 — DEBT-ARGUSPP-NTP-001 (DAY 167)\n',
        '                COMMAND test_crypto_provider_enterprise)\n'),
       (1,
        '    add_test(NAME test_e2e_rotation COMMAND test_e2e_rotation)\n'
        '\n'
        '    # NTP-1/2/3 — DEBT-ARGUSPP-NTP-001 (DAY 167)\n'
        'endif()\n',
        '    add_test(NAME test_e2e_rotation COMMAND test_e2e_rotation)\n'
        '\n'
        '    # NTP-1/2/3 — DEBT-ARGUSPP-NTP-001 (DAY 167). [COMMON-CTEST-D368] antes, solo con ARGUS_VAULT_ENABLED=ON: el '
        'pipeline no\n'
        '    # lo compilaba. Necesita chrony en marcha (lo hay en el defender; lo exige también el correlation-engine).\n'
        '    add_executable(test_ntp_health_check\n'
        '            tests/test_ntp_health_check.cpp\n'
        '    )\n'
        '    target_link_libraries(test_ntp_health_check PRIVATE\n'
        '            ntp_utils\n'
        '    )\n'
        '    add_test(NAME test_ntp_health_check COMMAND test_ntp_health_check)\n'
        '    set_tests_properties(test_ntp_health_check PROPERTIES TIMEOUT 10)\n'
        '\n'
        '    # [COMMON-CTEST-D368] todo tests/test_*.cpp tiene su add_test, o no se configura: test_alert_client.cpp estuvo '
        'desde el DAY 158\n'
        '    # sin compilarse y nadie lo vio. test_crypto_provider.cpp da test_crypto_provider_community (y _enterprise).\n'
        '    file(GLOB COMMON_TESTS_FUENTES CONFIGURE_DEPENDS ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_*.cpp)\n'
        '    foreach(fuente IN LISTS COMMON_TESTS_FUENTES)\n'
        '        get_filename_component(nombre ${fuente} NAME_WE)\n'
        '        if(NOT TEST ${nombre} AND NOT TEST ${nombre}_community)\n'
        '            message(FATAL_ERROR "[COMMON-CTEST] ${fuente} no tiene add_test: no lo ejecutaría nadie")\n'
        '        endif()\n'
        '    endforeach()\n'
        'endif()\n')]),
     ('common/tests/test_ntp_health_check.cpp',
      '7bc6a5e3b2856079eb900352c9715d94e4461b02d47f0a5f7aeebf097f479de2',
      '3e7c8a3f6be0ccec9038e9e5012c509859d7c335ce2a2ad98386c91a89c771bb',
      [(1,
        '// NTP-2: threshold=0.0 → siempre false (cualquier offset > 0 la falla)\n',
        '// NTP-2: threshold=-1.0 → siempre false (el offset es >= 0)\n'),
       (1,
        '    // ── NTP-2: threshold=0.0 → is_synchronized siempre false ─────────────\n'
        '    // No necesita mock: cualquier offset real > 0.0 falla el threshold.\n'
        '    // Cubre el caso de arranque abortado correctamente.\n',
        '    // ── NTP-2: threshold=-1.0 → is_synchronized siempre false ────────────\n'
        '    // No necesita mock: el offset es siempre >= 0. [COMMON-CTEST-D368] antes, 0.0, y fallaba con un offset de\n'
        '    // 0.000000000, que es lo que da chrony cuando tira de su reloj local (local stratum, como en el defender).\n'
        '    // Cubre el caso de arranque abortado correctamente.\n'),
       (1, 'is_synchronized(0.0);', 'is_synchronized(-1.0);'),
       (1,
        '"[NTP-2] PASS — threshold=0.0 correctamente rechazado\\n"',
        '"[NTP-2] PASS — threshold=-1.0 correctamente rechazado\\n"'),
       (1,
        '"[NTP-2] FAIL — offset exactamente 0.0 (imposible en práctica)\\n"',
        '"[NTP-2] FAIL — aceptado un offset por encima del umbral\\n"')])],
 3: [('common/tests/test_autonomy_publisher.cpp',
      '6cbcbd55748bbeaf9ad6d92aa34165eb6ba0e374e6bef322968b875c304d5653',
      '9abfa08df802b8a8f9a9cca364457021c92459a6b1c44b1bca76caa869919966',
      [(4,
        '        assert(recv_two(sub, topic, payload));\n',
        '        const bool recibido = recv_two(sub, topic, payload);  // [COMMON-CTEST-D368] fuera del assert\n'
        '        assert(recibido);\n')]),
     ('common/tests/test_etcd_registrar.cpp',
      'c2976bad35dfbed2bc6a708fb704c7c55c8efd076f229731989ecb88cc326be4',
      'e2318120939567999369e2879ca84c5190423d6451507073f016f4ef1ef36dcc',
      [(1,
        '        assert(reg.register_status(mat, "etcd-server", false) == true);\n',
        '        const bool registrado = reg.register_status(mat, "etcd-server", false);  // [COMMON-CTEST-D368] fuera del '
        'assert\n'
        '        assert(registrado);\n'),
       (1,
        '        assert(reg.register_status(mat, "sniffer", true) == true);\n',
        '        const bool registrado = reg.register_status(mat, "sniffer", true);  // [COMMON-CTEST-D368] fuera del assert\n'
        '        assert(registrado);\n')])]}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fin(msg):
    sys.exit("[D368] NO SE ESCRIBE NADA: " + msg)


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("1", "2", "3"):
        sys.exit(__doc__)
    n = int(sys.argv[1])
    if not (os.path.exists(".git") and os.path.isfile("Makefile")):
        fin("esto no es la raíz del repo")
    nuevos = []
    for ruta, partida, llegada, cambios in PIEZAS[n]:
        with open(ruta, "rb") as f:
            datos = f.read()
        if sha(datos) != partida:
            fin("%s: sha256 %s, esperaba %s%s" % (ruta, sha(datos), partida,
                " (ya está aplicado)" if sha(datos) == llegada else ""))
        texto = datos.decode("utf-8")
        for veces, viejo, nuevo in cambios:
            if texto.count(viejo) != veces:
                fin("%s: ancla %d veces, esperaba %d: %r" % (ruta, texto.count(viejo), veces, viejo[:70]))
            texto = texto.replace(viejo, nuevo)
        salida = texto.encode("utf-8")
        if sha(salida) != llegada:
            fin("%s: el resultado daría %s, esperaba %s" % (ruta, sha(salida), llegada))
        nuevos.append((ruta, salida, stat.S_IMODE(os.stat(ruta).st_mode), llegada))
    if n == 1:
        de, a, esperado = MOVER
        if os.path.exists(a):
            fin(a + " ya existe")
        with open(de, "rb") as f:
            if sha(f.read()) != esperado:
                fin(de + ": sha256 distinto del esperado")
    for ruta, salida, modo, _ in nuevos:
        tmp = ruta + ".d368tmp"
        with open(tmp, "wb") as f:
            f.write(salida)
        os.chmod(tmp, modo)
        os.replace(tmp, ruta)
    if n == 1:
        os.rename(MOVER[0], MOVER[1])
        print("movido %s -> %s" % MOVER[:2])
    for ruta, _, _, llegada in nuevos:
        with open(ruta, "rb") as f:
            print("%s  %s" % (sha(f.read()), ruta))
    print("[D368] pieza %d aplicada" % n)


main()
