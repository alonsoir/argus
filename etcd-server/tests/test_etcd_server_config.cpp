// etcd-server/tests/test_etcd_server_config.cpp — [ETCD-CONFIG-D312]
// Lector de etcd-server.json (server/secrets/heartbeat): JSON bueno, ausente, tipo, rango, reglas, obsoletos, y que
// el registro diga de dónde sale cada valor (clave=valor, [CONFIG-REGISTRO-D359]). Sin red ni ficheros.
#include "etcd_server/etcd_server_config.hpp"
#include <gtest/gtest.h>
#include <fstream>
#include <sstream>

using argus::etcdcfg::parse_etcd_server_config;
using json = nlohmann::json;

namespace {
json bueno() {
    return json::parse(R"({
      "server": {"host": "192.168.100.20", "port": 2379},
      "secrets": {"grace_period_seconds": 300, "default_key_length_bytes": 32, "min_rotation_interval_seconds": 600},
      "heartbeat": {"interval_seconds": 30, "timeout_multiplier": 3, "check_interval_seconds": 10},
      "autonomy": {"vault_check_seconds": 45, "notice_seconds": 120},
      "identity": {"component_id": "etcd-server", "keys_dir": "/etc/ml-defender/etcd-server"},
      "alerting": {"enabled": false, "providers": []}
    })");
}
struct Salida {
    std::ostringstream aviso, info;
    argus::config_log::Registro reg{"etcd-server", aviso};
};
const std::string kDef = "[CONFIG-DEFAULT] comp=etcd-server campo=";
}  // namespace

TEST(EtcdServerConfig, JsonBuenoTodoDelJson) {
    Salida o;
    auto r = parse_etcd_server_config(bueno(), o.reg, o.info);
    EXPECT_EQ(r.defectos, 0);
    EXPECT_EQ(r.obsoletos, 0);
    EXPECT_EQ(r.cfg.host, "192.168.100.20");
    EXPECT_EQ(r.cfg.port, 2379);
    EXPECT_EQ(r.cfg.min_rotation_interval_seconds, 600);
    EXPECT_EQ(o.aviso.str().find("[CONFIG-DEFAULT]"), std::string::npos) << o.aviso.str();
    EXPECT_NE(o.aviso.str().find("[CONFIG] comp=etcd-server campo=server.host valor=192.168.100.20 origen=json "), std::string::npos)
        << o.aviso.str();
    EXPECT_NE(o.info.str().find("[ETCD-CONFIG] server.host=192.168.100.20 server.port=2379 "), std::string::npos) << o.info.str();
    EXPECT_EQ(o.reg.resumen(), "");
}

TEST(EtcdServerConfig, VacioTodoDefectoYArranca) {
    Salida o;
    auto r = parse_etcd_server_config(json::object(), o.reg, o.info);
    EXPECT_EQ(r.defectos, 10);
    EXPECT_EQ(r.cfg.host, "0.0.0.0");
    EXPECT_EQ(r.cfg.port, 2379);
    EXPECT_EQ(r.cfg.grace_period_seconds, 300);
    EXPECT_EQ(r.cfg.heartbeat_check_interval_seconds, 10);
    EXPECT_NE(o.aviso.str().find(kDef + "server.port valor=2379 origen=defecto motivo=ausente id=CFG_DEFECTO_AUSENTE "
                                        "msg=\"falta en el JSON; formato: entero en [1024, 65535]; "),
              std::string::npos) << o.aviso.str();
    EXPECT_EQ(o.reg.defectos(), 10u);
}

TEST(EtcdServerConfig, RaizNoObjeto) {
    Salida o;
    auto r = parse_etcd_server_config(json::array(), o.reg, o.info);
    EXPECT_EQ(r.defectos, 10);
}

TEST(EtcdServerConfig, TiposEquivocados) {
    auto j = bueno();
    j["server"]["port"] = "2379";                     // cadena
    j["secrets"]["grace_period_seconds"] = 300.0;     // real
    j["heartbeat"]["timeout_multiplier"] = true;      // booleano
    j["server"]["host"] = 3232261140;                 // número, no cadena
    Salida o;
    auto r = parse_etcd_server_config(j, o.reg, o.info);
    EXPECT_EQ(r.defectos, 4);
    EXPECT_EQ(r.cfg.port, 2379);
    EXPECT_EQ(r.cfg.grace_period_seconds, 300);
    EXPECT_EQ(r.cfg.heartbeat_timeout_multiplier, 3);
    EXPECT_EQ(r.cfg.host, "0.0.0.0");
    EXPECT_NE(o.aviso.str().find(kDef + "server.port valor=2379 origen=defecto motivo=tipo "), std::string::npos) << o.aviso.str();
    EXPECT_NE(o.aviso.str().find(kDef + "secrets.grace_period_seconds valor=300 origen=defecto motivo=tipo "), std::string::npos);
}

