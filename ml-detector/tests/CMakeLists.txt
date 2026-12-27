# tests/CMakeLists.txt
# ML Defender - Test Suite
# Day 64: Recreated (was lost) + Day 64 CSV pipeline tests added
# Authors: Alonso Isidoro Roman + Claude (Anthropic)
#
# STRUCTURE:
#   unit/        — isolated detector/component tests (no external services)
#   integration/ — tests that exercise the full pipeline or need real data
#
# ADDING NEW TESTS:
#   1. Create test file in unit/ or integration/
#   2. Add an add_executable + target_link_libraries + add_test block below
#   3. Follow the pattern of the nearest similar test

# ============================================================================
# GTest — inherited from parent CMakeLists.txt find_package(GTest)
# ============================================================================

if(NOT GTest_FOUND)
    message(WARNING "⚠️  GTest not found — skipping all tests that require it")
endif()

# Convenience macro to reduce boilerplate for standard GTest targets
# Usage: ml_gtest(target_name source.cpp [extra_src1 ...])
#        then call target_link_libraries(target_name PRIVATE ...) if needed
macro(ml_gtest TARGET)
    add_executable(${TARGET} ${ARGN})
    target_include_directories(${TARGET} PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/../include
            ${CMAKE_BINARY_DIR}/proto
            ${ETCD_CLIENT_INCLUDE_DIR}
            ${CRYPTO_TRANSPORT_INCLUDE_DIR}
    )
    # Base GTest linkage — add more in the specific block if needed
    target_link_libraries(${TARGET} PRIVATE
            GTest::GTest
            GTest::Main
            Threads::Threads
    )
    add_test(NAME ${TARGET} COMMAND ${TARGET})
endmacro()

# ============================================================================
# UNIT TESTS — unit/
# ============================================================================

