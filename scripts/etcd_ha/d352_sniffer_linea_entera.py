#!/usr/bin/env python3
# d352_sniffer_linea_entera.py — [DDOS-LINEA-ENTERA-D352] DEBT-SNIFFER-LOG-LINEA-PARTIDA-001 (decisión de Alonso
# DAY352): las cinco líneas [DDOS-ESTADO] de sniffer/include/ddos_victim_board.hpp, cada una en UNA escritura
# (escribir_linea: un sputn con su \n). Medido DAY352 en el EMECAS de fix/d352-audit-emecas: «[DDOS-ESTADO] restauradas
# ✅ [etcd-client] Config uploaded successfully!» y el resto («10 victimas (1 bajo presion) …») en la línea siguiente;
# el veredicto R2 del reinicio ordenado no la reconoció y el EMECAS cayó. Test: bloque 16 de test_ddos_victim_board.cpp
# (cuenta las escrituras en cout y cerr).
#
# Uso, desde la raíz del repo y en una rama sacada de main: python3 scripts/etcd_ha/d352_sniffer_linea_entera.py
# Comprueba el sha256 de partida de cada fichero, que cada ancla aparece una vez y el sha256 de llegada; si algo falla
# no escribe nada. Conserva el modo de los ficheros.
import hashlib
import os
import stat
import sys

HPP = [
    ("#include <iostream>\n#include <string>\n",
     "#include <iostream>\n#include <sstream>  // [DDOS-LINEA-ENTERA-D352]\n#include <string>\n"),
    ("namespace sniffer {\n\nstruct DdosVictimCounts {\n",
     "namespace sniffer {\n"
     "\n"
     "// [DDOS-LINEA-ENTERA-D352] DEBT-SNIFFER-LOG-LINEA-PARTIDA-001: una línea del log en UNA escritura (un sputn, con su \\n\n"
     "// dentro). Con varios << seguidos, otro hilo escribe en medio y la parte (medido DAY352 en el EMECAS: «[DDOS-ESTADO]\n"
     "// restauradas ✅ [etcd-client] Config uploaded successfully!» y el resto en la línea siguiente; el veredicto R2 del\n"
     "// reinicio no la reconoció). cout y cerr siguen sincronizados con stdio (el sniffer no llama a sync_with_stdio): cada\n"
     "// sputn es un solo fwrite, que glibc hace con el FILE bloqueado. El flush va aparte y no escribe bytes. Lo prueba el\n"
     "// bloque 16 de test_ddos_victim_board.cpp.\n"
     "inline void escribir_linea(std::ostream& os, const std::string& linea) {\n"
     "    std::string s;\n"
     "    s.reserve(linea.size() + 1);\n"
     "    s.append(linea).push_back('\\n');\n"
     "    os.write(s.data(), static_cast<std::streamsize>(s.size()));\n"
     "    os.flush();\n"
     "}\n"
     "\n"
     "struct DdosVictimCounts {\n"),
    ("        if (r.ok) {\n"
     "            std::cout << \"[DDOS-ESTADO] restauradas \" << r.victimas << \" victimas (\" << r.bajo_presion\n"
     "                      << \" bajo presion) de \" << p.estado_ruta << \", volcado de hace \" << r.edad_ns / 1000000000ULL\n"
     "                      << \" s\" << std::endl;\n"
     "        } else if (!r.existe) {\n"
     "            std::cout << \"[DDOS-ESTADO] sin estado previo en \" << p.estado_ruta\n"
     "                      << \": todas las victimas arrancan en frio (normal en la primera ejecucion)\" << std::endl;\n"
     "        } else {\n"
     "            std::cerr << \"[DDOS-ESTADO] AVISO estado previo descartado (\" << r.motivo\n"
     "                      << \"): todas las victimas arrancan en frio. Guia: docs/operaciones/GUIA_OPERACIONES.md \"\n"
     "                         \"seccion DDOS-ESTADO\" << std::endl;\n"
     "        }\n",
     "        std::ostringstream o;  // [DDOS-LINEA-ENTERA-D352] la línea entera, y una sola escritura\n"
     "        if (r.ok) {\n"
     "            o << \"[DDOS-ESTADO] restauradas \" << r.victimas << \" victimas (\" << r.bajo_presion\n"
     "              << \" bajo presion) de \" << p.estado_ruta << \", volcado de hace \" << r.edad_ns / 1000000000ULL << \" s\";\n"
     "            escribir_linea(std::cout, o.str());\n"
     "        } else if (!r.existe) {\n"
     "            o << \"[DDOS-ESTADO] sin estado previo en \" << p.estado_ruta\n"
     "              << \": todas las victimas arrancan en frio (normal en la primera ejecucion)\";\n"
     "            escribir_linea(std::cout, o.str());\n"
     "        } else {\n"
     "            o << \"[DDOS-ESTADO] AVISO estado previo descartado (\" << r.motivo\n"
     "              << \"): todas las victimas arrancan en frio. Guia: docs/operaciones/GUIA_OPERACIONES.md \"\n"
     "                 \"seccion DDOS-ESTADO\";\n"
     "            escribir_linea(std::cerr, o.str());\n"
     "        }\n"),
    ("        if (volcar_estado(ewma_params_.estado_ruta, wall_now_ns(), err)) {\n"
     "            std::cout << \"[DDOS-ESTADO] volcado de parada: \" << ewma_.size() << \" victimas (\" << bajo\n"
     "                      << \" bajo presion) en \" << ewma_params_.estado_ruta << std::endl;\n"
     "        } else {\n"
     "            std::cerr << \"[DDOS-ESTADO] AVISO volcado de parada fallido: \" << err << std::endl;\n"
     "        }\n",
     "        std::ostringstream o;  // [DDOS-LINEA-ENTERA-D352] la línea entera, y una sola escritura\n"
     "        if (volcar_estado(ewma_params_.estado_ruta, wall_now_ns(), err)) {\n"
     "            o << \"[DDOS-ESTADO] volcado de parada: \" << ewma_.size() << \" victimas (\" << bajo\n"
     "              << \" bajo presion) en \" << ewma_params_.estado_ruta;\n"
     "            escribir_linea(std::cout, o.str());\n"
     "        } else {\n"
     "            o << \"[DDOS-ESTADO] AVISO volcado de parada fallido: \" << err;\n"
     "            escribir_linea(std::cerr, o.str());\n"
     "        }\n"),
]

