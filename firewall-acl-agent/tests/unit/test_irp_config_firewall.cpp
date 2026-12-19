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
#include <initializer_list>
#include <sstream>
#include <vector>
#include <string>
#include <unistd.h>

using namespace mldefender::firewall;
using argus::irp::Decision;
namespace fs = std::filesystem;

namespace {

bool hay(const std::vector<std::string>& v, const std::string& trozo) {
    return std::any_of(v.begin(), v.end(), [&](const std::string& l) { return l.find(trozo) != std::string::npos; });
}

// parse_irp con un registro propio; si se pide, lo que escribió y su resumen [CONFIG-REGISTRO-D359]
IrpConfig leer_irp(const std::string& ruta, std::string* log = nullptr) {
    std::ostringstream os;
    argus::config_log::Registro reg("firewall-acl-agent", os);
    auto c = ConfigLoader::parse_irp(ruta, reg);
    reg.escribir_resumen();
    if (log != nullptr) *log = os.str();
    return c;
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
    ASSERT_NO_THROW(c = leer_irp(p));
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
    ASSERT_NO_THROW(c = leer_irp(p));
    EXPECT_FALSE(c.auto_isolate);
    ASSERT_EQ(c.avisos.size(), 1u);
    EXPECT_NE(c.avisos[0].find("no se pudo leer"), std::string::npos);
}

TEST_F(IrpFirewallTest, SinAutoIsolateEsFalseYSeDice) {
    const std::string p = escribir("sin_auto.json", R"({"isolate_interface": "eth1"})");
    IrpConfig c;
    std::string log;
    ASSERT_NO_THROW(c = leer_irp(p, &log));
    EXPECT_FALSE(c.auto_isolate);
    EXPECT_EQ(c.isolate_interface, "eth1");
    EXPECT_NE(log.find("[CONFIG-DEFAULT] comp=firewall-acl-agent campo=isolate.auto_isolate valor=false origen=defecto "
                       "motivo=ausente "), std::string::npos) << log;
    EXPECT_NE(log.find("[CONFIG-RESUMEN] comp=firewall-acl-agent defectos=15 avisos=0 "), std::string::npos) << log;
    EXPECT_TRUE(hay(c.avisos, "campos con su defecto"));
}

// (2) valida: lo que antes entraba sin mirar y acababa en el argv de argus-network-isolate
TEST_F(IrpFirewallTest, InterfazMaliciosaNoLlega) {
    const std::string p = escribir("malicioso.json",
        R"({"auto_isolate": true, "isolate_interface": "eth1;reboot", "threat_score_threshold": 7,
            "auto_isolate_event_types": ["ransomware", "rm -rf /"]})");
    const auto c = leer_irp(p);
    EXPECT_TRUE(c.isolate_interface.empty());
    EXPECT_FLOAT_EQ(c.threat_score_threshold, 0.95f);
    EXPECT_EQ(c.auto_isolate_event_types, std::vector<std::string>{"ransomware"});
    EXPECT_TRUE(hay(c.avisos, "auto_isolate=true sin isolate_interface"));
}

