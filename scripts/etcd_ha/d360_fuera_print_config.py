#!/usr/bin/env python3
"""d360_fuera_print_config.py - ml-detector: fuera ConfigLoader::print_config, que nadie llama (DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001) [CONFIG-RETIRADOS-D360]

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d360_fuera_print_config.py
Comprueba el sha256 de partida, las lineas que sustituye y el sha256 de llegada. Si algo no cuadra, no escribe nada.
Conserva el modo de los ficheros. No ejecuta git.
"""
import hashlib
import os
import sys

FICHEROS = [{'f': 'ml-detector/include/config_loader.hpp',
  'antes': '0eacd3318c30282b1f1b482e93715db4ccf4dcf55edde967e1acc73a858b0936',
  'despues': 'e1a65661c04906253c99a100ea65ac45edff4d23c184bc9adfd4b9b056ba818e',
  'trozos': [(340,
    ['    static void print_config(const DetectorConfig& config, bool verbose = false);'],
    [])]},
 {'f': 'ml-detector/src/config_loader.cpp',
  'antes': 'dcad731f813219e68e61a9f7d259af108d53f3718c1c2774d6bc6fe059485843',
  'despues': 'e1587b99c2a03edd429c15e1660c0b1a3db0d02e1672d0cd8504ea7b9c665513',
  'trozos': [(4,
    ['#include <iomanip>'],
    []),
   (513,
    ['void ConfigLoader::print_config(const DetectorConfig& config, bool verbose) {',
     '    std::cout << "\\n\u2554\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2557\\n";',
     '    std::cout <<   "\u2551  ML DETECTOR TRICAPA - CONFIGURATION                          \u2551\\n";',
     '    std::cout <<   "\u255a\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u255d\\n\\n";',
     '    ',
     '    std::cout << "\U0001f4e6 Component: " << config.component.name << " v" << config.component.version << "\\n";',
     '    std::cout << "   Mode: " << config.component.mode << "\\n";',
     '    std::cout << "   Node: " << config.node_id << " @ " << config.cluster_name << "\\n";',
     '    std::cout << "   Profile: " << config.active_profile << "\\n\\n";',
     '    ',
     '    std::cout << "\U0001f50c Network:\\n";',
     '    std::cout << "   Input:  " << config.network.input_socket.socket_type << " " ',
     '              << config.network.input_socket.mode << " " << config.network.input_socket.endpoint << "\\n";',
     '    std::cout << "   Output: " << config.network.output_socket.socket_type << " "',
     '              << config.network.output_socket.mode << " " << config.network.output_socket.endpoint << "\\n\\n";',
     '    ',
     '    std::cout << "\U0001f9f5 Threading:\\n";',
     '    std::cout << "   Workers: " << config.threading.worker_threads << "\\n";',
     '    std::cout << "   ML Inference: " << config.threading.ml_inference_threads << " threads\\n";',
     '    std::cout << "   Feature Extraction: " << config.threading.feature_extractor_threads << " threads\\n";',
     '    std::cout << "   CPU Affinity: " << (config.threading.cpu_affinity.enabled ? "\u2705 enabled" : "\u274c disabled") << "\\n\\n";',
     '    ',
     '    std::cout << "\U0001f916 ML Models:\\n";',
     '    std::cout << "   Base Dir: " << config.ml.models_base_dir << "\\n";',
     '    std::cout << "   Level 1: " << (config.ml.level1.enabled ? "\u2705" : "\u274c") ',
     '              << " " << config.ml.level1.name << " (" << config.ml.level1.features_count << " features)\\n";',
     '    std::cout << "   DDoS v2: " << (config.ml.ddos_v2.enabled ? "\u2705" : "\u274c")  // [DDOS-V1-RETIRE-D306]',
     '              << " (k_ratio=" << config.ml.ddos_v2.k_ratio << ")\\n";',
     '    std::cout << "   Level 2 Ransomware: " << (config.ml.level2.ransomware.enabled ? "\u2705" : "\u274c")',
     '              << " " << config.ml.level2.ransomware.name << " (" << config.ml.level2.ransomware.features_count << " features)\\n";',
     '    std::cout << "   Level 3 Internal: " << (config.ml.level3.internal.enabled ? "\u2705" : "\u274c")',
     '              << " " << config.ml.level3.internal.name << " (" << config.ml.level3.internal.features_count << " features)\\n";',
     '    std::cout << "   Level 3 Web: " << (config.ml.level3.web.enabled ? "\u2705" : "\u274c")',
     '              << " " << config.ml.level3.web.name << " (" << config.ml.level3.web.features_count << " features)\\n\\n";',
     '    ',
     '    std::cout << "\U0001f4dd Logging: " << config.logging.level << " \u2192 " << config.logging.file << "\\n";',
     '    std::cout << "\U0001f4ca Monitoring: Stats every " << config.monitoring.stats_interval_seconds << "s\\n";',
     '    std::cout << "\U0001f512 Transport: Compression=" << (config.transport.compression.enabled ? "\u2705" : "\u274c")',
     '              << ", Encryption=" << (config.transport.encryption.enabled ? "\u2705" : "\u274c") << "\\n\\n";',
     '    ',
     '    if (verbose) {',
     '        std::cout << "\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\\n";',
     '        std::cout << "VERBOSE MODE - COMPLETE CONFIGURATION\\n";',
     '        std::cout << "\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\\n\\n";',
     '        ',
     '        // Aqu\xed a\xf1adir\xedas m\xe1s detalles si es necesario',
     '        std::cout << "ZMQ Connection Settings:\\n";',
     '        std::cout << "  SNDHWM: " << config.zmq.connection_settings.sndhwm << "\\n";',
     '        std::cout << "  RCVHWM: " << config.zmq.connection_settings.rcvhwm << "\\n";',
     '        std::cout << "  Linger: " << config.zmq.connection_settings.linger_ms << " ms\\n";',
     '        std::cout << "  Send Timeout: " << config.zmq.connection_settings.send_timeout_ms << " ms\\n";',
     '        std::cout << "  Recv Timeout: " << config.zmq.connection_settings.recv_timeout_ms << " ms\\n\\n";',
     '        ',
     '        std::cout << "ML Thresholds:\\n";',
     '        std::cout << "  Level 1 Attack: " << std::fixed << std::setprecision(2) << config.ml.thresholds.level1_attack << "\\n";',
     '        std::cout << "  Level 2 Ransomware: " << config.ml.thresholds.level2_ransomware << "\\n";',
     '        std::cout << "  Level 3 Anomaly: " << config.ml.thresholds.level3_anomaly << "\\n";',
     '        std::cout << "  Level 3 Web (traffic): " << config.ml.thresholds.level3_web << "\\n";',
     '        std::cout << "  Level 3 Internal: " << config.ml.thresholds.level3_internal << "\\n\\n";',
     '        ',
     '        std::cout << "Performance:\\n";',
     '        std::cout << "  Zero Copy: " << (config.performance.enable_zero_copy ? "\u2705" : "\u274c") << "\\n";',
     '        std::cout << "  Memory Pools: " << (config.performance.enable_memory_pools ? "\u2705" : "\u274c") << "\\n";',
     '        std::cout << "  SIMD: " << (config.performance.enable_simd ? "\u2705" : "\u274c") << "\\n";',
     '        std::cout << "  AVX2: " << (config.performance.enable_avx2 ? "\u2705" : "\u274c") << "\\n\\n";',
     '    }',
     '    ',
     '    std::cout << "\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\\n\\n";',
     '}',
     ''],
    [])]}]


