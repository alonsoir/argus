// ml-detector/tests/unit/test_config_cabezas.cpp — [CONFIG-RETIRADOS-D360] cada cabeza está en el JSON con todo lo suyo,
// o no está (decisiones de Alonso DAY360). Con el cargador de verdad (src/config_loader.cpp). Predicciones escritas antes
// de compilar:
//   1 el JSON del repo: solo ddos_v2 activa; ninguna línea CFG_NO_CONFIGURADO, ningún aviso; los umbrales de las cabezas
//     apagadas no se leen (no salen en el log);
//   2 una cabeza sin bloque: una línea [CONFIG] ... id=CFG_NO_CONFIGURADO, enabled=false, y no cuenta para el resumen;
//   3 ninguna cabeza activa (todas sin bloque, o todas apagadas): modo solo captura [CONFIG-CHECK-D363], una línea [CONFIG]
//     campo=ml id=CFG_SOLO_CAPTURA que no cuenta (antes, un [CONFIG-AVISO] motivo=sin_cabezas que sí contaba);
//   4 level1: enabled=true con las dos rutas se activa; enabled=false con rutas no se activa ni dice las rutas;
//     enabled=true sin una ruta, o con una ruta vacía o de otro tipo, no se activa y avisa por esa ruta (sin defecto);
//   5 umbral de una cabeza encendida: del JSON si vale; ausente, fuera de [0, 1] o "0,65" (texto) dan el defecto;
//   6 los campos en el sitio antiguo (ml.thresholds.*, ml.models_base_dir, ml.inference.*, ml.level1.features_count)
//     salen con [CONFIG-OBSOLETO] que dice dónde van ahora, y de ahí no se leen.
#include "config_loader.hpp"

#include <cstdio>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>

namespace {
int g_casos = 0;
int g_fallos = 0;
void comprueba(bool ok, const std::string& que, const std::string& detalle = "") {
    ++g_casos;
    if (!ok) {
        ++g_fallos;
        std::cerr << "FALLA: " << que << (detalle.empty() ? "" : "\n  " + detalle) << "\n";
    }
}
bool tiene(const std::string& s, const std::string& t) { return s.find(t) != std::string::npos; }
int cuenta(const std::string& s, const std::string& t) {
    int n = 0;
    for (auto p = s.find(t); p != std::string::npos; p = s.find(t, p + 1)) ++n;
    return n;
}
using nlohmann::json;

struct Carga {
    bool ok = false;
    std::string log;
    std::string error;
    size_t defectos = 0, avisos = 0;
    ml_detector::DetectorConfig c;
};
Carga cargar(const json& j, const std::string& nombre) {
    const auto ruta = std::filesystem::temp_directory_path() / ("test_config_cabezas_" + nombre + ".json");
    std::ofstream(ruta) << j.dump(2);
    Carga r;
    std::ostringstream captura;
    auto* antes = std::cerr.rdbuf(captura.rdbuf());
    try {
        ml_detector::ConfigLoader l(ruta.string());
        r.c = l.load();
        r.defectos = l.registro().defectos();
        r.avisos = l.registro().avisos();
        r.ok = true;
    } catch (const std::exception& e) {
        r.error = e.what();
    }
    std::cerr.rdbuf(antes);
    r.log = captura.str();
    std::filesystem::remove(ruta);
    return r;
}
std::string linea_de(const std::string& log, const std::string& campo) {
    const auto p = log.find(" campo=" + campo + " ");
    if (p == std::string::npos) return "";
    const auto i = log.rfind('\n', p);
    const auto f = log.find('\n', p);
    return log.substr(i == std::string::npos ? 0 : i + 1, f == std::string::npos ? std::string::npos : f - i - 1);
}
}  // namespace