TEST = [
    ("#include <cstdio>\n#include <thread>\n",
     "#include <cstdio>\n#include <streambuf>  // [DDOS-LINEA-ENTERA-D352]\n#include <string>\n#include <thread>\n"),
    ("        std::printf(\"ESTADO-PERSIST: 15a-15f\\n\");\n    }\n",
     "        std::printf(\"ESTADO-PERSIST: 15a-15f\\n\");\n    }\n"
     r'''    {   // 16. [DDOS-LINEA-ENTERA-D352] DEBT-SNIFFER-LOG-LINEA-PARTIDA-001: cada línea [DDOS-ESTADO], en UNA escritura (un
        // sputn con su \n). Con varios << seguidos, otro hilo puede escribir en medio (medido DAY352 en el EMECAS:
        // «[DDOS-ESTADO] restauradas ✅ [etcd-client] Config uploaded successfully!» y el resto en la línea siguiente; el
        // veredicto R2 del reinicio no la reconoció). Se cuentan las escrituras que llegan al streambuf de cout y de cerr.
        namespace dd = ::argus::ddos;
        struct Cuenta : std::streambuf {
            int escrituras = 0;
            std::string texto;
            std::streamsize xsputn(const char* s, std::streamsize n) override {
                ++escrituras;
                texto.append(s, static_cast<std::size_t>(n));
                return n;
            }
            int_type overflow(int_type c) override {
                if (!traits_type::eq_int_type(c, traits_type::eof())) {
                    ++escrituras;
                    texto.push_back(traits_type::to_char_type(c));
                }
                return traits_type::not_eof(c);
            }
        };
        // una sola escritura, una sola línea, terminada en \n y con lo esperado dentro
        auto una_linea = [](const Cuenta& c, const char* dentro) {
            return c.escrituras == 1 && !c.texto.empty() && c.texto.back() == '\n' &&
                   c.texto.find('\n') == c.texto.size() - 1 && c.texto.find(dentro) != std::string::npos;
        };
        auto captura = [](std::ostream& os, Cuenta& c, auto&& f) {
            std::streambuf* antes = os.rdbuf(&c);
            f();
            os.rdbuf(antes);
        };
        const std::string dir = "/tmp/argus_d352_linea_test";
        std::filesystem::remove_all(dir);
        std::filesystem::create_directories(dir);
        const uint64_t ahora = static_cast<uint64_t>(std::chrono::duration_cast<std::chrono::nanoseconds>(
                                                         std::chrono::system_clock::now().time_since_epoch())
                                                         .count());
        auto escribe = [](const std::string& ruta, const std::string& txt) {
            std::ofstream o(ruta, std::ios::trunc);
            o << txt;
        };
        const std::string cab = "argus-ddos-victim-estado v1\n", col = "dst_ip,proto,ewma,seen,bajo_presion\n";
        const std::string filas2 = "3232261121,17,10.5,5,1\n3232261132,6,30.25,100,0\n";  // .1 UDP bajo presion, .12 TCP
        auto meta = [&](const char* iv) {
            return "volcado_wall_ns=" + std::to_string(ahora - 2000000000ULL) + " interval_ms=" + iv + " filas=2\n";
        };
        dd::VictimEwmaParams p;
        // 16a restauradas (cout)
        p.estado_ruta = dir + "/bien.csv";
        escribe(p.estado_ruta, cab + meta("1000") + col + filas2);
        ::sniffer::DdosVictimBoard a;
        a.set_ewma_params(p);
        Cuenta c1;
        captura(std::cout, c1, [&] { a.restaurar_al_arrancar(); });
        CHECK(una_linea(c1, "[DDOS-ESTADO] restauradas 2 victimas (1 bajo presion) de "));
        // 16b sin estado previo (cout)
        p.estado_ruta = dir + "/no_existe.csv";
        ::sniffer::DdosVictimBoard b16;
        b16.set_ewma_params(p);
        Cuenta c2;
        captura(std::cout, c2, [&] { b16.restaurar_al_arrancar(); });
        CHECK(una_linea(c2, "[DDOS-ESTADO] sin estado previo en "));
        // 16c estado previo descartado (cerr): otro interval_ms
        p.estado_ruta = dir + "/otro_intervalo.csv";
        escribe(p.estado_ruta, cab + meta("500") + col + filas2);
        ::sniffer::DdosVictimBoard d;
        d.set_ewma_params(p);
        Cuenta c3;
        captura(std::cerr, c3, [&] { d.restaurar_al_arrancar(); });
        CHECK(una_linea(c3, "[DDOS-ESTADO] AVISO estado previo descartado ("));
        // 16d volcado de parada (cout), tras una foto
        p.estado_ruta = dir + "/parada.csv";
        ::sniffer::DdosVictimBoard v;
        v.set_ewma_params(p);
        v.activar_persistencia();
        DdosWindow w = make_window(1'000'000'000ULL, 2'000'000'000ULL);
        w.victims.push_back({0xC0A86401u, 17u, 100, 48'200});
        v.publish_window(1, w);
        Cuenta c4;
        captura(std::cout, c4, [&] { v.volcar_parada(); });
        CHECK(una_linea(c4, "[DDOS-ESTADO] volcado de parada: 1 victimas ("));
        // 16e volcado de parada fallido (cerr): ruta no escribible
        p.estado_ruta = "/proc/argus_d352_no/estado.csv";
        v.set_ewma_params(p);
        Cuenta c5;
        captura(std::cerr, c5, [&] { v.volcar_parada(); });
        CHECK(una_linea(c5, "[DDOS-ESTADO] AVISO volcado de parada fallido: "));
        std::filesystem::remove_all(dir);
        std::printf("LINEA-ENTERA: 16a-16e (escrituras %d %d %d %d %d)\n", c1.escrituras, c2.escrituras,
                    c3.escrituras, c4.escrituras, c5.escrituras);
    }
'''),
]

