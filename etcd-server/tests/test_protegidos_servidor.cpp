// test_protegidos_servidor.cpp — [PROTEGIDOS-MANIFIESTO-D318] ADR-060 8e.3b: GET/PUT del manifiesto de protegidos en el
// etcd-server, sobre MemoriaRegistryStore (sin red). Clave desechable generada aquí; firma con el formato de Vault
// transit (ayudantes de libs/protegidos/tests/ayuda_firma.hpp).
#include "etcd_server/protegidos_servidor.hpp"
#include "ayuda_firma.hpp"

#include <gtest/gtest.h>
#include <nlohmann/json.hpp>

#include <fstream>
#include <map>
#include <sstream>

using namespace argus::protegidos;
using namespace argus::protegidos::prueba;
using argus::almacen::MemoriaRegistryStore;
using nlohmann::json;

namespace {

const std::string kLab = entrada("infraestructura", "192.168.100.20/32") + "," + entrada("intranet", "192.168.100.61/32");

struct Banco {
    Par a, otra;
    ClavesProtegidos claves;
    MemoriaRegistryStore* mem = nullptr;  // propiedad del almacén
    std::ostringstream log;
    std::unique_ptr<AlmacenProtegidos> al;
    explicit Banco(const std::string& hospital = "hospital-lab") {
        EXPECT_GE(sodium_init(), 0);
        std::string err;
        EXPECT_TRUE(claves_protegidos_desde_hex(a.hex(), "", claves, err)) << err;
        auto m = std::make_unique<MemoriaRegistryStore>();
        mem = m.get();
        al = std::make_unique<AlmacenProtegidos>(std::move(m), claves, hospital, log);
    }
    std::string firmado(uint64_t v, const std::string& planta = kLab, const Par* p = nullptr,
                        const std::string& hospital = "hospital-lab", const std::string& otras = "",
                        const std::string& comun = "") {
        const std::string c = carga(v, planta, comun, "{\"infraestructura\":32,\"intranet\":24,\"dmz\":24,\"externos_criticos\":32}",
                                    hospital, "", otras);
        return sobre(c, firmar(p ? *p : a, c));
    }
};

}  // namespace

TEST(ProtegidosServidor, SinManifiestoGet404) {
    Banco b;
    const auto r = b.al->obtener();
    EXPECT_EQ(r.http, 404) << r.cuerpo;
}

TEST(ProtegidosServidor, PublicaYDevuelveElSobreTalCual) {
    Banco b;
    const std::string s1 = b.firmado(1);
    const auto p = b.al->publicar(s1, "argus-infra");
    ASSERT_EQ(p.http, 201) << p.cuerpo;
    EXPECT_EQ(json::parse(p.cuerpo)["version"], 1);
    const auto g = b.al->obtener();
    EXPECT_EQ(g.http, 200);
    EXPECT_EQ(g.cuerpo, s1);  // los bytes exactos: el firewall verifica la misma firma
    std::string h;
    EXPECT_EQ(b.mem->leer(AlmacenProtegidos::clave_version(1), h), argus::almacen::Estado::Ok);
    EXPECT_EQ(h, s1);
    EXPECT_NE(b.log.str().find("[PROTEGIDOS-PUBLICADO] version=1 anterior=0 cn=argus-infra"), std::string::npos) << b.log.str();
}

TEST(ProtegidosServidor, VersionNoMayor409YElHistoricoNoCambia) {
    Banco b;
    const std::string s1 = b.firmado(1), s2 = b.firmado(2);
    ASSERT_EQ(b.al->publicar(s2, "argus-infra").http, 201);
    EXPECT_EQ(b.al->publicar(s2, "argus-infra").http, 409);   // repetida
    EXPECT_EQ(b.al->publicar(s1, "argus-infra").http, 409);   // rollback
    EXPECT_EQ(b.al->obtener().cuerpo, s2);
    const std::string s3 = b.firmado(3);
    ASSERT_EQ(b.al->publicar(s3, "argus-infra").http, 201);
    std::string h;
    EXPECT_EQ(b.mem->leer(AlmacenProtegidos::clave_version(2), h), argus::almacen::Estado::Ok);
    EXPECT_EQ(h, s2);  // la anterior sigue en el histórico (deshacer = volver a firmarla como nueva)
    EXPECT_EQ(b.al->obtener().cuerpo, s3);
}

