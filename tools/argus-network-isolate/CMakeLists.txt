cmake_minimum_required(VERSION 3.20)
# [CLANG-TIDY-D350] compile_commands.json en el directorio de build, para clang-tidy (DEBT-AUDIT-CLANG-TIDY-001);
# como ml-detector. Aquí y no en el Makefile: vale para cualquier forma de configurar el componente.
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
project(argus-network-isolate VERSION 1.0.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

message(STATUS "Build type: ${CMAKE_BUILD_TYPE}")
message(STATUS "CXX Flags: ${CMAKE_CXX_FLAGS}")

find_package(spdlog REQUIRED)
find_package(nlohmann_json REQUIRED)
find_package(Threads REQUIRED)

add_executable(argus-network-isolate
    main.cpp
    isolate.cpp
)

# [IRP-SIN-SHELL-D346] common/include: argus/safe_exec.hpp y argus/ip_cidr_validator.hpp
target_include_directories(argus-network-isolate
    PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}
    ${CMAKE_CURRENT_SOURCE_DIR}/../../common/include
)

target_compile_options(argus-network-isolate
    PRIVATE
    -Wall -Wextra -Wpedantic
)

target_link_libraries(argus-network-isolate
    PRIVATE
    spdlog::spdlog
    nlohmann_json::nlohmann_json
    Threads::Threads
)

install(TARGETS argus-network-isolate RUNTIME DESTINATION /usr/local/bin)

message(STATUS "========================================")
message(STATUS "argus-network-isolate — ADR-042 IRP")
message(STATUS "========================================")
# ── Unit tests (ADR-042 DAY 143) ─────────────────────────────────────────
add_executable(test_isolate_config
    test_isolate_config.cpp
    isolate.cpp
)
target_include_directories(test_isolate_config PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}
    ${CMAKE_CURRENT_SOURCE_DIR}/../../common/include)  # [IRP-SIN-SHELL-D346]
target_link_libraries(test_isolate_config PRIVATE spdlog::spdlog nlohmann_json::nlohmann_json Threads::Threads)
# [D354] TEST-2e/2f leen el JSON del repo: el defecto del código tiene que ser su valor.
target_compile_definitions(test_isolate_config PRIVATE
    ARGUS_ISOLATE_JSON="${CMAKE_CURRENT_SOURCE_DIR}/config/isolate.json")
enable_testing()
add_test(NAME test_isolate_config COMMAND test_isolate_config)

