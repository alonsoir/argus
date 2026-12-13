// test_irp_config_firewall.cpp — [IRP-CARGADOR-D355] DEBT-IRP-ISOLATE-CONFIG-UN-CARGADOR-001
// El firewall lee isolate.json con el cargador común (common/include/argus/irp_config.hpp) y decide con
// argus::irp::decidir. Desde DAY154 (f27f3f9c) ningún test probaba parse_irp ni should_auto_isolate.
// Comprueba: (1) parse_irp no lanza nunca (regla DAY291) y sin fichero deja auto_isolate=false y un [IRP-AVISO];
// (2) valida (una interfaz maliciosa no llega al execv); (3) con config/isolate.json, los valores del fichero y
// ningún aviso; (4) BatchProcessor: sin interfaz, check_auto_isolate no lanza nada, devuelve SIN_INTERFAZ y cuenta;
// (5) el umbral, en float: 0.95 aísla con 0.95 exacto. Sin root: IPSetWrapper en dry_run; nunca se llega a AISLAR
// dentro de check_auto_isolate (haría fork+execv).
#include <gtest/gtest.h>
#include "firewall/batch_processor.hpp"
#include "firewall/config_loader.hpp"
#include "firewall/ipset_wrapper.hpp"
#include <algorithm>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <string>
#include <unistd.h>

using namespace mldefender::firewall;
using argus::irp::Decision;
namespace fs = std::filesystem;

namespace {

bool hay(const std::vector<std::string>& v, const std::string& trozo) {
    return std::any_of(v.begin(), v.end(), [&](const std::string& l) { return l.find(trozo) != std::string::npos; });
}

class IrpFirewallTest : public ::testing::Test {
protected:
    void SetUp() override {
        dir_ = fs::temp_directory_path() / ("argus_test_irp_fw_" + std::to_string(::getpid()));
        fs::create_directories(dir_);
        ipset_ = std::make_unique<IPSetWrapper>();
        ipset_->set_dry_run(true);  // nunca tocamos el kernel en estos tests
        processor_ = std::make_unique<BatchProcessor>(*ipset_);
    }
    void TearDown() override {
        std::error_code ec;
        fs::remove_all(dir_, ec);
    }
    std::string escribir(const std::string& nombre, const std::string& contenido) {
        const std::string p = (dir_ / nombre).string();
        std::ofstream(p) << contenido;
        return p;
    }
    static protobuf::Detection deteccion(protobuf::DetectionType t, float confianza) {
        protobuf::Detection d;
        d.set_src_ip("198.51.100.7");  // TEST-NET-2
        d.set_type(t);
        d.set_confidence(confianza);
        return d;
    }
    static IrpConfig activo(const std::string& interfaz) {
        IrpConfig c;
        c.auto_isolate = true;
        c.threat_score_threshold = static_cast<float>(0.95);
        c.auto_isolate_event_types = {"ransomware", "c2_beacon"};
        c.isolate_interface = interfaz;
        c.isolate_binary_path = "/nonexistent/argus-network-isolate";  // por si acaso: execv fallaría
        return c;
    }
    fs::path dir_;
    std::unique_ptr<IPSetWrapper> ipset_;
    std::unique_ptr<BatchProcessor> processor_;
};

}  // namespace

// (1) parse_irp no lanza nunca
TEST_F(IrpFirewallTest, SinFicheroArrancaSinAislamientoYAvisa) {
    const std::string p = (dir_ / "no_existe.json").string();
    IrpConfig c;
    ASSERT_NO_THROW(c = ConfigLoader::parse_irp(p));
    EXPECT_FALSE(c.auto_isolate);
    EXPECT_TRUE(c.isolate_interface.empty());
    EXPECT_TRUE(c.auto_isolate_event_types.empty());
    EXPECT_EQ(c.isolate_config_path, p);
    ASSERT_EQ(c.avisos.size(), 1u);
    EXPECT_NE(c.avisos[0].find("no se pudo leer"), std::string::npos);
}

TEST_F(IrpFirewallTest, JsonRotoArrancaSinAislamientoYAvisa) {
    const std::string p = escribir("roto.json", "{\"auto_isolate\": tru");
    IrpConfig c;
    ASSERT_NO_THROW(c = ConfigLoader::parse_irp(p));
    EXPECT_FALSE(c.auto_isolate);
    ASSERT_EQ(c.avisos.size(), 1u);
    EXPECT_NE(c.avisos[0].find("no se pudo leer"), std::string::npos);
}

TEST_F(IrpFirewallTest, SinAutoIsolateEsFalseYSeDice) {
    const std::string p = escribir("sin_auto.json", R"({"isolate_interface": "eth1"})");
    IrpConfig c;
    ASSERT_NO_THROW(c = ConfigLoader::parse_irp(p));
    EXPECT_FALSE(c.auto_isolate);
    EXPECT_EQ(c.isolate_interface, "eth1");
    EXPECT_TRUE(hay(c.informe, "[CONFIG-DEFAULT] auto_isolate"));
    EXPECT_TRUE(hay(c.avisos, "campos con su defecto"));
}

