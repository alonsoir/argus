#===----------------------------------------------------------------------===//
# ML Defender - Firewall ACL Agent
# CMakeLists.txt - Build Configuration (Day 50 - Observability Enhanced)
#===----------------------------------------------------------------------===//

cmake_minimum_required(VERSION 3.20)
# [CLANG-TIDY-D350] compile_commands.json en el directorio de build, para clang-tidy (DEBT-AUDIT-CLANG-TIDY-001);
# como ml-detector. Aquí y no en el Makefile: vale para cualquier forma de configurar el componente.
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

project(firewall-acl-agent
        VERSION 1.0.0
        DESCRIPTION "ML Defender - High-Performance Firewall ACL Agent (Day 50)"
        LANGUAGES CXX
)

#===----------------------------------------------------------------------===//
# C++ Standard
#===----------------------------------------------------------------------===//

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

# ============================================================================
# COMPILER FLAGS - CONTROLLED BY ROOT MAKEFILE
# ============================================================================
# ⚠️  NO HARDCODED FLAGS - All flags come from root Makefile via CMAKE_CXX_FLAGS
# ⚠️  DO NOT set CMAKE_CXX_FLAGS_RELEASE, CMAKE_CXX_FLAGS_DEBUG here
# ⚠️  DO NOT set -O, -g, -march, -flto, -fsanitize flags here
#
# The root Makefile controls all optimization and sanitizer flags via:
#   make PROFILE=production  → -O3 -march=native -DNDEBUG -flto
#   make PROFILE=debug       → -g -O0 -fno-omit-frame-pointer
#   make PROFILE=tsan        → -fsanitize=thread -g -O1
#   make PROFILE=asan        → -fsanitize=address -g -O1
# ============================================================================

message(STATUS "Build type: ${CMAKE_BUILD_TYPE}")
message(STATUS "C++ Standard: ${CMAKE_CXX_STANDARD}")
message(STATUS "CXX Flags (from Makefile): ${CMAKE_CXX_FLAGS}")

#===----------------------------------------------------------------------===//
# COMPILER OPTIONS - Warnings Only
#===----------------------------------------------------------------------===//
# ⚠️  Optimization flags are controlled by root Makefile
# ⚠️  Only warnings are set here

add_compile_options(
        -Wall
        -Wextra
        -Wpedantic
        -Werror
        -Wno-unused-parameter
)

#===----------------------------------------------------------------------===//
# Find Required Dependencies
#===----------------------------------------------------------------------===//

find_package(PkgConfig REQUIRED)

pkg_check_modules(ZMQ REQUIRED libzmq)
if(NOT ZMQ_FOUND)
    message(FATAL_ERROR "ZeroMQ not found. Install: sudo apt-get install libzmq3-dev")
endif()

find_package(Protobuf REQUIRED)
if(NOT Protobuf_FOUND)
    message(FATAL_ERROR "Protobuf not found. Install: sudo apt-get install libprotobuf-dev protobuf-compiler")
endif()

find_package(Boost 1.71 REQUIRED COMPONENTS
        system
        thread
        filesystem
)
if(NOT Boost_FOUND)
    message(FATAL_ERROR "Boost not found. Install: sudo apt-get install libboost-all-dev")
endif()

pkg_check_modules(JSONCPP REQUIRED jsoncpp)
if(NOT JSONCPP_FOUND)
    message(FATAL_ERROR "jsoncpp not found. Install: sudo apt-get install libjsoncpp-dev")
endif()

find_package(Threads REQUIRED)

find_package(OpenSSL REQUIRED)

# ============================================================================
# Day 50: Backtrace Support for Crash Diagnostics
# ============================================================================
find_library(BACKTRACE_LIB backtrace)
if(BACKTRACE_LIB)
    message(STATUS "✅ Found backtrace library: ${BACKTRACE_LIB}")
    set(HAVE_BACKTRACE TRUE)
else()
    message(STATUS "⚠️  backtrace library not found - using execinfo.h fallback")
    set(HAVE_BACKTRACE FALSE)
endif()

# ============================================================================
# crypto-transport Library
# ============================================================================
find_library(CRYPTO_TRANSPORT_LIB crypto_transport PATHS /usr/local/lib REQUIRED)
if(CRYPTO_TRANSPORT_LIB)
    message(STATUS "✅ Found crypto-transport: ${CRYPTO_TRANSPORT_LIB}")
    include_directories(/usr/local/include)
else()
    message(FATAL_ERROR "❌ crypto-transport not found. Install: cd /vagrant/crypto-transport/build && sudo make install")
endif()

# ADR-013 PHASE 2 — DAY 98: seed-client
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
if(SEED_CLIENT_LIB AND SEED_CLIENT_INCLUDE_DIR)
    message(STATUS "✅ Found seed-client: ${SEED_CLIENT_LIB}")
    include_directories(${SEED_CLIENT_INCLUDE_DIR})