TEST(EtcdServerConfig, IpMalFormada) {
    for (const char* mala : {"0.0.0", "256.1.1.1", "localhost", "", "::1"}) {
        auto j = bueno();
        j["server"]["host"] = mala;
        Salida o;
        auto r = parse_etcd_server_config(j, o.reg, o.info);
        EXPECT_EQ(r.cfg.host, "0.0.0.0") << mala;
        EXPECT_EQ(r.defectos, 1) << mala;
    }
}

TEST(EtcdServerConfig, FueraDeRango) {
    auto j = bueno();
    j["server"]["port"] = 80;                          // < 1024
    j["secrets"]["default_key_length_bytes"] = 16;     // < 32: HMAC-SHA256 con clave corta
    j["heartbeat"]["interval_seconds"] = -5;
    Salida o;
    auto r = parse_etcd_server_config(j, o.reg, o.info);
    EXPECT_EQ(r.defectos, 3);
    EXPECT_EQ(r.cfg.port, 2379);
    EXPECT_EQ(r.cfg.default_key_length_bytes, 32);
    EXPECT_EQ(r.cfg.heartbeat_interval_seconds, 30);
    EXPECT_NE(o.aviso.str().find(kDef + "secrets.default_key_length_bytes valor=32 origen=defecto motivo=rango id=CFG_DEFECTO_RANGO "
                                        "msg=\"valor no válido en el JSON: 16; formato: entero en [32, 64]"),
              std::string::npos) << o.aviso.str();
}

TEST(EtcdServerConfig, LimitesExactosValen) {
    auto j = bueno();
    j["server"]["port"] = 1024;
    j["secrets"]["default_key_length_bytes"] = 64;
    Salida o;
    auto r = parse_etcd_server_config(j, o.reg, o.info);
    EXPECT_EQ(r.defectos, 0) << o.aviso.str();
    EXPECT_EQ(r.cfg.port, 1024);
    EXPECT_EQ(r.cfg.default_key_length_bytes, 64);
}

TEST(EtcdServerConfig, ReglaRotacionMinimaContraGracia) {
    auto j = bueno();
    j["secrets"]["grace_period_seconds"] = 900;
    j["secrets"]["min_rotation_interval_seconds"] = 600;  // < gracia: las claves se acumularían
    Salida o;
    auto r = parse_etcd_server_config(j, o.reg, o.info);
    EXPECT_EQ(r.defectos, 2);  // los dos campos de la regla
    EXPECT_EQ(r.cfg.grace_period_seconds, 300);
    EXPECT_EQ(r.cfg.min_rotation_interval_seconds, 300);
    EXPECT_EQ(o.reg.resumen().rfind("[CONFIG-RESUMEN] comp=etcd-server defectos=2 avisos=0 "
                                    "campos=secrets.grace_period_seconds,secrets.min_rotation_interval_seconds ", 0), 0u);
    EXPECT_NE(o.aviso.str().find(kDef + "secrets.grace_period_seconds valor=300 origen=defecto motivo=regla "), std::string::npos)
        << o.aviso.str();
    EXPECT_EQ(o.aviso.str().find("campo=secrets.grace_period_seconds valor=900"), std::string::npos);  // se dice una sola vez
}

TEST(EtcdServerConfig, ReglaLatidos) {
    auto j = bueno();
    j["heartbeat"]["interval_seconds"] = 5;
    j["heartbeat"]["timeout_multiplier"] = 2;
    j["heartbeat"]["check_interval_seconds"] = 60;  // > 5 * 2: un muerto pasaría sin detectarse
    Salida o;
    auto r = parse_etcd_server_config(j, o.reg, o.info);
    EXPECT_EQ(r.defectos, 3);  // los tres campos de la regla
    EXPECT_EQ(r.cfg.heartbeat_interval_seconds, 30);
    EXPECT_EQ(r.cfg.heartbeat_timeout_multiplier, 3);
    EXPECT_EQ(r.cfg.heartbeat_check_interval_seconds, 10);
}

