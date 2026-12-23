// test_parada_resumen.cpp — [PARADA-ORDENADA-D364] DEBT-REINICIO-R1-COLA-001: lo que el firewall ha recibido desde su
// último [SOMBRA-DDOS] resumen no se pierde al parar. ZMQSubscriber de verdad, contra un publicador ZMQ de este test, con
// el ipset en dry_run (no toca el kernel). resumen_s=3600: el único resumen posible es el de la parada.
#include "crash_diagnostics.hpp"
#include "firewall/batch_processor.hpp"
#include "firewall/ipset_wrapper.hpp"
#include "firewall/zmq_subscriber.hpp"
#include "firewall_observability_logger.hpp"
#include "network_security.pb.h"

#include <zmq.hpp>

#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <iostream>
#include <memory>
#include <mutex>
#include <string>
#include <thread>

namespace mldefender::firewall::observability {
std::unique_ptr<ObservabilityLogger> g_logger = nullptr;
}
namespace mldefender::firewall::diagnostics {
std::unique_ptr<SystemState> g_system_state = nullptr;
}
using namespace mldefender::firewall;
using reloj = std::chrono::steady_clock;

static int fallos = 0, casos = 0;
static void comprueba(const std::string& n, bool ok) {
    ++casos;
    std::printf("%s%s\n", ok ? "PASA  " : "FALLA ", n.c_str());
    if (!ok) ++fallos;
}

// std::cout mientras vive; lo escribe el hilo del subscriber
struct Captura : std::streambuf {
    std::mutex m;
    std::string s;
    std::streambuf* viejo;
    Captura() : viejo(std::cout.rdbuf(this)) {}
    ~Captura() override { std::cout.rdbuf(viejo); }
    int overflow(int c) override {
        if (c != EOF) { std::lock_guard<std::mutex> l(m); s.push_back(static_cast<char>(c)); }
        return c;
    }
    std::streamsize xsputn(const char* p, std::streamsize n) override {
        std::lock_guard<std::mutex> l(m);
        s.append(p, static_cast<size_t>(n));
        return n;
    }
    std::string texto() { std::lock_guard<std::mutex> l(m); return s; }
};
static int veces(const std::string& t, const std::string& x) {
    int n = 0;
    for (size_t i = t.find(x); i != std::string::npos; i = t.find(x, i + 1)) ++n;
    return n;
}

static std::string evento(const char* decision) {
    protobuf::NetworkSecurityEvent e;
    e.set_event_id("prueba");
    e.mutable_ml_analysis();
    e.mutable_provenance()->set_final_decision(decision);
    return e.SerializeAsString();
}

// Publica drops+allows, espera a que el subscriber los reciba, lo para y devuelve lo que escribió
static std::string corrida(const std::string& dir, int drops, int allows, long& ms_parada, bool& recibidos) {
    diagnostics::g_system_state = std::make_unique<diagnostics::SystemState>();
    diagnostics::g_system_state->is_running.store(true);
    zmq::context_t ctx(1);
    zmq::socket_t pub(ctx, zmq::socket_type::pub);
    pub.set(zmq::sockopt::linger, 0);
    pub.bind("tcp://127.0.0.1:*");
    IPSetWrapper ipset;
    ipset.set_dry_run(true);
    BatchProcessor procesador(ipset);
    ZMQSubscriber::Config c;
    c.endpoint = pub.get(zmq::sockopt::last_endpoint);
    c.recv_timeout_ms = 100;
    c.high_water_mark = 1000;
    c.log_directory = dir;
    c.ddos_shadow.resumen_s = 3600;
    Captura cap;
    auto sub_p = std::make_unique<ZMQSubscriber>(procesador, c, nullptr);
    ZMQSubscriber& sub = *sub_p;
    std::thread hilo([&] { sub.run(); });
    const auto limite = reloj::now() + std::chrono::seconds(10);
    // la suscripción tarda en llegar al publicador: un mensaje ilegible (no cuenta como evento) hasta que se reciba uno
    while (sub.get_stats().parse_errors.load() == 0 && reloj::now() < limite) {
        pub.send(zmq::str_buffer("\xff\xff\xff"), zmq::send_flags::none);
        std::this_thread::sleep_for(std::chrono::milliseconds(20));
    }
    for (int i = 0; i < drops + allows; ++i) {
        const std::string m = evento(i < drops ? "DROP" : "ALLOW");
        pub.send(zmq::buffer(m), zmq::send_flags::none);
    }
    const auto total = static_cast<uint64_t>(drops + allows);
    while (sub.get_stats().messages_received.load() < total && reloj::now() < limite)
        std::this_thread::sleep_for(std::chrono::milliseconds(5));
    recibidos = sub.get_stats().messages_received.load() == total;
    const auto t0 = reloj::now();
    sub.stop();
    hilo.join();
    sub_p.reset();  // con su logger: esperaba 5 s de más en cada parada
    ms_parada = std::chrono::duration_cast<std::chrono::milliseconds>(reloj::now() - t0).count();
    return cap.texto();
}

int main() {
    char plantilla[] = "/tmp/argus_test_parada_XXXXXX";
    const char* d = mkdtemp(plantilla);
    if (!d) return 1;
    long ms = 0;
    bool rec = false;
    {
        const std::string t = corrida(d, 6, 4, ms, rec);
        comprueba("recibe los 10 eventos", rec);
        comprueba("al parar escribe un resumen, y solo uno", veces(t, "[SOMBRA-DDOS] resumen:") == 1);
        comprueba("con los 6 DROP y los 4 ALLOW recibidos desde el último",
                  t.find("eventos=10 ") != std::string::npos &&
                      t.find("final_decision DROP=6 ALLOW=4 otro_o_vacio=0") != std::string::npos);
        comprueba("y sus líneas de protegidos y aislados", veces(t, "[SOMBRA-DDOS] protegidos: alertas=") == 1 &&
                                                               veces(t, "[SOMBRA-DDOS] aislados: drop=") == 1);
        comprueba("para y se destruye en menos de 2 s", ms < 2000);
    }
    {
        const std::string t = corrida(d, 0, 0, ms, rec);
        comprueba("sin eventos no escribe un resumen vacío", veces(t, "[SOMBRA-DDOS] resumen:") == 0);
    }
    std::error_code ec;
    std::filesystem::remove_all(d, ec);
    std::printf("test_parada_resumen: %d/%d\n", casos - fallos, casos);
    return fallos == 0 ? 0 : 1;
}