else()
    message(FATAL_ERROR "❌ seed-client not found. Run make seed-client-build from project root")
endif()

# LZ4 (descompresión directa — DAY 98)
find_package(PkgConfig REQUIRED)
pkg_check_modules(LZ4 REQUIRED liblz4)
message(STATUS "✅ LZ4 found: ${LZ4_VERSION}")
include_directories(${LZ4_INCLUDE_DIRS})

# ============================================================================
# [PROTEGIDOS-MANIFIESTO-D318] ADR-060 F-B: verificador del manifiesto de protegidos y rangos en libs/protegidos,
# compartido con el etcd-server. Estática y compilada aquí con las opciones de este binario (ver su CMakeLists.txt).
# ============================================================================
option(BUILD_TESTS "Build unit tests" ON)
set(ARGUS_PROTEGIDOS_TESTS ${BUILD_TESTS} CACHE BOOL "Tests de libs/protegidos" FORCE)
add_subdirectory(${CMAKE_CURRENT_SOURCE_DIR}/../libs/protegidos ${CMAKE_CURRENT_BINARY_DIR}/libs-protegidos)
include_directories(${CMAKE_CURRENT_SOURCE_DIR}/../libs/protegidos/include)


# ============================================================================
# etcd-client Library (Custom)
# ============================================================================
set(ETCD_CLIENT_LIB /vagrant/etcd-client/build/libetcd_client.so)
set(ETCD_CLIENT_INCLUDE_DIR /vagrant/etcd-client/include)

if(EXISTS ${ETCD_CLIENT_LIB})
    message(STATUS "✅ Found etcd-client library: ${ETCD_CLIENT_LIB}")
    include_directories(${ETCD_CLIENT_INCLUDE_DIR})
    set(HAVE_ETCD_CLIENT TRUE)
else()
    message(STATUS "⚠️  etcd-client library not found - will build without etcd integration")
    set(HAVE_ETCD_CLIENT FALSE)
endif()

#===----------------------------------------------------------------------===//
# Protobuf Unificado
#===----------------------------------------------------------------------===//

if(NOT EXISTS "${CMAKE_BINARY_DIR}/proto/network_security.pb.cc")
    message(FATAL_ERROR "❌ Protobuf unificado no encontrado. Ejecuta: cd /vagrant/protobuf && ./generate.sh")
else()
    message(STATUS "✅ Protobuf unificado encontrado: ${CMAKE_BINARY_DIR}/proto/network_security.pb.cc")
endif()

set(PROTO_SOURCES ${CMAKE_BINARY_DIR}/proto/network_security.pb.cc)
set(PROTO_HEADERS ${CMAKE_BINARY_DIR}/proto/network_security.pb.h)

#===----------------------------------------------------------------------===//
# Include Directories (Day 50: Enhanced)
#===----------------------------------------------------------------------===//

include_directories(
        ${CMAKE_CURRENT_SOURCE_DIR}/include
        ${CMAKE_BINARY_DIR}/proto

        ${ZMQ_INCLUDE_DIRS}
        ${Protobuf_INCLUDE_DIRS}
        ${Boost_INCLUDE_DIRS}
        ${JSONCPP_INCLUDE_DIRS}
)

#===----------------------------------------------------------------------===//
# Source Files
#===----------------------------------------------------------------------===//

set(FIREWALL_CORE_SOURCES
        src/core/ipset_wrapper.cpp
        src/core/iptables_wrapper.cpp
        src/core/batch_processor.cpp
        src/core/config_loader.cpp
        src/core/comprobar_config.cpp    # [CONFIG-CHECK-D364] --check-config
        src/core/etcd_client.cpp
        src/core/autonomy_reactor.cpp
        src/core/autonomy_subscriber.cpp
        src/core/clave_csv.cpp           # [FW-CSV-CLAVE-B2-D316] clave HMAC del CSV pedida cada intervalo
        # src/core/acl_intelligence.cpp     # TODO: Phase 2+
)

set(FIREWALL_API_SOURCES
        src/api/zmq_subscriber.cpp
)

set(FIREWALL_UTIL_SOURCES
        src/core/logger.cpp              # Logger asíncrono + payload storage
        # src/utils/metrics.cpp           # TODO: Phase 2 (unified metrics)
)

set(FIREWALL_MAIN_SOURCE
        src/main.cpp
)

#===----------------------------------------------------------------------===//
# Core Library (Day 50: Enhanced)
#===----------------------------------------------------------------------===//

add_library(firewall_core STATIC
        ${FIREWALL_CORE_SOURCES}
        ${FIREWALL_API_SOURCES}
        ${FIREWALL_UTIL_SOURCES}
        ${PROTO_SOURCES}
)

