// test_config_loader_setname.cpp
//
// ACCEPTANCE TEST — H-2: set_name llega a ipset como argumento (ipset_wrapper.cpp) y el agente corre como root. Un
// set_name que no encaja en la allow-list estricta de ipset ([A-Za-z0-9_-]{1,31}, sin '-' inicial) NUNCA se aplica.
// [CONFIG-ARRANQUE-D361] (decisión de Alonso DAY361): ya no impide arrancar. En ipsets.blacklist se aplica el nombre por
// defecto con [CONFIG-DEFAULT] y el agente bloquea igual; otro ipset con un nombre que no vale no se crea, con
// [CONFIG-AVISO]. El cargador de verdad (load_from_file) con un JSON mínimo en un directorio temporal.
// Authors: Alonso Isidoro Roman + Claude (Anthropic).

#include <gtest/gtest.h>
#include "firewall/config_loader.hpp"

#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>

using mldefender::firewall::ConfigLoader;
using mldefender::firewall::FirewallAgentConfig;

namespace {

const std::string kDefecto = "ml_defender_blacklist_test";

struct Carga {
    FirewallAgentConfig c;
    std::string log;
};

// Carga {"ipsets": ipsets} y nada más: lo demás, sus defectos.
Carga cargar(const Json::Value& ipsets) {
    Json::Value raiz(Json::objectValue);
    raiz["ipsets"] = ipsets;
    char dir[] = "/tmp/test_setname_XXXXXX";
    EXPECT_NE(mkdtemp(dir), nullptr);
    const std::string d = dir;
    { std::ofstream(d + "/firewall.json") << raiz; }
    Carga r;
    std::ostringstream todo;
    auto* o = std::cout.rdbuf(todo.rdbuf());
    auto* e = std::cerr.rdbuf(todo.rdbuf());
    try {
        r.c = ConfigLoader::load_from_file(d + "/firewall.json", d + "/");
    } catch (const std::exception& ex) {
        ADD_FAILURE() << "lanzó: " << ex.what();
    }
    std::cout.rdbuf(o);
    std::cerr.rdbuf(e);
    std::filesystem::remove_all(d);
    r.log = todo.str();
    return r;
}

// El nombre que se aplica a blacklist con este set_name en el JSON.
Carga con_nombre(const std::string& set_name) {
    Json::Value ipsets(Json::objectValue);
    ipsets["blacklist"]["set_name"] = set_name;
    return cargar(ipsets);
}

bool rechazado(const std::string& set_name) {
    const auto r = con_nombre(set_name);
    return r.c.ipsets.at("blacklist").set_name == kDefecto &&
           r.log.find("[CONFIG-DEFAULT] comp=firewall-acl-agent campo=ipsets.blacklist.set_name valor=" + kDefecto +
                      " origen=defecto motivo=formato ") != std::string::npos;
}

bool aplicado(const std::string& set_name) {
    const auto r = con_nombre(set_name);
    return r.c.ipsets.at("blacklist").set_name == set_name &&
           r.log.find("[CONFIG] comp=firewall-acl-agent campo=ipsets.blacklist.set_name ") != std::string::npos;
}

}  // namespace

// GREEN: nombres legitimos se aplican.
TEST(ConfigLoaderSetName, AcceptsValidNames) {
    EXPECT_TRUE(aplicado("blacklist"));
    EXPECT_TRUE(aplicado("ml_defender_blacklist_lab"));
    EXPECT_TRUE(aplicado("argus-v1_2025"));
}

// RED: inyeccion de comando clasica (separador de shell): nunca se aplica.
TEST(ConfigLoaderSetName, RejectsCommandSeparator) {
    EXPECT_TRUE(rechazado("blacklist; rm -rf /"));
    EXPECT_TRUE(rechazado("x$(reboot)"));
    EXPECT_TRUE(rechazado("a`id`"));
    EXPECT_TRUE(rechazado("a && curl evil"));
}

// RED: espacios y metacaracteres de shell.
TEST(ConfigLoaderSetName, RejectsShellMetacharacters) {
    EXPECT_TRUE(rechazado("set name"));
    EXPECT_TRUE(rechazado("set|name"));
    EXPECT_TRUE(rechazado("set>name"));
}

// RED: vacio y exceso de longitud (limite real de ipset = 31).
TEST(ConfigLoaderSetName, RejectsEmptyAndTooLong) {
    EXPECT_TRUE(rechazado(""));
    EXPECT_TRUE(rechazado(std::string(32, 'a')));
    // 31 chars es el limite -> se aplica.
    EXPECT_TRUE(aplicado(std::string(31, 'a')));
}

// RED: CWE-88 — guion inicial se interpreta como flag de ipset.
TEST(ConfigLoaderSetName, RejectsLeadingDash) {
    EXPECT_TRUE(rechazado("-X"));
    EXPECT_TRUE(rechazado("-exist"));
}

// RED: newline (defensa explícita, no incidental).
TEST(ConfigLoaderSetName, RejectsNewline) {
    EXPECT_TRUE(rechazado("x\nadd evil 6.6.6.6"));
}

// RED: de otro tipo (un número) tampoco se aplica.
TEST(ConfigLoaderSetName, RejectsNonString) {
    Json::Value ipsets(Json::objectValue);
    ipsets["blacklist"]["set_name"] = 7;
    const auto r = cargar(ipsets);
    EXPECT_EQ(r.c.ipsets.at("blacklist").set_name, kDefecto);
    EXPECT_NE(r.log.find("campo=ipsets.blacklist.set_name valor=" + kDefecto + " origen=defecto motivo=tipo "),
              std::string::npos) << r.log;
}

// Otro ipset con un nombre que no vale: no se crea, con [CONFIG-AVISO]; blacklist sigue.
TEST(ConfigLoaderSetName, OtroIpsetConNombreMaloNoSeCrea) {
    Json::Value ipsets(Json::objectValue);
    ipsets["blacklist"]["set_name"] = "ml_defender_blacklist_lab";
    ipsets["whitelist"]["set_name"] = "w; iptables -F";
    const auto r = cargar(ipsets);
    EXPECT_EQ(r.c.ipsets.count("whitelist"), 0u);
    EXPECT_EQ(r.c.ipsets.at("blacklist").set_name, "ml_defender_blacklist_lab");
    EXPECT_NE(r.log.find("[CONFIG-AVISO] comp=firewall-acl-agent campo=ipsets.whitelist.set_name "), std::string::npos) << r.log;
    EXPECT_NE(r.log.find("este ipset NO se crea"), std::string::npos) << r.log;
}