TEST(ProtegidosServidor, FirmaYHospital403FormatoYPlanta400) {
    Banco b;
    EXPECT_EQ(b.al->publicar(b.firmado(1, kLab, &b.otra), "argus-infra").http, 403);           // otra clave
    EXPECT_EQ(b.al->publicar(b.firmado(1, kLab, nullptr, "otro-hospital"), "x").http, 403);    // otro hospital
    EXPECT_EQ(b.al->publicar("{no es json", "x").http, 400);
    // En OTRA planta, la misma red e interfaz que en comun: ese firewall lo rechazaría, así que el servidor también
    const std::string dup = entrada("intranet", "10.9.0.0/24", "eth1");
    EXPECT_EQ(b.al->publicar(b.firmado(1, kLab, nullptr, "hospital-lab", ",\"planta-2\":[" + dup + "]", dup), "x").http, 400);
    EXPECT_EQ(b.al->obtener().http, 404);   // nada se guardó
    EXPECT_NE(b.log.str().find("[PROTEGIDOS-PUT-RECHAZADO] cn=argus-infra motivo=firma"), std::string::npos) << b.log.str();
}

TEST(ProtegidosServidor, DemasiadoGrande413) {
    Banco b;
    EXPECT_EQ(b.al->publicar(std::string(kProtegidosMaxSobreBytes + 1, ' '), "x").http, 413);
}

TEST(ProtegidosServidor, AlmacenCaido503YSeRecupera) {
    Banco b;
    b.mem->simular_caido(true);
    EXPECT_EQ(b.al->publicar(b.firmado(1), "x").http, 503);
    EXPECT_EQ(b.al->obtener().http, 503);
    b.mem->simular_caido(false);
    EXPECT_EQ(b.al->publicar(b.firmado(1), "x").http, 201);
}

TEST(ProtegidosServidor, YaExisteEnElHistorico409) {
    // Publicación anterior a medias: protegidos/v/2 escrito, vigente todavía en 1
    Banco b;
    ASSERT_EQ(b.al->publicar(b.firmado(1), "x").http, 201);
    const std::string s2 = b.firmado(2);
    ASSERT_EQ(b.mem->poner(AlmacenProtegidos::clave_version(2), s2), argus::almacen::Estado::Ok);
    EXPECT_EQ(b.al->publicar(s2, "x").http, 409);
    EXPECT_EQ(b.al->publicar(b.firmado(3), "x").http, 201);
}

TEST(ProtegidosServidor, VigenteQueYaNoVerificaUsaElHistorico) {
    Banco b;
    ASSERT_EQ(b.al->publicar(b.firmado(5), "x").http, 201);
    ASSERT_EQ(b.mem->poner("protegidos/vigente", "{basura"), argus::almacen::Estado::Ok);
    EXPECT_EQ(b.al->publicar(b.firmado(4), "x").http, 409);   // la mayor del histórico es 5
    EXPECT_EQ(b.al->publicar(b.firmado(6), "x").http, 201);
    EXPECT_NE(b.log.str().find("[PROTEGIDOS-ALMACEN] el vigente guardado ya no verifica"), std::string::npos);
}

TEST(ProtegidosServidor, SinHospital503) {
    Banco b("");
    EXPECT_EQ(b.al->obtener().http, 503);
    EXPECT_EQ(b.al->publicar(b.firmado(1), "x").http, 503);
}