target_link_libraries(firewall_core
        PUBLIC
        ${Protobuf_LIBRARIES}
        ${ZMQ_LIBRARIES}
        ${Boost_LIBRARIES}
        ${JSONCPP_LIBRARIES}
        Threads::Threads
        ${CRYPTO_TRANSPORT_LIB}
        ${SEED_CLIENT_LIB}
        ${LZ4_LIBRARIES}
        OpenSSL::Crypto
)

# Day 50: Add backtrace library if available
if(HAVE_BACKTRACE)
    target_link_libraries(firewall_core PUBLIC ${BACKTRACE_LIB})
    message(STATUS "✅ Linking backtrace library to firewall_core")
endif()

# etcd-client (custom library)
if(HAVE_ETCD_CLIENT)
    target_link_libraries(firewall_core PUBLIC ${ETCD_CLIENT_LIB})
    message(STATUS "✅ Linking etcd-client library to firewall_core")
endif()

target_include_directories(firewall_core
        PUBLIC
        ${CMAKE_CURRENT_SOURCE_DIR}/include
        ${CMAKE_BINARY_DIR}/proto
        ${ZMQ_INCLUDE_DIRS}
        ${JSONCPP_INCLUDE_DIRS}
        ${SEED_CLIENT_INCLUDE_DIR}
        ${LZ4_INCLUDE_DIRS}
        ${CMAKE_CURRENT_SOURCE_DIR}/../contrib/safe-path/include
        ${CMAKE_CURRENT_SOURCE_DIR}/../common/include
        /usr/local/include
)

# [PROTEGIDOS-MANIFIESTO-D318] verificador del manifiesto y clave pública compilada (libs/protegidos, ADR-060)
target_link_libraries(firewall_core PUBLIC argus_protegidos argus_protegidos_clave)

#===----------------------------------------------------------------------===//
# Main Executable (Day 50: Enhanced)
#===----------------------------------------------------------------------===//

add_executable(firewall-acl-agent
        ${FIREWALL_MAIN_SOURCE}
)

target_link_libraries(firewall-acl-agent
        PRIVATE
        firewall_core
        OpenSSL::Crypto
        OpenSSL::SSL
)
#===----------------------------------------------------------------------===//
# ADR-012 PHASE 1b — Plugin Loader (DAY 102)
#===----------------------------------------------------------------------===//
find_library(PLUGIN_LOADER_LIB
    NAMES plugin_loader
    PATHS /usr/local/lib
    NO_DEFAULT_PATH
)
find_path(PLUGIN_LOADER_INCLUDE_DIR
    NAMES plugin_loader/plugin_loader.hpp
    PATHS /usr/local/include
    NO_DEFAULT_PATH
)
if(PLUGIN_LOADER_LIB AND PLUGIN_LOADER_INCLUDE_DIR)
    message(STATUS "plugin-loader: ${PLUGIN_LOADER_LIB}")
    target_include_directories(firewall-acl-agent PRIVATE ${PLUGIN_LOADER_INCLUDE_DIR})
    target_link_libraries(firewall-acl-agent PRIVATE ${PLUGIN_LOADER_LIB} dl)
    target_compile_definitions(firewall-acl-agent PRIVATE PLUGIN_LOADER_ENABLED)
else()
    message(WARNING "plugin-loader not found — PLUGIN_LOADER_ENABLED disabled")
endif()

# Day 50: Link additional libraries for crash diagnostics
# Note: execinfo.h is provided by glibc, no additional linking needed on Linux
# backtrace library is already linked via firewall_core

#===----------------------------------------------------------------------===//
# Installation
#===----------------------------------------------------------------------===//

install(TARGETS firewall-acl-agent
        RUNTIME DESTINATION bin
)

install(DIRECTORY config/
        DESTINATION etc/ml-defender/firewall
        FILES_MATCHING PATTERN "*.json"
)

install(FILES systemd/firewall-acl-agent.service
        DESTINATION /etc/systemd/system/
        OPTIONAL
)

#===----------------------------------------------------------------------===//
# Testing (BUILD_TESTS se declara arriba, con libs/protegidos)
#===----------------------------------------------------------------------===//