def main():
    if len(sys.argv) != 1:
        sys.exit("uso: python3 scripts/etcd_ha/d360_fuera_print_config.py")
    escribir = []
    for x in FICHEROS:
        if not x["antes"] and os.path.lexists(x["f"]):
            sys.exit("PARADA: %s ya existe (nada escrito)" % x["f"])
        try:
            b = b""
            if x["antes"]:
                with open(x["f"], "rb") as g:
                    b = g.read()
        except OSError as e:
            sys.exit("PARADA: %s (nada escrito; ejecutalo desde la raiz del repo)" % e)
        h = hashlib.sha256(b).hexdigest()
        if h == x["despues"]:
            sys.exit("PARADA: %s ya tiene el cambio (nada escrito)" % x["f"])
        if x["antes"] and h != x["antes"]:
            sys.exit("PARADA: %s no es el de partida (nada escrito)" % x["f"])
        lineas = b.decode("utf-8").split("\n")
        for i, viejas, nuevas in reversed(x["trozos"]):
            if lineas[i:i + len(viejas)] != viejas:
                sys.exit("PARADA: %s, linea %d: no cuadra (nada escrito)" % (x["f"], i + 1))
            lineas[i:i + len(viejas)] = nuevas
        n = "\n".join(lineas).encode("utf-8")
        if hashlib.sha256(n).hexdigest() != x["despues"]:
            sys.exit("PARADA: %s: el resultado no es el esperado (nada escrito)" % x["f"])
        escribir.append((x["f"], n))
    for f, n in escribir:
        os.makedirs(os.path.dirname(f) or ".", exist_ok=True)
        with open(f, "wb") as g:  # sobre el mismo fichero: conserva el modo
            g.write(n)
        print("OK %s  %s" % (hashlib.sha256(n).hexdigest(), f))


main()
