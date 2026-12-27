#!/usr/bin/perl
# d369_medir_flow_uid.pl - DAY369, DEBT-SNIFFER-FLOW-UID-TCP-LARGA-001. Solo lee.
# Pregunta: flow_start (cols 6 y 7 del bronce) es la hora del flujo o la de cada paquete?
# event_id de argus = <mono_ns del paquete>_<xor>. Si flow_start es la hora del paquete, flow_start - mono_ns
# es el ancla del reloj: casi constante dentro de un fichero. Si es la del flujo, crece con cada paquete.
# Uso: find ... | perl d369_medir_flow_uid.pl    (un fichero por linea). Una pasada, coste lineal.
use strict; use warnings; use integer;
my ($filas, $otras) = (0, 0);
my (%n, %ini, %prim, %ult, %fich);
my @lista = <STDIN>; chomp @lista;
for my $f (@lista) {
    open(my $h, '<', $f) or die "no se puede leer $f: $!\n";
    while (my $l = <$h>) {
        my @c = split /,/, $l;
        if (@c < 19 || $c[1] ne 'argus' || $c[2] !~ /^(\d+)_\d+$/) { $otras++; next; }
        my $mono = $1;
        my $ns = $c[5] * 1000000000 + $c[6];
        my $k = "$c[7]:$c[9]>$c[8]:$c[10]/$c[11]";
        $filas++; $n{$k}++; $ini{$k}{$ns / 1000} = 1;
        $prim{$k} = $mono if !defined $prim{$k} || $mono < $prim{$k};
        $ult{$k}  = $mono if !defined $ult{$k}  || $mono > $ult{$k};
        my $d = $ns - $mono;
        my $r = $fich{$f} ||= [$d, $d, 0];
        $r->[0] = $d if $d < $r->[0];
        $r->[1] = $d if $d > $r->[1];
        $r->[2]++;
    }
    close $h;
}
die "ninguna fila de argus con event_id <mono>_<xor> (otras=$otras)\n" unless $filas;
my $uids = 0; $uids += keys %{ $ini{$_} } for keys %ini;
print "ficheros=", scalar(@lista), " filas=$filas otras=$otras tuplas=", scalar(keys %n), " inicios_distintos=$uids\n";
print "\n-- los 10 ficheros con mayor variacion de (flow_start - hora del paquete), en us --\n";
my @f = sort { ($fich{$b}[1] - $fich{$b}[0]) <=> ($fich{$a}[1] - $fich{$a}[0]) || $a cmp $b } keys %fich;
splice(@f, 10) if @f > 10;
printf "%10d us  filas=%-8d %s\n", ($fich{$_}[1] - $fich{$_}[0]) / 1000, $fich{$_}[2], $_ for @f;
print "\n-- las 10 tuplas con mas filas --\n";
my @t = sort { $n{$b} <=> $n{$a} || $a cmp $b } keys %n;
splice(@t, 10) if @t > 10;
for my $k (@t) {
    my $ms = ($ult{$k} - $prim{$k}) / 1000000;
    my $cada = $n{$k} > 1 ? $ms / ($n{$k} - 1) : 0;
    printf "filas=%-7d inicios=%-7d dura=%d ms  una fila cada %d ms  %s\n",
        $n{$k}, scalar(keys %{ $ini{$k} }), $ms, $cada, $k;
}