int main() {
    std::ifstream f(ARGUS_ML_JSON);
    const json repo = json::parse(f);

    // 1
    const auto a = cargar(repo, "repo");
    comprueba(a.ok, "1 el JSON del repo carga", a.error);
    comprueba(a.c.ml.ddos_v2.enabled && !a.c.ml.level1.enabled && !a.c.ml.level2.ransomware.enabled &&
                  !a.c.ml.level3.web.enabled && !a.c.ml.level3.internal.enabled,
              "1 solo ddos_v2 activa");
    comprueba(cuenta(a.log, "CFG_NO_CONFIGURADO") == 0 && cuenta(a.log, "[CONFIG-AVISO]") == 0, "1 nada sin configurar",
              a.log);
    comprueba(!tiene(a.log, ".threshold ") && !tiene(a.log, "ml.level1.model_file"),
              "1 los campos de las cabezas apagadas no salen en el log");
    comprueba(tiene(a.log, "campo=ml.ddos_v2.k_ratio valor=3 origen=json"), "1 k_ratio sí, la cabeza está encendida");

    // 2
    for (const auto& [ptr, campo] : {std::pair{"/ml/ddos_v2", "ml.ddos_v2"}, {"/ml/level1", "ml.level1"},
                                     {"/ml/level2/ransomware", "ml.level2.ransomware"}, {"/ml/level3/web", "ml.level3.web"},
                                     {"/ml/level3/internal", "ml.level3.internal"}}) {
        json j = repo;
        const json::json_pointer p(ptr);
        j[p.parent_pointer()].erase(p.back());
        const auto r = cargar(j, "sin");
        const auto l = linea_de(r.log, campo);
        comprueba(r.ok && l.rfind("[CONFIG] comp=ml-detector campo=" + std::string(campo) + " valor=\"\" origen=ninguno "
                                  "id=CFG_NO_CONFIGURADO", 0) == 0,
                  std::string("2 sin bloque: ") + campo, l);
        comprueba(!tiene(r.log, std::string(campo) + ".enabled"), std::string("2 sin bloque no se lee enabled: ") + campo);
        comprueba(r.defectos == a.defectos, std::string("2 no cuenta para el resumen: ") + campo);
    }
    {
        json j = repo;
        j["ml"].erase("level2");
        const auto r = cargar(j, "sinl2");
        comprueba(r.ok && tiene(linea_de(r.log, "ml.level2.ransomware"), "CFG_NO_CONFIGURADO"),
                  "2 sin level2 entero: ransomware no configurada", r.log);
    }

    // 3
    {
        json j = repo;
        for (const char* k : {"ddos_v2", "level1", "level2", "level3"}) j["ml"].erase(k);
        const auto r = cargar(j, "ninguna");
        comprueba(r.ok && cuenta(r.log, "[CONFIG] comp=ml-detector campo=ml valor=ninguna_cabeza origen=json "
                                        "id=CFG_SOLO_CAPTURA ") == 1 &&
                      !tiene(r.log, "motivo=sin_cabezas") && r.avisos == a.avisos && r.defectos == a.defectos,
                  "3 sin ninguna cabeza: modo solo captura, que no cuenta", r.log);
        json k = repo;
        k["ml"]["ddos_v2"]["enabled"] = false;
        const auto s = cargar(k, "apagadas");
        comprueba(s.ok && tiene(s.log, "id=CFG_SOLO_CAPTURA") && s.avisos == a.avisos, "3 todas apagadas: lo mismo", s.log);
        comprueba(!tiene(s.log, "ml.ddos_v2.k_ratio"), "3 ddos_v2 apagada: k_ratio no se lee");
        comprueba(!tiene(a.log, "CFG_SOLO_CAPTURA") && !tiene(a.log, "motivo=sin_cabezas"),
                  "3 con una activa no hay ni modo solo captura ni aviso");
    }

    // 4
    {
        json j = repo;
        j["ml"]["level1"]["enabled"] = true;
        const auto r = cargar(j, "l1on");
        comprueba(r.ok && r.c.ml.level1.enabled && r.c.ml.level1.models_base_dir == "models/production" &&
                      r.c.ml.level1.model_file == "level1/level1_attack_detector.onnx",
                  "4 true + rutas: activa con las rutas del JSON", r.log);
        comprueba(tiene(r.log, "campo=ml.level1.model_file valor=level1/level1_attack_detector.onnx origen=json") &&
                      tiene(r.log, "campo=ml.level1.threshold valor=0.65 origen=json") &&
                      tiene(r.log, "campo=ml.level1.inference.intra_op_threads valor=4 origen=json") &&
                      r.c.ml.level1.inference.warmup_iterations == 10 && r.c.ml.level1.inference.enable_model_warmup,
                  "4 true + rutas: umbral e inferencia del JSON", r.log);
        comprueba(!tiene(a.log, "models_base_dir"), "4 false + rutas: ni se activa ni dice las rutas");

        for (const auto& [clave, valor, motivo] :
             {std::tuple{"model_file", json(), "ausente"}, {"models_base_dir", json(), "ausente"},
              {"model_file", json(""), "formato"}, {"models_base_dir", json(5), "tipo"},
              {"model_file", json("a\nb"), "formato"}}) {
            json k = j;
            if (valor.is_null()) k["ml"]["level1"].erase(clave);
            else k["ml"]["level1"][clave] = valor;
            const auto s = cargar(k, "l1mal");
            const auto l = linea_de(s.log, std::string("ml.level1.") + clave);
            comprueba(s.ok && !s.c.ml.level1.enabled && l.rfind("[CONFIG-AVISO]", 0) == 0 &&
                          tiene(l, std::string("motivo=") + motivo) && tiene(l, "no tiene valor por defecto") &&
                          !tiene(s.log, "ml.level1.threshold"),
                      std::string("4 true sin ") + clave + " válida (" + motivo + "): no se activa y avisa", l);
            comprueba(s.avisos == a.avisos + 1, std::string("4 el aviso cuenta: ") + clave);
        }
        json k = repo;
        k["ml"]["level1"].erase("model_file");
        k["ml"]["level1"].erase("models_base_dir");
        const auto s = cargar(k, "l1offsin");
        comprueba(s.ok && !s.c.ml.level1.enabled && s.avisos == a.avisos, "4 false sin rutas: apagada y sin aviso");
    }

    // 5
    for (const auto& [valor, motivo, esperado] :
         {std::tuple{json(0.9), "", 0.9f}, {json(), "ausente", 0.75f}, {json(1.5), "rango", 0.75f},
          {json(-0.1), "rango", 0.75f}, {json("0,65"), "tipo", 0.75f}, {json("0.65"), "tipo", 0.75f}}) {
        json j = repo;
        j["ml"]["level2"]["ransomware"]["enabled"] = true;
        if (valor.is_null()) j["ml"]["level2"]["ransomware"].erase("threshold");
        else j["ml"]["level2"]["ransomware"]["threshold"] = valor;
        const auto r = cargar(j, "umbral");
        const auto l = linea_de(r.log, "ml.level2.ransomware.threshold");
        const bool linea_ok = motivo[0] == '\0' ? l.rfind("[CONFIG] ", 0) == 0 && tiene(l, "origen=json")
                                                : l.rfind("[CONFIG-DEFAULT] ", 0) == 0 && tiene(l, "valor=0.75") &&
                                                      tiene(l, std::string("motivo=") + motivo);
        comprueba(r.ok && r.c.ml.level2.ransomware.enabled && r.c.ml.level2.ransomware.threshold == esperado && linea_ok,
                  "5 umbral " + valor.dump(), l);
    }

    // 6
    {
        json j = repo;
        j["ml"]["models_base_dir"] = "otro/dir";
        j["ml"]["thresholds"] = json{{"level1_attack", 0.1}, {"level2_ransomware", 0.2}, {"level3_web", 0.3},
                                     {"level3_internal", 0.4}};
        j["ml"]["inference"] = json{{"enable_model_warmup", false}, {"warmup_iterations", 1}, {"intra_op_threads", 1}};
        j["ml"]["level1"]["features_count"] = 48;
        j["ml"]["level2"]["ransomware"]["enabled"] = true;
        const auto r = cargar(j, "movidos");
        const auto movidos = ml_detector::ConfigLoader::campos_movidos();
        comprueba(movidos.size() == 8, "6 la lista de movidos tiene 8", std::to_string(movidos.size()));
        for (const auto& [antes, ahora] : movidos) {
            const auto l = linea_de(r.log, antes);
            comprueba(l.rfind("[CONFIG-OBSOLETO] ", 0) == 0 && tiene(l, "ahora va en " + ahora),
                      "6 " + antes + " dice que va en " + ahora, l);
        }
        const auto l = linea_de(r.log, "ml.level1.features_count");
        comprueba(l.rfind("[CONFIG-OBSOLETO] ", 0) == 0 && tiene(l, "modelo ONNX"), "6 features_count: lo dice el modelo",
                  l);
        comprueba(r.ok && cuenta(r.log, "[CONFIG-OBSOLETO]") == 9, "6 nueve obsoletos",
                  std::to_string(cuenta(r.log, "[CONFIG-OBSOLETO]")));
        comprueba(r.c.ml.level2.ransomware.threshold == 0.75f, "6 el umbral del sitio antiguo (0.2) no se aplica");
        comprueba(r.defectos == a.defectos, "6 los obsoletos no cuentan en el resumen");
    }

    std::printf("[CONFIG-CABEZAS] %d casos, %d fallos\n", g_casos, g_fallos);
    return g_fallos == 0 ? 0 : 1;
}
