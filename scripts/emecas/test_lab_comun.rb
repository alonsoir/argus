# frozen_string_literal: true
# [DEBIAN-FECHA-D329] tests de lab_comun.rb (anfitrión; sin gemas: biblioteca estándar y un directorio temporal).
# Cada caso comprueba el valor Y que el error o el aviso salen, para que un validador que lo aceptara todo falle aquí.
require "tmpdir"
require_relative "lab_comun"

AHORA = Time.utc(2026, 11, 17, 6, 0, 0)
# [CACHE-DESCARGAS-D341] los dos campos de la caché de descargas, válidos: los casos de fecha y límite los llevan para
# que sus avisos no se cuenten.
# [AUDIT-EMECAS-D352] y el límite de make audit, válido, por lo mismo.
CACHE_OK = "argus_lab_cache_descargas: false\nargus_lab_cache_descargas_descripcion: \"una línea\"\n" \
           "argus_audit_llamada_limite_s: 900\n"
$fallos = 0
$casos = 0

def caso(nombre, contenido)
  Dir.mktmpdir do |d|
    ruta = File.join(d, "all.yml")
    File.write(ruta, contenido)
    r = ArgusLabComun.cargar(ruta, AHORA)
    ok = yield(*r)
    $casos += 1
    $fallos += 1 unless ok
    puts "#{ok ? '✅' : '❌'} #{nombre}"
  end
end

caso("fecha y límite válidos", "argus_debian_snapshot: \"20261115T000000Z\"\nargus_lab_llamada_vm_limite_s: 30\n" + CACHE_OK) do |f, l, e, a, ap|
  f == "20261115T000000Z" && l == 30 && e.empty? && a.empty? && ap.size == 5
end
caso("fecha ausente -> error de fabricante", "argus_lab_llamada_vm_limite_s: 30\n") do |f, _l, e, _a, _ap|
  f.nil? && e.size == 1 && e[0].include?("falta") && e[0].include?("ERROR DE FABRICANTE")
end
caso("fecha mal formada", "argus_debian_snapshot: \"2026-11-15\"\n") do |f, _l, e, _a, _ap|
  f.nil? && e.size == 1 && e[0].include?("mal formado")
end
caso("fecha sin comillas (YAML la lee como número o texto) se trata igual",
     "argus_debian_snapshot: 20261115\n") do |f, _l, e, _a, _ap|
  f.nil? && e.size == 1 && e[0].include?("mal formado")
end
caso("fecha imposible (30 de febrero)", "argus_debian_snapshot: \"20260230T000000Z\"\n") do |f, _l, e, _a, _ap|
  f.nil? && e.size == 1 && e[0].include?("no es una fecha real")
end
caso("fecha anterior a la caja", "argus_debian_snapshot: \"20240101T000000Z\"\n") do |f, _l, e, _a, _ap|
  f.nil? && e.size == 1 && e[0].include?("fuera de límites")
end
caso("fecha futura", "argus_debian_snapshot: \"20261118T000000Z\"\n") do |f, _l, e, _a, _ap|
  f.nil? && e.size == 1 && e[0].include?("fuera de límites")
end
caso("límite ausente -> 60 con aviso", "argus_debian_snapshot: \"20261115T000000Z\"\n" + CACHE_OK) do |f, l, e, a, ap|
  f && l == 60 && e.empty? && a.size == 1 && a[0].include?("falta") && ap.any? { |x| x.include?("defecto del código") }
end
caso("límite fuera de rango -> 60 con aviso", "argus_debian_snapshot: \"20261115T000000Z\"\nargus_lab_llamada_vm_limite_s: 5\n" + CACHE_OK) do |_f, l, e, a, _ap|
  l == 60 && e.empty? && a.size == 1 && a[0].include?("mal")