if(BUILD_TESTS)
    enable_testing()

    find_package(GTest)
    if(NOT GTest_FOUND)
        message(STATUS "GTest not found, fetching from GitHub...")
        include(FetchContent)
        FetchContent_Declare(
                googletest
                GIT_REPOSITORY https://github.com/google/googletest.git
                GIT_TAG release-1.12.1
        )
        FetchContent_MakeAvailable(googletest)
    endif()

    set(TEST_SOURCES
            tests/unit/test_ipset_is_valid_ip.cpp
            tests/unit/test_logger.cpp
            tests/unit/test_clave_csv.cpp   # ← [FW-CSV-CLAVE-B2-D316]
            tests/unit/test_config_loader_traversal.cpp
            tests/unit/test_config_loader_setname.cpp
            tests/unit/test_set_name_validator.cpp
            tests/unit/test_parse_autonomy_cidr_injection.cpp   # ← DAY190 CWE-78
            tests/unit/test_comment_validator.cpp
            tests/unit/test_safe_exec.cpp
            tests/unit/test_batch_processor_recidivism.cpp   # ← RECIDIVISM-D276
            tests/unit/test_batch_processor_episodio.cpp     # ← [DDOS-MITIGACION-B2-D302]
            tests/test_globals_stub.cpp
    )

    add_executable(firewall_tests
            ${TEST_SOURCES}
    )

    target_include_directories(firewall_tests
            PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/src/core
    )

    target_link_libraries(firewall_tests
            PRIVATE
            firewall_core
            OpenSSL::Crypto
            GTest::gtest
            GTest::gtest_main
    )

    include(GoogleTest)

    # test_auto_isolate — standalone (propio main, sin GTest)
    add_executable(test_auto_isolate
            tests/test_auto_isolate.cpp
    )
    target_include_directories(test_auto_isolate
            PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/include
            ${CMAKE_CURRENT_SOURCE_DIR}/src/core
    )
    target_link_libraries(test_auto_isolate
            PRIVATE
            firewall_core
    )
    add_test(NAME test_auto_isolate COMMAND test_auto_isolate)

    # [PARADA-ORDENADA-D364] test_parada_resumen — al parar no se pierde el periodo en curso (standalone, sin GTest)
    add_executable(test_parada_resumen
            tests/unit/test_parada_resumen.cpp
    )
    target_link_libraries(test_parada_resumen
            PRIVATE
            firewall_core
    )
    add_test(NAME test_parada_resumen COMMAND test_parada_resumen)

    # [IRP-CARGADOR-D355] test_irp_config_firewall — parse_irp con el cargador común y la decisión del IRP (GTest)
    add_executable(test_irp_config_firewall
            tests/unit/test_irp_config_firewall.cpp
            tests/test_globals_stub.cpp
    )
    target_include_directories(test_irp_config_firewall
            PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/include
            ${CMAKE_CURRENT_SOURCE_DIR}/src/core
    )
    target_compile_definitions(test_irp_config_firewall PRIVATE
            ARGUS_ISOLATE_JSON="${CMAKE_CURRENT_SOURCE_DIR}/../tools/argus-network-isolate/config/isolate.json"
            FIREWALL_JSON="${CMAKE_CURRENT_SOURCE_DIR}/config/firewall.json")  # [RUTA-CONFIG-D356]
    target_link_libraries(test_irp_config_firewall
            PRIVATE
            firewall_core
            GTest::gtest
            GTest::gtest_main
    )
    add_test(NAME test_irp_config_firewall COMMAND test_irp_config_firewall)

    # test_autonomy_subscriber — standalone (propio main, sin GTest)
    add_executable(test_autonomy_subscriber
            tests/test_autonomy_subscriber.cpp
    )
    target_include_directories(test_autonomy_subscriber
            PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/include
            ${CMAKE_CURRENT_SOURCE_DIR}/tests
            ${ZMQ_INCLUDE_DIRS}
    )
    target_link_libraries(test_autonomy_subscriber
            PRIVATE
            firewall_core
            ${ZMQ_LIBRARIES}
    )
    add_test(NAME test_autonomy_subscriber COMMAND test_autonomy_subscriber)

    # test_ip_cidr_validator — standalone (propio main CHECK, sin GTest) — DAY190 CWE-78
    add_executable(test_ip_cidr_validator
            tests/unit/test_ip_cidr_validator.cpp
    )
    target_include_directories(test_ip_cidr_validator
            PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/include
            ${CMAKE_CURRENT_SOURCE_DIR}/../common/include  # [PROTEGIDOS-MANIFIESTO-D318] argus/ip_cidr_validator.hpp
    )
    add_test(NAME test_ip_cidr_validator COMMAND test_ip_cidr_validator)

    # [PROTEGIDOS-MANIFIESTO-D318] test_protegidos_rangos, _manifiesto y _claves viven en libs/protegidos
    # (ARGUS_PROTEGIDOS_TESTS = BUILD_TESTS)