TEST(EtcdServerConfig, ObsoletosAvisanYNoCuentanComoDefecto) {
    auto j = bueno();
    j["server"]["worker_threads"] = 4;
    j["secrets"]["rotation_interval_hours"] = 168;
    j["secrets"]["storage"] = json::object();
    j["heartbeat"]["enabled"] = true;
    j["auto_restart"] = json::object();
    j["security"] = json::object();
    Salida o;
    auto r = parse_etcd_server_config(j, o.reg, o.info);
    EXPECT_EQ(r.defectos, 0);
    EXPECT_EQ(r.obsoletos, 6);
    EXPECT_NE(o.aviso.str().find("[CONFIG-OBSOLETO] comp=etcd-server campo=auto_restart "), std::string::npos) << o.aviso.str();
    EXPECT_NE(o.aviso.str().find("[CONFIG-OBSOLETO] comp=etcd-server campo=secrets.rotation_interval_hours "), std::string::npos);
}

TEST(EtcdServerConfig, BloqueQueNoEsObjeto) {
    auto j = bueno();
    j["heartbeat"] = 30;
    Salida o;
    auto r = parse_etcd_server_config(j, o.reg, o.info);
    EXPECT_EQ(r.defectos, 3);
    EXPECT_NE(o.aviso.str().find(kDef + "heartbeat.interval_seconds valor=30 origen=defecto motivo=ausente "), std::string::npos);
}

// [VAULT-VIGIA-D358] autonomy: cada cuánto se pregunta a Vault y cada cuánto se repite el aviso
TEST(EtcdServerConfig, AutonomiaDelJson) {
    Salida o;
    auto r = parse_etcd_server_config(bueno(), o.reg, o.info);
    EXPECT_EQ(r.cfg.vault_check_seconds, 45);
    EXPECT_EQ(r.cfg.autonomy_notice_seconds, 120);
    EXPECT_NE(o.info.str().find("autonomy.vault_check_seconds=45 autonomy.notice_seconds=120"), std::string::npos) << o.info.str();
}

TEST(EtcdServerConfig, AutonomiaCeroYFueraDeRangoAvisanYVanADefecto) {
    for (int malo : {0, -1, 4, 3601}) {
        auto j = bueno();
        j["autonomy"]["vault_check_seconds"] = malo;
        j["autonomy"]["notice_seconds"] = malo;
        Salida o;
        auto r = parse_etcd_server_config(j, o.reg, o.info);
        EXPECT_EQ(r.defectos, 2) << malo;
        EXPECT_EQ(r.cfg.vault_check_seconds, 30) << malo;
        EXPECT_EQ(r.cfg.autonomy_notice_seconds, 300) << malo;
        EXPECT_NE(o.aviso.str().find(kDef + "autonomy.vault_check_seconds valor=30 origen=defecto motivo=rango "), std::string::npos)
            << o.aviso.str();
        EXPECT_NE(o.aviso.str().find("valor no válido en el JSON: " + std::to_string(malo) + "; formato: entero en [10, 3600];"), std::string::npos)
            << o.aviso.str();
    }
    for (auto [v, a] : {std::pair{5, 10}, std::pair{3600, 3600}}) {  // los límites valen
        auto j = bueno();
        j["autonomy"] = {{"vault_check_seconds", v}, {"notice_seconds", a}};
        Salida o;
        EXPECT_EQ(parse_etcd_server_config(j, o.reg, o.info).defectos, 0) << o.aviso.str();
    }
}

TEST(EtcdServerConfig, LosJsonDelRepoTraenTodosLosCampos) {
    for (const char* f : {"/etcd-server.json", "/etcd-server.smoke-enterprise.json"}) {
        std::ifstream is(std::string(ETCD_SERVER_CONFIG_DIR) + f);
        ASSERT_TRUE(is) << f;
        Salida o;
        auto r = parse_etcd_server_config(json::parse(is), o.reg, o.info);
        EXPECT_EQ(r.defectos, 0) << f << "\n" << o.aviso.str();
        if (std::string(f) == "/etcd-server.json") {  // los defectos del código son los del JSON
            EXPECT_EQ(r.cfg.vault_check_seconds, argus::etcdcfg::EtcdServerConfig{}.vault_check_seconds);
            EXPECT_EQ(r.cfg.autonomy_notice_seconds, argus::etcdcfg::EtcdServerConfig{}.autonomy_notice_seconds);
        }
    }
}
