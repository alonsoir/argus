// sniffer/include/dual_nic_manager.hpp
// Phase 1, Day 7 - Dual-NIC Deployment Manager
#pragma once

#include <string>
#include <vector>
#include <map>
#include <cstdint>

namespace sniffer {

    // Interface deployment modes (must match eBPF definitions)
    enum class InterfaceMode : uint8_t {
        DISABLED = 0,
        HOST_BASED = 1,   // Capture only traffic destined to this host
        GATEWAY = 2       // Capture ALL transit traffic (inline inspection)
    };

    // Interface configuration
    struct InterfaceConfig {
        std::string name;           // "eth0", "eth1"
        uint32_t ifindex;           // Network interface index
        InterfaceMode mode;         // Host-based or Gateway
        bool is_wan;                // true=WAN-facing, false=LAN-facing
    };

    // [CONFIG-CAMPOS-D362] deployment ya leído y validado por el cargador (ConfigManager::parse_deployment): el modo y
    // las interfaces con su papel; el ifindex lo pone initialize(). Sin bloque deployment: host-only sobre
    // capture.interface.
    struct DespliegueConfig {
        std::string modo = "host-only";  // host-only | gateway-only | dual
        std::vector<InterfaceConfig> interfaces;
    };

    // [ENGANCHE-D362] dónde se engancha el eBPF: en las interfaces de deployment, sea cual sea el modo, si el despliegue
    // quedó configurado en el mapa iface_configs del kernel; si no (DualNICManager falló o el programa no trae el mapa),
    // en capture.interface. Antes solo el modo dual usaba deployment: host-only y gateway-only caían a capture.interface.
    inline std::vector<std::string> interfaces_a_enganchar(bool despliegue_ok, const std::vector<InterfaceConfig>& ifs,
                                                           const std::string& capture_interface) {
        std::vector<std::string> r;
        if (despliegue_ok) {
            for (const auto& i : ifs) r.push_back(i.name);
        }
        if (r.empty()) r.push_back(capture_interface);
        return r;
    }

    class DualNICManager {
    public:
        explicit DualNICManager(const DespliegueConfig& despliegue);
        ~DualNICManager() = default;

        // Initialize and configure interfaces
        void initialize();
        void configure_bpf_map(int interface_configs_fd);

        // Getters
        const std::vector<InterfaceConfig>& get_interfaces() const { return interfaces_; }
        bool is_dual_mode() const { return deployment_mode_ == "dual"; }
        std::string get_deployment_mode() const { return deployment_mode_; }

        // Network setup (optional - for gateway mode)
        void enable_ip_forwarding();

        // Validation
        bool validate_interfaces();

    private:
        std::string deployment_mode_;  // "host-only", "gateway-only", "dual"
        std::vector<InterfaceConfig> interfaces_;
        DespliegueConfig despliegue_;

        // Helpers
        uint32_t get_interface_index(const std::string& iface_name);
        void parse_deployment_config();
        void log_configuration() const;
    };

} // namespace sniffer