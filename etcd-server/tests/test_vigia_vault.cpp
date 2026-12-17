// etcd-server/tests/test_vigia_vault.cpp — [VAULT-VIGIA-D358] la decisión del bucle del etcd-server sobre Vault. Sin red.
#include "etcd_server/vigia_vault.hpp"
#include <gtest/gtest.h>

using argus::vigia::Accion;
using argus::vigia::decidir;
using M = ml_defender::OperationalMode;

TEST(VigiaVault, CaeYVuelve) {
    EXPECT_EQ(decidir(M::NORMAL, true, M::NORMAL, 9999, 300), Accion::Nada);
    EXPECT_EQ(decidir(M::NORMAL, false, M::AUTONOMOUS, 0, 300), Accion::Entrar);
    EXPECT_EQ(decidir(M::AUTONOMOUS, false, M::AUTONOMOUS, 0, 300), Accion::Nada);
    EXPECT_EQ(decidir(M::AUTONOMOUS, true, M::NORMAL, 0, 300), Accion::Salir);
}

// Arranque con AUTONOMOUS guardado en disco y Vault ya bien: antes se quedaba en AUTONOMOUS (miraba el resultado anterior)
TEST(VigiaVault, EstadoGuardadoConVaultBienSale) {
    EXPECT_EQ(decidir(M::AUTONOMOUS, true, M::NORMAL, 30, 300), Accion::Salir);
}

TEST(VigiaVault, RepiteElAviso) {
    EXPECT_EQ(decidir(M::AUTONOMOUS, false, M::AUTONOMOUS, 299, 300), Accion::Nada);
    EXPECT_EQ(decidir(M::AUTONOMOUS, false, M::AUTONOMOUS, 300, 300), Accion::Avisar);
    EXPECT_EQ(decidir(M::DEGRADED, true, M::DEGRADED, 300, 300), Accion::Avisar);
}

TEST(VigiaVault, DerivacionFallidaDegradaYEsTerminal) {
    EXPECT_EQ(decidir(M::NORMAL, false, M::DEGRADED, 0, 300), Accion::Degradar);
    EXPECT_EQ(decidir(M::AUTONOMOUS, false, M::DEGRADED, 0, 300), Accion::Degradar);
    EXPECT_EQ(decidir(M::DEGRADED, true, M::DEGRADED, 0, 300), Accion::Nada);
}
