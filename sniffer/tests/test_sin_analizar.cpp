// sniffer/tests/test_sin_analizar.cpp — [SIN-ANALIZAR-D369] cuándo y qué se dice de las tramas sin analizar. Sin root.
//   1 con el contador a 0, nada; 2 al crecer, una línea con las nuevas y el total; 3 si no crece, nada;
//   4 vuelve a crecer: solo las nuevas; 5 si retrocede (programa recargado), nada, y desde ahí cuenta bien;
//   6 una sola línea, sin saltos.
#include "sin_analizar.hpp"

#include <cstdio>
#include <string>

namespace {
int g_fallos = 0;
void comprueba(bool ok, const char* que) {
    std::printf("%s  %s\n", ok ? "PASA " : "FALLA", que);
    if (!ok) ++g_fallos;
}
}  // namespace

int main() {
    sniffer::AvisoSinAnalizar a;
    comprueba(a.linea(0).empty(), "1 contador a 0: nada");
    const std::string l = a.linea(5);
    comprueba(l.rfind("[SIN-ANALIZAR] comp=sniffer nuevas=5 total=5 ", 0) == 0, "2 al crecer: las nuevas y el total");
    comprueba(l.find('\n') == std::string::npos, "6 una sola línea");
    comprueba(a.linea(5).empty(), "3 sin más: nada");
    comprueba(a.linea(12).rfind("[SIN-ANALIZAR] comp=sniffer nuevas=7 total=12 ", 0) == 0, "4 vuelve a crecer: solo las nuevas");
    comprueba(a.linea(3).empty(), "5 retrocede: nada");
    comprueba(a.linea(4).rfind("[SIN-ANALIZAR] comp=sniffer nuevas=1 total=4 ", 0) == 0, "5 y desde ahí cuenta bien");
    std::printf("RESULTADO %s\n", g_fallos == 0 ? "PASA" : "FALLA");
    return g_fallos == 0 ? 0 : 1;
}
