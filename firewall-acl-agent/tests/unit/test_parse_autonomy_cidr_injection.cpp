// test_parse_autonomy_cidr_injection.cpp — DAY190 · DEBT-AUTONOMY-REACTOR-CWE78-001
// Test de ATAQUE de integración: un CIDR malicioso en firewall.json["autonomy"] NUNCA llega a autonomy_reactor
// (iptables -s <cidr>; por system() hasta DAY347, hoy por execv sin shell).
// [CONFIG-ARRANQUE-D361] (decisión de Alonso DAY361): ConfigLoader::parse_autonomy ya no lanza. Si whitelist_cidrs falta,
// no es una lista, está vacía o UN solo elemento no es un CIDR, se aplica la lista ENTERA por defecto (las tres redes
// privadas) con [CONFIG-DEFAULT] y su motivo; nunca a medias ni con el valor malo. Predicciones escritas antes de compilar.
#include <gtest/gtest.h>
#include <json/json.h>
#include "firewall/config_loader.hpp"

#include <sstream>
#include <string>
#include <vector>

using mldefender::firewall::ConfigLoader;
using mldefender::firewall::kWhitelistCidrsDefecto;

namespace {
Json::Value autonomy_with(const std::vector<std::string>& cidrs) {
    Json::Value j;
    j["whitelist_cidrs"] = Json::Value(Json::arrayValue);
    for (const auto& c : cidrs) j["whitelist_cidrs"].append(c);
    return j;
}

struct Lectura {
    std::vector<std::string> cidrs;
    std::string log;
};
Lectura leer(const Json::Value& j) {
    std::ostringstream os;
    argus::config_log::Registro reg("firewall-acl-agent", os);
    Lectura l;
    EXPECT_NO_THROW(l.cidrs = ConfigLoader::parse_autonomy(j, reg).whitelist_cidrs);
    l.log = os.str();
    return l;
}
// El ataque no pasa: se aplica la lista entera por defecto, con su motivo, y el texto malo no está en lo aplicado.
void defecto(const Json::Value& j, const std::string& motivo, const std::string& malo = "") {
    const auto l = leer(j);
    EXPECT_EQ(l.cidrs, kWhitelistCidrsDefecto);
    EXPECT_NE(l.log.find("[CONFIG-DEFAULT] comp=firewall-acl-agent campo=autonomy.whitelist_cidrs "
                         "valor=[10.0.0.0/8,172.16.0.0/12,192.168.0.0/16] origen=defecto motivo=" + motivo + " "),
              std::string::npos) << l.log;
    for (const auto& c : l.cidrs) EXPECT_TRUE(malo.empty() || c.find(malo) == std::string::npos) << c;
}
}  // namespace

// ATAQUE-1: separador de comando ';' — aunque el otro CIDR sea bueno, la lista entera toma el defecto
TEST(ParseAutonomyCidrInjection, RejectsSemicolonCommandChain) {
    defecto(autonomy_with({"10.0.0.0/8", "1.2.3.0/24; iptables -F"}), "formato", "iptables");
}

// ATAQUE-2: bypass histórico por newline
TEST(ParseAutonomyCidrInjection, RejectsNewlineInjection) {
    defecto(autonomy_with({"1.2.3.4/24\nadd evil 6.6.6.6"}), "formato", "evil");
}

// ATAQUE-3: sustitución de comando
TEST(ParseAutonomyCidrInjection, RejectsCommandSubstitution) {
    defecto(autonomy_with({"$(reboot)"}), "formato", "reboot");
}

// Sin el campo, de otro tipo, vacía o con un elemento que no es texto
TEST(ParseAutonomyCidrInjection, DefectoSiFaltaONoVale) {
    defecto(Json::Value(Json::objectValue), "ausente");
    Json::Value t;
    t["whitelist_cidrs"] = "10.0.0.0/8";
    defecto(t, "tipo");
    defecto(autonomy_with({}), "formato");
    Json::Value n = autonomy_with({"10.0.0.0/8"});
    n["whitelist_cidrs"].append(8);
    defecto(n, "formato");
}

// CONTROL: config legítima se aplica tal cual (no rompimos el camino feliz)
TEST(ParseAutonomyCidrInjection, AcceptsLegitimateCidrs) {
    const auto l = leer(autonomy_with({"10.1.0.0/16", "fd00::/8"}));
    EXPECT_EQ(l.cidrs, (std::vector<std::string>{"10.1.0.0/16", "fd00::/8"}));
    EXPECT_NE(l.log.find("[CONFIG] comp=firewall-acl-agent campo=autonomy.whitelist_cidrs valor=[10.1.0.0/16,fd00::/8] origen=json "),
              std::string::npos) << l.log;
}
