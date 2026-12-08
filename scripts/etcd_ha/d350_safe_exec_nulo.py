#!/usr/bin/env python3
# scripts/etcd_ha/d350_safe_exec_nulo.py — [SAFE-EXEC-NULO-D350] firewall-acl-agent/tests/unit/test_safe_exec.cpp,
# RejectsNullByteInArgument: "chain\\0evil" en vez de "chain\\x00evil" (\\x00e es un solo carácter, 0x0E: el test no
# probaba un nulo interno; medido DAY350, señalado por clang-tidy bugprone-string-constructor) y dos ASSERT que
# comprueban el dato antes de usarlo. Se ejecuta desde la raíz del repo: sha256 de partida, ancla una vez, nada se
# escribe si algo falla, sha256 de llegada, conserva el modo.
import hashlib, os, sys
F = 'firewall-acl-agent/tests/unit/test_safe_exec.cpp'
ANCLA = '    std::string arg_with_null("chain\\x00evil", 10);\n'
NUEVO = '    // [SAFE-EXEC-NULO-D350] "\\0" y no "\\x00": \\x se come todos los dígitos hexadecimales que le siguen, y "\\x00evil"\n    // era 0x0E + "vil" (medido DAY350; lo señaló clang-tidy, bugprone-string-constructor): el único nulo era el\n    // terminador del literal, al final, y el test no probaba el nulo interno que dice. El dato se comprueba antes.\n    std::string arg_with_null("chain\\0evil", 10);\n    ASSERT_EQ(arg_with_null.find(\'\\0\'), 5u) << "el nulo tiene que ser interno, en la posición 5";\n    ASSERT_EQ(arg_with_null.substr(6), "evil") << "detrás del nulo, evil entero";\n'
PARTIDA = '68e0eab03d1b452f875ba2888bf031d1b99c364eea2d285e2eb53ad7c41b73b1'
LLEGADA = '127f8d61b4441c5f3819881f7132a3b394ccfea02c5478f427859f163a61ea03'
h = lambda x: hashlib.sha256(x.encode("utf-8")).hexdigest()
def fallo(m): print("FALLA: " + m); sys.exit(1)
if not os.path.isfile(F): fallo("no existe " + F + " (ejecutar desde la raíz del repo)")
s = open(F, encoding="utf-8").read()
if h(s) != PARTIDA: fallo("sha256 de partida " + h(s) + ", se espera " + PARTIDA)
if s.count(ANCLA) != 1: fallo("el ancla aparece " + str(s.count(ANCLA)) + " veces")
s = s.replace(ANCLA, NUEVO)
if h(s) != LLEGADA: fallo("sha256 de llegada " + h(s) + ", se espera " + LLEGADA)
modo = os.stat(F).st_mode & 0o7777
with open(F + ".d350tmp", "w", encoding="utf-8") as o: o.write(s)
os.chmod(F + ".d350tmp", modo); os.replace(F + ".d350tmp", F)
print("OK " + F + " " + LLEGADA)
