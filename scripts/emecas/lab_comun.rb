# frozen_string_literal: true
# [DEBIAN-FECHA-D329] aRGus NDR -- valores comunes a todas las lentes del laboratorio
# (ansible/inventory/group_vars/all.yml). Una sola validación para el Vagrantfile y para make kernel-homogeneo.
#
#   argus_debian_snapshot          AAAAMMDDTHHMMSSZ (UTC), fecha real, de 20240905T000000Z al momento actual.
#                                  Sin defecto: falta o mal -> error (de fabricante); quien lo use para.
#   argus_lab_llamada_vm_limite_s  entero [10, 600]. Falta o mal -> 60, con aviso.
#   argus_audit_llamada_limite_s   [AUDIT-EMECAS-D352] entero [60, 7200]: límite de las llamadas largas de make audit
#                                  (contrib/audit/audit.mk). Falta o mal -> 3600, con aviso.
#   argus_lab_cache_descargas      [CACHE-DESCARGAS-D341] true o false (booleano de YAML, sin comillas). Falta o mal ->
#                                  true (una sola descarga, en el defender), con aviso.
#   argus_lab_cache_descargas_descripcion  texto de una línea, de 1 a 500 caracteres: qué hace el interruptor encendido
#                                  y apagado (va al log con su valor). Falta o mal -> el de DESCRIPCION_DEFECTO, con aviso.
#
# Ningún valor se lee en silencio: cargar devuelve, además de errores y avisos, una línea por campo con el valor
# aplicado y de dónde sale.
#
# Uso (anfitrión): ruby lab_comun.rb fecha <all.yml>   -> imprime la fecha; errores y avisos a stderr; rc 1 si error
#                  ruby lab_comun.rb limite <all.yml>  -> imprime el límite; la línea de origen a stderr
#                  ruby lab_comun.rb cache <all.yml>   -> imprime true o false; a stderr, el valor aplicado, de dónde
#                                                         sale y la descripción
#                  ruby lab_comun.rb audit-limite <all.yml> -> imprime el límite de las llamadas largas de make audit;
#                                                         la línea de origen a stderr
require "yaml"