end
caso("límite de tipo erróneo -> 60 con aviso", "argus_debian_snapshot: \"20261115T000000Z\"\nargus_lab_llamada_vm_limite_s: \"30\"\n" + CACHE_OK) do |_f, l, _e, a, _ap|
  l == 60 && a.size == 1
end
caso("fichero que no es un mapa", "- uno\n- dos\n") do |f, _l, e, _a, _ap|
  f.nil? && e.size == 1 && e[0].include?("falta")
end

# [CACHE-DESCARGAS-D341] argus_lab_cache_descargas y su descripción
BASE = "argus_debian_snapshot: \"20261115T000000Z\"\nargus_lab_llamada_vm_limite_s: 30\nargus_audit_llamada_limite_s: 900\n"
DESC = "argus_lab_cache_descargas_descripcion: \"una línea\"\n"
caso("caché true", BASE + "argus_lab_cache_descargas: true\n" + DESC) do |_f, _l, e, a, ap, c, d|
  c == true && d == "una línea" && e.empty? && a.empty? && ap.include?("argus_lab_cache_descargas=true (de #{ap[0][/\(de (.*)\)/, 1]})")
end
caso("caché false", BASE + "argus_lab_cache_descargas: false\n" + DESC) do |_f, _l, e, a, _ap, c, _d|
  c == false && e.empty? && a.empty?
end
# El defecto es true (DAY341): los casos mal formados dicen «false» de otra manera, para que caer en el defecto se vea.
caso("caché ausente -> true con aviso", BASE + DESC) do |_f, _l, e, a, ap, c, _d|
  c == true && e.empty? && a.size == 1 && a[0].include?("argus_lab_cache_descargas: falta") &&
    ap.any? { |x| x.start_with?("argus_lab_cache_descargas=true (defecto del código") }
end
caso("caché entre comillas (\"false\") -> true con aviso", BASE + "argus_lab_cache_descargas: \"false\"\n" + DESC) do |_f, _l, e, a, _ap, c, _d|
  c == true && e.empty? && a.size == 1 && a[0].include?("mal")
end
caso("caché 0 -> true con aviso", BASE + "argus_lab_cache_descargas: 0\n" + DESC) do |_f, _l, _e, a, _ap, c, _d|
  c == true && a.size == 1 && a[0].include?("mal")
end
# Medido DAY341: Psych (YAML 1.1) lee yes como el booleano true, no como texto.
caso("caché yes (booleano en el YAML de Ruby) -> true", BASE + "argus_lab_cache_descargas: yes\n" + DESC) do |_f, _l, _e, a, _ap, c, _d|
  c == true && a.empty?
end
caso("caché \"no\" entre comillas -> true con aviso", BASE + "argus_lab_cache_descargas: \"no\"\n" + DESC) do |_f, _l, _e, a, _ap, c, _d|
  c == true && a.size == 1 && a[0].include?("mal")
end
caso("descripción ausente -> la del código con aviso", BASE + "argus_lab_cache_descargas: false\n") do |_f, _l, e, a, _ap, c, d|
  c == false && d == ArgusLabComun::DESCRIPCION_DEFECTO && e.empty? && a.size == 1 && a[0].include?("descripcion: falta")
end
caso("descripción vacía -> la del código con aviso", BASE + "argus_lab_cache_descargas: true\nargus_lab_cache_descargas_descripcion: \"  \"\n") do |_f, _l, _e, a, _ap, _c, d|
  d == ArgusLabComun::DESCRIPCION_DEFECTO && a.size == 1 && a[0].include?("mal")
end
caso("descripción de 501 caracteres -> la del código con aviso",
     BASE + "argus_lab_cache_descargas: true\nargus_lab_cache_descargas_descripcion: \"#{'x' * 501}\"\n") do |_f, _l, _e, a, _ap, _c, d|
  d == ArgusLabComun::DESCRIPCION_DEFECTO && a.size == 1
