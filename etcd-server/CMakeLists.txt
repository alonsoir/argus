cmake_minimum_required(VERSION 3.16)
# [CLANG-TIDY-D350] compile_commands.json en el directorio de build, para clang-tidy (DEBT-AUDIT-CLANG-TIDY-001);
# como ml-detector. Aquí y no en el Makefile: vale para cualquier forma de configurar el componente.
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
project(etcd-server VERSION 1.0.0)

# ============================================================================
# C++20 STANDARD
# ============================================================================
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# ============================================================================
# COMPILER FLAGS - CONTROLLED BY ROOT MAKEFILE
# ============================================================================
# ⚠️  NO HARDCODED FLAGS - All flags come from root Makefile via CMAKE_CXX_FLAGS
# ⚠️  DO NOT set -O, -g, -march, -fsanitize flags here
#
# The root Makefile controls all optimization and sanitizer flags via:
#   make PROFILE=production  → -O3 -march=native -DNDEBUG -flto
#   make PROFILE=debug       → -g -O0 -fno-omit-frame-pointer
#   make PROFILE=tsan        → -fsanitize=thread -g -O1
#   make PROFILE=asan        → -fsanitize=address -g -O1
# ============================================================================

message(STATUS "========================================")
message(STATUS "etcd-server Configuration")
message(STATUS "========================================")
message(STATUS "Build type: ${CMAKE_BUILD_TYPE}")
message(STATUS "C++ Standard: ${CMAKE_CXX_STANDARD}")
message(STATUS "CXX Flags (from Makefile): ${CMAKE_CXX_FLAGS}")

# ============================================================================
# DEPENDENCIES
# ============================================================================
find_package(PkgConfig REQUIRED)
find_package(Threads REQUIRED)

# ============================================================================
# OPENSSL (for HMAC-SHA256 in tests)
# ============================================================================
find_package(OpenSSL REQUIRED)
if(OPENSSL_FOUND)
    message(STATUS "✅ OpenSSL found - HMAC support enabled")
    message(STATUS "   Version: ${OPENSSL_VERSION}")
    message(STATUS "   Include: ${OPENSSL_INCLUDE_DIR}")
    message(STATUS "   Libraries: ${OPENSSL_LIBRARIES}")
else()
    message(FATAL_ERROR "OpenSSL not found - Install: sudo apt-get install libssl-dev")
endif()

# ============================================================================
# LIBSODIUM (for crypto_manager.cpp direct usage + random number generation)
# ============================================================================
pkg_check_modules(LIBSODIUM REQUIRED libsodium)
if(LIBSODIUM_FOUND)
    message(STATUS "✅ libsodium found - Using ChaCha20-Poly1305 + randombytes")
else()
    message(FATAL_ERROR "libsodium not found - Install: sudo apt-get install libsodium-dev")
endif()

# ============================================================================
# LZ4 (for compression_lz4.cpp)
# ============================================================================
pkg_check_modules(LZ4 REQUIRED liblz4)
if(NOT LZ4_FOUND)
    message(FATAL_ERROR "liblz4 not found. Install: sudo apt-get install liblz4-dev")
endif()
message(STATUS "✅ LZ4 found - Compression enabled")

# ============================================================================
# CRYPTO-TRANSPORT LIBRARY (Unified cryptography)
# ============================================================================
# crypto-transport provides: ChaCha20-Poly1305 + utilities
find_library(CRYPTO_TRANSPORT_LIB
        NAMES crypto_transport
        PATHS
        /usr/local/lib
        /vagrant/crypto-transport/build
        NO_DEFAULT_PATH
)

find_path(CRYPTO_TRANSPORT_INCLUDE_DIR
        NAMES crypto_transport/crypto_manager.hpp
        PATHS
        /usr/local/include
        /vagrant/crypto-transport/include
        NO_DEFAULT_PATH
)

if(CRYPTO_TRANSPORT_LIB AND CRYPTO_TRANSPORT_INCLUDE_DIR)
    message(STATUS "✅ Found crypto-transport library: ${CRYPTO_TRANSPORT_LIB}")
    message(STATUS "✅ Found crypto-transport headers: ${CRYPTO_TRANSPORT_INCLUDE_DIR}")