// (2) valida: lo que antes entraba sin mirar y acababa en el argv de argus-network-isolate
TEST_F(IrpFirewallTest, InterfazMaliciosaNoLlega) {
    const std::string p = escribir("malicioso.json",
        R"({"auto_isolate": true, "isolate_interface": "eth1;reboot", "threat_score_threshold": 7,
            "auto_isolate_event_types": ["ransomware", "rm -rf /"]})");
    const auto c = ConfigLoader::parse_irp(p);
    EXPECT_TRUE(c.isolate_interface.empty());
    EXPECT_FLOAT_EQ(c.threat_score_threshold, 0.95f);
    EXPECT_EQ(c.auto_isolate_event_types, std::vector<std::string>{"ransomware"});
    EXPECT_TRUE(hay(c.avisos, "auto_isolate=true sin isolate_interface"));
}

// (3) el fichero del repo
TEST_F(IrpFirewallTest, ConfigDelRepo) {
    const auto c = ConfigLoader::parse_irp(ARGUS_ISOLATE_JSON);
    EXPECT_FALSE(c.auto_isolate);  // DEBT-IRP-AUTOISO-FALSE-001
    EXPECT_EQ(c.isolate_interface, "eth1");
    EXPECT_FLOAT_EQ(c.threat_score_threshold, 0.95f);
    EXPECT_EQ(c.auto_isolate_event_types, (std::vector<std::string>{"ransomware", "lateral_movement", "c2_beacon"}));
    EXPECT_TRUE(c.avisos.empty());
    EXPECT_FALSE(hay(c.informe, "[CONFIG-DEFAULT]"));
}

// (4) BatchProcessor sin interfaz: no lanza, devuelve SIN_INTERFAZ y cuenta
TEST_F(IrpFirewallTest, SinInterfazNoLanzaYCuenta) {
    processor_->set_irp_config(activo(""));
    const auto d = deteccion(protobuf::DetectionType::DETECTION_RANSOMWARE, 0.99f);
    EXPECT_FALSE(processor_->should_auto_isolate(d));
    EXPECT_EQ(processor_->decision_irp(d), Decision::SIN_INTERFAZ);
    EXPECT_EQ(processor_->irp_no_lanzados_sin_interfaz(), 0u);
    EXPECT_EQ(processor_->check_auto_isolate(d), Decision::SIN_INTERFAZ);
    EXPECT_EQ(processor_->check_auto_isolate(d), Decision::SIN_INTERFAZ);
    EXPECT_EQ(processor_->irp_no_lanzados_sin_interfaz(), 2u);
}

TEST_F(IrpFirewallTest, NoCuentaLoQueNoTocabaAislar) {
    processor_->set_irp_config(activo(""));
    EXPECT_EQ(processor_->check_auto_isolate(deteccion(protobuf::DetectionType::DETECTION_DDOS, 0.99f)),
              Decision::TIPO_NO_ACTIVO);
    EXPECT_EQ(processor_->check_auto_isolate(deteccion(protobuf::DetectionType::DETECTION_INTERNAL_THREAT, 0.99f)),
              Decision::TIPO_NO_ACTIVO);  // lateral_movement no está en la lista de activo()
    EXPECT_EQ(processor_->check_auto_isolate(deteccion(protobuf::DetectionType::DETECTION_RANSOMWARE, 0.5f)),
              Decision::BAJO_UMBRAL);
    EXPECT_EQ(processor_->irp_no_lanzados_sin_interfaz(), 0u);
}

TEST_F(IrpFirewallTest, DesactivadoNoHaceNada) {
    auto c = activo("");
    c.auto_isolate = false;
    processor_->set_irp_config(c);
    EXPECT_EQ(processor_->check_auto_isolate(deteccion(protobuf::DetectionType::DETECTION_RANSOMWARE, 1.0f)),
              Decision::NO_ACTIVADO);
    EXPECT_EQ(processor_->irp_no_lanzados_sin_interfaz(), 0u);
}

// (5) con interfaz, la decisión es AISLAR (sin llamar a check_auto_isolate: haría fork+execv); umbral en float
TEST_F(IrpFirewallTest, ConInterfazAislaConElUmbralExacto) {
    processor_->set_irp_config(activo("eth1"));
    const float u = static_cast<float>(0.95);
    EXPECT_EQ(processor_->decision_irp(deteccion(protobuf::DetectionType::DETECTION_RANSOMWARE, u)), Decision::AISLAR);
    EXPECT_TRUE(processor_->should_auto_isolate(deteccion(protobuf::DetectionType::DETECTION_SUSPICIOUS_TRAFFIC, u)));
    EXPECT_EQ(processor_->decision_irp(deteccion(protobuf::DetectionType::DETECTION_RANSOMWARE,
                                                 std::nextafter(u, 0.0f))),
              Decision::BAJO_UMBRAL);
}
