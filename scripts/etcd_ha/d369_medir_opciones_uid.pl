#!/usr/bin/perl
# d369_medir_opciones_uid.pl - DAY369, DEBT-SNIFFER-FLOW-UID-TCP-LARGA-001. Solo lee.
# Cuantos nodos NetworkFlow de argus daria el mismo bronce: hoy, con A (hora del flujo) y con B (community_id solo).
# A se simula: una tupla por sentido abre flujo nuevo tras mas de IDLE segundos sin paquetes o en otro arranque de
# la VM (el ancla flow_start - mono_ns cambia mas de 60 s). No simula los desalojos por tabla llena.
# Uso: find ... | sort | perl d369_medir_opciones_uid.pl    Una pasada, coste lineal; los ficheros, en orden.
use strict; use warnings; use integer;
my $IDLE = 300; my $NS = 1000000000;
my ($filas, $otras, $hoy, $a) = (0, 0, 0, 0);
my (%ult, %ancla, %visto, %sentidos, %flujos);
my @lista = <STDIN>; chomp @lista;
for my $f (@lista) {
    open(my $h, '<', $f) or die "no se puede leer $f: $!\n";
    while (my $l = <$h>) {
        my @c = split /,/, $l;
        if (@c < 19 || $c[1] ne 'argus' || $c[2] !~ /^(\d+)_\d+$/) { $otras++; next; }
        my $mono = $1; my $d = $c[5] * $NS + $c[6] - $mono; my $cid = $c[4];
        my $k = "$c[7]:$c[9]>$c[8]:$c[10]/$c[11]";
        $filas++;
        my $nuevo = !defined $ult{$k};
        if ($nuevo) { $sentidos{$cid}++; }
        else {
            my $salto = $d - $ancla{$k}; $salto = -$salto if $salto < 0;
            my $otro_arranque = $salto > 60 * $NS;
            $nuevo = 1 if $otro_arranque || $mono - $ult{$k} > $IDLE * $NS;
            $ult{$k} = 0 if $otro_arranque;
        }
        if ($nuevo) { $a++; $flujos{$cid}{$k}++; }
        $ult{$k} = $mono if $nuevo || $mono > $ult{$k};
        $ancla{$k} = $d;
    }
    close $h;
}
die "ninguna fila de argus con event_id <mono>_<xor> (otras=$otras)\n" unless $filas;
my $b = keys %sentidos; my ($dos, $junta, $max, $peor) = (0, 0, 0, '');
for my $cid (keys %flujos) {
    $dos++ if $sentidos{$cid} > 1;
    my $m = 0; my $q = '';
    for my $k (keys %{ $flujos{$cid} }) { ($m, $q) = ($flujos{$cid}{$k}, $k) if $flujos{$cid}{$k} > $m; }
    $junta++ if $m > 1;
    ($max, $peor) = ($m, $q) if $m > $max || ($m == $max && $q lt $peor);
}
print "ficheros=", scalar(@lista), " filas=$filas otras=$otras\n";
print "A nodos=$a (hora del flujo, por sentido, idle=$IDLE s)\n";
print "B nodos=$b (community_id sin hora)\n";
print "community_id con los dos sentidos=$dos\n";
print "community_id en que B junta varios flujos del mismo sentido=$junta (maximo=$max, $peor)\n";