end
caso("descripción de dos líneas -> la del código con aviso",
     BASE + "argus_lab_cache_descargas: true\nargus_lab_cache_descargas_descripcion: \"uno\\ndos\"\n") do |_f, _l, _e, a, _ap, _c, d|
  d == ArgusLabComun::DESCRIPCION_DEFECTO && a.size == 1
end
caso("descripción numérica -> la del código con aviso", BASE + "argus_lab_cache_descargas: true\nargus_lab_cache_descargas_descripcion: 5\n") do |_f, _l, _e, a, _ap, _c, d|
  d == ArgusLabComun::DESCRIPCION_DEFECTO && a.size == 1
end

# [AUDIT-EMECAS-D352] argus_audit_llamada_limite_s. El defecto es 3600: los casos mal formados usan otros valores, para
# que caer en el defecto se vea.
AUD = "argus_debian_snapshot: \"20261115T000000Z\"\nargus_lab_llamada_vm_limite_s: 30\n" \
      "argus_lab_cache_descargas: false\nargus_lab_cache_descargas_descripcion: \"una línea\"\n"
caso("límite de audit 900", AUD + "argus_audit_llamada_limite_s: 900\n") do |_f, _l, e, a, ap, _c, _d, al|
  al == 900 && e.empty? && a.empty? && ap.any? { |x| x.start_with?("argus_audit_llamada_limite_s=900 (de ") }
end
caso("límite de audit en los bordes: 60", AUD + "argus_audit_llamada_limite_s: 60\n") do |_f, _l, _e, a, _ap, _c, _d, al|
  al == 60 && a.empty?
end
caso("límite de audit en los bordes: 7200", AUD + "argus_audit_llamada_limite_s: 7200\n") do |_f, _l, _e, a, _ap, _c, _d, al|
  al == 7200 && a.empty?
end
caso("límite de audit ausente -> 3600 con aviso", AUD) do |_f, _l, e, a, ap, _c, _d, al|
  al == 3600 && e.empty? && a.size == 1 && a[0].include?("argus_audit_llamada_limite_s: falta") &&
    ap.any? { |x| x.start_with?("argus_audit_llamada_limite_s=3600 (defecto del código") }
end
caso("límite de audit 59 -> 3600 con aviso", AUD + "argus_audit_llamada_limite_s: 59\n") do |_f, _l, _e, a, _ap, _c, _d, al|
  al == 3600 && a.size == 1 && a[0].include?("mal")
end
caso("límite de audit 7201 -> 3600 con aviso", AUD + "argus_audit_llamada_limite_s: 7201\n") do |_f, _l, _e, a, _ap, _c, _d, al|
  al == 3600 && a.size == 1 && a[0].include?("mal")
end
caso("límite de audit entre comillas -> 3600 con aviso", AUD + "argus_audit_llamada_limite_s: \"900\"\n") do |_f, _l, _e, a, _ap, _c, _d, al|
  al == 3600 && a.size == 1 && a[0].include?("mal")
end
caso("límite de audit decimal -> 3600 con aviso", AUD + "argus_audit_llamada_limite_s: 900.5\n") do |_f, _l, _e, a, _ap, _c, _d, al|
  al == 3600 && a.size == 1 && a[0].include?("mal")
end

# El all.yml del repo: sin avisos ni errores, y su descripción es la del código.
r = ArgusLabComun.cargar(File.expand_path(File.join(__dir__, "..", "..", "ansible", "inventory", "group_vars", "all.yml")), AHORA)
ok = r[2].empty? && r[3].empty? && r[6] == ArgusLabComun::DESCRIPCION_DEFECTO && r[5] == ArgusLabComun::CACHE_DEFECTO &&
     r[7] == ArgusLabComun::AUDIT_LIMITE_DEFECTO
$casos += 1
$fallos += 1 unless ok
puts "#{ok ? '✅' : '❌'} all.yml del repo: sin avisos, con la descripción y el valor que trae el código"

puts "#{$casos - $fallos}/#{$casos} casos"
exit($fallos.zero? ? 0 : 1)
