# scripts/emecas/lab_apagar.sh — [LAB-APAGAR-D374] (anfitrión) cómo se apaga una VM sin tumbar VBoxSVC. Lo cargan (source)
# lab_parar.sh (`make halt`) y lab_reiniciar.sh (el EMECAS); no se ejecuta solo. Mientras una VM se apaga, `vagrant halt` y
# `vagrant reload` la consultan cada segundo con `VBoxManage showvminfo`, que abre una sesión: si la VM termina de apagarse en
# medio, VBoxSVC se cae y se lleva las demás (issue #1078 de VirtualBox). Aquí la VM se apaga sola desde dentro y se espera
# mirando `VBoxManage list runningvms`, que no abre sesión (medido DAY372).
# Quien lo carga pone D, LIM (s), VAGRANT, VBOXMANAGE, MAQUINAS (.vagrant/machines) y la función log.
con_limite() { perl "$D/con_limite.pl" "$LIM" "$@" < /dev/null; }

# en_marcha VM -> 0 en marcha; 1 apagada; 2 no se sabe (VBoxManage no contesta); 3 sin crear (Vagrant no tiene su id)
en_marcha() {
  local id lista
  id=$(cat "$MAQUINAS/$1/virtualbox/id" 2>/dev/null)
  [ -n "$id" ] || return 3
  lista=$(con_limite "$VBOXMANAGE" list runningvms 2>/dev/null) || return 2
  case "$lista" in *"{$id}"*) return 0 ;; *) return 1 ;; esac
}

# apagar_vm VM: desde dentro y, si vence el límite o no contesta, `vagrant halt --force` de esa VM, con aviso. Una sin id
# también lo intenta: quien llama decide si se la salta
apagar_vm() {
  local vm=$1 e rc t0=$SECONDS
  en_marcha "$vm"; e=$?
  if [ "$e" = 1 ]; then log "$vm: ya estaba apagada"; return 0; fi
  con_limite "$VAGRANT" ssh "$vm" -c "sudo systemd-run --quiet --on-active=3 systemctl poweroff" > /dev/null 2>&1; rc=$?
  [ "$rc" = 0 ] || log "⚠️  AVISO $vm: no se le ha podido pedir el apagado (rc=$rc)"
  while en_marcha "$vm"; e=$?; [ "$e" != 1 ] && [ "$rc" = 0 ] && [ $((SECONDS - t0)) -lt "$LIM" ]; do sleep 1; done
  if [ "$e" = 1 ]; then log "$vm: apagada en $((SECONDS - t0)) s"; return 0; fi
  log "⚠️  AVISO $vm: sigue en marcha a los $((SECONDS - t0)) s: vagrant halt --force"
  con_limite "$VAGRANT" halt --force "$vm" || log "⚠️  AVISO $vm: vagrant halt --force rc=$?"
}
