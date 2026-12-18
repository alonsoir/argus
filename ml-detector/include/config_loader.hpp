#pragma once
// ml_detector/include/config_loader.hpp
#include <string>
#include <utility>
#include <vector>
#include <nlohmann/json.hpp>

#include "argus/config_registro.hpp"  // [CONFIG-REGISTRO-D359]

namespace ml_detector {

/**
 * @brief Configuración COMPLETA del ML Detector Tricapa
 * Estructura 1:1 con ml_detector_config.json - JSON ES LA LEY
 */
struct DetectorConfig {
    // [CONFIG-RETIRADOS-D360] ransomware, traffic (web) e internal van compilados dentro del binario y sin certificar:
    // del JSON solo se lee si están encendidas y su umbral. Sus metadatos volverán cuando se rehagan (v2).
    struct CabezaEmbebida {
        bool enabled = false;
        float threshold = 0.0f;  // solo se lee con la cabeza encendida
    };

    // Network
    struct {
        struct {
            std::string endpoint;
            std::string mode;
            int high_water_mark;
        } input_socket;
        struct {
            std::string endpoint;
            std::string mode;
            int high_water_mark;
        } output_socket;
    } network;
    
    // ZMQ
    struct {
        struct {
            int linger_ms;
        } connection_settings;
    } zmq;
    
    // ETCD [ETCD-CLIENTE-D316] F1: el bloque tal cual; lo lee y valida etcd_client::leer_bloque_etcd() al arrancar
    // (antes: 12 campos obligatorios con get_required, 7 de ellos sin ningún uso)
    struct {
        nlohmann::json bloque;
    } etcd;
    
    // ML [CONFIG-RETIRADOS-D360] cada cabeza con todo lo suyo, o sin bloque (no configurada: enabled=false y nada más)
    struct {
        // [DDOS-V2-D293] cabeza DDoS v2 factorizada: etapa 1 = victim_rate_ratio >= k_ratio
        struct {
            bool enabled = false;
            double k_ratio = 3.0;
        } ddos_v2;
        
        // level1: el único modelo que se carga de fichero (ONNX). Sus rutas no tienen defecto; el número de rasgos lo
        // dice el modelo.
        struct {
            bool enabled = false;
            float threshold = 0.0f;  // solo se lee con la cabeza encendida
            std::string models_base_dir;
            std::string model_file;
            struct {
                bool enable_model_warmup = false;
                int warmup_iterations = 0;
                int intra_op_threads = 1;
            } inference;
        } level1;

        struct {
            CabezaEmbebida ransomware;
        } level2;

        struct {
            CabezaEmbebida internal;
            CabezaEmbebida web;
        } level3;

    } ml;
    
    // Monitoring
    struct {
        int stats_interval_seconds;
        int heads_log_interval_seconds = 60;  // [HEADS-INTERVALO-D305] resumen [HEADS]; [10, 3600] s, defecto 60
        struct {
            int max_memory_usage_mb;
        } alerts;
    } monitoring;
    
    // Logging
    struct {
        std::string level;
        std::string file;
    } logging;
    
    // Correlation Writer (bronce correlation_v1) — DAY 201/203
    // DEBT-CONFIG-BRONZE-HARDCODE-001 + DEBT-CIRCUIT-BRONZE-ROTATION-FOLLOW-001
    struct {
        std::string base_dir;
        int rotation_seconds;
        bool include_fast_alerts = false;  // [BRONZE-FASTALERT-D296] fast-alerts al bronce solo cuando sean fiables
    } correlation_writer;

    // [BRONCE-CLAVE-D310] cada cuanto el ml-detector pide su clave HMAC del bronce al etcd-server (entero en [10, 3600])
    struct {
        int check_interval_seconds = 60;
    } bronze_key;

    // [DDOS-DATASET-D287] dataset DDoS v2 de laboratorio (CSV plano); apagado por defecto
    struct {
        bool enabled = false;
        std::string base_dir;
    } ddos_dataset_writer;

    // Scoring thresholds (dual-score architecture)
    struct {
        float divergence_warn_threshold;   // score_divergence > X → DIVERGENCE source
        float malicious_threshold;         // final_score >= X → "MALICIOUS" / "DROP"
    } scoring;

    // [CONFIG-REGISTRO-D359] cada cuánto se repite [CONFIG-RESUMEN] (entero en [60, 86400])
    struct {
        long long repetir_segundos = argus::config_log::kRepetirDefecto;
    } config_avisos;
};

/**
 * @brief ConfigLoader - Lee ml_detector_config.json COMPLETO
 * REGLA: JSON es LA LEY. [CONFIG-RETIRADOS-D360] Si un campo falta o no vale (tipo, rango, formato), se aplica el
 * defecto del código (el mismo valor que trae el JSON de referencia), se dice con [CONFIG-DEFAULT] y el proceso arranca
 * igual. Excepción: una cabeza sin bloque no se configura, y una ruta de modelo no tiene defecto. Un fichero que no es
 * JSON sí impide arrancar: validarlo es cosa del despliegue.
 */
class ConfigLoader {
public:
    explicit ConfigLoader(const std::string& config_path);
    DetectorConfig load();
    static std::vector<std::string> campos_retirados();  // [CONFIG-RETIRADOS-D360] los que avisa con [CONFIG-OBSOLETO]
    static std::vector<std::pair<std::string, std::string>> campos_movidos();  // [CONFIG-RETIRADOS-D360] antes, ahora
    argus::config_log::Registro& registro() { return registro_; }  // lo que no salió del JSON [CONFIG-REGISTRO-D359]
    
private:
    std::string config_path_;
    nlohmann::json json_;
    argus::config_log::Registro registro_;

};

} // namespace ml_detector