#pragma once
// sniffer/include/fast_detector_config.hpp
// Fast Detector configuration (externalized from ring_consumer.cpp)
// Day 12 - ML Validation Architecture

namespace sniffer {

    struct FastDetectorRansomwareScores {
        double high_threat = 0.95;
        double suspicious = 0.70;
        double alert = 0.75;
    };

    struct FastDetectorRansomwareThresholds {
        int external_ips_30s = 15;
        int smb_diversity = 10;
    };

    struct FastDetectorRansomware {
        FastDetectorRansomwareScores scores;
        FastDetectorRansomwareThresholds activation_thresholds;
        int window_interval_seconds = 30;  // [HEADS-SNIFFER-D305] emision de ventanas (capa 2), [5, 3600] s
    };

    struct FastDetectorLogging {
        bool log_activations = true;
    };

    struct FastDetectorConfig {
        bool enabled = false;  // [HEADS-SNIFFER-D305] el JSON decide; apagado si no se dice lo contrario
        FastDetectorRansomware ransomware;
        FastDetectorLogging logging;
    };

} // namespace sniffer