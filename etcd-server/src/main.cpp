// etcd-server/src/main.cpp
// Day 54: Compatible con namespace etcd_server::
//
// Co-authored-by: Claude (Anthropic)
// Co-authored-by: Alonso

#include "etcd_server/etcd_server.hpp"
#include "etcd_server/secrets_manager.hpp"
#include "etcd_server/etcd_server_config.hpp"
#include "etcd_server/etcd_server_authz.hpp"
#include "etcd_server/etcd_server_almacen.hpp"
#include "etcd_server/etcd_registry_store.hpp"
#include "etcd_server/etcd_server_claves.hpp"   // [ETCD-CLAVES-D314]
#include "etcd_server/vigia_vault.hpp"          // [VAULT-VIGIA-D358]
#include "etcd_server/vault_secret_store.hpp"   // [ETCD-CLAVES-D314]
#include "etcd_server/protegidos_servidor.hpp"   // [PROTEGIDOS-MANIFIESTO-D318]
#include <nlohmann/json.hpp>
#include <iostream>
#include <csignal>
#include <exception>
#include <vault_client/crypto_provider.h>
#include <fstream>
#include <filesystem>
#include <vault_client/autonomy_publisher.h>
#include <vault_client/crypto_autonomy.h>
#include <vault_client/autonomy_state_writer.h>
#include <sodium.h>
#include <sstream>
#include "alert_client.hpp"
#include "argus/ruta_config.hpp"   // [RUTA-CONFIG-D357]
#include "argus/config_nlohmann.hpp"  // [CONFIG-REGISTRO-D359]
#include "argus/json_estricto.hpp"  // [JSON-ESTRICTO-D369]
#include <iomanip>
#include <optional>
#include <cstdio>

// [PROTEGIDOS-MANIFIESTO-D318] declarado ANTES que g_server: se destruye después (el servidor lo usa hasta pararse)
std::unique_ptr<argus::protegidos::AlmacenProtegidos> g_protegidos;
std::unique_ptr<EtcdServer> g_server;
std::shared_ptr<etcd_server::SecretsManager> g_secrets_manager;

void signal_handler(int signal) {
    std::cout << std::endl << "📡 Recibida señal " << signal << ", cerrando etcd-server..." << std::endl;
    if (g_server) {
        g_server->stop();
    }
    exit(0);
}