# [DDOS-MITIGACION-D301] test de la mitigacion ddos_v2 (mismo patron que test_protegidos_rangos)
    # test_ddos_mitigacion — DAY300, rangos protegidos de la cabeza DDoS (header-only, CHECK propio) [PROTEGIDOS-D300]
    add_executable(test_ddos_mitigacion
            tests/unit/test_ddos_mitigacion.cpp
    )
    target_include_directories(test_ddos_mitigacion
            PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/include
    )
    add_test(NAME test_ddos_mitigacion COMMAND test_ddos_mitigacion)

    # test_ddos_shadow_policy — DAY293, política por víctima en sombra (header-only, propio CHECK) [DDOS-SHADOW-D293]
    add_executable(test_ddos_shadow_policy
            tests/unit/test_ddos_shadow_policy.cpp
    )
    target_include_directories(test_ddos_shadow_policy
            PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/include
    )
    add_test(NAME test_ddos_shadow_policy COMMAND test_ddos_shadow_policy)
    # test_seq_tracker - DAY297, contadores de producer_seq por productor (header-only, propio CHECK) [TIMEBASE-SEQ-D297]
    add_executable(test_seq_tracker
            tests/unit/test_seq_tracker.cpp
    )
    target_include_directories(test_seq_tracker
            PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/include
    )
    add_test(NAME test_seq_tracker COMMAND test_seq_tracker)
    # test_observability_logger - DAY356, el logger del firewall: cada línea en el disco al volver, formato, nivel,
    # modo añadir; incluye la cabecera la primera para probar que se basta sola (header-only, CHECK propio) [FW-LOGGER-D356]
    add_executable(test_observability_logger
            tests/unit/test_observability_logger.cpp
    )
    target_include_directories(test_observability_logger
            PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/include
    )
    add_test(NAME test_observability_logger COMMAND test_observability_logger)
    # test_config_log - DAY356, common/include/argus/config_log.hpp (líneas de configuración clave=valor); aquí porque
    # los tests de common/ no se lanzan (DEBT-COMMON-CTEST-SIN-LANZAR-001). Header-only, CHECK propio [CONFIG-CLAVE-VALOR-D356]
    add_executable(test_config_log
            tests/unit/test_config_log.cpp
    )
    target_include_directories(test_config_log
            PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/../common/include
    )
    add_test(NAME test_config_log COMMAND test_config_log)
    # test_ruta_config - DAY357, common/include/argus/ruta_config.hpp (qué JSON usa cada proceso, la misma regla en todos);
    # aquí por lo mismo que test_config_log. Header-only, CHECK propio [RUTA-CONFIG-D357]
    add_executable(test_ruta_config
            tests/unit/test_ruta_config.cpp
    )
    target_include_directories(test_ruta_config
            PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/../common/include
    )
    # los avisos más estrictos de los componentes que la incluyen (ml-detector): el 1.er build de DAY357 cayó en
    # ml-detector por un -Wsign-conversion de config_log.hpp que los tests del firewall no veían
    target_compile_options(test_ruta_config PRIVATE -Wconversion -Wsign-conversion)
    add_test(NAME test_ruta_config COMMAND test_ruta_config)

    # test_config_firewall - DAY359, la regla del JSON en el firewall: el cargador de verdad con el firewall.json del repo
    # (todo sale de él) y con el roto (arranca con los defectos). Sin root, CHECK propio [CONFIG-REGISTRO-D359]
    add_executable(test_config_firewall
            tests/unit/test_config_firewall.cpp
    )
    target_compile_definitions(test_config_firewall PRIVATE
            FIREWALL_JSON="${CMAKE_CURRENT_SOURCE_DIR}/config/firewall.json")
    target_link_libraries(test_config_firewall PRIVATE firewall_core)
    add_test(NAME test_config_firewall COMMAND test_config_firewall)

    # test_config_retirados - DAY361 [CONFIG-RETIRADOS-D361] los campos del firewall.json que ningún código leía
    # (DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001): el JSON del repo ya no los trae y, si uno antiguo los trae, cada uno sale con
    # [CONFIG-OBSOLETO] y el agente carga igual. El cargador de verdad; sin root
    add_executable(test_config_retirados
            tests/unit/test_config_retirados.cpp
    )
    target_compile_definitions(test_config_retirados PRIVATE
            FIREWALL_JSON="${CMAKE_CURRENT_SOURCE_DIR}/config/firewall.json")
    target_link_libraries(test_config_retirados PRIVATE firewall_core)
    add_test(NAME test_config_retirados COMMAND test_config_retirados)

    # test_config_campos - DAY361 [CONFIG-CAMPOS-D361] los 26 campos que se leían en silencio, con la regla común: valor
    # del JSON o defecto (el valor del JSON del repo) con su motivo, y el agente carga igual. El cargador de verdad; sin root
    add_executable(test_config_campos
            tests/unit/test_config_campos.cpp
    )
    target_compile_definitions(test_config_campos PRIVATE
            FIREWALL_JSON="${CMAKE_CURRENT_SOURCE_DIR}/config/firewall.json")
    target_link_libraries(test_config_campos PRIVATE firewall_core)
    add_test(NAME test_config_campos COMMAND test_config_campos)

    # test_config_arranque - DAY361 [CONFIG-ARRANQUE-D361] ningún campo del firewall.json impide arrancar: un JSON vacío,
    # sin autonomy, sin ipsets o con la cadena o el nombre del set mal, carga con sus defectos; solo el fichero que no es
    # JSON no carga. El cargador de verdad; sin root
    add_executable(test_config_arranque
            tests/unit/test_config_arranque.cpp
    )
    target_compile_definitions(test_config_arranque PRIVATE
            FIREWALL_JSON="${CMAKE_CURRENT_SOURCE_DIR}/config/firewall.json")
    target_link_libraries(test_config_arranque PRIVATE firewall_core)
    add_test(NAME test_config_arranque COMMAND test_config_arranque)

    # test_config_check - DAY364 [CONFIG-CHECK-D364] firewall-acl-agent --check-config: el cargador, el isolate.json y el
    # bloque etcd de verdad, y la línea [CONFIG-CHECK] de common/include/argus/config_check.hpp. Sin root
    add_executable(test_config_check
            tests/unit/test_config_check.cpp
    )
    target_compile_definitions(test_config_check PRIVATE
            ARGUS_ISOLATE_JSON="${CMAKE_CURRENT_SOURCE_DIR}/../tools/argus-network-isolate/config/isolate.json"
            FIREWALL_JSON="${CMAKE_CURRENT_SOURCE_DIR}/config/firewall.json")
    target_link_libraries(test_config_check PRIVATE firewall_core)
    add_test(NAME test_config_check COMMAND test_config_check)