else()
    message(FATAL_ERROR "❌ crypto-transport not found
    Library: ${CRYPTO_TRANSPORT_LIB}
    Headers: ${CRYPTO_TRANSPORT_INCLUDE_DIR}

    Fix: Run 'make crypto-transport-build' from project root")
endif()

# ============================================================================
# SEED-CLIENT LIBRARY (ADR-013 PHASE 2 — DAY 98)
# ============================================================================
find_library(SEED_CLIENT_LIB
        NAMES seed_client
        PATHS /usr/local/lib
        NO_DEFAULT_PATH
)

find_path(SEED_CLIENT_INCLUDE_DIR
        NAMES seed_client/seed_client.hpp
        PATHS /usr/local/include
        NO_DEFAULT_PATH
)
find_library(CRYPTO_PROVIDER_LIB
        NAMES crypto_provider
        PATHS /usr/local/lib
        NO_DEFAULT_PATH
)
find_path(CRYPTO_PROVIDER_INCLUDE_DIR
        NAMES vault_client/crypto_provider.h
        PATHS /usr/local/include
        NO_DEFAULT_PATH
)

if(SEED_CLIENT_LIB AND SEED_CLIENT_INCLUDE_DIR)
    message(STATUS "✅ Found seed-client library: ${SEED_CLIENT_LIB}")
    message(STATUS "✅ Found seed-client headers: ${SEED_CLIENT_INCLUDE_DIR}")
else()
    message(FATAL_ERROR "❌ seed-client not found
    Library: ${SEED_CLIENT_LIB}
    Headers: ${SEED_CLIENT_INCLUDE_DIR}

    Fix: Run 'make seed-client-build' from project root")
endif()


# ============================================================================
# INCLUDE DIRECTORIES
# ============================================================================
include_directories(
        ${CMAKE_CURRENT_SOURCE_DIR}/include
        ${CRYPTO_TRANSPORT_INCLUDE_DIR}
        ${LIBSODIUM_INCLUDE_DIRS}
        ${LZ4_INCLUDE_DIRS}
        ${OPENSSL_INCLUDE_DIR}
        /usr/local/include
)

# ============================================================================
# SOURCES (Day 53: Added secrets_manager.cpp)
# ============================================================================
set(SOURCES
        src/main.cpp
        src/etcd_server.cpp
        src/component_registry.cpp
        src/crypto_manager.cpp
        src/compression_lz4.cpp
        src/secrets_manager.cpp
        src/etcd_registry_store.cpp
        src/vault_secret_store.cpp
        src/protegidos_servidor.cpp   # [PROTEGIDOS-MANIFIESTO-D318] GET/PUT /v1/protegidos (ADR-060 8e.3b)
)

# ============================================================================
# [PROTEGIDOS-MANIFIESTO-D318] ADR-060 F-A/F-B: el verificador del manifiesto de protegidos (libs/protegidos, estática,
# compilada con las opciones de este binario) y la clave pública compilada, la misma que el firewall-acl-agent: -D o el
# fichero que deja el bootstrap en el defender, donde se compilan los dos. Sin la clave actual no compila.
# ============================================================================
set(ARGUS_PROTEGIDOS_TESTS OFF CACHE BOOL "Tests de libs/protegidos (los corre el firewall-acl-agent)" FORCE)
add_subdirectory(${CMAKE_CURRENT_SOURCE_DIR}/../libs/protegidos ${CMAKE_CURRENT_BINARY_DIR}/libs-protegidos)

# ============================================================================
# ETCD-CPP-APIV3 v0.15.3 (gRPC + TLS hacia el etcd real) [ETCD-REGISTRO-D313]
# Instalada por el Vagrantfile en /usr/local (sus dependencias: grpc++ y protobuf de Debian)
# ============================================================================
find_library(ETCD_CPP_API_LIB NAMES etcd-cpp-api PATHS /usr/local/lib NO_DEFAULT_PATH)
find_path(ETCD_CPP_API_INCLUDE_DIR NAMES etcd/SyncClient.hpp PATHS /usr/local/include NO_DEFAULT_PATH)
find_library(GRPCPP_LIB NAMES grpc++)
find_library(PROTOBUF_LIB NAMES protobuf)
if(ETCD_CPP_API_LIB AND ETCD_CPP_API_INCLUDE_DIR AND GRPCPP_LIB AND PROTOBUF_LIB)
    message(STATUS "✅ Found etcd-cpp-apiv3: ${ETCD_CPP_API_LIB} (grpc++: ${GRPCPP_LIB})")
else()
    message(FATAL_ERROR "❌ etcd-cpp-apiv3 (v0.15.3), grpc++ o protobuf no encontrados
    etcd-cpp-api: ${ETCD_CPP_API_LIB} / ${ETCD_CPP_API_INCLUDE_DIR}
    grpc++: ${GRPCPP_LIB}  protobuf: ${PROTOBUF_LIB}
    Fix: aprovisionamiento del Vagrantfile (etcd-cpp-apiv3 v0.15.3 en /usr/local)")
endif()

# ============================================================================
# EXECUTABLE
# ============================================================================
add_executable(etcd-server ${SOURCES})

# ============================================================================
# COMPILER OPTIONS - Warnings Only
# ============================================================================
# ⚠️  Optimization flags (-O2, -O3, -g, -march, -fsanitize)
# ⚠️  are controlled by root Makefile
# ⚠️  Only warnings are set here

target_compile_options(etcd-server
        PRIVATE
        -Wall
        -Wextra
        -Wpedantic
)
target_compile_definitions(etcd-server PRIVATE CPPHTTPLIB_OPENSSL_SUPPORT)
# [ETCD-REGISTRO-D313] etcd-cpp-apiv3 se compiló con gRPC 1.51 (> 1.31) y por tanto con WITH_GRPC_CHANNEL_CLASS: quien
# incluye sus cabeceras debe definirla igual (si no, SyncClient declara grpc_impl::ChannelArguments)
target_compile_definitions(etcd-server PRIVATE WITH_GRPC_CHANNEL_CLASS)

# ============================================================================
# LINK LIBRARIES
# ============================================================================
target_link_libraries(etcd-server
        PRIVATE
        crypto_transport
        seed_client
        ${CRYPTO_PROVIDER_LIB}
        argus_protegidos_clave   # [PROTEGIDOS-MANIFIESTO-D318] (arrastra argus_protegidos)
        sodium
        lz4
        ${OPENSSL_LIBRARIES}
        fmt
        curl
        ${ETCD_CPP_API_LIB}
        ${GRPCPP_LIB}
        ${PROTOBUF_LIB}
)

# ============================================================================
# INCLUDE DIRECTORIES (target-specific)
# ============================================================================
target_include_directories(etcd-server
        PRIVATE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
        ${CMAKE_CURRENT_SOURCE_DIR}/../common/include
        ${CMAKE_CURRENT_SOURCE_DIR}/../libs/latido/include   # [LATIDO-DATOS-D321] regla única de los datos del latido
        ${CRYPTO_TRANSPORT_INCLUDE_DIR}
        ${SEED_CLIENT_INCLUDE_DIR}
        ${CRYPTO_PROVIDER_INCLUDE_DIR}
        ${LIBSODIUM_INCLUDE_DIRS}
        ${LZ4_INCLUDE_DIRS}
        ${OPENSSL_INCLUDE_DIR}
        /usr/local/include
)

# ============================================================================
# TESTS (Day 53: Added SecretsManager tests)
# ============================================================================
option(BUILD_TESTS "Build test executables" ON)

# ── GTest (igual que firewall-acl-agent) ─────────────────────────────────────
find_package(GTest)
if(NOT GTest_FOUND)
    message(STATUS "GTest not found, fetching from GitHub...")
    include(FetchContent)
    FetchContent_Declare(
        googletest
        GIT_REPOSITORY https://github.com/google/googletest.git
        GIT_TAG        v1.14.0
    )
    set(gtest_force_shared_crt ON CACHE BOOL "" FORCE)
    FetchContent_MakeAvailable(googletest)
endif()

if(BUILD_TESTS)
# ── Test B: Autonomy Integration DAY 156 ─────────────────────────────────────
add_executable(test_autonomy_integration
    tests/test_autonomy_integration.cpp
)
target_include_directories(test_autonomy_integration PRIVATE
    ${CMAKE_SOURCE_DIR}/src
    /usr/local/include
    /usr/local/include/vault_client
)
target_link_libraries(test_autonomy_integration PRIVATE
    GTest::gtest_main
    ${CRYPTO_PROVIDER_LIB}
    zmq
)
target_include_directories(test_autonomy_integration PRIVATE
    /usr/include/nlohmann
    /usr/include
)
add_test(NAME test_autonomy_integration COMMAND test_autonomy_integration)


    message(STATUS "========================================")
    message(STATUS "Building Tests")
    message(STATUS "========================================")

    # Test 1: SecretsManager Unit Tests
    # add_executable(test_secrets_manager
    #         tests/test_secrets_manager.cpp
    #         src/secrets_manager.cpp
    # )

    # target_include_directories(test_secrets_manager
    #         PRIVATE
    #         ${CMAKE_CURRENT_SOURCE_DIR}/include
    #         ${LIBSODIUM_INCLUDE_DIRS}
    #         ${OPENSSL_INCLUDE_DIR}
    # )

    # target_link_libraries(test_secrets_manager
    #         PRIVATE
    #         Threads::Threads
    #         ${LIBSODIUM_LIBRARIES}
    #         OpenSSL::SSL
    #         OpenSSL::Crypto
    # )

    # Test 2: HMAC Integration Tests
    add_executable(test_hmac_integration
            tests/test_hmac_integration.cpp
            src/secrets_manager.cpp
    )
    target_include_directories(test_hmac_integration
            PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/include
            ${LIBSODIUM_INCLUDE_DIRS}
            ${OPENSSL_INCLUDE_DIR}
    )
    target_link_libraries(test_hmac_integration
            PRIVATE
            Threads::Threads
            ${LIBSODIUM_LIBRARIES}
            OpenSSL::SSL
            OpenSSL::Crypto
            fmt
    )
    add_test(NAME test_hmac_integration COMMAND test_hmac_integration)

    # Grace period
    # add_executable(test_secrets_manager_grace_period
    #         tests/test_secrets_manager_grace_period.cpp
    #         src/secrets_manager.cpp
    # )

    # target_include_directories(test_secrets_manager_grace_period
    #         PRIVATE
    #         ${CMAKE_SOURCE_DIR}/include
    # )

    # target_link_libraries(test_secrets_manager_grace_period
    #         PRIVATE
    #         GTest::gtest
    #         GTest::gtest_main
    #         spdlog::spdlog
    #         OpenSSL::SSL
    #         OpenSSL::Crypto
    # )

    # Test: SecretsManager Basic (Day 55)
    enable_testing()
    add_executable(test_secrets_manager_simple
            tests/test_secrets_manager_simple.cpp
            src/secrets_manager.cpp
    )

    target_include_directories(test_secrets_manager_simple
            PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/include
            ${OPENSSL_INCLUDE_DIR}
    )

    # DEBT-COMPILER-WARNINGS-CLEANUP-001: assert() activo en tests independientemente del PROFILE
    target_compile_options(test_secrets_manager_simple PRIVATE -UNDEBUG)
    add_test(NAME test_secrets_manager_simple COMMAND test_secrets_manager_simple)
    target_link_libraries(test_secrets_manager_simple
            PRIVATE
            Threads::Threads
            OpenSSL::SSL
            OpenSSL::Crypto
            fmt
    )

    # [CONFIG-REGISTRO-D359] las cabeceras de configuración usan argus/config_registro.hpp: para todos los targets
    include_directories(${CMAKE_CURRENT_SOURCE_DIR}/../common/include)

    # [ETCD-CONFIG-D312] lector de etcd-server.json (server/secrets/heartbeat): defectos, tipos, rangos, reglas, obsoletos
    add_executable(test_etcd_server_config tests/test_etcd_server_config.cpp)
    target_include_directories(test_etcd_server_config PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/include)
    target_compile_definitions(test_etcd_server_config PRIVATE
            ETCD_SERVER_CONFIG_DIR="${CMAKE_CURRENT_SOURCE_DIR}/config")
    target_link_libraries(test_etcd_server_config PRIVATE GTest::gtest_main)
    add_test(NAME test_etcd_server_config COMMAND test_etcd_server_config)
    # [VAULT-VIGIA-D358] qué hace el etcd-server al volver a preguntar a Vault: entrar, salir, degradar, repetir el aviso
    add_executable(test_vigia_vault tests/test_vigia_vault.cpp)
    target_include_directories(test_vigia_vault PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/include /usr/local/include)
    target_link_libraries(test_vigia_vault PRIVATE GTest::gtest_main)
    add_test(NAME test_vigia_vault COMMAND test_vigia_vault)
    # [COMMON-CTEST-D368] common/include/alert_client.hpp, el SOS a Discord y Telegram. Aquí porque el etcd-server es su único
    # usuario; en common/tests no lo compilaba nadie desde 40f1b75f. No sale a la red (medido: ningún connect)
    add_executable(test_alert_client tests/test_alert_client.cpp)
    target_include_directories(test_alert_client PRIVATE /usr/local/include)
    target_link_libraries(test_alert_client PRIVATE GTest::gtest_main Threads::Threads OpenSSL::SSL OpenSSL::Crypto)
    add_test(NAME test_alert_client COMMAND test_alert_client)
    set_tests_properties(test_alert_client PROPERTIES TIMEOUT 30)
    # [RUTA-CONFIG-D357] el binario de verdad con -c bueno, vacío, fuera del prefijo y con --check-config. No llega a
    # escuchar en ningún puerto ni escribe fuera de su temporal
    add_test(NAME test_etcd_server_ruta
            COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_etcd_server_ruta.sh $<TARGET_FILE:etcd-server>
                    ${CMAKE_CURRENT_SOURCE_DIR}/config/etcd-server.json)
    set_tests_properties(test_etcd_server_ruta PROPERTIES TIMEOUT 60)

    # [ETCD-AUTHZ-D313] tls y authz de etcd-server.json: tabla, plantillas, CN/OU de certificados creados en el test,
    # casos ambiguos, y que los defectos del código sean los que traen los JSON del repo
    add_executable(test_etcd_server_authz tests/test_etcd_server_authz.cpp)
    target_include_directories(test_etcd_server_authz PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/include)
    target_compile_definitions(test_etcd_server_authz PRIVATE
            ETCD_SERVER_CONFIG_DIR="${CMAKE_CURRENT_SOURCE_DIR}/config")
    target_link_libraries(test_etcd_server_authz PRIVATE GTest::gtest_main OpenSSL::SSL OpenSSL::Crypto)
    add_test(NAME test_etcd_server_authz COMMAND test_etcd_server_authz)

    # [ETCD-REGISTRO-D313] registro sobre el almacén: muerto/revivido, etcd no disponible (lectura de copia, escritura
    # 503), recarga, época, nombres; con MemoriaRegistryStore y reloj inyectado (sin red)
    add_executable(test_registro_componentes tests/test_registro_componentes.cpp)
    target_include_directories(test_registro_componentes PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/include)
    target_compile_definitions(test_registro_componentes PRIVATE
            ETCD_SERVER_CONFIG_DIR="${CMAKE_CURRENT_SOURCE_DIR}/config")
    target_link_libraries(test_registro_componentes PRIVATE GTest::gtest_main OpenSSL::SSL OpenSSL::Crypto)
    add_test(NAME test_registro_componentes COMMAND test_registro_componentes)

    # [LATIDO-DATOS-D321] ADR-060 8e.4c (H-H): la regla única de los datos del latido (libs/latido) y lo que hace el
    # registro con ellos (guardar, conservar al marcar muerto, rechazo sin perder el latido)
    add_executable(test_latido_datos tests/test_latido_datos.cpp)
    target_include_directories(test_latido_datos PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/include
            ${CMAKE_CURRENT_SOURCE_DIR}/../libs/latido/include)
    target_link_libraries(test_latido_datos PRIVATE GTest::gtest_main OpenSSL::SSL OpenSSL::Crypto)
    add_test(NAME test_latido_datos COMMAND test_latido_datos)
    # [ETCD-CLAVES-D314] almacen_claves de etcd-server.json (fatales en modo vault, rangos, JSON del repo) y ventana de
    # dos del SecretsManager sobre MemoriaSecretStore con reloj inyectado (sin red): reinicio, rotación, caducidad,
    # enfriamiento, almacén caído, CAS entre dos instancias, huella repetida, log sin claves
    add_executable(test_almacen_claves tests/test_almacen_claves.cpp src/secrets_manager.cpp)
    target_include_directories(test_almacen_claves PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/include)
    target_compile_definitions(test_almacen_claves PRIVATE
            ETCD_SERVER_CONFIG_DIR="${CMAKE_CURRENT_SOURCE_DIR}/config")
    target_link_libraries(test_almacen_claves PRIVATE GTest::gtest_main Threads::Threads OpenSSL::SSL OpenSSL::Crypto)
    add_test(NAME test_almacen_claves COMMAND test_almacen_claves)
    # [PROTEGIDOS-MANIFIESTO-D318] GET/PUT del manifiesto de protegidos sobre MemoriaRegistryStore (sin red): publicar,
    # versión no mayor, ya existe, firma, hospital, planta con duplicado, almacén caído, vigente que ya no verifica,
    # sin configurar; histórico por versión (D319, 8e.3d-0); clave desechable generada en el test (ayudantes de
    # libs/protegidos/tests)
    add_executable(test_protegidos_servidor tests/test_protegidos_servidor.cpp src/protegidos_servidor.cpp)
    target_include_directories(test_protegidos_servidor PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/include
            ${CMAKE_CURRENT_SOURCE_DIR}/../libs/protegidos/tests ${LIBSODIUM_INCLUDE_DIRS})
    target_compile_definitions(test_protegidos_servidor PRIVATE
            ETCD_SERVER_CONFIG_DIR="${CMAKE_CURRENT_SOURCE_DIR}/config")
    target_link_libraries(test_protegidos_servidor PRIVATE GTest::gtest_main argus_protegidos sodium)
    add_test(NAME test_protegidos_servidor COMMAND test_protegidos_servidor)
    # target_include_directories(test_hmac_integration
    #         PRIVATE
    #         ${CMAKE_CURRENT_SOURCE_DIR}/include
    #         ${LIBSODIUM_INCLUDE_DIRS}
    #         ${OPENSSL_INCLUDE_DIR}
    # )

    # target_link_libraries(test_hmac_integration
    #         PRIVATE
    #         Threads::Threads
    #         ${LIBSODIUM_LIBRARIES}
    #         OpenSSL::SSL
    #         OpenSSL::Crypto
    # )
    # Add to test suite
    # add_test(NAME SecretsManagerGracePeriod COMMAND test_secrets_manager_grace_period)

    # ============================================================================
    # Notes:
    # ============================================================================
    #
    # This adds a new test executable for the grace period functionality.
    #
    # Dependencies:
    # - GTest (already in your project)
    # - spdlog (already in your project)
    # - OpenSSL (for RAND_bytes in key generation)
    # - nlohmann_json (header-only, already in your project)
    #
    # Make sure OpenSSL is found earlier in your CMakeLists.txt with:
    # find_package(OpenSSL REQUIRED)
    #
    # If you get linker errors about OpenSSL, add:
    # target_link_libraries(your_main_target PRIVATE OpenSSL::SSL OpenSSL::Crypto)
    message(STATUS "✅ Test executables configured:")
    message(STATUS "   - test_secrets_manager")
    message(STATUS "   - test_hmac_integration")
    message(STATUS "========================================")
endif()

# ============================================================================
# SUMMARY
# ============================================================================
message(STATUS "========================================")
message(STATUS "Build Configuration:")
message(STATUS "  C++ Standard: ${CMAKE_CXX_STANDARD}")
message(STATUS "  Build Type: ${CMAKE_BUILD_TYPE}")
message(STATUS "  CXX Flags: ${CMAKE_CXX_FLAGS}")
message(STATUS "========================================")
message(STATUS "Dependencies:")
message(STATUS "  crypto-transport: ${CRYPTO_TRANSPORT_LIB}")
message(STATUS "  libsodium: ${LIBSODIUM_LIBRARIES}")
message(STATUS "  LZ4: ${LZ4_LIBRARIES}")
message(STATUS "  OpenSSL: ${OPENSSL_LIBRARIES}")
message(STATUS "========================================")
message(STATUS "Sources:")
foreach(src ${SOURCES})
    message(STATUS "  - ${src}")
endforeach()
message(STATUS "========================================")
message(STATUS "🎯 Single Source of Truth:")
message(STATUS "  Compiler Flags: Controlled by root Makefile via PROFILE")
message(STATUS "========================================")

# [DAY182] -UNDEBUG: assert() vivo en production (regla DAY 144)
# Reactiva assert() bajo -DNDEBUG en estos test standalone.
# if(TARGET) protege ante targets en bloques condicionales desactivados.
if(TARGET test_secrets_manager)
    target_compile_options(test_secrets_manager PRIVATE -UNDEBUG)
endif()
if(TARGET test_hmac_integration)
    target_compile_options(test_hmac_integration PRIVATE -UNDEBUG)
endif()