TEST(ProtegidosServidor, HistoricoPorVersion) {
    // [PROTEGIDOS-MANIFIESTO-D319] 8e.3d-0: GET /v1/protegidos/v/{n}, para el diff y el deshacer de argus-infra
    Banco b;
    EXPECT_EQ(b.al->obtener_version("1").http, 404);   // nada publicado
    const std::string s1 = b.firmado(1), s2 = b.firmado(2);
    ASSERT_EQ(b.al->publicar(s1, "argus-infra").http, 201);
    ASSERT_EQ(b.al->publicar(s2, "argus-infra").http, 201);
    const auto g1 = b.al->obtener_version("1");
    EXPECT_EQ(g1.http, 200);
    EXPECT_EQ(g1.cuerpo, s1);                           // los bytes exactos: argus-infra verifica la misma firma
    EXPECT_EQ(b.al->obtener_version("2").cuerpo, s2);
    EXPECT_EQ(b.al->obtener().cuerpo, s2);              // el vigente no cambia por leer el histórico
    const auto g3 = b.al->obtener_version("3");
    EXPECT_EQ(g3.http, 404);
    EXPECT_EQ(json::parse(g3.cuerpo)["motivo"], "sin-version");
    for (const char* mal : {"0", "01", "", "-1", "1a", "abc", "18446744073709551616", "99999999999999999999",
                            "123456789012345678901", " 1", "1 "}) {
        const auto r = b.al->obtener_version(mal);
        EXPECT_EQ(r.http, 400) << "'" << mal << "'";
        EXPECT_EQ(json::parse(r.cuerpo)["motivo"], "formato") << mal;
    }
    EXPECT_EQ(b.al->obtener_version("18446744073709551615").http, 404);   // el máximo de 64 bits es válido
    b.mem->simular_caido(true);
    EXPECT_EQ(b.al->obtener_version("1").http, 503);
    b.mem->simular_caido(false);
    EXPECT_EQ(b.al->obtener_version("1").http, 200);
}

TEST(ProtegidosServidor, HistoricoSinHospital503) {
    Banco b("");
    EXPECT_EQ(b.al->obtener_version("1").http, 503);
}

TEST(ProtegidosServidor, ClaveVersionOrdenaBien) {
    EXPECT_EQ(AlmacenProtegidos::clave_version(7), "protegidos/v/00000000000000000007");
    EXPECT_LT(AlmacenProtegidos::clave_version(9), AlmacenProtegidos::clave_version(10));
}

// ── bloque protegidos de etcd-server.json ───────────────────────────────────

TEST(ProtegidosServidorConfig, LecturaYAviso) {
    using argus::config_log::Registro;
    std::ostringstream a1, i1;
    Registro r1("etcd-server", a1);
    EXPECT_EQ(parse_protegidos_config(json::parse(R"({"protegidos": {"hospital_id": "hospital-lab"}})"), r1, i1).hospital_id,
              "hospital-lab");
    EXPECT_EQ(r1.resumen(), "");
    EXPECT_NE(a1.str().find("[CONFIG] comp=etcd-server campo=protegidos.hospital_id valor=hospital-lab origen=json "), std::string::npos);
    EXPECT_NE(i1.str().find("[ETCD-PROTEGIDOS] protegidos.hospital_id=hospital-lab"), std::string::npos);
    for (const auto& [mal, motivo] : {std::pair{R"({})", "ausente"}, std::pair{R"({"protegidos": 3})", "ausente"},
                                      std::pair{R"({"protegidos": {}})", "ausente"},
                                      std::pair{R"({"protegidos": {"hospital_id": 3}})", "tipo"},
                                      std::pair{R"({"protegidos": {"hospital_id": "Hosp_Lab"}})", "formato"},
                                      std::pair{R"({"protegidos": {"hospital_id": ""}})", "formato"}}) {
        std::ostringstream a, i;
        Registro reg("etcd-server", a);
        EXPECT_TRUE(parse_protegidos_config(json::parse(mal), reg, i).hospital_id.empty()) << mal;
        EXPECT_EQ(reg.avisos(), 1u) << mal;  // sin defecto posible: aviso, no defecto [CONFIG-REGISTRO-D359]
        EXPECT_EQ(reg.defectos(), 0u) << mal;
        EXPECT_NE(a.str().find(std::string("[CONFIG-AVISO] comp=etcd-server campo=protegidos.hospital_id valor=\"\" "
                                           "origen=ninguno motivo=") + motivo + " "), std::string::npos) << mal << "\n" << a.str();
    }
}

TEST(ProtegidosServidorConfig, LosDosJsonDelRepoLoTraen) {
    for (const char* f : {"etcd-server.json", "etcd-server.smoke-enterprise.json"}) {
        std::ifstream in(std::string(ETCD_SERVER_CONFIG_DIR) + "/" + f);
        ASSERT_TRUE(in.good()) << f;
        std::ostringstream a, i;
        argus::config_log::Registro reg("etcd-server", a);
        EXPECT_EQ(parse_protegidos_config(json::parse(in), reg, i).hospital_id, "hospital-lab") << f;
        EXPECT_EQ(reg.resumen(), "") << f << a.str();
    }
}
