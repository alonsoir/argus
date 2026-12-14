// [CONFIG-CLAVE-VALOR-D356] Pruebas de common/include/argus/config_log.hpp (header-only, CHECK propio). Va en los tests del
// firewall porque los de common/ no se lanzan (DEBT-COMMON-CTEST-SIN-LANZAR-001). Incluye la cabecera la primera para
// probar que se basta sola. Comprueba: el orden y las claves fijas en español; que motivo solo sale si hay; que msg va
// siempre entre comillas; los escapes (una línea de log es siempre una línea); y que escribir() deja una sola línea
// con su salto. Predicciones escritas antes de compilar (DAY356).
#include "argus/config_log.hpp"

#include <cstdio>
#include <sstream>
#include <string>

namespace {
int g_ok = 0;
int g_fallos = 0;
namespace cl = argus::config_log;

#define CHECK(cond)                                                                    \
    do {                                                                               \
        if (cond) {                                                                    \
            ++g_ok;                                                                    \
        } else {                                                                       \
            ++g_fallos;                                                                \
            std::printf("FALLO %s:%d %s\n", __FILE__, __LINE__, #cond);                \
        }                                                                              \
    } while (0)

#define CHECK_EQ_STR(a, b)                                                             \
    do {                                                                               \
        const std::string a_ = (a), b_ = (b);                                          \
        if (a_ == b_) {                                                                \
            ++g_ok;                                                                    \
        } else {                                                                       \
            ++g_fallos;                                                                \
            std::printf("FALLO %s:%d\n  leído:    %s\n  esperado: %s\n", __FILE__, __LINE__, a_.c_str(), b_.c_str()); \
        }                                                                              \
    } while (0)

cl::Campo base() {
    cl::Campo c;
    c.comp = "firewall-acl-agent";
    c.campo = "irp.isolate_json";
    c.valor = "/etc/ml-defender/firewall-acl-agent/isolate.json";
    c.origen = "json";
    c.id = "CFG_JSON";
    c.msg = "valor del JSON";
    return c;
}

// 1. [CONFIG]: sin motivo; claves en este orden.
void caso_config() {
    CHECK_EQ_STR(cl::linea(base()),
                 "[CONFIG] comp=firewall-acl-agent campo=irp.isolate_json "
                 "valor=/etc/ml-defender/firewall-acl-agent/isolate.json origen=json id=CFG_JSON msg=\"valor del JSON\"");
}

// 2. [CONFIG-DEFAULT] y [CONFIG-OBSOLETO]: con motivo, entre origen e id.
void caso_defecto_obsoleto() {
    auto c = base();
    c.nivel = cl::Nivel::defecto;
    c.origen = "defecto";
    c.motivo = "ausente";
    c.id = "CFG_DEFECTO_AUSENTE";
    c.msg = "falta";
    CHECK_EQ_STR(cl::linea(c),
                 "[CONFIG-DEFAULT] comp=firewall-acl-agent campo=irp.isolate_json "
                 "valor=/etc/ml-defender/firewall-acl-agent/isolate.json origen=defecto motivo=ausente "
                 "id=CFG_DEFECTO_AUSENTE msg=\"falta\"");
    c.nivel = cl::Nivel::obsoleto;
    CHECK(cl::linea(c).rfind("[CONFIG-OBSOLETO] comp=", 0) == 0);
    CHECK(cl::linea(base()).find(" motivo=") == std::string::npos);
}

// 3. Valores: tal cual si no hace falta; entre comillas con espacio, '=', comillas, '\' o vacío; -c tal cual.
void caso_valores() {
    CHECK_EQ_STR(cl::valor("-c"), "-c");
    CHECK_EQ_STR(cl::valor("a b"), "\"a b\"");
    CHECK_EQ_STR(cl::valor("a=b"), "\"a=b\"");
    CHECK_EQ_STR(cl::valor("a\"b"), "\"a\\\"b\"");
    CHECK_EQ_STR(cl::valor("a\\b"), "\"a\\\\b\"");
    CHECK_EQ_STR(cl::valor(""), "\"\"");
    CHECK_EQ_STR(cl::valor("ñandú"), "ñandú");  // UTF-8 no es control: tal cual
}

// 4. Una línea es siempre una línea: \n \r \t y los demás controles, escapados. msg vacío: "".
void caso_una_linea() {
    auto c = base();
    c.valor = "x\ny\rz\tw\x01v\x7f";
    c.msg = "dos\nlíneas";
    const std::string l = cl::linea(c);
    CHECK(l.find('\n') == std::string::npos && l.find('\r') == std::string::npos && l.find('\t') == std::string::npos);
    CHECK(l.find("valor=\"x\\ny\\rz\\tw\\x01v\\x7f\"") != std::string::npos);
    CHECK(l.find("msg=\"dos\\nlíneas\"") != std::string::npos);
    c.msg.clear();
    CHECK(cl::linea(c).size() >= 7 && cl::linea(c).compare(cl::linea(c).size() - 7, 7, " msg=\"\"") == 0);
}

// 5. escribir(): exactamente la línea y un salto.
void caso_escribir() {
    std::ostringstream os;
    cl::escribir(os, base());
    CHECK_EQ_STR(os.str(), cl::linea(base()) + "\n");
}
}  // namespace

int main() {
    caso_config();
    caso_defecto_obsoleto();
    caso_valores();
    caso_una_linea();
    caso_escribir();
    std::printf("test_config_log: %d bien, %d fallos\n", g_ok, g_fallos);
    return g_fallos == 0 ? 0 : 1;
}
