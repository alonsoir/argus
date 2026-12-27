#!/usr/bin/perl
# d369_medir_arranques_uid.pl - DAY369, DEBT-SNIFFER-FLOW-UID-TCP-LARGA-001. Solo lee.
# Por que A da mas nodos de lo previsto: separa cada arranque de la VM y cuenta las causas de abrir un flujo.
# Arranque = ancla (flow_start - mono_ns) a menos de 60 s; un salto de reloj mayor contaria como otro arranque.
# Uso: find ... | sort | perl d369_medir_arranques_uid.pl    Coste: filas x arranques en el peor caso (son pocos).
use strict; use warnings; use integer;
my $IDLE = 300; my $NS = 1000000000; my $TOL = 60 * $NS;
my ($filas, $otras, $prim, $arr, $idle) = (0, 0, 0, 0, 0);
my (@b, %global, %puerto); my $act = -1;
sub cerca { my $x = $_[0] - $_[1]; $x = -$x if $x < 0; return $x <= $TOL; }
my @lista = <STDIN>; chomp @lista;
for my $f (@lista) {
    open(my $h, '<', $f) or die "no se puede leer $f: $!\n";
    while (my $l = <$h>) {
        my @c = split /,/, $l;
        if (@c < 19 || $c[1] ne 'argus' || $c[2] !~ /^(\d+)_\d+$/) { $otras++; next; }
        my $mono = $1; my $d = $c[5] * $NS + $c[6] - $mono;
        if ($act < 0 || !cerca($d, $b[$act]{d})) {
            $act = -1;
            for my $i (0 .. $#b) { if (cerca($d, $b[$i]{d})) { $act = $i; last; } }
            if ($act < 0) { push @b, { d => $d, filas => 0, a => 0, idle => 0, ini => $c[5], fin => $c[5] }; $act = $#b; }
        }
        my $r = $b[$act]; $r->{d} = $d; $r->{filas}++; $filas++;
        $r->{ini} = $c[5] if $c[5] < $r->{ini}; $r->{fin} = $c[5] if $c[5] > $r->{fin};
        my $k = "$c[7]:$c[9]>$c[8]:$c[10]/$c[11]";
        my $u = $r->{ult}{$k};
        if (!defined $u) {
            $r->{a}++; $r->{cid}{$c[4]} ||= 1;
            if ($global{$k}++) { $arr++; } else { $prim++; }
        } elsif ($mono - $u > $IDLE * $NS) {
            $r->{a}++; $r->{idle}++; $idle++; $r->{cid}{$c[4]} = 2;
            my $p = $c[9] < $c[10] ? $c[9] : $c[10]; $puerto{"$p/$c[11]"}++;
        }
        $r->{ult}{$k} = $mono if !defined $u || $mono > $u;
    }
    close $h;
}
die "ninguna fila de argus con event_id <mono>_<xor> (otras=$otras)\n" unless $filas;
my $total = $prim + $arr + $idle;
print "ficheros=", scalar(@lista), " filas=$filas otras=$otras arranques=", scalar(@b), "\n";
print "A nodos=$total = primera_vez $prim + repetida_en_otro_arranque $arr + tras_mas_de_${IDLE}s_en_el_mismo $idle\n";
print "\n-- por arranque (hora local del Mac) --\n";
my $sb = 0;
for my $r (sort { $a->{ini} <=> $b->{ini} } @b) {
    my $n = keys %{ $r->{cid} }; $sb += $n;
    my $j = grep { $_ == 2 } values %{ $r->{cid} };
    my @i = localtime($r->{ini}); my @e = localtime($r->{fin});
    printf "%02d/%02d %02d:%02d - %02d/%02d %02d:%02d  filas=%-8d A=%-7d por_idle=%-6d B=%-7d B_junta=%d\n",
        $i[3], $i[4] + 1, $i[2], $i[1], $e[3], $e[4] + 1, $e[2], $e[1], $r->{filas}, $r->{a}, $r->{idle}, $n, $j;
}
print "suma de B por arranque=$sb\n";
print "\n-- los 10 puertos (el menor de los dos) que mas reabren tras ${IDLE}s --\n";
my @p = sort { $puerto{$b} <=> $puerto{$a} || $a cmp $b } keys %puerto; splice(@p, 10) if @p > 10;
printf "%-12s %d\n", $_, $puerto{$_} for @p;
