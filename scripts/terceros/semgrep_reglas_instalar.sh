#!/usr/bin/env bash
# scripts/terceros/semgrep_reglas_instalar.sh — [SEMGREP-REGLAS-D346] DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001, lente G:
# trae, como root en el defender, el repositorio de reglas de los mantenedores de semgrep en el commit de
# provisioning/semgrep-reglas/COMMIT (gf_clonar_commit de lib_git_fijado.sh: sin tags, por su SHA-1, HEAD comprobado) a
# SR_DEST, y comprueba que su carpeta c/ trae reglas. Si SR_DEST ya es ese commit, no baja nada. Clona a un directorio
# aparte y solo si está bien sustituye al anterior: un fallo no deja SR_DEST a medias. Sale con 1 si algo no cuadra.
# Lo llama make audit-semgrep (opcional), junto a semgrep_instalar.sh; make audit usa --config SR_DEST/c.
# Las funciones sr_* no tocan el sistema (las prueba scripts/terceros/test_semgrep_reglas_instalar.sh en el Mac).
set -u
LC_ALL=C; export LC_ALL
sr_aqui=$(dirname "$0")
. "$sr_aqui/lib_git_fijado.sh"
SR_URL=${SR_URL:-https://github.com/semgrep/semgrep-rules}
SR_COMMIT_F=${SR_COMMIT_F:-$sr_aqui/../../provisioning/semgrep-reglas/COMMIT}
SR_DEST=${SR_DEST:-/opt/argus/semgrep-reglas}

# sr_reglas DIR -> imprime cuántos ficheros de reglas (.yaml, sin los .test.yaml) hay en DIR/c; rc 1 si ninguno
sr_reglas() {
  local n
  n=$(find "$1/c" -name '*.yaml' ! -name '*.test.yaml' 2>/dev/null | wc -l | tr -d ' ')
  echo "$n"
  [ "$n" -gt 0 ]
}

# sr_ya_esta DIR COMMIT -> rc 0 si DIR es un clon propio (con su .git) cuyo HEAD es COMMIT y trae reglas en c/
sr_ya_esta() {
  [ -d "$1/.git" ] && [ "$(git -C "$1" rev-parse HEAD 2>/dev/null)" = "$2" ] && sr_reglas "$1" >/dev/null
}

main() {
  local c r n tmp
  c=$(gf_commit_de_fichero "$SR_COMMIT_F") ||
    { echo "[SEMGREP-REGLAS] ❌ $SR_COMMIT_F: hace falta una línea sin comentar de 40 hexadecimales en minúscula"; return 1; }
  if sr_ya_esta "$SR_DEST" "$c"; then
    echo "[SEMGREP-REGLAS] ✅ $SR_DEST ya es $c; no se baja nada"
    return 0
  fi
  mkdir -p "$(dirname "$SR_DEST")" || return 1
  tmp="$SR_DEST.nuevo.$$"
  r=$(gf_clonar_commit "$SR_URL" "$tmp" "$c") || { rm -rf "$tmp"; echo "[SEMGREP-REGLAS] ❌ $r"; return 1; }
  n=$(sr_reglas "$tmp") || { rm -rf "$tmp"; echo "[SEMGREP-REGLAS] ❌ $c no trae reglas en c/"; return 1; }
  rm -rf "$SR_DEST" && mv "$tmp" "$SR_DEST" || { rm -rf "$tmp"; echo "[SEMGREP-REGLAS] ❌ no se pudo poner en $SR_DEST"; return 1; }
  echo "[SEMGREP-REGLAS] ✅ $SR_DEST: $SR_URL en $c, $n ficheros de reglas en c/"
  echo "[SEMGREP-REGLAS]    uso: semgrep scan --config $SR_DEST/c (make audit)"
}

if [ "${BASH_SOURCE[0]}" = "$0" ]; then main "$@"; exit $?; fi
