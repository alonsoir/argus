// ml-detector/tests/unit/test_config_registro.cpp — [CONFIG-REGISTRO-D359] argus/config_registro.hpp y
// argus/config_nlohmann.hpp: la regla del JSON común a todos los componentes. Sin GTest, con main propio. Predicciones
// escritas antes de compilar.
#include "argus/config_nlohmann.hpp"

#include <chrono>
#include <iostream>
#include <sstream>
#include <string>

namespace {
int g_casos = 0;
int g_fallos = 0;
void comprueba(bool ok, const std::string& que) {
    ++g_casos;
    if (!ok) {
        ++g_fallos;
        std::cerr << "FALLA: " << que << "\n";
    }
}
void igual(const std::string& leido, const std::string& esperado, const std::string& que) {
    comprueba(leido == esperado, que);
    if (leido != esperado) std::cerr << "  leído:    " << leido << "\n  esperado: " << esperado << "\n";
}
bool tiene(const std::string& s, const std::string& t) { return s.find(t) != std::string::npos; }

namespace cl = argus::config_log;
namespace cn = argus::config_nlohmann;
using nlohmann::json;

// Un entero en [10, 3600] con defecto 60: valor, motivo del defecto ("" si sale del JSON) y lo que se cuenta.
void entero(const json& blk, long long esperado, const std::string& motivo, const std::string& que) {
    std::ostringstream log;
    cl::Registro r("c", log);
    const auto v = r.entero("b.x", cn::entero(blk, "x"), 60, 10, 3600);
    const auto s = log.str();
    comprueba(v == esperado, "entero " + que + ": valor " + std::to_string(v));
    const std::string ini = motivo.empty()
                                ? "[CONFIG] comp=c campo=b.x valor=" + std::to_string(esperado) + " origen=json id="
                                : "[CONFIG-DEFAULT] comp=c campo=b.x valor=60 origen=defecto motivo=" + motivo + " id=";
    comprueba(s.rfind(ini, 0) == 0, "entero " + que + ": línea " + s);
    comprueba(motivo.empty() || tiene(s, "entero en [10, 3600]"), "entero " + que + ": límites en el aviso");
    comprueba(r.defectos() == (motivo.empty() ? 0U : 1U), "entero " + que + ": cuenta");
    comprueba(s.find('\n') == s.size() - 1, "entero " + que + ": una sola línea");
}

void real(const json& blk, double esperado, const std::string& motivo, const std::string& que) {
    std::ostringstream log;
    cl::Registro r("c", log);
    const auto v = r.real("b.x", cn::real(blk, "x"), 3.0, 1.5, 50.0);
    comprueba(v >= esperado && v <= esperado, "real " + que + ": valor");
    comprueba(tiene(log.str(), motivo.empty() ? "origen=json" : "motivo=" + motivo), "real " + que + ": " + log.str());
    comprueba(motivo.empty() || tiene(log.str(), "número en [1.5, 50]"), "real " + que + ": límites");
}
}  // namespace

