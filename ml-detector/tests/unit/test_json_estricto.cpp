// ml-detector/tests/unit/test_json_estricto.cpp — [JSON-ESTRICTO-D369] common/include/argus/json_estricto.hpp: claves
// repetidas (con su ruta) y lo que no es JSON estricto, y que cada cosa se dice, cuenta y no lanza. Aquí por lo mismo que
// test_config_registro: con los avisos del compilador más estrictos de los componentes que la usan.
#include "argus/json_estricto.hpp"

#include <iostream>
#include <sstream>
#include <string>
#include <vector>

namespace {
int g_casos = 0;
int g_fallos = 0;
void comprueba(bool ok, const std::string& que, const std::string& extra = "") {
    ++g_casos;
    if (!ok) {
        ++g_fallos;
        std::cerr << "FALLA: " << que << (extra.empty() ? "" : ": ") << extra << "\n";
    }
}
int cuenta(const std::string& s, const std::string& t) {
    int n = 0;
    for (auto p = s.find(t); p != std::string::npos; p = s.find(t, p + t.size())) ++n;
    return n;
}
argus::json_estricto::Hallazgos revisar(const std::string& s) {
    std::istringstream in(s);
    return argus::json_estricto::revisar(in);
}
using V = std::vector<std::string>;
std::string junta(const V& v) {
    std::string s;
    for (const auto& x : v) s += x + " ";
    return s;
}
void repetidas(const std::string& que, const std::string& json, const V& esperadas) {
    const auto h = revisar(json);
    comprueba(h.repetidas == esperadas && h.error.empty() && h.repetidas_de_mas == 0, que, junta(h.repetidas) + h.error);
}
struct Aviso {
    std::string log;
    std::size_t avisos = 0;
    std::size_t defectos = 0;
    std::string resumen;
};
Aviso avisar(const std::string& s, const std::string& prefijo = "") {
    std::ostringstream os;
    argus::config_log::Registro reg("prueba", os);
    std::istringstream in(s);
    std::string gastado((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());  // el lector ya lo leyó
    in.get();                                                                                     // y dejó eof y fail
    argus::json_estricto::avisar(in, reg, prefijo);
    return {os.str(), reg.avisos(), reg.defectos(), reg.resumen()};
}
}  // namespace

int main() {
    // limpios: la misma clave en objetos distintos no es una repetición
    repetidas("limpio", R"({"a": {"x": 1}, "b": {"x": 2}, "x": [ {"x": 1}, {"x": 2} ]})" "\n", {});
    repetidas("limpio: claves que solo cambian en mayúsculas", R"({"a": 1, "A": 2})", {});
    repetidas("limpio: el mismo texto como clave y como valor", R"({"a": "a", "b": ["a", "a"]})", {});
    repetidas("limpio: vacíos", R"({"a": {}, "b": [], "c": [[], {}]})", {});
    // repetidas, con su ruta
    repetidas("en la raíz", R"({"a": 1, "a": 2})", {"a"});
    repetidas("dentro", R"({"zmq": {"topic": "x", "hwm": 1, "topic": "y"}})", {"zmq.topic"});
    repetidas("en una lista de objetos", R"({"l": [1, {"p": 1}, {"p": 1, "p": 2}]})", {"l[2].p"});
    repetidas("en listas anidadas", R"([[0, [{"k": 1, "k": 1}]]])", {"[0][1][0].k"});
    repetidas("tres veces: se nombra una", R"({"a": 1, "a": 2, "a": 3})", {"a"});
    repetidas("un bloque entero repetido, y otra dentro del segundo", R"({"b": {"c": 1}, "b": {"c": 1, "c": 2}})", {"b", "b.c"});
    repetidas("la misma escrita con un escape", R"({"ab": 1, "\u0061b": 2})", {"ab"});
    // no estricto
    for (const char* mal : {"{\"a\": 1} basura", "{\"a\": 1}\n{\"a\": 1}", "// nota\n{\"a\": 1}", "{\"a\": 1,}", "{\"a\": [1,]}", "{\"a\": 1"}) {
        const auto h = revisar(mal);
        comprueba(!h.error.empty() && !h.limpio(), std::string("no estricto: ") + mal);
    }
    {
        const auto h = revisar("{\"a\": 1, \"a\": 2} {}");
        comprueba(h.repetidas == V{"a"} && !h.error.empty(), "repetida y texto detrás: las dos cosas");
    }
    // tope de las que se nombran, y muchas claves sin repetir
    {
        std::string s = "{\"z\": 0";
        for (int v = 0; v < 2; ++v)
            for (int i = 0; i < 25; ++i) s += ", \"k" + std::to_string(i) + "\": 1";
        const auto h = revisar(s + "}");
        comprueba(h.repetidas.size() == 20 && h.repetidas_de_mas == 5, "25 repetidas: 20 nombradas y 5 contadas");
        const auto a = avisar(s + "}");
        comprueba(a.avisos == 21 && cuenta(a.log, "\n") == 21 && cuenta(a.log, "y otras 5 claves repetidas más") == 1,
                  "25 repetidas: 21 líneas", std::to_string(a.avisos));
    }
    // avisar(): relee desde el principio, dice cada cosa en una línea y cuenta como aviso, no como defecto
    {
        const auto a = avisar(R"({"a": 1})");
        comprueba(a.log.empty() && a.avisos == 0 && a.resumen.empty(), "avisar: un fichero limpio no dice nada", a.log);
    }
    {
        const auto a = avisar("{\"zmq\": {\"topic\": 1, \"topic\": 2}} {}");
        comprueba(cuenta(a.log, "[CONFIG-AVISO] comp=prueba campo=zmq.topic valor=\"\" origen=json motivo=formato "
                                "id=CFG_JSON_REPETIDA msg=") == 1, "avisar: la repetida, con su ruta", a.log);
        comprueba(cuenta(a.log, "[CONFIG-AVISO] comp=prueba campo=fichero valor=\"\" origen=json motivo=formato "
                                "id=CFG_JSON_NO_ESTRICTO msg=") == 1, "avisar: el texto detrás", a.log);
        comprueba(a.avisos == 2 && a.defectos == 0 && cuenta(a.resumen, "defectos=0 avisos=2 campos=zmq.topic,fichero ") == 1,
                  "avisar: cuentan para el resumen", a.resumen);
    }
    {
        const auto a = avisar("{\"nft_path\": 1, \"nft_path\": 2}", "isolate.");
        comprueba(cuenta(a.log, " campo=isolate.nft_path ") == 1, "avisar: con prefijo", a.log);
    }
    {
        const auto a = avisar("{\"a\\nb \\\"c\": 1, \"a\\nb \\\"c\": 2}");
        comprueba(cuenta(a.log, "\n") == 1 && cuenta(a.log, "campo=\"a\\nb \\\"c\" ") == 1, "avisar: una clave rara, en una línea", a.log);
    }
    std::cout << "test_json_estricto: " << (g_casos - g_fallos) << "/" << g_casos << " casos PASAN\n";
    return g_fallos == 0 ? 0 : 1;
}
