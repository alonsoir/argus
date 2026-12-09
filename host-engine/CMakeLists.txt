cmake_minimum_required(VERSION 3.16)
# [CLANG-TIDY-D350] compile_commands.json en el directorio de build, para clang-tidy (DEBT-AUDIT-CLANG-TIDY-001);
# como ml-detector. Aquí y no en el Makefile: vale para cualquier forma de configurar el componente.
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
project(argus_host_engine LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(PkgConfig REQUIRED)

# Fallback defensivo de PKG_CONFIG_PATH (lección DAY 207 del converter de red):
# shells no-interactivos (vagrant ssh -c) pueden no cargar .bashrc; añadir la ruta
# real sin pisar un PKG_CONFIG_PATH ya correcto.
if(EXISTS "/usr/lib/x86_64-linux-gnu/pkgconfig")
    set(ENV{PKG_CONFIG_PATH} "/usr/lib/x86_64-linux-gnu/pkgconfig:$ENV{PKG_CONFIG_PATH}")
endif()

pkg_check_modules(ARROW   REQUIRED arrow)
pkg_check_modules(PARQUET REQUIRED parquet)
message(STATUS "arrow: ${ARROW_VERSION} | parquet: ${PARQUET_VERSION}")

# Puerta de integridad HMAC-SHA256. El converter host NO enlaza correlation_engine
# (invariante ISLA) -> OpenSSL::Crypto se pide explícito, no se hereda.
find_package(OpenSSL REQUIRED)

add_executable(host_bronze_to_gold_converter tools/host_bronze_to_gold_converter.cpp)
target_include_directories(host_bronze_to_gold_converter PRIVATE
        ${ARROW_INCLUDE_DIRS} ${PARQUET_INCLUDE_DIRS})
target_link_directories(host_bronze_to_gold_converter PRIVATE
        ${ARROW_LIBRARY_DIRS} ${PARQUET_LIBRARY_DIRS})
target_link_libraries(host_bronze_to_gold_converter PRIVATE
        ${ARROW_LIBRARIES} ${PARQUET_LIBRARIES} OpenSSL::Crypto)

# Añadir junto a los find_package existentes (Arrow/Parquet/OpenSSL de Pieza 2):
find_library(KUZU_LIB kuzu REQUIRED)
find_path(KUZU_INCLUDE_DIR kuzu.hpp REQUIRED)

# Biblioteca del mapeo puro (sin Kuzu, testeable aislada):
add_library(host_row STATIC src/host_row.cpp)
target_include_directories(host_row PUBLIC ${CMAKE_SOURCE_DIR}/include)

# [HOST-CYPHER-PREPARADO-D346] escritura en Kuzu con sentencias preparadas (sin Arrow, testeable aislada):
add_library(host_kuzu_writer STATIC src/kuzu_host_writer.cpp)
target_include_directories(host_kuzu_writer PUBLIC ${CMAKE_SOURCE_DIR}/include ${KUZU_INCLUDE_DIR})
target_link_libraries(host_kuzu_writer PUBLIC host_row ${KUZU_LIB})

# Loader (toca Kuzu + Arrow/Parquet):
add_executable(host_parquet_to_kuzu_loader tools/host_parquet_to_kuzu_loader.cpp)
target_include_directories(host_parquet_to_kuzu_loader PRIVATE
        ${CMAKE_SOURCE_DIR}/include ${KUZU_INCLUDE_DIR} ${ARROW_INCLUDE_DIRS})
target_link_libraries(host_parquet_to_kuzu_loader PRIVATE
        host_kuzu_writer host_row ${KUZU_LIB} ${ARROW_LIBRARIES} ${PARQUET_LIBRARIES})

# Test del mapeo (sin Kuzu):
enable_testing()
add_executable(test_host_row tests/test_host_row.cpp)
target_link_libraries(test_host_row PRIVATE host_row)
add_test(NAME test_host_row COMMAND test_host_row)

# [HOST-CYPHER-PREPARADO-D346] el writer contra Kuzu y el schema real, en BD efímera (sin Arrow):
add_executable(test_kuzu_host_writer tests/test_kuzu_host_writer.cpp)
target_link_libraries(test_kuzu_host_writer PRIVATE host_kuzu_writer)
add_test(NAME test_kuzu_host_writer
         COMMAND test_kuzu_host_writer ${CMAKE_SOURCE_DIR}/schema/host_domain_v1.cypher)