int main() {
    entero(json{{"x", 60}}, 60, "", "60");
    entero(json{{"x", 10}}, 10, "", "límite inferior");
    entero(json{{"x", 3600}}, 3600, "", "límite superior");
    entero(json::object(), 60, "ausente", "ausente");
    entero(json(7), 60, "ausente", "bloque que no es objeto");
    entero(json{{"x", 9}}, 60, "rango", "9");
    entero(json{{"x", 3601}}, 60, "rango", "3601");
    entero(json{{"x", -5}}, 60, "rango", "-5");
    entero(json{{"x", 18446744073709551615ULL}}, 60, "rango", "uint64 enorme");
    entero(json{{"x", 60.0}}, 60, "tipo", "60.0");
    entero(json{{"x", "60"}}, 60, "tipo", "texto");
    entero(json{{"x", true}}, 60, "tipo", "true");
    entero(json{{"x", nullptr}}, 60, "tipo", "null");
    entero(json{{"x", "a\nb"}}, 60, "tipo", "texto con salto de línea");

    real(json{{"x", 2.5}}, 2.5, "", "2.5");
    real(json{{"x", 4}}, 4.0, "", "un entero vale");
    real(json{{"x", 1.4}}, 3.0, "rango", "1.4");
    real(json{{"x", 51}}, 3.0, "rango", "51");
    real(json{{"x", "3"}}, 3.0, "tipo", "texto");
    real(json::object(), 3.0, "ausente", "ausente");

    {
        std::ostringstream log;
        cl::Registro r("c", log);
        comprueba(r.booleano("x", cn::booleano(json{{"x", true}}, "x"), false), "booleano true");
        comprueba(!r.booleano("x", cn::booleano(json{{"x", "true"}}, "x"), false), "booleano: el texto no vale sin pedirlo");
        comprueba(r.booleano("x", cn::booleano(json{{"x", "TRUE"}}, "x", true), false), "booleano: el texto vale si se pide");
        comprueba(r.booleano("x", cn::booleano(json::object(), "x"), true), "booleano ausente con defecto true");
        comprueba(r.defectos() == 2, "booleano: dos defectos");
    }
    {  // las líneas, enteras
        std::ostringstream log;
        cl::Registro r("ml-detector", log);
        igual(r.resumen(), "", "sin nada que arreglar no hay resumen");
        r.escribir_resumen();
        igual(log.str(), "", "y no escribe nada");
        r.real("ml.ddos_v2.k_ratio", cn::real(json{{"k", 99}}, "k"), 3.0, 1.5, 50.0, "detalle");
        igual(log.str(),
              "[CONFIG-DEFAULT] comp=ml-detector campo=ml.ddos_v2.k_ratio valor=3 origen=defecto motivo=rango "
              "id=CFG_DEFECTO_RANGO msg=\"valor no válido en el JSON: 99; formato: número en [1.5, 50]; se aplica el valor por "
              "defecto: detalle\"\n",
              "línea de defecto");
        log.str("");
        r.aviso("protegidos.hospital_id", "ausente", "sin él no hay protegidos");
        igual(log.str(),
              "[CONFIG-AVISO] comp=ml-detector campo=protegidos.hospital_id valor=\"\" origen=ninguno motivo=ausente "
              "id=CFG_SIN_DEFECTO msg=\"sin él no hay protegidos\"\n",
              "línea de aviso");
        log.str("");
        r.parcial("isolate.whitelist_ports", "[22]", "lista de enteros en [1, 65535]", "[0,\"x\"]");
        igual(log.str(),
              "[CONFIG-DEFAULT] comp=ml-detector campo=isolate.whitelist_ports valor=[22] origen=json motivo=formato "
              "id=CFG_LISTA_PARCIAL msg=\"elementos no válidos, descartados: [0,\\\"x\\\"]; formato: lista de enteros en "
              "[1, 65535]; se aplican los demás\"\n",
              "línea de lista parcial");
        r.obsoleto("csv_writer", "se ignora");
        r.contar_defecto("fichero");
        log.str("");
        r.escribir_resumen();
        igual(log.str(),
              "[CONFIG-RESUMEN] comp=ml-detector defectos=3 avisos=1 campos=ml.ddos_v2.k_ratio,protegidos.hospital_id,isolate.whitelist_ports,fichero "
              "id=CFG_RESUMEN msg=\"hay campos que no salen del JSON: revísalos; al arrancar se dijo el motivo de cada uno\"\n",
              "resumen: defectos y avisos, no los obsoletos");
    }
    {  // un valor enorme no llena el log ni parte un carácter
        std::string largo = "\"";
        for (int i = 0; i < 5000; ++i) largo += "ñ";
        const auto a = cl::acotado(largo);
        comprueba(a.size() == 82 && a.substr(79) == "...", "acotado: " + std::to_string(a.size()));
        igual(cl::acotado("corto"), "corto", "lo corto no se toca");
    }
    {  // cada cuánto: mismos límites para todos
        std::ostringstream log;
        cl::Registro r("c", log);
        comprueba(cn::repetir_segundos(json{{"config_avisos", {{"repetir_segundos", 60}}}}, r) == 60, "repetir 60");
        comprueba(cn::repetir_segundos(json{{"config_avisos", {{"repetir_segundos", 86400}}}}, r) == 86400, "repetir 86400");
        comprueba(r.defectos() == 0, "repetir: del JSON");
        comprueba(cn::repetir_segundos(json{{"config_avisos", {{"repetir_segundos", 59}}}}, r) == 3600, "repetir 59");
        comprueba(cn::repetir_segundos(json{{"config_avisos", {{"repetir_segundos", 86401}}}}, r) == 3600, "repetir 86401");
        comprueba(cn::repetir_segundos(json::object(), r) == 3600, "repetir ausente");
        comprueba(r.defectos() == 3, "repetir: tres defectos");
    }
    {  // Repetidor: a los N segundos, una vez, y otra vez a los N siguientes
        using S = std::chrono::seconds;
        const cl::Repetidor::Reloj::time_point t0{};
        cl::Repetidor rep(60, t0);
        comprueba(!rep.toca(t0 + S(59)), "a los 59 s no toca");
        comprueba(rep.toca(t0 + S(60)), "a los 60 s toca");
        comprueba(!rep.toca(t0 + S(61)), "a los 61 s no repite");
        comprueba(!rep.toca(t0 + S(119)), "a los 119 s tampoco");
        comprueba(rep.toca(t0 + S(120)), "a los 120 s toca otra vez");
    }

    std::cout << "[test_config_registro] " << (g_casos - g_fallos) << "/" << g_casos << " comprobaciones OK" << std::endl;
    return g_fallos == 0 ? 0 : 1;
}
