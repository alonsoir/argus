#!/usr/bin/env python3
# d372_caducidad.py - DAY372 (DDOS-CADUCIDAD-D372). En la raiz del repo, sobre fix/d371-ddos-niveles:
#   python3 scripts/etcd_ha/d372_caducidad.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'docs/operaciones/GUIA_OPERACIONES.md': (
            '3382428b85b5d4a2658d57d71457bd6b34f2f4a330f5696d32a9bcb37cb17d64',
            'c7a3bf71a1609e041b12b793a835677db468527ee6ba8437c18316639e070b67', [
            (103, 104, [
                'de `ddos_victim_niveles_margen` veces lo aceptado, la v\xedctima se sigue mirando pero no se act\xfaa. Nada se acepta solo, y\n',
                'lo aceptado caduca tras `ddos_victim_niveles_caducidad_dias` d\xedas sin usarse.\n',
            ]),
            (111, 111, [
                '- `[DDOS-NIVELES] AVISO N niveles aceptados han caducado`: ese tr\xe1fico no se ve\xeda desde hac\xeda tiempo y ha vuelto. Cuenta\n',
                '  otra vez como presi\xf3n: revisar qui\xe9n lo env\xeda antes de volver a aceptarlo.\n',
            ]),
        ]),
        'scripts/testing/config_resumen_vm.sh': (
            'fdc71841877e671c2f2b0d4de216cc16d0c7f3a9177f9134cce5b05cdad15d64',
            'f521388b5aeb0214d2b94c9f6c912c0813b350e18fd0cfbd10b90e275da31871', [
            (124, 125, [
                '  n=$(grep "^\\[CONFIG\\] comp=$COMP .* origen=json " "$T/bien.log" | grep -vc " campo=etcd\\."); [ "$n" = 76 ]; ver $? "C1 sus otros 76 campos del JSON, cada uno dicho ($n)"\n',
            ]),
        ]),
        'sniffer/config/sniffer.json': (
            '9cfc3c6bb29a8e30ca66be5ad62a05a5c9627e7ad2d49d9bd8178ca6739a08b2',
            'd723bfd9d5c169bfe28c0c397f0246ecaa2eb073a8e5da3a2157d0d6870bb4f1', [
            (163, 163, [
                '    "_doc_ddos_victim_niveles_caducidad_dias": "entero, rango [1, 365], defecto 35. [DDOS-CADUCIDAD-D372] Dias sin usarse tras los que un nivel aceptado deja de valer, desde que se acepto o desde la ultima vez que cubrio a su victima. Caducado, vuelve a contar como presion y se avisa con [DDOS-NIVELES]. Si falta o esta fuera de rango: defecto con [CONFIG-DEFAULT].",\n',
                '    "ddos_victim_niveles_caducidad_dias": 35,\n',
            ]),
        ]),
        'sniffer/include/ddos_contract_v2.hpp': (
            '420fa77ff7344ea263b076d2d936099fa8af0bbce5f2fec4029be61679195c48',
            '8c5b67484244e08686cb174cc2a5fb35a9794ab33ecd22e6329e15740e208f0c', [
            (63, 63, [
                '    uint64_t niveles_caducidad_dias = 35;       // [DDOS-CADUCIDAD-D372] dias sin usarse hasta que un nivel deja de valer\n',
            ]),
            (82, 82, [
                'inline constexpr double kVictimNivelesCaducidadMin = 1.0, kVictimNivelesCaducidadMax = 365.0;  // [DDOS-CADUCIDAD-D372]\n',
            ]),
            (106, 106, [
                '           victim_ewma_in_range(static_cast<double>(p.niveles_caducidad_dias), kVictimNivelesCaducidadMin,\n',
                '                                kVictimNivelesCaducidadMax) &&\n',
            ]),
        ]),
        'sniffer/include/ddos_niveles.hpp': (
            '55ea73e94541cc2e9cf6afd938a8258180fc44c093d9d976f8a9d2d4cc2f3c36',
            'eba67cbd7e4a5a1ee7af73866bfc04b80cb8feb5a11123a559ce92e2372d8265', [
            (10, 10, [
                '//\n',
                '// [DDOS-CADUCIDAD-D372] Un nivel caduca a los N d\xedas sin usarse, contados desde que se acept\xf3 (columna dia) o desde la \xfaltima\n',
                '// vez que cubri\xf3 a su v\xedctima, que se guarda con lo apuntado. Caducado, la v\xedctima vuelve a estar bajo presi\xf3n y se apunta.\n',
            ]),
            (41, 42, [
                '    struct Aceptado {\n',
                '        double pps = 0.0;\n',
                '        int64_t dia = 0;  // en que se acept\xf3: d\xedas desde 1970, hora local\n',
                '        int64_t uso = 0;  // \xfaltimo en que cubri\xf3 a su v\xedctima; 0, ninguno\n',
                '        bool dicho = false;\n',
                '    };\n',
                '    using Horas = std::array<Aceptado, 24>;\n',
                '    using Usos = std::array<int64_t, 24>;\n',
            ]),
            (44, 45, [
                '    static constexpr const char* kColumnas = "dst_ip,proto,hora,pps,dia";\n',
            ]),
            (47, 47, [
                '    static constexpr const char* kColumnasUsos = "dst_ip,proto,hora,dia";\n',
                '    static constexpr int64_t kDiaMax = 1000000;\n',
            ]),
            (88, 88, [
                '            long long dia = 0;\n',
            ]),
            (90, 91, [
                '            if (std::sscanf(l.c_str(), "%llu,%llu,%llu,%lf,%lld%n", &ip, &proto, &hora, &pps, &dia, &usados) != 5 ||\n',
            ]),
            (92, 93, [
                '                !std::isfinite(pps) || pps <= 0.0 || pps > kPpsMax || dia < 1 || dia > kDiaMax) {\n',
            ]),
            (95, 96, [
                '            nuevo[(ip << 32) | proto][hora] = {pps, dia, 0, false};\n',
            ]),
            (99, 99, [
                '        // El \xfaltimo uso sobrevive a la relectura y al reinicio. El de un nivel retirado se olvida.\n',
                '        for (auto it = usos_.begin(); it != usos_.end();) {\n',
                '            const auto a = nuevo.find(it->first);\n',
                '            if (a == nuevo.end()) {\n',
                '                it = usos_.erase(it);\n',
                '                continue;\n',
                '            }\n',
                '            for (std::size_t i = 0; i < a->second.size(); ++i) {\n',
                '                if (a->second[i].pps > 0.0) a->second[i].uso = it->second[i];\n',
                '                else it->second[i] = 0;\n',
                '            }\n',
                '            ++it;\n',
                '        }\n',
            ]),
            (119, 122, [
                '    // \xbfCubre lo aceptado ese tr\xe1fico a esa hora? Vale el nivel de esa hora y los de sus dos vecinas (una tarea se adelanta, se\n',
                '    // alarga o cambia con el horario de verano), si no ha caducado. El que cubre queda usado hoy.\n',
                '    bool cubre(uint64_t clave, int hora, int64_t dia, double pps, double margen, int64_t caducidad_dias) {\n',
            ]),
            (123, 124, [
                '        if (it == aceptado_.end()) return false;\n',
                '        bool si = false;\n',
            ]),
            (125, 129, [
                '        for (const std::size_t i : {(h + 23) % 24, h, (h + 1) % 24}) {\n',
                '            Aceptado& a = it->second[i];\n',
                '            if (pps >= margen * a.pps) continue;\n',
                '            if (!vigente(a, dia, caducidad_dias)) {\n',
                '                caducados_ += a.dicho ? 0U : 1U;\n',
                '                a.dicho = true;\n',
                '                continue;\n',
                '            }\n',
                '            si = true;\n',
                '            if (a.uso != dia) usos_[clave][i] = a.uso = dia;\n',
                '        }\n',
                '        return si;\n',
                '    }\n',
                '    // Un d\xeda por delante de hoy (reloj corregido, viaje) no alarga nada: el uso se ignora y el nivel no vale.\n',
                '    static bool vigente(const Aceptado& a, int64_t hoy, int64_t caducidad_dias) {\n',
                '        const int64_t desde = a.uso > a.dia && a.uso <= hoy + 1 ? a.uso : a.dia;\n',
                '        return desde <= hoy + 1 && hoy - desde <= caducidad_dias;\n',
                '    }\n',
                '    // Niveles caducados que habr\xedan cubierto algo, desde la \xfaltima vez que se pregunt\xf3\n',
                '    uint64_t caducados() {\n',
                '        const uint64_t n = caducados_;\n',
                '        caducados_ = 0;\n',
                '        return n;\n',
            ]),
            (185, 185, [
                '        std::size_t usos = 0;\n',
                '        for (const auto& kv : usos_) {\n',
                '            for (const auto d : kv.second) usos += d > 0 ? 1U : 0U;\n',
                '        }\n',
            ]),
            (201, 201, [
                '            f << "usos=" << usos << \'\\n\' << kColumnasUsos << \'\\n\';\n',
                '            for (const auto& [clave, dias] : usos_) {\n',
                '                for (std::size_t i = 0; i < dias.size(); ++i) {\n',
                "                    if (dias[i] > 0) f << (clave >> 32) << ',' << (clave & 0xffffffffULL) << ',' << i << ',' << dias[i] << '\\n';\n",
                '                }\n',
                '            }\n',
            ]),
            (233, 234, [
                '        while (leidas < filas && std::getline(f, l)) {\n',
            ]),
            (253, 253, [
                '        unsigned long long usos = 0, usos_leidos = 0;\n',
                '        std::unordered_map<uint64_t, Usos> nuevos_usos;\n',
                '        if (!std::getline(f, l) || std::sscanf(l.c_str(), "usos=%llu", &usos) != 1 || !std::getline(f, l) || l != kColumnasUsos) {\n',
                '            r.motivo = "faltan los usos";\n',
                '            return r;\n',
                '        }\n',
                '        while (std::getline(f, l)) {\n',
                '            unsigned long long ip = 0, proto = 0, hora = 0;\n',
                '            long long dia = 0;\n',
                '            int usados = 0;\n',
                '            if (std::sscanf(l.c_str(), "%llu,%llu,%llu,%lld%n", &ip, &proto, &hora, &dia, &usados) != 4 ||\n',
                '                static_cast<std::size_t>(usados) != l.size() || ip > 0xffffffffULL || proto > 255ULL || hora > 23ULL || dia < 1 ||\n',
                '                dia > kDiaMax) {\n',
                '                r.motivo = "uso " + std::to_string(usos_leidos + 1) + " mal formado";\n',
                '                return r;\n',
                '            }\n',
                '            nuevos_usos[(ip << 32) | proto][hora] = dia;\n',
                '            ++usos_leidos;\n',
                '        }\n',
                '        if (usos_leidos != usos) {\n',
                '            r.motivo = "usos leidos distintos de los anunciados";\n',
                '            return r;\n',
                '        }\n',
            ]),
            (254, 254, [
                '        usos_ = std::move(nuevos_usos);\n',
            ]),
            (270, 270, [
                '    std::unordered_map<uint64_t, Usos> usos_;  // solo de lo aceptado\n',
            ]),
            (271, 271, [
                '    uint64_t caducados_ = 0;\n',
            ]),
        ]),
        'sniffer/include/ddos_victim_board.hpp': (
            'e381f06fb1d9dacbf2b4d51aba361145468a37e8136a324c09d5ca6d54d681a4',
            'e83ef20cc4768eb50762ca0a16a6ac91cf45ce9a771f5c9b8554703e93572476', [
            (133, 134, [
                '                    if (niveles_.cubre(key, hl.hora, hl.dia, pps, ewma_params_.niveles_margen,\n',
                '                                       static_cast<int64_t>(ewma_params_.niveles_caducidad_dias))) {\n',
            ]),
            (448, 448, [
                '                                          "docs/operaciones/GUIA_OPERACIONES.md seccion DDOS-NIVELES");\n',
                '        }\n',
                '        const uint64_t caducados = niveles_.caducados();  // [DDOS-CADUCIDAD-D372]\n',
                '        if (caducados > 0) {\n',
                '            escribir_linea(std::cerr, "[DDOS-NIVELES] AVISO " + std::to_string(caducados) + " niveles aceptados han caducado (mas de " +\n',
                '                                          std::to_string(ewma_params_.niveles_caducidad_dias) +\n',
                '                                          " dias sin usarse): su trafico vuelve a contar como presion. Guia: "\n',
            ]),
        ]),
        'sniffer/src/userspace/config_manager.cpp': (
            'f1a7286dea93f7520f94b67a8abfdfedbfa4f90bff097629c9c906fcb0a2b039',
            '8c6e4046deb0bc1bcb1d53218711490546423046c0b149297c34e9540a8fa8f4', [
            (446, 446, [
                '    p.niveles_caducidad_dias = entero("ddos_victim_niveles_caducidad_dias", d.niveles_caducidad_dias,\n',
                '                                      dd::kVictimNivelesCaducidadMin, dd::kVictimNivelesCaducidadMax);  // [DDOS-CADUCIDAD-D372]\n',
            ]),
            (467, 467, [
                '              << " niveles_caducidad_dias=" << p.niveles_caducidad_dias\n',
            ]),
        ]),
        'sniffer/tests/test_config_sniffer.cpp': (
            'b93d07dadf53ef1be0174415380b6f9439ec32d8d3895cef8ac2a57f7d586e61',
            '7557ac1fe76c799a9d68838802e0609748ffaf3f358ced06fb900d8d600f31d0', [
            (159, 160, [
                '    comprueba(n == 76, "sniffer.json: 76 campos dichos con [CONFIG]", std::to_string(n));\n',
            ]),
            (168, 169, [
                '    // y el de [DDOS-CADUCIDAD-D372]\n',
                '    comprueba(sin.ok && sin.c.registro.defectos() == 44 && una_linea_por_campo(sin.log, "sin secciones") == n,\n',
            ]),
            (177, 177, [
                '                  ea.niveles_caducidad_dias == eb.niveles_caducidad_dias &&\n',
            ]),
            (218, 219, [
                '    comprueba(una_linea_por_campo(mal.log, "JSON roto") == 76, "JSON roto: los mismos 76 campos");\n',
            ]),
        ]),
        'sniffer/tests/test_ddos_victim_board.cpp': (
            '1417fe008b9c2c3e54e6c3a0240e05096977e54d100591b0df13dedb5ef07a9f',
            'a8c3f7ead45f22b222a32255efe66b378b1cc87923ae42e17f8430493a4bafc5', [
            (720, 721, [
                '        const std::string CAB = "argus-ddos-niveles v1\\nfilas=1\\ndst_ip,proto,hora,pps,dia\\n";\n',
                '        const std::string HOY = "," + std::to_string(T0 / DIA);  // aceptado el dia de T0\n',
            ]),
            (741, 742, [
                '            escribe(niveles, CAB + K_TXT + "22,400" + HOY + "\\n");\n',
            ]),
            (760, 764, [
                '            const std::string buena = K_TXT + "22,400" + HOY + "\\n";\n',
                '            const std::string malos[] = {"otra cosa\\n", "argus-ddos-niveles v1\\nfilas=2\\ndst_ip,proto,hora,pps,dia\\n" + buena,\n',
                '                                         CAB + K_TXT + "24,400" + HOY + "\\n", CAB + K_TXT + "22,nan" + HOY + "\\n",\n',
                '                                         CAB + K_TXT + "22,-1" + HOY + "\\n", CAB + K_TXT + "22,400\\n", CAB + K_TXT + "22,400,0\\n",\n',
                '                                         CAB + K_TXT + "22,400" + HOY + " x\\n", CAB + K_TXT + "22,0" + HOY + "\\n"};\n',
            ]),
            (794, 795, [
                '            escribe(dir + "/h_niveles.csv", CAB + K_TXT + "22,400" + HOY + "\\n");\n',
            ]),
            (807, 807, [
                '        {\n',
                '            // 18j [DDOS-CADUCIDAD-D372] 35 dias sin usarse: vale el 35, no el 36; y usarlo lo renueva\n',
                '            Banco x;\n',
                '            preparar(x, "j");\n',
                '            const std::string niveles = dir + "/j_niveles.csv", fila = K_TXT + "22,400" + HOY + "\\n";\n',
                '            x.b.activar_persistencia();\n',
                '            x.b.activar_niveles();\n',
                '            escribe(niveles, CAB + fila);\n',
                '            CHECK(a_las(x, T0 + 35 * DIA + 22 * 3600, 400) == E::Aceptada);\n',
                '            CHECK(a_las(x, T0 + 70 * DIA + 23 * 3600, 400) == E::Aceptada);  // una hora despues: renueva el mismo nivel\n',
                '            // 18k el uso sobrevive a un reinicio y a que argus-ddos reescriba el fichero\n',
                '            x.b.volcar_parada();\n',
                '            Banco y;\n',
                '            preparar(y, "j");\n',
                '            y.b.activar_persistencia();\n',
                '            y.b.activar_niveles();\n',
                '            CHECK(a_las(y, T0 + 105 * DIA + 22 * 3600, 400) == E::Aceptada);\n',
                '            escribe(niveles, "argus-ddos-niveles v1\\nfilas=2\\ndst_ip,proto,hora,pps,dia\\n" + fila + "1,6,3,50" + HOY + "\\n");\n',
                '            CHECK(a_las(y, T0 + 140 * DIA + 22 * 3600, 400) == E::Aceptada);\n',
                '            log.str("");\n',
                '            // caducado: es presion, se apunta para el administrador y se dice una vez\n',
                '            CHECK(a_las(y, T0 + 176 * DIA + 22 * 3600, 400, 3) == E::BajoPresion);\n',
                '            CHECK(y.b.niveles().presion().at(K)[22].ventanas == 3);\n',
                '            y.b.volcar_parada();\n',
                '            CHECK(dicho("AVISO 1 niveles aceptados han caducado (mas de 35 dias sin usarse)"));\n',
                '            ventana(y, 400);\n',
                '            y.b.volcar_parada();\n',
                '            CHECK(!dicho("han caducado"));\n',
                '            // 18l retirado y vuelto a aceptar: cuenta la fecha nueva, no el uso de antes\n',
                '            escribe(niveles, "argus-ddos-niveles v1\\nfilas=0\\ndst_ip,proto,hora,pps,dia\\n");\n',
                '            CHECK(a_las(y, T0 + 176 * DIA + 22 * 3600, 400) == E::BajoPresion);\n',
                '            y.b.volcar_parada();\n',
                '            std::ifstream guardado(dir + "/j_presion.csv");\n',
                '            const std::string todo{std::istreambuf_iterator<char>(guardado), {}};\n',
                '            CHECK(todo.find("\\nusos=0\\n") != std::string::npos);\n',
                '            escribe(niveles, CAB + K_TXT + "22,400," + std::to_string(T0 / DIA + 176) + "\\n");\n',
                '            CHECK(a_las(y, T0 + 177 * DIA + 22 * 3600, 400) == E::Aceptada);\n',
                '            // 18m una fecha del futuro no vale (ni alarga nada)\n',
                '            escribe(niveles, CAB + K_TXT + "22,400," + std::to_string(T0 / DIA + 300) + "\\n");\n',
                '            y.b.volcar_parada();\n',
                '            Banco z;\n',
                '            preparar(z, "m");\n',
                '            z.b.activar_niveles();\n',
                '            escribe(dir + "/m_niveles.csv", CAB + K_TXT + "22,400," + std::to_string(T0 / DIA + 300) + "\\n");\n',
                '            CHECK(a_las(z, T0 + 22 * 3600, 400) == E::BajoPresion);\n',
                '            // 18n el fichero con los usos rotos se descarta entero\n',
                '            Banco w;\n',
                '            preparar(w, "n");\n',
                '            escribe(dir + "/n_presion.csv", "argus-ddos-presion v1\\nfilas=0\\ndst_ip,proto,hora,ventanas,suma_pps,max_pps,dias,ultimo_dia\\n"\n',
                '                                            "usos=1\\ndst_ip,proto,hora,dia\\n1,6,24,9\\n");\n',
                '            log.str("");\n',
                '            w.b.activar_niveles();\n',
                '            CHECK(dicho("se descarta (uso 1 mal formado)"));\n',
                '        }\n',
            ]),
            (810, 811, [
                '        std::printf("NIVELES: 18a-18n\\n");\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d372_caducidad.py 1')
    if not os.path.exists('.git') or not os.path.exists('Vagrantfile'):
        sys.exit('NO: esto no es la raiz del repo')
    listos = []
    for ruta, (partida, llegada, trozos) in PASOS[sys.argv[1]].items():
        if partida is None:
            if os.path.exists(ruta):
                sys.exit('NO: ya existe %s (nada escrito)' % ruta)
            lineas = []
        else:
            with open(ruta, 'rb') as f:
                datos = f.read()
            if sha(datos) != partida:
                sys.exit('NO: %s no es el de partida: %s (nada escrito)' % (ruta, sha(datos)))
            lineas = datos.decode('utf-8').splitlines(True)
        if llegada is None:
            listos.append((ruta, None))
            continue
        for desde, hasta, nuevas in reversed(trozos):
            lineas[desde:hasta] = nuevas
        salida = ''.join(lineas).encode('utf-8')
        if sha(salida) != llegada:
            sys.exit('NO: %s no llega a su sha256 (nada escrito)' % ruta)
        listos.append((ruta, salida))
    for ruta, salida in listos:
        if salida is None:
            os.remove(ruta)
            print('BORRADO %s' % ruta)
            continue
        with open(ruta, 'wb') as f:
            f.write(salida)
        print('OK %s  %s' % (sha(salida), ruta))


main()