int main(int argc, char** argv) {
    // SET_TERMINATE — DAY 100 (ADR-022: fail-closed, unhandled exceptions)
    std::set_terminate([]() {
        std::cerr << "[FATAL] std::terminate() called — unhandled exception or contract violation\n";
        std::abort();
    });
    std::cout << "🚀 Iniciando etcd-server v0.3 - Day 54 Grace Period..." << std::endl;

    // [ETCD-CONFIG-D312] -c/--config RUTA y --check-config (lee y valida el JSON y sale:
    // 0 sin defectos, 1 con alguno; los obsoletos solo avisan). El JSON es la ley: si no se puede leer, o un campo
    // falta o está mal, se avisa ([CONFIG-DEFAULT]) y se usa el defecto validado.
    std::optional<std::string> arg_config;
    bool check_only = false;
    for (int i = 1; i < argc; ++i) {
        const std::string a = argv[i];
        if ((a == "-c" || a == "--config") && i + 1 < argc) {
            arg_config = argv[++i];
        } else if (a == "--check-config") {
            check_only = true;
        } else {
            std::cerr << "Uso: etcd-server [-c|--config RUTA] [--check-config]" << std::endl;
            return 2;
        }
    }
    // [RUTA-CONFIG-D357] la misma regla que firewall, sniffer y ml-detector (argus/ruta_config.hpp), y una sola ruta para
    // todo el proceso: lector, identidad Ed25519 y registro. --check-config no arranca nada y acepta cualquier ruta:
    // Ansible valida con él el fichero temporal ANTES de escribirlo en /etc/ml-defender/ (deploy_configs.yml).
    std::string config_path;
    if (check_only) {
        config_path = arg_config.value_or(argus::ruta_config::kEtcdServer);
    } else {
        const auto ruta = argus::ruta_config::resolver("etcd-server", arg_config, argus::ruta_config::kEtcdServer, std::cout);
        if (!ruta) return 1;
        config_path = *ruta;
    }
    // [CONFIG-REGISTRO-D359] cada campo, con su valor y su origen; lo que no sale del JSON, en [CONFIG-RESUMEN]
    argus::config_log::Registro registro("etcd-server", std::cout);
    if (!arg_config && !check_only) registro.contar_defecto("fichero");
    nlohmann::json root = nlohmann::json::object();
    bool fichero_ok = false;
    {
        std::ifstream f(config_path);
        if (!f.good()) {
            registro.aviso("fichero", "ausente", "no se puede abrir " + config_path + ": se usan los defectos de todos los campos");
        } else {
            try {
                root = nlohmann::json::parse(f);
                fichero_ok = true;
                argus::json_estricto::avisar(f, registro);  // [JSON-ESTRICTO-D369]
            } catch (const std::exception& e) {
                registro.aviso("fichero", "formato", config_path + " no es JSON válido (" + e.what() +
                                                         "): se usan los defectos de todos los campos");
            }
        }
    }
    const auto leida = argus::etcdcfg::parse_etcd_server_config(root, registro);
    const auto& cfg = leida.cfg;
    // [ETCD-AUTHZ-D313] bloques tls y authz del mismo JSON
    const auto leida_tls = argus::etcdcfg::parse_tls_config(root, registro);
    const auto& tls = leida_tls.cfg;
    auto leida_authz = argus::etcdauthz::parse_authz(root, registro);
    // [ETCD-REGISTRO-D313] bloque almacen (etcd real | memoria de transición)
    const auto leida_almacen = argus::etcdcfg::parse_almacen_config(root, registro);
    const auto& almacen_cfg = leida_almacen.cfg;
    // [ETCD-CLAVES-D314] bloque almacen_claves (Vault | memoria de transición). Direcciones y certificados de Vault
    // ausentes o mal formados en modo vault: [ETCD-VAULT-FATAL], no se arranca (decisión de Alonso DAY314)
    const auto leida_claves = argus::etcdcfg::parse_almacen_claves_config(root, registro);
    const auto& claves_cfg = leida_claves.cfg;
    // [PROTEGIDOS-MANIFIESTO-D318] bloque protegidos (hospital_id; sin defecto sano: ausente = 503 en /v1/protegidos)
    const auto protegidos_cfg = argus::protegidos::parse_protegidos_config(root, registro, std::cout);
    const long long avisos_repetir_segundos = argus::config_nlohmann::repetir_segundos(root, registro);
    registro.escribir_resumen();
    const auto defectos = registro.defectos();
    const auto avisos = registro.avisos();
    // En mtls, los tres ficheros deben poder leerse: si no, el servidor no arranca ([ETCD-TLS-FATAL])
    int tls_ilegibles = 0;
    if (tls.modo == "mtls") {
        for (const auto* r : {&tls.ca_file, &tls.cert_file, &tls.key_file}) {
            std::ifstream f(*r, std::ios::binary);
            if (!f.good() || f.peek() == std::ifstream::traits_type::eof()) {
                std::cerr << "[ETCD-TLS-FATAL] no se puede leer " << *r << " (o está vacío)" << std::endl;
                ++tls_ilegibles;
            }
        }
    }
    // En modo etcd, los certificados del almacén deben poder leerse; si no, el registro no estará disponible (503),
    // pero el proceso arranca igual (no es TLS de servicio): aviso [ETCD-ALMACEN-FICHERO]
    int almacen_ilegibles = 0;
    // [ETCD-ALMACEN-FATAL-D315] con campos fatales no se miran los ficheros (las rutas pueden ser las de ejemplo)
    const int almacen_fatales = static_cast<int>(leida_almacen.fatales.size());
    if (almacen_cfg.modo == "etcd" && almacen_fatales == 0) {
        for (const auto* r : {&almacen_cfg.ca_file, &almacen_cfg.cert_file, &almacen_cfg.key_file}) {
            std::ifstream f(*r, std::ios::binary);
            if (!f.good() || f.peek() == std::ifstream::traits_type::eof()) {
                std::cerr << "[ETCD-ALMACEN-FICHERO] no se puede leer " << *r
                          << " (o está vacío): el registro no estará disponible (503)" << std::endl;
                ++almacen_ilegibles;
            }
        }
    } else if (almacen_cfg.modo == "memoria") {
        std::cerr << "[ETCD-ALMACEN-MEMORIA] almacen.modo=memoria: el registro vive solo en memoria y se pierde al "
                     "reiniciar. Solo para el smoke enterprise de emecas++ (DEBT-VAULT-ENTERPRISE-SMOKE-VM-001)" << std::endl;
    }
    // [ETCD-CLAVES-D314] en modo vault, los certificados para Vault deben poder leerse: si no, no hay claves nunca
    // (error de configuración, no un fallo pasajero): fatal como los de TLS
    int claves_ilegibles = 0;
    if (claves_cfg.modo == "vault" && leida_claves.fatales.empty()) {
        for (const auto* r : {&claves_cfg.ca_file, &claves_cfg.cert_file, &claves_cfg.key_file}) {
            std::ifstream f(*r, std::ios::binary);
            if (!f.good() || f.peek() == std::ifstream::traits_type::eof()) {
                std::cerr << "[ETCD-VAULT-FATAL] no se puede leer " << *r << " (o está vacío): sin él no hay login en "
                          << "Vault; no se arranca" << std::endl;
                ++claves_ilegibles;
            }
        }
    } else if (claves_cfg.modo == "memoria") {
        std::cerr << "[ETCD-CLAVES-MEMORIA] almacen_claves.modo=memoria: las claves HMAC viven solo en memoria y se "
                     "pierden al reiniciar. Solo para el smoke enterprise de emecas++ (DEBT-VAULT-ENTERPRISE-SMOKE-VM-001)" << std::endl;
    }
    const int claves_fatales = static_cast<int>(leida_claves.fatales.size()) + claves_ilegibles;
    if (check_only) {
        const bool limpio = fichero_ok && defectos == 0 && avisos == 0 && tls_ilegibles == 0 && almacen_ilegibles == 0 &&
                            almacen_fatales == 0 && claves_fatales == 0;
        std::cout << "[ETCD-CONFIG-CHECK] " << config_path << ": " << (limpio ? "OK" : "CON DEFECTOS")
                  << " (defectos=" << defectos << ", avisos=" << avisos << ", obsoletos=" << leida.obsoletos << ", tls.modo=" << tls.modo
                  << ", ficheros_tls_ilegibles=" << tls_ilegibles << ", almacen.modo=" << almacen_cfg.modo
                  << ", ficheros_almacen_ilegibles=" << almacen_ilegibles << ", almacen_fatales=" << almacen_fatales
                  << ", almacen_claves.modo=" << claves_cfg.modo
                  << ", claves_fatales=" << claves_fatales << ")" << std::endl;
        return limpio ? 0 : 1;
    }

    if (almacen_fatales > 0) {
        std::cerr << "[ETCD-ALMACEN-FATAL] " << almacen_fatales << " problemas en almacen de " << config_path
                  << ": el etcd-server no arranca (revisar con --check-config)" << std::endl;
        return 1;
    }
    if (claves_fatales > 0) {
        std::cerr << "[ETCD-VAULT-FATAL] " << claves_fatales << " problemas en almacen_claves de " << config_path
                  << ": el etcd-server no arranca (revisar con --check-config)" << std::endl;
        return 1;
    }

    std::signal(SIGINT, signal_handler);
    std::signal(SIGTERM, signal_handler);

    try {
        // ═══════════════════════════════════════════════════════════
        // STEP 1: Initialize SecretsManager (Day 54)
        // ═══════════════════════════════════════════════════════════
        // ═══════════════════════════════════════════════════════════
        // STEP 0: ICryptoProvider — identidad criptográfica (ADR-044 DAY 151)
        // SeedClient + CryptoTransport (canal ZeroMQ) NO se tocan — Opción B.
        // ICryptoProvider gestiona identidad Ed25519 y bootstrap status.
        // ═══════════════════════════════════════════════════════════

        // ═══════════════════════════════════════════════════════════
        // STEP 0b: CryptoAutonomyStateMachine + AutonomyPublisher (DAY 156)
        // DEBT-AUTONOMY-CRYPTO-INTEGRATION-001
        // etcd-server es el único publisher de autonomía en el nodo (Q1 DAY 155).
        // ═══════════════════════════════════════════════════════════
        // [ETCD-CONFIG-D312] /run/argus ANTES del AutonomyPublisher: su socket ipc vive ahí. Si faltaba (VM etcd,
        // DAY312) el arranque moría con "No such file or directory"; se creaba más abajo, tarde.
        std::filesystem::create_directories("/run/argus");
        const std::string autonomy_endpoint = "ipc:///run/argus/autonomy.sock";
        ml_defender::common::AutonomyPublisher autonomy_pub(
            autonomy_endpoint, "etcd-server", 0
        );
        ml_defender::CryptoAutonomy autonomy_sm(
            "etcd-server",
            autonomy_pub.make_callback()
        );
        std::cout << "✅ AutonomyPublisher + CryptoAutonomySM inicializados" << std::endl;
        std::cout << "   endpoint: " << autonomy_endpoint << std::endl;

        std::cout << std::endl;
        std::cout << "═══════════════════════════════════════════════════════" << std::endl;
        std::cout << "  STEP 0: ICryptoProvider — identidad Ed25519         " << std::endl;
        std::cout << "═══════════════════════════════════════════════════════" << std::endl;

        ml_defender::CryptoProviderConfig crypto_cfg;
        crypto_cfg.component_name        = "etcd-server";
        crypto_cfg.component_config_path = config_path;  // [RUTA-CONFIG-D357] el JSON de -c (antes, un directorio fijo)

        auto crypto_provider = ml_defender::CryptoProvider::create(crypto_cfg);
        auto crypto_material = crypto_provider->get_material();

        // ═══════════════════════════════════════════════════════════
        // STEP 0c: AutonomyStateWriter — persistencia de estado (DAY 157)
        // DEBT-AUTONOMY-STATE-PERSISTENCE-001
        // ═══════════════════════════════════════════════════════════
        ml_defender::AutonomyStateWriter autonomy_writer;
        uint64_t autonomy_sequence = 0;

        // Leer estado previo firmado con la clave pública del componente
        auto persisted = autonomy_writer.read_and_verify(crypto_material.pk);
        if (persisted.has_value() &&
            persisted->mode == ml_defender::OperationalMode::AUTONOMOUS)
        {
            std::cout << "[autonomy] Estado persistido: AUTONOMOUS (seq="
                      << persisted->sequence << ") — arrancando en AUTONOMOUS"
                      << std::endl;
            autonomy_sm.on_vault_unreachable();
            autonomy_sequence = persisted->sequence;
        } else {
            std::cout << "[autonomy] Sin estado AUTONOMOUS persistido — arrancando NORMAL"
                      << std::endl;
        }

        // Fingerprint hex
        char fp_buf[65] = {};
        for (size_t i = 0; i < crypto_material.fingerprint.size(); ++i) {
            snprintf(fp_buf + i * 2, 3, "%02x", crypto_material.fingerprint[i]);
        }
        std::string fingerprint_hex(fp_buf);

        // Escribir /run/argus/etcd-bootstrap-status.json (0600)
        // Fichero efímero: indica material criptográfico válido antes del arranque.
        // Se borra tras g_server->start().
        const std::string bootstrap_path = "/run/argus/etcd-bootstrap-status.json";
        try {
            // DEBT-BOOTSTRAP-STATUS-SIGNATURE-001 (DAY 157)
            // Construir JSON canónico a firmar (sin signature_hex, claves ordenadas)
            const std::string provider_str =
                crypto_provider->is_healthy() ? "ok" : "degraded";
            const std::string canonical =
                std::string("{") +
                "\"component\":\"etcd-server\"," +
                "\"fingerprint\":\"" + fingerprint_hex + "\"," +
                "\"from_cache\":" + (crypto_material.from_cache ? "true" : "false") + "," +
                "\"key_version\":" + std::to_string(crypto_material.key_version) + "," +
                "\"provider\":\"" + provider_str + "\"," +
                "\"timestamp\":\"" + crypto_material.derivation_timestamp + "\"" +
                "}";

            // Firmar con Ed25519 (mismo patrón que autonomy_state_writer.h)
            std::array<uint8_t, crypto_sign_BYTES> sig{};
            unsigned long long sig_len = 0;
            if (crypto_sign_detached(
                    sig.data(), &sig_len,
                    reinterpret_cast<const uint8_t*>(canonical.data()),
                    canonical.size(),
                    crypto_material.sk.data()) != 0)
            {
                throw std::runtime_error("crypto_sign_detached falló en bootstrap status");
            }

            // Convertir firma a hex
            std::ostringstream sig_oss;
            sig_oss << std::hex << std::setfill('0');
            for (size_t i = 0; i < sig_len; ++i)
                sig_oss << std::setw(2) << static_cast<unsigned>(sig[i]);
            const std::string sig_hex = sig_oss.str();

            // Escribir JSON final con signature_hex — escritura atómica tmp→rename
            const std::string tmp_path = bootstrap_path + ".tmp";
            {
                std::ofstream bsf(tmp_path);
                bsf << "{\n"
                    << "  \"component\": \"etcd-server\",\n"
                    << "  \"provider\": \"" << provider_str << "\",\n"
                    << "  \"fingerprint\": \"" << fingerprint_hex << "\",\n"
                    << "  \"key_version\": " << crypto_material.key_version << ",\n"
                    << "  \"from_cache\": " << (crypto_material.from_cache ? "true" : "false") << ",\n"
                    << "  \"timestamp\": \"" << crypto_material.derivation_timestamp << "\",\n"
                    << "  \"signature_hex\": \"" << sig_hex << "\"\n"
                    << "}\n";
                bsf.flush();
            }
            // fsync via FILE* para durabilidad antes del rename
            {
                FILE* f = ::fopen(tmp_path.c_str(), "r");
                if (f) { ::fsync(::fileno(f)); ::fclose(f); }
            }
            std::rename(tmp_path.c_str(), bootstrap_path.c_str());
            std::filesystem::permissions(bootstrap_path,
                std::filesystem::perms::owner_read | std::filesystem::perms::owner_write,
                std::filesystem::perm_options::replace);
            std::cout << "✅ ICryptoProvider OK — fingerprint: "
                      << fingerprint_hex.substr(0, 16) << "..." << std::endl;
            std::cout << "✅ Bootstrap status firmado (Ed25519): " << bootstrap_path << std::endl;
        } catch (const std::exception& e) {
            // No fatal — el fichero es informativo, no bloquea el arranque
            std::cerr << "⚠️  No se pudo escribir bootstrap status: " << e.what() << std::endl;
        }

        std::cout << std::endl;
        std::cout << "═══════════════════════════════════════════════════════" << std::endl;
        std::cout << "  Initializing SecretsManager (Day 54)" << std::endl;
        std::cout << "═══════════════════════════════════════════════════════" << std::endl;

        // [ETCD-CLAVES-D314] ventana de dos sobre el almacén de claves (Vault en la VM etcd; memoria solo en el smoke
        // enterprise de emecas++). Los parámetros, del JSON (validado por argus::etcdcfg)
        std::unique_ptr<argus::claves::ISecretStore> almacen_claves;
        if (claves_cfg.modo == "vault") {
            almacen_claves = std::make_unique<argus::claves::VaultSecretStore>(claves_cfg, std::cout);
        } else {
            almacen_claves = std::make_unique<argus::claves::MemoriaSecretStore>();
        }
        const etcd_server::SecretsConfig sec{cfg.grace_period_seconds, cfg.default_key_length_bytes,
                                             cfg.min_rotation_interval_seconds};
        g_secrets_manager = std::make_shared<etcd_server::SecretsManager>(
            sec, std::move(almacen_claves), claves_cfg.modo == "memoria", claves_cfg.aviso_intervalo_s,
            claves_cfg.sondeo_s);
        g_secrets_manager->comprobar_al_arrancar();
        g_secrets_manager->arrancar_monitor();

        // ═══════════════════════════════════════════════════════════
        // STEP 2: Initialize EtcdServer
        // ═══════════════════════════════════════════════════════════
        std::cout << std::endl;
        std::cout << "═══════════════════════════════════════════════════════" << std::endl;
        std::cout << "  Initializing EtcdServer" << std::endl;
        std::cout << "═══════════════════════════════════════════════════════" << std::endl;

        std::unique_ptr<argus::almacen::IRegistryStore> almacen;
        if (almacen_cfg.modo == "etcd") {
            almacen = std::make_unique<argus::almacen::EtcdRegistryStore>(almacen_cfg);
        } else {
            almacen = std::make_unique<argus::almacen::MemoriaRegistryStore>();
        }
        g_server = std::make_unique<EtcdServer>(cfg, tls, std::move(leida_authz.reglas), almacen_cfg,
                                                std::move(almacen), config_path);
        g_server->set_secrets_manager(g_secrets_manager.get());

        // [PROTEGIDOS-MANIFIESTO-D318] ADR-060 8e.3b: el manifiesto de protegidos, en el mismo etcd que el registro (su
        // propio cliente) y verificado con la clave pública compilada (F-A, la misma que el firewall-acl-agent)
        {
            const auto& k = argus::protegidos::claves_protegidos_compiladas();
            std::cout << "[PROTEGIDOS-CLAVE] actual huella=" << argus::protegidos::huella_clave_protegidos(k.actual)
                      << (k.hay_siguiente ? " siguiente huella=" + argus::protegidos::huella_clave_protegidos(k.siguiente)
                                          : std::string(" siguiente=ninguna"))
                      << " (compiladas) hospital=" << (protegidos_cfg.hospital_id.empty()
                                                           ? std::string("SIN CONFIGURAR (503)")
                                                           : protegidos_cfg.hospital_id)
                      << std::endl;
            std::unique_ptr<argus::almacen::IRegistryStore> almacen_prot;
            if (almacen_cfg.modo == "etcd") {
                almacen_prot = std::make_unique<argus::almacen::EtcdRegistryStore>(almacen_cfg);
            } else {
                almacen_prot = std::make_unique<argus::almacen::MemoriaRegistryStore>();
            }
            g_protegidos = std::make_unique<argus::protegidos::AlmacenProtegidos>(
                std::move(almacen_prot), k, protegidos_cfg.hospital_id, std::cout);
            g_server->set_protegidos(g_protegidos.get());
        }

        if (!g_server->initialize()) {
            std::cerr << "❌ Error inicializando etcd-server" << std::endl;
            return 1;
        }

        std::cout << "✅ etcd-server inicializado correctamente" << std::endl;
        std::cout << std::endl;

        // ═══════════════════════════════════════════════════════════
        // STEP 3: Start Server ([ETCD-AUTHZ-D313] rutas y permisos: las líneas [ETCD-AUTHZ] de arriba)
        // ═══════════════════════════════════════════════════════════
        std::cout << "🌐 Escuchando en " << (tls.modo == "mtls" ? "https://" : "http://") << cfg.host << ":"
                  << cfg.port << std::endl;
        g_server->start();

        // ═══════════════════════════════════════════════════════════
        // STEP 4: registro y latido del propio etcd-server, EN PROCESO ([ETCD-AUTHZ-D313], decisión de Alonso DAY313)
        // Antes: HttpEtcdRegistrar + CryptoEpochCoordinator contra sí mismo por HTTP (registro, latido cada 30 s y
        // sondeo de /v1/epoch cada 2 s, cuyo callback solo escribía en el log). Con HTTPS ese bucle fallaba; ahora va
        // directo a su ComponentRegistry y GET /components sigue mostrándolo. [ADR045-FUERA-D316] /v1/epoch, fuera.
        // ═══════════════════════════════════════════════════════════
        const std::string yo = nlohmann::json{
            {"component", "etcd-server"},
            {"key_version", crypto_material.key_version},
            {"family", crypto_material.family},
            {"started_with_cache", crypto_material.from_cache}
        }.dump();
        if (g_server->register_component("etcd-server", yo)) {
            std::cout << "✅ etcd-server registrado en proceso (sin red)" << std::endl;
        } else {
            std::cerr << "❌ etcd-server no se pudo registrar en proceso (almacén no disponible): se reintenta con "
                         "cada latido" << std::endl;
        }
        auto last_self_heartbeat = std::chrono::steady_clock::now();
        auto last_tls_warning = std::chrono::steady_clock::now();

        // Borrar bootstrap status — servidor activo y aceptando conexiones
        try {
            std::filesystem::remove(bootstrap_path);
            std::cout << "✅ Bootstrap status eliminado (servidor activo)" << std::endl;
        } catch (...) {}

        // ── Health-check loop con SM de autonomía (DAY 156) ──────────────
        // [VAULT-VIGIA-D358] si ya se sabe que Vault no responde (se arrancó de la caché) o el estado guardado no es
        // NORMAL, la primera comprobación es inmediata
        auto last_vault_check = std::chrono::steady_clock::now();
        auto last_autonomy_notice = last_vault_check;
        if (!crypto_provider->is_healthy() || autonomy_sm.current_mode() != ml_defender::OperationalMode::NORMAL) {
            last_vault_check -= std::chrono::seconds(cfg.vault_check_seconds);
        }

        // ── AlertClient (DEBT-ALERTING-EDGE-SOS-001) ─────────────────────────────
        // [ETCD-CONFIG-D312] el mismo JSON ya leído (-c/--config), no una segunda lectura de una ruta fija
        argus::AlertClient alert_client([&]() -> nlohmann::json {
            if (root.is_object() && root.contains("alerting")) return root;
            return nlohmann::json{{"alerting", {{"enabled", false}}}};
        }());
        argus::config_log::Repetidor repetidor(avisos_repetir_segundos, std::chrono::steady_clock::now());  // [CONFIG-REGISTRO-D359]
        while (g_server->is_running()) {
            auto now     = std::chrono::steady_clock::now();
            if (repetidor.toca(now)) registro.escribir_resumen();
            auto elapsed = std::chrono::duration_cast<std::chrono::seconds>(
                               now - last_vault_check).count();

            // [ETCD-AUTHZ-D313] latido propio en proceso, cada heartbeat.interval_seconds
            if (std::chrono::duration_cast<std::chrono::seconds>(now - last_self_heartbeat).count() >=
                cfg.heartbeat_interval_seconds) {
                // [ETCD-REGISTRO-D313] si el almacén no respondía al arrancar (o lo perdió), se vuelve a registrar
                if (!g_server->update_heartbeat("etcd-server") && g_server->register_component("etcd-server", yo)) {
                    std::cout << "✅ etcd-server registrado en proceso (reintento)" << std::endl;
                }
                last_self_heartbeat = now;
            }
            // [ETCD-AUTHZ-D313] en modo http, aviso periódico: que nadie lo olvide encendido
            if (tls.modo != "mtls" &&
                std::chrono::duration_cast<std::chrono::seconds>(now - last_tls_warning).count() >=
                    tls.aviso_http_intervalo_s) {
                std::cerr << "[ETCD-TLS-DESACTIVADO] sirviendo HTTP en claro sin autenticación en " << cfg.host << ":"
                          << cfg.port << " (tls.modo=http, solo para el smoke enterprise de emecas++)" << std::endl;
                last_tls_warning = now;
            }

            // [VAULT-VIGIA-D358] solo si la identidad sale de un servicio (Vault): se le vuelve a preguntar. Puede tardar
            // hasta el timeout del cliente (5 s) más su jitter (1 s); las peticiones HTTP van en otros hilos.
            if (crypto_provider->source_is_remote() && elapsed >= cfg.vault_check_seconds) {
                using argus::vigia::Accion;
                const bool vault_ok = crypto_provider->refresh();
                now = std::chrono::steady_clock::now();
                const auto desde_aviso =
                    std::chrono::duration_cast<std::chrono::seconds>(now - last_autonomy_notice).count();
                const auto persistir = [&](ml_defender::OperationalMode modo, const char* motivo) {
                    try {
                        autonomy_writer.write(modo, crypto_material.sk, "etcd-server", motivo, ++autonomy_sequence);
                        std::cout << "[autonomy] Estado " << ml_defender::operational_mode_str(modo)
                                  << " persistido (seq=" << autonomy_sequence << ")" << std::endl;
                    } catch (const std::exception& e) {
                        std::cerr << "[autonomy] WARN: no se pudo persistir estado: " << e.what() << std::endl;
                    }
                };
                switch (argus::vigia::decidir(autonomy_sm.current_mode(), vault_ok,
                                              crypto_provider->get_operational_mode(), desde_aviso,
                                              cfg.autonomy_notice_seconds)) {
                    case Accion::Entrar:
                        std::cout << "[autonomy] Vault KO → AUTONOMOUS: se sigue con las claves ya cargadas" << std::endl;
                        autonomy_sm.on_vault_unreachable();
                        alert_client.send_sos({
                            .node            = "etcd-server",
                            .component       = "etcd-server",
                            .event           = "AUTONOMOUS_STATE_ACTIVATED",
                            .pipeline_status = "vault_unreachable"
                        });
                        persistir(ml_defender::OperationalMode::AUTONOMOUS, "vault_unreachable");
                        last_autonomy_notice = now;
                        break;
                    case Accion::Salir:
                        std::cout << "[autonomy] Vault OK → RECONCILING" << std::endl;
                        autonomy_sm.on_vault_restored();
                        // on_reconciliation_ok() se llamará tras validar material
                        // DEBT-CRYPTO-RECONCILIATION-001
                        autonomy_sm.on_reconciliation_ok();
                        persistir(ml_defender::OperationalMode::NORMAL, "vault_restored");
                        break;
                    case Accion::Degradar:
                        std::cerr << "[autonomy] la derivación de claves falla con lo que da Vault → DEGRADED (posible "
                                     "manipulación); hay que revisar Vault y reiniciar" << std::endl;
                        autonomy_sm.on_tamper_detected();
                        alert_client.send_sos({
                            .node            = "etcd-server",
                            .component       = "etcd-server",
                            .event           = "DEGRADED_STATE_ACTIVATED",
                            .pipeline_status = "tamper_detected"
                        });
                        last_autonomy_notice = now;
                        break;
                    case Accion::Avisar:
                        std::cerr << "[autonomy] AVISO: sigue en "
                                  << ml_defender::operational_mode_str(autonomy_sm.current_mode())
                                  << " (autonomy.notice_seconds=" << cfg.autonomy_notice_seconds << ")" << std::endl;
                        last_autonomy_notice = now;
                        break;
                    case Accion::Nada:
                        break;
                }
                last_vault_check = now;
            }

            std::this_thread::sleep_for(std::chrono::seconds(1));
        }

    } catch (const std::exception& e) {
        std::cerr << "❌ Excepción fatal: " << e.what() << std::endl;
        return 1;
    }

    std::cout << "👋 etcd-server terminado" << std::endl;
    return 0;
}