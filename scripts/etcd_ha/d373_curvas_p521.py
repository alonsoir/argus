#!/usr/bin/env python3
# d373_curvas_p521.py - DAY373 (CURVAS-D373). En la raiz del repo, rama fix/d373-curvas-p521, sobre fix/d373-captura-ipv6:
#   python3 scripts/etcd_ha/d373_curvas_p521.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'etcd-client/src/http_client.cpp': (
            '6b8358118d51d6911366f7b50c9511da9d2e0b325700d387d634f28f52ba9fc8',
            'd3e850224af0db8326f4e88e2b481063549d86297914ced918ff8b24473ae338', [
            (5, 5, [
                '#include <openssl/ssl.h>\n',
            ]),
            (88, 88, [
                '            // [CURVAS-D373] la clave de la sesi\xf3n, solo con P-521: ni X25519 ni P-256 (NSA/NIST, 30-dic-2026)\n',
                '            if (cli.is_valid() && SSL_CTX_set1_groups_list(static_cast<SSL_CTX*>(cli.tls_context()), "P-521") != 1) {\n',
                '                errores << " " << url << ": esta OpenSSL no tiene P-521;";\n',
                '                break;\n',
                '            }\n',
            ]),
        ]),
        'etcd-client/tests/test_etcd_cliente_tls.cpp': (
            '3aca7d4eb4e59227caecd48eb01e2e5800d9bf80bd4ae84b039b2a26f24d8c5a',
            '042e0b03e773cc6c0a62b8530dbaf4f54a90000da58a6b1995531907886f72b0', [
            (51, 52, [
                '          << "ca() { openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-521 -nodes -keyout $1.key -out $1.crt"\n',
            ]),
            (53, 54, [
                '          << "hoja() { openssl req -new -newkey ec -pkeyopt ec_paramgen_curve:P-521 -nodes -keyout $1.key -out $1.csr"\n',
            ]),
            (318, 318, [
                '    }\n',
                '    // [CURVAS-D373] la clave de la sesi\xf3n, solo con P-521: con un servidor que no la admite no hay conexi\xf3n\n',
                '    for (const auto& [grupos, vale] : {std::pair{"X25519:P-256:P-384", false}, std::pair{"X25519:P-521", true}}) {\n',
                '        Falso d(p, "servidor.crt", "servidor.key");\n',
                '        COMPRUEBA("T1b el servidor de prueba admite solo esos grupos",\n',
                '                  SSL_CTX_set1_groups_list(static_cast<SSL_CTX*>(d.srv->tls_context()), grupos) == 1);\n',
                '        CapturaCerr cap;\n',
                '        EtcdClient c(base(p, {d.url()}));\n',
                '        COMPRUEBA((std::string("T1b servidor con ") + grupos).c_str(), c.connect() == vale && (d.cuenta("/health") > 0) == vale);\n',
            ]),
        ]),
        'etcd-server/src/etcd_server.cpp': (
            '8786fe489cf441e775e1e9cef59fe9f625d69a5a1624211fbce066ac3d81f744',
            'd3fe1fe761af32332355d117b587040e9c7d81f47d3f7b0360b05c0fc96d8f78', [
            (116, 116, [
                '        // [CURVAS-D373] la clave de la sesi\xf3n, solo con P-521: ni X25519 ni P-256 (NSA/NIST, 30-dic-2026)\n',
                '        if (SSL_CTX_set1_groups_list(static_cast<SSL_CTX*>(ssl->tls_context()), "P-521") != 1) {\n',
                '            std::cerr << "[ETCD-TLS-FATAL] esta OpenSSL no tiene P-521: no se sirve" << std::endl;\n',
                '            return false;\n',
                '        }\n',
            ]),
            (117, 118, [
                '        std::cout << "[ETCD-TLS] HTTPS con mTLS e intercambio de claves P-521: CA de cliente " << tls_.ca_file << ", certificado " << tls_.cert_file\n',
            ]),
        ]),
        'etcd-server/src/vault_secret_store.cpp': (
            '95ac7404d5a66daf2f634bf6b7cdfd8065b6ce1ebb07e6ac198160d29d21599e',
            '82896fb271c39599ee979d0d9f9ebc06189d72398753f721eb2dc15fcb7c7a3f', [
            (3, 3, [
                '#include <openssl/ssl.h>\n',
            ]),
            (60, 60, [
                '    // [CURVAS-D373] la clave de la sesi\xf3n, solo con P-521: ni X25519 ni P-256 (NSA/NIST, 30-dic-2026)\n',
                '    if (cli.is_valid() && SSL_CTX_set1_groups_list(static_cast<SSL_CTX*>(cli.tls_context()), "P-521") != 1) {\n',
                '        r.error = "esta OpenSSL no tiene P-521";\n',
                '        return r;\n',
                '    }\n',
            ]),
        ]),
        'etcd-server/tests/test_etcd_server_authz.cpp': (
            '96a182ed0dbee7f0e3b6546bc7650d70444fe8c62d7ca4fcc8f57495b7a213c2',
            'b79007342eaab5fbfa0b58db8fa13fd13ba4fc4f1735f138840b71431fb54afc', [
            (41, 42, [
                '    EVP_PKEY* k = EVP_EC_gen("P-521");\n',
            ]),
        ]),
        'ml-detector/tests/integration/test_etcd_client_hmac.cpp': (
            '7937afbe518143df079426360b3c5d85ad204313258f40fe1c19b722d735e7ea',
            '5ebcef086dd7a1f182782323b96002d7428a2a4b26c7380825f049100d0c56e2', [
            (43, 44, [
                '          << "openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-521 -nodes -keyout ca.key -out ca.crt"\n',
            ]),
            (45, 46, [
                '          << "hoja() { openssl req -new -newkey ec -pkeyopt ec_paramgen_curve:P-521 -nodes -keyout $1.key -out $1.csr"\n',
            ]),
        ]),
        'provisioning/vault/argus-vault-unseal': (
            '6ca2d53cecd500f791e54639bc07d99f855c3ed1ef8bc040330abc21b263dd2d',
            'e27a3bb4dd006666eed250deb04157bd6e9c5bf9018b3c40ea81680bb5e4a7e4', [
            (41, 41, [
                '        ctx.set_ecdh_curve("secp521r1")  # [CURVAS-D373] la clave de la sesi\xf3n, solo con P-521\n',
            ]),
        ]),
        'scripts/bronze_key/clave_bronce.py': (
            '5f56c92cf386574bb13b9ed27ae052c733c9babb04ccc7ec84b6d0b8376d981d',
            'e815219eada4868ee83eb89a95e08d8491f45d601bfa2e2b1901e8e59fb00002', [
            (113, 113, [
                '        ctx.set_ecdh_curve("secp521r1")  # [CURVAS-D373] la clave de la sesi\xf3n, solo con P-521\n',
            ]),
        ]),
        'scripts/etcd_ha/d312_pki.sh': (
            '22c5d2332e7940a6779c343f4d4a427bcbf24176cfe69718c44c7abe419aa2f1',
            '40265f9d09f9ad282e46ced8931196a9f190c1a5ce7003f2c017c691d8f3e66e', [
            (25, 25, [
                'CURVA=secp521r1  # [CURVAS-D373] claves P-521 y firmas SHA-512. Una PKI anterior (P-256) no se mezcla: se crea otra\n',
            ]),
            (47, 48, [
                '  openssl ecparam -name "$CURVA" -genkey -noout -out "$D/$nom.key"\n',
            ]),
            (58, 59, [
                '    -set_serial "0x$(openssl rand -hex 16)" -days "$DIAS_HOJA" -sha512 -extfile "$D/$nom.ext" -out "$D/$nom.crt" 2>/dev/null\n',
            ]),
            (63, 63, [
                'curva_de() { openssl x509 -in "$1" -noout -text | sed -n \'s/^ *ASN1 OID: *//p\'; }\n',
                '\n',
            ]),
            (65, 65, [
                '  [ "$(curva_de "$D/ca.crt")" = "$CURVA" ] || { mal=$((mal+1)); log "ca.crt es $(curva_de "$D/ca.crt"), no $CURVA: hace falta una PKI nueva (init en otro directorio)"; }\n',
            ]),
            (73, 73, [
                '    c=$(curva_de "$f"); [ "$c" = "$CURVA" ] || { mal=$((mal+1)); v="$v curva=$c"; }\n',
            ]),
            (103, 104, [
                '    openssl ecparam -name "$CURVA" -genkey -noout -out "$D/ca.key"\n',
            ]),
            (106, 107, [
                '    openssl x509 -req -in "$D/ca.csr" -signkey "$D/ca.key" -days "$DIAS_CA" -sha512 \\\n',
            ]),
        ]),
        'scripts/etcd_ha/test_etcd_cluster.sh': (
            '0ad99b2c5a1ce3bde58354d92ae22a5a7f1f0f07ee23e99f6c04c8f28462e70e',
            '7c89638b933273a02ca31a7fb90e1f6088db5f2561fe53dedefa8fdd31fe489f', [
            (10, 10, [
                '#   T6 curvas [CURVAS-D373]: etcd (todos), Vault y el etcd-server sirven con certificado P-521 y negocian con P-521 la clave\n',
                '#      de la sesi\xf3n; el etcd-server, solo con P-521. (El gRPC del etcd-server hacia etcd fija P-256: DEBT-GRPC-CURVA-P256-001.)\n',
            ]),
            (70, 71, [
                'V "$PRIMERO" "cd /tmp && openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:secp521r1 -nodes -days 1 -subj /CN=intruso -keyout argus_intruso.key -out argus_intruso.crt 2>/dev/null; $E --endpoints=https://127.0.0.1:2381 endpoint health > /tmp/argus_t4_bien.txt 2>&1; echo BIEN=\\$?; sudo etcdctl --cacert=/etc/etcd/tls/ca.crt --cert=/tmp/argus_intruso.crt --key=/tmp/argus_intruso.key --command-timeout=5s --endpoints=https://127.0.0.1:2381 endpoint health > /tmp/argus_t4_mal.txt 2>&1; echo INTRUSO=\\$?; rm -f /tmp/argus_intruso.*" > "$T/t4.txt"\n',
            ]),
            (74, 74, [
                '\n',
                '# T6\n',
                'OSSL="sudo openssl s_client -CAfile /etc/etcd/tls/ca.crt -verify_return_error"  # sin certificado de cliente: basta para verlo, y Falco vigila qui\xe9n lee las claves\n',
                'DIRS="127.0.0.1:8200 127.0.0.1:2379 $(awk -F\'\\t\' \'$1 == "nodo" {printf "%s:2381 ", $3}\' "$T/lista.txt")"\n',
                'V "$PRIMERO" "for d in $DIRS; do echo \\"== \\$d\\"; timeout 10 $OSSL -connect \\$d -groups P-521 < /dev/null 2>&1 | grep -E \'Server Temp Key|Server public key|Verify return code\' | sort -u; done; echo \'== fin\'; timeout 10 $OSSL -connect 127.0.0.1:2379 -groups X25519 < /dev/null 2>&1 | grep -E \'Server Temp Key|alert\'" > "$T/t6.txt"\n',
                'n6=0\n',
                'for d in $DIRS; do\n',
                '  b=$(awk -v d="== $d" \'$0 == d {f = 1; next} /^== / {f = 0} f\' "$T/t6.txt")\n',
                '  grep -q \'Verify return code: 0 \' <<< "$b" || { cat "$T/t6.txt"; falla "T6: $d no contesta o su certificado no es de la CA"; }\n',
                '  grep -q \'Server public key is 521 bit\' <<< "$b" || { cat "$T/t6.txt"; falla "T6: el certificado de $d no es P-521 (\xbfPKI anterior a DAY373? hace falta una nueva)"; }\n',
                '  grep -q \'Server Temp Key: .*secp521r1\' <<< "$b" || { cat "$T/t6.txt"; falla "T6: $d no negocia la clave de la sesi\xf3n con P-521"; }\n',
                '  n6=$((n6+1))\n',
                'done\n',
                'sed \'1,/^== fin$/d\' "$T/t6.txt" > "$T/t6_no.txt"\n',
                'grep -q \'Server Temp Key\' "$T/t6_no.txt" && { cat "$T/t6.txt"; falla "T6: el etcd-server negocia con X25519"; }\n',
                'grep -q \'alert\' "$T/t6_no.txt" || { cat "$T/t6.txt"; falla "T6: SIN MEDIDA, el etcd-server no rechaza ni acepta X25519"; }\n',
                'echo "[TEST-ETCD-CLUSTER] T6 PASA: $n6 servicios con certificado y clave de sesi\xf3n P-521; el etcd-server rechaza X25519"\n',
            ]),
        ]),
        'scripts/etcd_ha/test_pki_nodos.sh': (
            'e3747b06fae8ec92d2f98202d2c64a64c7fa7653079fa7d8585d9b078a2adb18',
            'bcd84c20937cb1e02899e250f58681121da3bdfa10d0d5de8772026e84abd988', [
            (46, 46, [
                '    tx=$(openssl x509 -in "$f" -noout -text)\n',
                '    echo "$tx" | grep -q \'ASN1 OID: secp521r1\' && echo "$tx" | grep -q \'Signature Algorithm: ecdsa-with-SHA512\' || { echo "  $f no es P-521 con firma SHA-512"; mal=$((mal+1)); }\n',
            ]),
            (50, 51, [
                'echo "[TEST-PKI-NODOS] T1 PASA: $NN nodos x 3 certificados, firmados por la CA, CN/OU, SAN con su IP y 127.0.0.1, EKU, P-521 y claves 600"\n',
            ]),
        ]),
        'tools/argus-infra/argus-infra.py': (
            '77ca95efc2245f785bb90dadff3aaa83d54f09e8729240c1a29ef7bcf206a7a9',
            'eab93ebc426d5f945430eeb149a2a82e75ffcec647e122938698628d2bdc1c58', [
            (623, 623, [
                '        self.ctx.set_ecdh_curve("secp521r1")  # [CURVAS-D373] la clave de la sesi\xf3n, solo con P-521\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d373_curvas_p521.py 1')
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
        os.makedirs(os.path.dirname(ruta) or '.', exist_ok=True)
        with open(ruta, 'wb') as f:
            f.write(salida)
        print('OK %s  %s' % (sha(salida), ruta))


main()