# ── Test A: Autonomy E2E DAY 156 ─────────────────────────────────────────────
add_executable(test_autonomy_e2e
    tests/test_autonomy_e2e.cpp
)
target_include_directories(test_autonomy_e2e PRIVATE
    ${CMAKE_SOURCE_DIR}/include
    /usr/local/include
    /usr/local/include/vault_client
)
target_link_libraries(test_autonomy_e2e PRIVATE
    firewall_core
    GTest::gtest_main
    crypto_provider
    zmq
)
add_test(NAME test_autonomy_e2e COMMAND test_autonomy_e2e)

    # [H-2 DAY188 tests wired]
    # H-2 DAY188: ipset injection (INTEGRACION, requiere root+ipset -> VM, no make test normal)
    add_executable(test_ipset_injection_integration
        tests/unit/test_ipset_injection_integration.cpp
    )
    target_include_directories(test_ipset_injection_integration PRIVATE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
        ${CMAKE_CURRENT_SOURCE_DIR}/src/core
    )
    target_link_libraries(test_ipset_injection_integration PRIVATE
        firewall_core
        GTest::gtest
        GTest::gtest_main
    )
    add_test(NAME test_ipset_injection_integration COMMAND test_ipset_injection_integration)
    set_tests_properties(test_ipset_injection_integration PROPERTIES LABELS "e2e;root")

    # [ARGUS-WHITELIST-D301] [ARGUS-CADENA-D301] reglas base de aRGus contra el kernel (requiere root; sin root sale 77 = Skipped)
    add_executable(test_argus_cadena_root
        tests/unit/test_argus_cadena_root.cpp
    )
    target_include_directories(test_argus_cadena_root PRIVATE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
        ${CMAKE_CURRENT_SOURCE_DIR}/src/core
    )
    target_link_libraries(test_argus_cadena_root PRIVATE
        firewall_core
    )
    add_test(NAME test_argus_cadena_root COMMAND test_argus_cadena_root)
    set_tests_properties(test_argus_cadena_root PROPERTIES LABELS "e2e;root" SKIP_RETURN_CODE 77)

    # [PROTEGIDOS-VIGIA-D320] ADR-060 D8, 8e.4a: el vigía kernel <-> manifiesto. Parte pura (sin root) y contra el
    # kernel (requiere root; sin root sale 77 = Skipped).
    add_executable(test_protegidos_vigia
        tests/unit/test_protegidos_vigia.cpp
    )
    target_include_directories(test_protegidos_vigia PRIVATE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
        ${CMAKE_CURRENT_SOURCE_DIR}/src/core
    )
    target_link_libraries(test_protegidos_vigia PRIVATE
        firewall_core
    )
    add_test(NAME test_protegidos_vigia COMMAND test_protegidos_vigia)

    add_executable(test_protegidos_vigia_root
        tests/unit/test_protegidos_vigia_root.cpp
    )
    target_include_directories(test_protegidos_vigia_root PRIVATE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
        ${CMAKE_CURRENT_SOURCE_DIR}/src/core
    )
    target_link_libraries(test_protegidos_vigia_root PRIVATE
        firewall_core
    )
    add_test(NAME test_protegidos_vigia_root COMMAND test_protegidos_vigia_root)
    set_tests_properties(test_protegidos_vigia_root PROPERTIES LABELS "e2e;root" SKIP_RETURN_CODE 77)

    # [PROTEGIDOS-ANTISPOOF-D320] ADR-060 D8, 8e.4b: antispoofing en raw PREROUTING. Parte pura (sin root) y contra el
    # kernel con netns + veth (requiere root y hash:ip,mac; si falta alguno sale 77 = Skipped, que el gate e2e cuenta).
    add_executable(test_protegidos_antispoof
        tests/unit/test_protegidos_antispoof.cpp
    )
    target_include_directories(test_protegidos_antispoof PRIVATE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
        ${CMAKE_CURRENT_SOURCE_DIR}/src/core
    )
    target_link_libraries(test_protegidos_antispoof PRIVATE
        firewall_core
    )
    add_test(NAME test_protegidos_antispoof COMMAND test_protegidos_antispoof)

    # [PROTEGIDOS-RP-FILTER-D321] ADR-060 H-F (8e.4c): rp_filter leído e informado, con un /proc falso
    add_executable(test_protegidos_rp_filter
        tests/unit/test_protegidos_rp_filter.cpp
    )
    target_include_directories(test_protegidos_rp_filter PRIVATE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
    )
    add_test(NAME test_protegidos_rp_filter COMMAND test_protegidos_rp_filter)

    add_executable(test_protegidos_antispoof_root
        tests/unit/test_protegidos_antispoof_root.cpp
    )
    target_include_directories(test_protegidos_antispoof_root PRIVATE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
        ${CMAKE_CURRENT_SOURCE_DIR}/src/core
    )
    target_link_libraries(test_protegidos_antispoof_root PRIVATE
        firewall_core
    )
    add_test(NAME test_protegidos_antispoof_root COMMAND test_protegidos_antispoof_root)
    set_tests_properties(test_protegidos_antispoof_root PROPERTIES LABELS "e2e;root" SKIP_RETURN_CODE 77)

    # test_recidivism_e2e — RECIDIVISM-D276 (INTEGRACION, requiere root+ipset -> VM, no make test normal)
    add_executable(test_recidivism_e2e
        tests/test_recidivism_e2e.cpp
        tests/test_globals_stub.cpp   # ← HOTFIX-E2E-GLOBALS-001: g_logger/g_system_state
    )
    target_include_directories(test_recidivism_e2e PRIVATE
        ${CMAKE_CURRENT_SOURCE_DIR}/include
        ${CMAKE_CURRENT_SOURCE_DIR}/src/core
    )
    target_link_libraries(test_recidivism_e2e PRIVATE
        firewall_core
        GTest::gtest
        GTest::gtest_main
    )
    add_test(NAME test_recidivism_e2e COMMAND test_recidivism_e2e)
    set_tests_properties(test_recidivism_e2e PROPERTIES LABELS "e2e;root")

    # H-2 DAY189: ipset SET_NAME injection (INTEGRACION, root+ipset -> VM)
    add_executable(test_ipset_setname_injection_integration
            tests/unit/test_ipset_setname_injection_integration.cpp
    )
    target_include_directories(test_ipset_setname_injection_integration PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/include
            ${CMAKE_CURRENT_SOURCE_DIR}/src/core
    )
    target_link_libraries(test_ipset_setname_injection_integration PRIVATE
            firewall_core
            GTest::gtest
            GTest::gtest_main
    )
    add_test(NAME test_ipset_setname_injection_integration COMMAND test_ipset_setname_injection_integration)
    set_tests_properties(test_ipset_setname_injection_integration PROPERTIES LABELS "e2e;root")

    gtest_discover_tests(firewall_tests)

    # [ARGUS-GATE-PERF-D303] IPSetWrapperTest fuera de firewall_tests: necesita root (ipset del kernel).
    #   funcionales -> ipset_wrapper_tests       LABEL e2e  (make test-firewall-e2e; root; falla si algo se salta)
    #   rendimiento -> ipset_wrapper_perf_tests  LABEL perf (make test-firewall-perf; root; mide, no falla por tiempo)
    # test-components excluye e2e|root|perf: ningun Skipped por falta de root.
    # [ARGUS-GATE-PERF-D303-B] medido: gtest_discover_tests(PROPERTIES LABELS "a;b") aplana la lista y solo
    # queda la primera etiqueta. Por eso una sola etiqueta por ejecutable descubierto.
    add_executable(ipset_wrapper_tests
            tests/unit/test_ipset_wrapper.cpp
            tests/test_globals_stub.cpp
    )
    target_include_directories(ipset_wrapper_tests PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/src/core)
    target_link_libraries(ipset_wrapper_tests PRIVATE firewall_core OpenSSL::Crypto GTest::gtest GTest::gtest_main)
    gtest_discover_tests(ipset_wrapper_tests PROPERTIES LABELS e2e)

    add_executable(ipset_wrapper_perf_tests
            tests/unit/test_ipset_wrapper_perf.cpp
            tests/test_globals_stub.cpp
    )
    target_include_directories(ipset_wrapper_perf_tests PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/src/core)
    target_link_libraries(ipset_wrapper_perf_tests PRIVATE firewall_core OpenSSL::Crypto GTest::gtest GTest::gtest_main)
    gtest_discover_tests(ipset_wrapper_perf_tests PROPERTIES LABELS perf)

    message(STATUS "✅ Unit tests enabled (including logger tests)")
