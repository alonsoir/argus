#!/usr/bin/perl
# d369_medir_ntp.pl - DAY369. Solo lee. De donde sale el NTP (y el DNS) del bronce de aRGus, y que puertos pesan mas.
# Puerto de una fila = el menor de los dos. Reapertura = la misma tupla y sentido tras mas de 300 s en el mismo arranque
# de la VM, contada igual que en d369_medir_arranques_uid.pl: los totales de 123 y 53 tienen que coincidir con los suyos.
# Uso: perl d369_medir_ntp.pl < lista_de_ficheros    (ordenada). Una pasada, coste lineal.
use strict; use warnings; use integer;
my $IDLE = 300; my $NS = 1000000000; my $TOL = 60 * $NS;
my ($filas, $otras) = (0, 0);
my (@anc, @ult, %puerto, %par, %clase); my $act = -1;
sub cerca { my $x = $_[0] - $_[1]; $x = -$x if $x < 0; return $x <= $TOL; }
my @lista = <STDIN>; chomp @lista;
for my $f (@lista) {
    open(my $h, '<', $f) or die "no se puede leer $f: $!\n";
    while (my $l = <$h>) {
        my @c = split /,/, $l;
        if (@c < 19 || $c[1] ne 'argus' || $c[2] !~ /^(\d+)_\d+$/) { $otras++; next; }
        my $mono = $1; my $d = $c[5] * $NS + $c[6] - $mono;
        if ($act < 0 || !cerca($d, $anc[$act])) {
            $act = -1;
            for my $i (0 .. $#anc) { if (cerca($d, $anc[$i])) { $act = $i; last; } }
            if ($act < 0) { push @anc, $d; push @ult, {}; $act = $#anc; }
        }
        $anc[$act] = $d; $filas++;
        my $p = $c[9] < $c[10] ? $c[9] : $c[10];
        $puerto{"$p/$c[11]"}++;
        next unless $c[11] eq 'UDP' && ($p == 123 || $p == 53);
        my $k = "$c[7]:$c[9]>$c[8]:$c[10]";
        my $u = $ult[$act]{$k};
        my $re = (defined $u && $mono - $u > $IDLE * $NS) ? 1 : 0;
        my $lab = "$c[7]>$c[8]" =~ /192\.168\.100\.(50|51|61)(>|$)/ ? 'pcap del client (.50 .51 .61)' : 'resto';
        my $x = $clase{"$p $lab"} ||= [0, 0]; $x->[0]++; $x->[1] += $re;
        my $y = $par{"$p $c[7] > $c[8]"} ||= [0, 0]; $y->[0]++; $y->[1] += $re;
        $ult[$act]{$k} = $mono if !defined $u || $mono > $u;
    }
    close $h;
}
die "ninguna fila de argus con event_id <mono>_<xor> (otras=$otras)\n" unless $filas;
print "ficheros=", scalar(@lista), " filas=$filas otras=$otras arranques=", scalar(@anc), "\n";
print "\n-- los 10 puertos con mas filas --\n";
my @p = sort { $puerto{$b} <=> $puerto{$a} || $a cmp $b } keys %puerto; splice(@p, 10) if @p > 10;
for my $k (@p) { my $c = $puerto{$k} * 10000 / $filas; printf "%-12s filas=%-9d %d.%02d %%\n", $k, $puerto{$k}, $c / 100, $c % 100; }
print "\n-- NTP (123) y DNS (53), por origen --\n";
printf "%-36s filas=%-8d reaperturas=%d\n", $_, @{ $clase{$_} } for sort keys %clase;
print "\n-- los 15 pares de IP con mas filas de NTP y DNS --\n";
my @q = sort { $par{$b}[0] <=> $par{$a}[0] || $a cmp $b } keys %par; splice(@q, 15) if @q > 15;
printf "%-40s filas=%-8d reaperturas=%d\n", $_, @{ $par{$_} } for @q;
