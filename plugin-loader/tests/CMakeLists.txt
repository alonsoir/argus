# ============================================================================
# plugin-loader/tests/CMakeLists.txt — TEST-PLUGIN-INVOKE-1 (DAY 102)
# [PLUGIN-LOADER-TESTS-D368] Lo activa plugin-loader-build (-DBUILD_TESTS=ON). Enlaza la biblioteca que se está compilando, no
# la de /usr/local: en una VM nueva aún no está instalada y el test se omitía con un WARNING.
# ============================================================================
add_executable(test_invoke_all test_invoke_all.cpp)
target_link_libraries(test_invoke_all PRIVATE plugin_loader)
target_compile_options(test_invoke_all PRIVATE -Wall -Wextra -Wpedantic -UNDEBUG)  # assert() vivo en Release (regla DAY144)
add_test(NAME TEST-PLUGIN-INVOKE-1 COMMAND test_invoke_all)
set_tests_properties(TEST-PLUGIN-INVOKE-1 PROPERTIES TIMEOUT 30)