# ── test_classifier (empty stub — will be filled later) ──────────────────────
if(GTest_FOUND AND EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/unit/test_classifier.cpp")
    ml_gtest(test_classifier unit/test_classifier.cpp)
    target_link_libraries(test_classifier PRIVATE
            PkgConfig::ZMQ
            ${Protobuf_LIBRARIES}
            onnxruntime
    )
endif()

# ── test_feature_extractor (empty stub) ──────────────────────────────────────
if(GTest_FOUND AND EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/unit/test_feature_extractor.cpp")
    ml_gtest(test_feature_extractor unit/test_feature_extractor.cpp)
    target_link_libraries(test_feature_extractor PRIVATE
            ${Protobuf_LIBRARIES}
    )
endif()

# ── test_model_loader (empty stub) ───────────────────────────────────────────
if(GTest_FOUND AND EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/unit/test_model_loader.cpp")
    ml_gtest(test_model_loader unit/test_model_loader.cpp)
    target_link_libraries(test_model_loader PRIVATE
            onnxruntime
            ${Protobuf_LIBRARIES}
    )
endif()

# ── test_zmq_memory_overflow — DEBT-INTEGER-OVERFLOW-TEST-001 (ADR-037 F17) ──
if(GTest_FOUND AND EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/unit/test_zmq_memory_overflow.cpp")
    ml_gtest(test_zmq_memory_overflow unit/test_zmq_memory_overflow.cpp)
    # No extra libs needed — memory_utils.hpp is header-only, zero deps
    message(STATUS "✅ test_zmq_memory_overflow registered (DEBT-INTEGER-OVERFLOW-TEST-001)")
endif()
# ── test_ransomware_detector — uses ransomware_detector library target ────────
if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/unit/test_ransomware_detector.cpp")

    add_executable(test_ransomware_detector_unit
            unit/test_ransomware_detector.cpp
    )
    target_include_directories(test_ransomware_detector_unit PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/../include
    )
    target_link_libraries(test_ransomware_detector_unit PRIVATE
            ransomware_detector
    )
    add_test(NAME RansomwareDetectorUnit
            COMMAND test_ransomware_detector_unit)
endif()

# ── test_detectors — NO GTest, has its own main() ────────────────────────────
# Kept as a standalone executable for its benchmark output.
# Run manually: ./build/test_detectors
if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/unit/test_detectors.cpp")
    add_executable(test_detectors
            unit/test_detectors.cpp
            ../src/traffic_detector.cpp
            ../src/internal_detector.cpp
    )
    target_include_directories(test_detectors PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/../include
            ${CMAKE_BINARY_DIR}/proto
    )
    target_link_libraries(test_detectors PRIVATE
            Threads::Threads
    )
    # Not registered with ctest (no GTest, benchmark output not suitable for CI)
    add_test(NAME test_detectors COMMAND test_detectors)
endif()

# ============================================================================
# INTEGRATION TESTS — integration/
# ============================================================================

# ── test_pipeline (empty stub) ────────────────────────────────────────────────
if(GTest_FOUND AND
        EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/integration/test_pipeline.cpp")
    ml_gtest(test_pipeline
            integration/test_pipeline.cpp
    )
    target_link_libraries(test_pipeline PRIVATE
            PkgConfig::ZMQ
            ${Protobuf_LIBRARIES}
            onnxruntime
            ${ETCD_CLIENT_LIB}
            ${CRYPTO_TRANSPORT_LIB}
            OpenSSL::SSL
            OpenSSL::Crypto
    )
    if(TARGET spdlog::spdlog)
        target_link_libraries(test_pipeline PRIVATE spdlog::spdlog)
    elseif(TARGET PkgConfig::SPDLOG)
        target_link_libraries(test_pipeline PRIVATE PkgConfig::SPDLOG)
    endif()
endif()

# ============================================================================
# DAY 64 — test_etcd_client_hmac (clave HMAC del bronce desde el etcd-server)
# ============================================================================
# [CSV-WRITER-RETIRE-D310] test_csv_event_writer y test_csv_feature_extraction se retiraron con el
# CsvEventWriter (DAY310).
#   test_etcd_client_hmac      → etcd_client.cpp, httplib, nlohmann_json, spdlog

# Helper: spdlog target name varies by how it was found
macro(ml_link_spdlog TARGET)
    if(TARGET spdlog::spdlog)
        target_link_libraries(${TARGET} PRIVATE spdlog::spdlog)
    elseif(TARGET PkgConfig::SPDLOG)
        target_link_libraries(${TARGET} PRIVATE PkgConfig::SPDLOG)
    endif()
endmacro()

macro(ml_link_nlohmann TARGET)
    if(TARGET nlohmann_json::nlohmann_json)
        target_link_libraries(${TARGET} PRIVATE nlohmann_json::nlohmann_json)
    elseif(TARGET nlohmann_json)
        target_link_libraries(${TARGET} PRIVATE nlohmann_json)
    endif()
endmacro()

# ── test_correlation_roundtrip — DAY 175 PRUEBA DE ORO contrato correlation_v1 ──
if(GTest_FOUND AND
        EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/integration/test_correlation_roundtrip.cpp")
    ml_gtest(test_correlation_roundtrip
            integration/test_correlation_roundtrip.cpp
            ../src/correlation_writer.cpp
            ../../correlation-engine/src/correlation_reader.cpp
            ${PROTO_SOURCES}
    )
    target_include_directories(test_correlation_roundtrip PRIVATE
            ../../correlation-engine/include
    )
    target_link_libraries(test_correlation_roundtrip PRIVATE
            ${Protobuf_LIBRARIES}
            ${CORRELATION_V1_LIB}        # ← DAY 185: serialización ahora en libcorrelation_v1
            OpenSSL::SSL
            OpenSSL::Crypto
    )
    if(DEFINED LIBSODIUM_LIBRARIES)
        target_link_libraries(test_correlation_roundtrip PRIVATE ${LIBSODIUM_LIBRARIES})
    endif()
    ml_link_spdlog(test_correlation_roundtrip)
    message(STATUS "✅ test_correlation_roundtrip registered")
endif()

# ── test_bronze_key — DAY310 [BRONCE-CLAVE-D310]: clave del bronce en el CorrelationWriter ──
# Nunca bronce sin firma; cada segmento una sola clave; cambio de clave cierra el segmento; clave invalida no
# sustituye a la vigente; dos segmentos en el mismo segundo no se pisan. Verifica con parse_and_verify REAL.
if(GTest_FOUND AND
        EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/integration/test_bronze_key.cpp")
    ml_gtest(test_bronze_key
            integration/test_bronze_key.cpp
            ../src/correlation_writer.cpp
            ../../correlation-engine/src/correlation_reader.cpp
            ${PROTO_SOURCES}
    )
    target_include_directories(test_bronze_key PRIVATE
            ../../correlation-engine/include
    )
    target_link_libraries(test_bronze_key PRIVATE
            ${Protobuf_LIBRARIES}
            ${CORRELATION_V1_LIB}
            OpenSSL::SSL
            OpenSSL::Crypto
    )
    if(DEFINED LIBSODIUM_LIBRARIES)
        target_link_libraries(test_bronze_key PRIVATE ${LIBSODIUM_LIBRARIES})
    endif()
    ml_link_spdlog(test_bronze_key)
    message(STATUS "✅ test_bronze_key registered")
endif()

# ── test_etcd_client_hmac ─────────────────────────────────────────────────────
# [ETCD-CLIENTE-D316] etcd-server falso = httplib::SSLServer con PKI desechable (openssl en /tmp, E2).
# CPPHTTPLIB_OPENSSL_SUPPORT igual que en libetcd_client para que httplib.h sea el mismo en ambos lados (ODR).
if(GTest_FOUND AND
        EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/integration/test_etcd_client_hmac.cpp")

    ml_gtest(test_etcd_client_hmac
            integration/test_etcd_client_hmac.cpp
            ../src/etcd_client.cpp
    )
    target_include_directories(test_etcd_client_hmac PRIVATE
            /usr/local/include   # ← httplib.h para MockEtcdServer
            ${ETCD_CLIENT_INCLUDE_DIR}
    )
    target_compile_definitions(test_etcd_client_hmac PRIVATE CPPHTTPLIB_OPENSSL_SUPPORT)
    target_link_libraries(test_etcd_client_hmac PRIVATE
            ${ETCD_CLIENT_LIB}
            ${CRYPTO_TRANSPORT_LIB}
            OpenSSL::SSL
            OpenSSL::Crypto
    )
    ml_link_spdlog(test_etcd_client_hmac)
    ml_link_nlohmann(test_etcd_client_hmac)
endif()

# test_correlation_v1_oracle — RETIRADO DAY187 (Camino A). Era el árbitro del
# refactor byte-idéntico (DAY185 B3): comparaba serialize(to_row) vs bytes del
# build_row PRE-refactor. Cumplida su misión, build_row borrado, su sucesor es el
# fuzz diferencial de DAY187 (fuzz-correlation-equiv, 240k casos). El golden sigue
# cubierto por capture_golden + test_correlation_roundtrip (write↔read real).

# ============================================================================
# SUMMARY
# ============================================================================
message(STATUS "")
message(STATUS "─── Test suite ──────────────────────────────")
message(STATUS "  Unit:")
message(STATUS "    test_classifier             (stub)")
message(STATUS "    test_feature_extractor       (stub)")
message(STATUS "    test_model_loader            (stub)")
message(STATUS "    test_ransomware_detector_unit")
message(STATUS "    test_detectors               (standalone + ctest: traffic e internal)")
message(STATUS "  Integration:")
message(STATUS "    test_pipeline                (stub)")
message(STATUS "  Day 64 — clave HMAC:")
message(STATUS "    test_etcd_client_hmac")
message(STATUS "─────────────────────────────────────────────")
message(STATUS "")

# [DAY182] -UNDEBUG: assert() vivo en production (regla DAY 144)
# Reactiva assert() bajo -DNDEBUG en estos test standalone.
# if(TARGET) protege ante targets en bloques condicionales desactivados.
if(TARGET test_ransomware_detector_unit)
    target_compile_options(test_ransomware_detector_unit PRIVATE -UNDEBUG)
endif()
if(TARGET test_detectors)
    target_compile_options(test_detectors PRIVATE -UNDEBUG)
endif()

# ── capture_golden — DAY 185 B2: genera el golden del oráculo (NO es un test) ──
if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/integration/capture_golden.cpp")
    add_executable(capture_golden
            integration/capture_golden.cpp
            ../src/correlation_writer.cpp
            ${PROTO_SOURCES}
    )
    target_include_directories(capture_golden PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/../include
            ${CMAKE_BINARY_DIR}/proto
    )
    target_link_libraries(capture_golden PRIVATE
            ${Protobuf_LIBRARIES}
            ${CORRELATION_V1_LIB}
            OpenSSL::SSL
            OpenSSL::Crypto
    )
    ml_link_spdlog(capture_golden)
    message(STATUS "✅ capture_golden registered (DAY 185 B2, standalone)")
endif()

# ── test_l2_gate — DAY271, predicado puro de la compuerta L2 (grieta B) ──────
# NO GTest, has its own main(). Solo depende de l2_gate.hpp (sin dependencias):
# ni detectores, ni proto, ni threads. Registrado en ctest (pass/fail limpio).
if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/unit/test_l2_gate.cpp")
    add_executable(test_l2_gate
            unit/test_l2_gate.cpp
    )
    target_include_directories(test_l2_gate PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/../include
    )
    add_test(NAME test_l2_gate COMMAND test_l2_gate)
endif()
# ── test_ddos_v2_parity — DAY293, paridad Python/C++ de la cabeza DDoS v2 factorizada [DDOS-V2-D293] ──
if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/unit/test_ddos_v2_parity.cpp")
    add_executable(test_ddos_v2_parity
            unit/test_ddos_v2_parity.cpp
    )
    target_include_directories(test_ddos_v2_parity PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/../include
    )
    target_compile_features(test_ddos_v2_parity PRIVATE cxx_std_20)
    target_compile_definitions(test_ddos_v2_parity PRIVATE
            DDOS_V2_PARITY_CSV="${CMAKE_CURRENT_SOURCE_DIR}/data/ddos_v2_paridad_muestra.csv"
    )
    add_test(NAME test_ddos_v2_parity COMMAND test_ddos_v2_parity)
endif()
# ── test_heads_config — DAY305 [HEADS-TESTS-D305] lectores de configuracion de las cabezas (heads_config.hpp) ──
if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/unit/test_heads_config.cpp")
    add_executable(test_heads_config
            unit/test_heads_config.cpp
    )
    target_include_directories(test_heads_config PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/../include
            ${CMAKE_CURRENT_SOURCE_DIR}/../../common/include  # argus/config_registro.hpp [CONFIG-REGISTRO-D359]
    )
    target_compile_features(test_heads_config PRIVATE cxx_std_20)
    ml_link_nlohmann(test_heads_config)
    add_test(NAME test_heads_config COMMAND test_heads_config)
endif()
# ── test_config_registro — DAY359 [CONFIG-REGISTRO-D359] la regla del JSON comun (argus/config_registro.hpp y
# argus/config_nlohmann.hpp); aqui porque los de common/ no se lanzan (DEBT-COMMON-CTEST-SIN-LANZAR-001). Con los mismos
# avisos que el ejecutable: cabeceras que incluyen todos los componentes ──
if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/unit/test_config_registro.cpp")
    add_executable(test_config_registro
            unit/test_config_registro.cpp
    )
    target_include_directories(test_config_registro PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/../../common/include
    )
    target_compile_features(test_config_registro PRIVATE cxx_std_20)
    target_compile_options(test_config_registro PRIVATE -Wall -Wextra -Wpedantic -Wconversion -Wsign-conversion)
    ml_link_nlohmann(test_config_registro)
    add_test(NAME test_config_registro COMMAND test_config_registro)
endif()
# ── test_json_estricto — DAY369 [JSON-ESTRICTO-D369] claves repetidas y texto de más (argus/json_estricto.hpp) ──
if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/unit/test_json_estricto.cpp")
    add_executable(test_json_estricto
            unit/test_json_estricto.cpp
    )
    target_include_directories(test_json_estricto PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/../../common/include
    )
    target_compile_features(test_json_estricto PRIVATE cxx_std_20)
    target_compile_options(test_json_estricto PRIVATE -Wall -Wextra -Wpedantic -Wconversion -Wsign-conversion)
    ml_link_nlohmann(test_json_estricto)
    add_test(NAME test_json_estricto COMMAND test_json_estricto)
endif()

# ── test_config_retirados — DAY360 [CONFIG-RETIRADOS-D360] los campos obligatorios que ningún código leía
# (DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001): el JSON del repo ya no los trae y, si un JSON antiguo los trae, cada uno sale con
# [CONFIG-OBSOLETO] y el proceso carga igual. Con el cargador de verdad (src/config_loader.cpp) ──
if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/unit/test_config_retirados.cpp")
    add_executable(test_config_retirados
            unit/test_config_retirados.cpp
            ${CMAKE_CURRENT_SOURCE_DIR}/../src/config_loader.cpp
    )
    target_include_directories(test_config_retirados PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/../include
            ${CMAKE_CURRENT_SOURCE_DIR}/../../common/include
    )
    target_compile_features(test_config_retirados PRIVATE cxx_std_20)
    target_compile_options(test_config_retirados PRIVATE -Wall -Wextra -Wpedantic -Wconversion)
    target_compile_definitions(test_config_retirados PRIVATE
            ARGUS_ML_JSON="${CMAKE_CURRENT_SOURCE_DIR}/../config/ml_detector_config.json")
    ml_link_nlohmann(test_config_retirados)
    add_test(NAME test_config_retirados COMMAND test_config_retirados)
endif()

# ── test_config_cabezas — DAY360 [CONFIG-RETIRADOS-D360] cada cabeza está en el JSON con todo lo suyo (enabled, umbral y,
# en level1, rutas e inferencia) o no está: sin bloque no se configura ni se le aplica ningún defecto; una ruta de modelo
# no tiene defecto. Con el cargador de verdad (src/config_loader.cpp) ──
if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/unit/test_config_cabezas.cpp")
    add_executable(test_config_cabezas
            unit/test_config_cabezas.cpp
            ${CMAKE_CURRENT_SOURCE_DIR}/../src/config_loader.cpp
    )
    target_include_directories(test_config_cabezas PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/../include
            ${CMAKE_CURRENT_SOURCE_DIR}/../../common/include
    )
    target_compile_features(test_config_cabezas PRIVATE cxx_std_20)
    target_compile_options(test_config_cabezas PRIVATE -Wall -Wextra -Wpedantic -Wconversion)
    target_compile_definitions(test_config_cabezas PRIVATE
            ARGUS_ML_JSON="${CMAKE_CURRENT_SOURCE_DIR}/../config/ml_detector_config.json")
    ml_link_nlohmann(test_config_cabezas)
    add_test(NAME test_config_cabezas COMMAND test_config_cabezas)
endif()

# ── test_config_campos — DAY360 [CONFIG-RETIRADOS-D360] los campos que eran obligatorios (get_required) siguen la regla
# común: el valor del JSON si vale; si falta o no vale, el defecto del código con [CONFIG-DEFAULT], y el ml-detector
# arranca igual. Con el cargador de verdad (src/config_loader.cpp) ──
if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/unit/test_config_campos.cpp")
    add_executable(test_config_campos
            unit/test_config_campos.cpp
            ${CMAKE_CURRENT_SOURCE_DIR}/../src/config_loader.cpp
    )
    target_include_directories(test_config_campos PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/../include
            ${CMAKE_CURRENT_SOURCE_DIR}/../../common/include
    )
    target_compile_features(test_config_campos PRIVATE cxx_std_20)
    target_compile_options(test_config_campos PRIVATE -Wall -Wextra -Wpedantic -Wconversion)
    target_compile_definitions(test_config_campos PRIVATE
            ARGUS_ML_JSON="${CMAKE_CURRENT_SOURCE_DIR}/../config/ml_detector_config.json")
    ml_link_nlohmann(test_config_campos)
    add_test(NAME test_config_campos COMMAND test_config_campos)
endif()

# ── test_config_check — DAY363 [CONFIG-CHECK-D363] ml-detector --check-config: el cargador y el lector del bloque etcd de
# verdad (la misma libetcd_client.so que el binario) y la línea [CONFIG-CHECK] de common/include/argus/config_check.hpp.
# Sin root ──
if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/unit/test_config_check.cpp")
    add_executable(test_config_check
            unit/test_config_check.cpp
            ${CMAKE_CURRENT_SOURCE_DIR}/../src/comprobar_config.cpp
            ${CMAKE_CURRENT_SOURCE_DIR}/../src/config_loader.cpp
    )
    target_include_directories(test_config_check PRIVATE
            ${CMAKE_CURRENT_SOURCE_DIR}/../include
            ${CMAKE_CURRENT_SOURCE_DIR}/../../common/include
            ${ETCD_CLIENT_INCLUDE_DIR}
    )
    target_compile_features(test_config_check PRIVATE cxx_std_20)
    target_compile_options(test_config_check PRIVATE -Wall -Wextra -Wpedantic -Wconversion -Wsign-conversion)
    target_compile_definitions(test_config_check PRIVATE
            ARGUS_ML_JSON="${CMAKE_CURRENT_SOURCE_DIR}/../config/ml_detector_config.json")
    target_link_libraries(test_config_check PRIVATE ${ETCD_CLIENT_LIB} Threads::Threads)
    ml_link_nlohmann(test_config_check)
    add_test(NAME test_config_check COMMAND test_config_check)
endif()