endif()

#===----------------------------------------------------------------------===//
# Build Summary (Day 50: Enhanced)
#===----------------------------------------------------------------------===//

message(STATUS "")
message(STATUS "╔════════════════════════════════════════════════════════╗")
message(STATUS "║  ML Defender - Firewall ACL Agent Configuration       ║")
message(STATUS "║  Day 50: Comprehensive Observability Integration      ║")
message(STATUS "╚════════════════════════════════════════════════════════╝")
message(STATUS "")
message(STATUS "Version:           ${PROJECT_VERSION}")
message(STATUS "C++ Standard:      C++${CMAKE_CXX_STANDARD}")
message(STATUS "Build Type:        ${CMAKE_BUILD_TYPE}")
message(STATUS "CXX Flags:         ${CMAKE_CXX_FLAGS}")
message(STATUS "")
message(STATUS "✅ Components:")
message(STATUS "  Logger:          IMPLEMENTED (async + payload storage)")
message(STATUS "  Observability:   IMPLEMENTED (Day 50 - microsecond logging)")
message(STATUS "  Crash Diag:      IMPLEMENTED (backtrace + state dumps)")
message(STATUS "  Metrics:         TODO (unified system)")
message(STATUS "  ACL Intelligence: TODO (Phase 2+)")
message(STATUS "")
message(STATUS "🔬 Day 50 Observability:")
message(STATUS "  Headers:         firewall_observability_logger.hpp")
message(STATUS "                   crash_diagnostics.hpp")
message(STATUS "  Log Levels:      DEBUG, INFO, BATCH, IPSET, WARN, ERROR, CRASH")
message(STATUS "  Precision:       Microsecond timestamps")
message(STATUS "  Thread Safety:   Mutex-protected + atomic counters")
message(STATUS "  Crash Handling:  Signal handlers with backtrace")
message(STATUS "  Backtrace Lib:   ${HAVE_BACKTRACE}")
message(STATUS "")
message(STATUS "📊 Logging Output:")
message(STATUS "  Observability:   /vagrant/logs/firewall-acl-agent/firewall_detailed.log")
message(STATUS "  JSON metadata:   /vagrant/logs/blocked/TIMESTAMP.json")
message(STATUS "  Protobuf payload: /vagrant/logs/blocked/TIMESTAMP.proto")
message(STATUS "  Format:          Timestamp-based (unique, sortable)")
message(STATUS "")
message(STATUS "🔗 RAG Integration Ready:")
message(STATUS "  ✅ Structured JSON for vector DB")
message(STATUS "  ✅ Full protobuf for forensic analysis")
message(STATUS "  ✅ Async design (non-blocking)")
message(STATUS "")
message(STATUS "🎯 Single Source of Truth:")
message(STATUS "  Compiler Flags: Controlled by root Makefile via PROFILE")
message(STATUS "")
message(STATUS "⚡ Performance Target: 1M+ packets/sec DROP rate")
message(STATUS "🎯 Design Philosophy: Via Appia Quality")
message(STATUS "🔬 Day 50 Motto: Fiat Lux - Let there be light")
message(STATUS "")
message(STATUS "╚════════════════════════════════════════════════════════╝")
message(STATUS "")

# [DAY182] -UNDEBUG: assert() vivo en production (regla DAY 144)
# Reactiva assert() bajo -DNDEBUG en estos test standalone.
# if(TARGET) protege ante targets en bloques condicionales desactivados.
if(TARGET test_auto_isolate)
    target_compile_options(test_auto_isolate PRIVATE -UNDEBUG)
endif()
if(TARGET test_autonomy_subscriber)
    target_compile_options(test_autonomy_subscriber PRIVATE -UNDEBUG)
endif()
if(TARGET test_ip_cidr_validator)
    target_compile_options(test_ip_cidr_validator PRIVATE -UNDEBUG)
endif()