CAMBIOS = [
    ("sniffer/include/ddos_victim_board.hpp", HPP),
    ("sniffer/tests/test_ddos_victim_board.cpp", TEST),
]

SHA = {
    "sniffer/include/ddos_victim_board.hpp": ("8b5173dd939ce5b42d55ca66add0fa36124ff864cc05776bfdd08506724d750e", "7ac569f8b6f7894d69ce6e3e75dbdca95143aed586f2bd24cee2b3257008f502"),
    "sniffer/tests/test_ddos_victim_board.cpp": ("867a9d023a747289c1f6bfa1f9f68140918c46343cff6549cb56bda76d76df0c", "b9c6d023d022cb580a57795dd7222d1a19af29bbb9518266451ab8e18ad0cb93"),
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    calcular = os.environ.get("D352_CALCULAR") == "1"  # solo para calcular la tabla SHA; nunca al aplicar
    solo = os.environ.get("D352_SOLO")  # solo para la prueba contra el código viejo: aplica un fichero
    escribir, fallos = {}, []
    for ruta, anclas in CAMBIOS:
        if solo and ruta != solo:
            continue
        with open(ruta, "rb") as f:
            antes = f.read()
        if not calcular and not solo and sha(antes) != SHA[ruta][0]:
            fallos.append(f"{ruta}: sha256 de partida {sha(antes)}, se esperaba {SHA[ruta][0]}")
            continue
        texto = antes.decode("utf-8")
        for i, (viejo, nuevo) in enumerate(anclas):
            n = texto.count(viejo)
            if n != 1:
                fallos.append(f"{ruta}: ancla {i} aparece {n} veces (se esperaba 1)")
                continue
            texto = texto.replace(viejo, nuevo, 1)
        despues = texto.encode("utf-8")
        if not calcular and not solo and sha(despues) != SHA[ruta][1]:
            fallos.append(f"{ruta}: sha256 de llegada {sha(despues)}, se esperaba {SHA[ruta][1]}")
        escribir[ruta] = (antes, despues)
    if calcular:
        for ruta, (antes, despues) in escribir.items():
            print(f'    "{ruta}": ("{sha(antes)}", "{sha(despues)}"),')
        print("fallos:", fallos)
        return 0 if not fallos else 1
    if fallos:
        for x in fallos:
            print("❌", x)
        print("❌ nada escrito")
        return 1
    for ruta, (_, despues) in escribir.items():
        modo = stat.S_IMODE(os.stat(ruta).st_mode)
        tmp = ruta + ".d352.tmp"
        with open(tmp, "wb") as f:
            f.write(despues)
        os.chmod(tmp, modo)
        os.replace(tmp, ruta)
        print(f"✅ {ruta} (modo {oct(modo)})")
    print("✅ d352_sniffer_linea_entera: hecho")
    return 0


if __name__ == "__main__":
    sys.exit(main())