// (3) el fichero del repo
TEST_F(IrpFirewallTest, ConfigDelRepo) {
    std::string log;
    const auto c = leer_irp(ARGUS_ISOLATE_JSON, &log);
    EXPECT_FALSE(c.auto_isolate);  // DEBT-IRP-AUTOISO-FALSE-001
    EXPECT_EQ(c.isolate_interface, "eth1");
    EXPECT_FLOAT_EQ(c.threat_score_threshold, 0.95f);
    EXPECT_EQ(c.auto_isolate_event_types, (std::vector<std::string>{"ransomware", "lateral_movement", "c2_beacon"}));
    EXPECT_TRUE(c.avisos.empty());
    EXPECT_EQ(std::count(log.begin(), log.end(), '\n'), 16) << log;
    EXPECT_EQ(log.find("[CONFIG-"), std::string::npos) << log;  // ni defectos, ni avisos, ni resumen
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

// ── [RUTA-CONFIG-D356] irp.isolate_json y los bloques obsoletos (DEBT-LAB-RUNTIME-STANDARD-001, parte c1) ───────────
// La ruta de isolate.json sale del JSON del firewall (antes, fija en el código). Cada caso, con la línea clave=valor
// que deja en el log (argus/config_log.hpp). Predicciones escritas antes de compilar.
namespace {
Json::Value raiz_irp(const Json::Value& isolate_json) {
    Json::Value r(Json::objectValue);
    r["irp"] = Json::Value(Json::objectValue);
    r["irp"]["isolate_json"] = isolate_json;
    return r;
}
std::string ruta_y_log(const Json::Value& raiz, std::string& log) {
    std::ostringstream os;
    argus::config_log::Registro reg("firewall-acl-agent", os);
    const std::string r = ConfigLoader::leer_ruta_isolate(raiz, reg);
    log = os.str();
    return r;
}
// el log es una única línea, con salto final, que empieza por la etiqueta y lleva cada trozo
bool una_linea(const std::string& log, const std::string& etiqueta, std::initializer_list<const char*> trozos) {
    if (log.empty() || log.back() != '\n' || log.find('\n') != log.size() - 1) return false;
    if (log.rfind(etiqueta + " comp=firewall-acl-agent campo=irp.isolate_json ", 0) != 0) return false;
    for (const char* t : trozos) if (log.find(t) == std::string::npos) return false;
    return true;
}
}  // namespace

TEST(RutaIsolate, DelJsonSiVale) {
    std::string log;
    EXPECT_EQ(ruta_y_log(raiz_irp("/etc/ml-defender/otra-planta/isolate.json"), log),
              "/etc/ml-defender/otra-planta/isolate.json");
    EXPECT_TRUE(una_linea(log, "[CONFIG]", {"valor=/etc/ml-defender/otra-planta/isolate.json", "origen=json",
                                            "id=CFG_JSON"})) << log;
    EXPECT_EQ(log.find("motivo="), std::string::npos) << log;
    // normalizada: lo que se aplica es lo que se dice
    EXPECT_EQ(ruta_y_log(raiz_irp("/etc/ml-defender//a/./b/../isolate.json"), log), "/etc/ml-defender/a/isolate.json");
    EXPECT_TRUE(una_linea(log, "[CONFIG]", {"valor=/etc/ml-defender/a/isolate.json"})) << log;
}

TEST(RutaIsolate, DefectoConSuMotivo) {
    const std::string d = kRutaIsolateDefecto;
    struct Caso { Json::Value raiz; const char* motivo; const char* id; };
    Json::Value sin_irp(Json::objectValue);
    Json::Value irp_no_objeto(Json::objectValue);
    irp_no_objeto["irp"] = "isolate.json";
    Json::Value irp_sin_campo(Json::objectValue);
    irp_sin_campo["irp"] = Json::Value(Json::objectValue);
    const std::vector<Caso> casos = {
        {sin_irp, "motivo=ausente", "id=CFG_DEFECTO_AUSENTE"},
        {irp_no_objeto, "motivo=ausente", "id=CFG_DEFECTO_AUSENTE"},
        {irp_sin_campo, "motivo=ausente", "id=CFG_DEFECTO_AUSENTE"},
        {Json::Value(Json::nullValue), "motivo=ausente", "id=CFG_DEFECTO_AUSENTE"},
        {raiz_irp(42), "motivo=tipo", "id=CFG_DEFECTO_TIPO"},
        {raiz_irp(Json::Value(Json::arrayValue)), "motivo=tipo", "id=CFG_DEFECTO_TIPO"},
        {raiz_irp(""), "motivo=vacio", "id=CFG_DEFECTO_VACIO"},
        {raiz_irp("/tmp/isolate.json"), "motivo=prefijo", "id=CFG_DEFECTO_PREFIJO"},
        {raiz_irp("isolate.json"), "motivo=prefijo", "id=CFG_DEFECTO_PREFIJO"},
        {raiz_irp("/etc/ml-defender/../shadow"), "motivo=prefijo", "id=CFG_DEFECTO_PREFIJO"},
        {raiz_irp("/etc/ml-defenderX/isolate.json"), "motivo=prefijo", "id=CFG_DEFECTO_PREFIJO"},
    };
    for (const auto& c : casos) {
        std::string log;
        EXPECT_EQ(ruta_y_log(c.raiz, log), d) << c.motivo;
        EXPECT_TRUE(una_linea(log, "[CONFIG-DEFAULT]", {("valor=" + d).c_str(), "origen=defecto", c.motivo, c.id}))
            << log;
    }
}

TEST(RutaIsolate, ElDefectoEsElDelJsonDelRepo) {
    // el defecto del código y el valor que trae config/firewall.json, iguales (regla DAY308)
    std::ifstream f(FIREWALL_JSON);
    ASSERT_TRUE(f.good()) << FIREWALL_JSON;
    Json::Value raiz;
    Json::CharReaderBuilder b;
    std::string err;
    ASSERT_TRUE(Json::parseFromStream(b, f, &raiz, &err)) << err;
    std::string log;
    EXPECT_EQ(ruta_y_log(raiz, log), std::string(kRutaIsolateDefecto));
    EXPECT_TRUE(una_linea(log, "[CONFIG]", {"origen=json"})) << log;
    EXPECT_TRUE(raiz["irp"].isMember("_comment_isolate_json"));
}

TEST(RutaIsolate, ObsoletosSeAvisan) {
    Json::Value raiz(Json::objectValue);
    std::ostringstream os;
    argus::config_log::Registro reg("firewall-acl-agent", os);
    ConfigLoader::avisar_obsoletos(raiz, reg);
    EXPECT_EQ(os.str(), "");  // sin alerting, nada (la lista entera la prueba test_config_retirados [CONFIG-RETIRADOS-D361])
    raiz["alerting"] = Json::Value(Json::objectValue);
    raiz["alerting"]["enabled"] = false;
    ConfigLoader::avisar_obsoletos(raiz, reg);
    const std::string l = os.str();
    EXPECT_EQ(l.rfind("[CONFIG-OBSOLETO] comp=firewall-acl-agent campo=alerting ", 0), 0u) << l;
    EXPECT_NE(l.find(" motivo=sin_uso "), std::string::npos) << l;
    EXPECT_NE(l.find("abre una PR"), std::string::npos) << l;  // [CONFIG-RETIRADOS-D361] alerting salió del JSON
    EXPECT_EQ(l.find('\n'), l.size() - 1) << l;
    EXPECT_EQ(reg.resumen(), "");  // un obsoleto no cambia nada: no se repite
}