module ArgusLabComun
  FECHA_RE = /\A\d{8}T\d{6}Z\z/
  FECHA_MIN = "20240905T000000Z"
  LIMITE_DEFECTO = 60
  LIMITE_MIN = 10
  LIMITE_MAX = 600
  CACHE_DEFECTO = true  # el mismo valor que trae all.yml (decisión de Alonso DAY341)
  DESCRIPCION_MAX = 500
  AUDIT_LIMITE_DEFECTO = 3600  # [AUDIT-EMECAS-D352] el mismo valor que trae all.yml (DAY308)
  AUDIT_LIMITE_MIN = 60
  AUDIT_LIMITE_MAX = 7200
  # La misma que trae all.yml (DAY308: los defectos del código son los valores del fichero).
  DESCRIPCION_DEFECTO = "true: el defender baja cada .deb o tarball de terceros una vez por corrida a dist/vendor/ (el " \
                        "EMECAS la vacía al empezar) y las demás VMs lo toman de ahí; si no está, FALLAN. false: cada " \
                        "VM lo baja de su mantenedor. En los dos casos cada VM comprueba el sha256 de provisioning/<producto>/SHA256 " \
                        "antes de instalar. Hoy: Falco, el agente de Wazuh, Vault y el tarball de etcd."
  FABRICANTE = "ERROR DE FABRICANTE: avisar a aRGus (el laboratorio debió verlo antes); no es un fallo del despliegue"

  # -> [fecha_o_nil, limite, errores, avisos, aplicados, cache, descripcion, audit_limite]
  def self.cargar(ruta, ahora = Time.now.utc)
    errores = []
    avisos = []
    aplicados = []
    datos = begin
      YAML.safe_load(File.read(ruta)) || {}
    rescue StandardError => e
      return [nil, LIMITE_DEFECTO, ["#{ruta}: no se puede leer (#{e.class}: #{e.message}). #{FABRICANTE}"], [], [],
              CACHE_DEFECTO, DESCRIPCION_DEFECTO, AUDIT_LIMITE_DEFECTO]
    end
    datos = {} unless datos.is_a?(Hash)

    fecha = nil
    f = datos["argus_debian_snapshot"]
    formato = "formato AAAAMMDDTHHMMSSZ (UTC), de #{FECHA_MIN} al momento actual"
    if f.nil?
      errores << "argus_debian_snapshot: falta en #{ruta} (#{formato}). #{FABRICANTE}"
    elsif !(f.is_a?(String) && FECHA_RE.match?(f))
      errores << "argus_debian_snapshot: #{f.inspect} mal formado en #{ruta} (#{formato}). #{FABRICANTE}"
    else
      t = begin
        Time.utc(f[0, 4].to_i, f[4, 2].to_i, f[6, 2].to_i, f[9, 2].to_i, f[11, 2].to_i, f[13, 2].to_i)
      rescue ArgumentError
        nil
      end
      if t.nil? || t.strftime("%Y%m%dT%H%M%SZ") != f
        errores << "argus_debian_snapshot: #{f} no es una fecha real en #{ruta} (#{formato}). #{FABRICANTE}"
      elsif f < FECHA_MIN || t > ahora
        errores << "argus_debian_snapshot: #{f} fuera de límites en #{ruta} (#{formato}). #{FABRICANTE}"
      else
        fecha = f
        aplicados << "argus_debian_snapshot=#{f} (de #{ruta})"
      end
    end

    limite = LIMITE_DEFECTO
    l = datos["argus_lab_llamada_vm_limite_s"]
    rango = "entero [#{LIMITE_MIN}, #{LIMITE_MAX}]"
    if l.nil?
      avisos << "argus_lab_llamada_vm_limite_s: falta en #{ruta} (#{rango}); se aplica #{LIMITE_DEFECTO}"
      aplicados << "argus_lab_llamada_vm_limite_s=#{LIMITE_DEFECTO} (defecto del código: falta en #{ruta})"
    elsif !l.is_a?(Integer) || l < LIMITE_MIN || l > LIMITE_MAX
      avisos << "argus_lab_llamada_vm_limite_s: #{l.inspect} mal en #{ruta} (#{rango}); se aplica #{LIMITE_DEFECTO}"
      aplicados << "argus_lab_llamada_vm_limite_s=#{LIMITE_DEFECTO} (defecto del código: #{l.inspect} mal formado)"
    else
      limite = l
      aplicados << "argus_lab_llamada_vm_limite_s=#{l} (de #{ruta})"
    end

    cache = CACHE_DEFECTO
    c = datos["argus_lab_cache_descargas"]
    tipo = "true o false, sin comillas"
    if c.nil?
      avisos << "argus_lab_cache_descargas: falta en #{ruta} (#{tipo}); se aplica #{CACHE_DEFECTO}"
      aplicados << "argus_lab_cache_descargas=#{CACHE_DEFECTO} (defecto del código: falta en #{ruta})"
    elsif c != true && c != false
      avisos << "argus_lab_cache_descargas: #{c.inspect} mal en #{ruta} (#{tipo}); se aplica #{CACHE_DEFECTO}"
      aplicados << "argus_lab_cache_descargas=#{CACHE_DEFECTO} (defecto del código: #{c.inspect} mal formado)"
    else
      cache = c
      aplicados << "argus_lab_cache_descargas=#{c} (de #{ruta})"
    end

    descripcion = DESCRIPCION_DEFECTO
    d = datos["argus_lab_cache_descargas_descripcion"]
    texto = "texto de una línea, de 1 a #{DESCRIPCION_MAX} caracteres"
    if d.nil?
      avisos << "argus_lab_cache_descargas_descripcion: falta en #{ruta} (#{texto}); se aplica la del código"
      aplicados << "argus_lab_cache_descargas_descripcion (defecto del código: falta en #{ruta})"
    elsif !d.is_a?(String) || d.strip.empty? || d.length > DESCRIPCION_MAX || d.include?("\n")
      avisos << "argus_lab_cache_descargas_descripcion: mal en #{ruta} (#{texto}); se aplica la del código"
      aplicados << "argus_lab_cache_descargas_descripcion (defecto del código: mal formada)"
    else
      descripcion = d
      aplicados << "argus_lab_cache_descargas_descripcion (de #{ruta})"
    end

    audit_limite = AUDIT_LIMITE_DEFECTO
    al = datos["argus_audit_llamada_limite_s"]
    arango = "entero [#{AUDIT_LIMITE_MIN}, #{AUDIT_LIMITE_MAX}]"
    if al.nil?
      avisos << "argus_audit_llamada_limite_s: falta en #{ruta} (#{arango}); se aplica #{AUDIT_LIMITE_DEFECTO}"
      aplicados << "argus_audit_llamada_limite_s=#{AUDIT_LIMITE_DEFECTO} (defecto del código: falta en #{ruta})"
    elsif !al.is_a?(Integer) || al < AUDIT_LIMITE_MIN || al > AUDIT_LIMITE_MAX
      avisos << "argus_audit_llamada_limite_s: #{al.inspect} mal en #{ruta} (#{arango}); se aplica #{AUDIT_LIMITE_DEFECTO}"
      aplicados << "argus_audit_llamada_limite_s=#{AUDIT_LIMITE_DEFECTO} (defecto del código: #{al.inspect} mal formado)"
    else
      audit_limite = al
      aplicados << "argus_audit_llamada_limite_s=#{al} (de #{ruta})"
    end

    [fecha, limite, errores, avisos, aplicados, cache, descripcion, audit_limite]
  end
end

if $PROGRAM_NAME == __FILE__
  campo, ruta = ARGV
  unless %w[fecha limite cache audit-limite].include?(campo) && ruta
    warn "uso: ruby #{File.basename(__FILE__)} fecha|limite|cache|audit-limite <all.yml>"
    exit 2
  end
  fecha, limite, errores, avisos, aplicados, cache, descripcion, audit_limite = ArgusLabComun.cargar(ruta)
  avisos.each { |a| warn "[DEBIAN-FECHA-D329] ⚠️  AVISO #{a}" }
  if campo == "fecha"
    unless errores.empty?
      errores.each { |e| warn "[DEBIAN-FECHA-D329] ❌ #{e}" }
      exit 1
    end
    aplicados.grep(/\Aargus_debian_snapshot=/).each { |a| warn "[DEBIAN-FECHA-D329] aplicado #{a}" }
    puts fecha
  elsif campo == "limite"
    aplicados.grep(/\Aargus_lab_llamada_vm_limite_s=/).each { |a| warn "[DEBIAN-FECHA-D329] aplicado #{a}" }
    puts limite
  elsif campo == "audit-limite"
    aplicados.grep(/\Aargus_audit_llamada_limite_s=/).each { |a| warn "[AUDIT-EMECAS-D352] aplicado #{a}" }
    puts audit_limite
  else
    aplicados.grep(/\Aargus_lab_cache_descargas/).each { |a| warn "[CACHE-DESCARGAS-D341] aplicado #{a}" }
    warn "[CACHE-DESCARGAS-D341] #{descripcion}"
    puts cache
  end
end
