#!/usr/bin/env python3
# DAY362 rama 2, commit 3: el resumen de la VM cuenta los 72 campos del sniffer [CONFIG-CAMPOS-D362]
# Parcheador DAY362 (rama 2): ficheros enteros en base64. Comprueba la raiz del repo y el sha256 de partida de cada
# fichero (None = fichero nuevo); escribe todo en temporales y sustituye conservando el modo; comprueba el sha256 de
# llegada. Si algo no cuadra, no escribe nada. Uso, desde la raiz del repo: python3 scripts/etcd_ha/<este fichero>
import base64, hashlib, os, sys
FICHEROS = [
    ('scripts/testing/config_resumen_vm.sh', '179df095f7facdcf09ddd8ddc89923c2ac32327df13b17e41e1905ef9b3b3157', '2f1e49fa550de1e7d7a6d7b86feaea9c96e2dadce5672125af0cb01315e92d10', (
     'IyEvYmluL2Jhc2gKIyBbQ09ORklHLVJFR0lTVFJPLUQzNTldIChkZWZlbmRlciwgcm9vdDsgbG8gbGFuemEgbWFrZSB0ZXN0LWNv'
     'bmZpZy1yZXN1bWVuIGNvbiBlbCBwaXBlbGluZSBwYXJhZG8pIGVsIHByb2Nlc28gZGUgdmVyZGFkOgojICAgQzEgY29uIHN1IEpT'
     'T04sIG5pbmfDum4gW0NPTkZJRy1ERUZBVUxUXSBuaSBbQ09ORklHLVJFU1VNRU5dIHN1eW9zLCB5IGxvcyB2YWxvcmVzIGRpY2hv'
     'cyBjb24gW0NPTkZJR107CiMgICBDMiBjb24gdW4gSlNPTiBjb24gdHJlcyBkZWZlY3RvcyBwdWVzdG9zIGEgcHJvcMOzc2l0byAo'
     'eSwgZW4gZWwgZmlyZXdhbGwsIHNpbiB1biBjYW1wbyBxdWUgbm8gdGllbmUgZGVmZWN0bykgYXJyYW5jYSBpZ3VhbCwKIyAgICAg'
     'IGxvcyBkaWNlIHkgZXNjcmliZSB1biBbQ09ORklHLVJFU1VNRU5dIHF1ZSBsb3Mgbm9tYnJhOwojICAgQzMgbG8gcmVwaXRlIGEg'
     'bG9zIGNvbmZpZ19hdmlzb3MucmVwZXRpcl9zZWd1bmRvcyAoYXF1w60gNjApLCBpZ3VhbDsKIyAgIEM0IChzbmlmZmVyKSBtaWVu'
     'dHJhcyBsbyByZXBpdGUsIFNJR1RFUk0gbG8gc2lndWUgcGFyYW5kbyBkZSBmb3JtYSBvcmRlbmFkYTogZXMgZWwgbWlzbW8gaGls'
     'byBlbCBxdWUgaGFjZSBsYXMgZG9zIGNvc2FzLgojIEVsIEpTT04gZGUgcHJ1ZWJhIHZhIGVuIHVuIGRpcmVjdG9yaW8gcHJvcGlv'
     'IGJham8gL2V0Yy9tbC1kZWZlbmRlci8geSBjb24gZXRjZC5lbmRwb2ludHMgZW4gdW4gcHVlcnRvIGxvY2FsIGNlcnJhZG86IGFz'
     'w60gbGVlCiMgZWwgYmxvcXVlIGV0Y2QgZW50ZXJvLCBwZXJvIG5vIHNlIHJlZ2lzdHJhIGVuIGVsIGV0Y2Qtc2VydmVyIG5pIGxl'
     'IHN1YmUgZXNhIGNvbmZpZ3VyYWNpw7NuLiBTZSBib3JyYSBhbCBzYWxpci4gVGFyZGEgdW5vcwojIDEwMCBzIHBvciBjb21wb25l'
     'bnRlLiBFbCBzbmlmZmVyIHNlIGVuZ2FuY2hhIGEgc3VzIGludGVyZmFjZXMgY29tbyBzaWVtcHJlIHkgbGFzIHN1ZWx0YSBhbCBw'
     'YXJhcjsgc3UgQ1NWIHZhIGFwYWdhZG8geSBzdQojIGVzdGFkbyBwb3IgdsOtY3RpbWEsIGVuIGVsIGRpcmVjdG9yaW8gZGUgcHJ1'
     'ZWJhLiBFbCBmaXJld2FsbCBsZWUgYWRlbcOhcyBlbCBpc29sYXRlLmpzb24gaW5zdGFsYWRvLCBzaW4gdG9jYXJsbzsKIyB2YSBl'
     'biBkcnlfcnVuIChubyB0b2NhIGlwc2V0IG5pIGlwdGFibGVzKSB5IGVzY3JpYmUgc3UgbG9nLCBzdSBDU1YgeSBsYSBjYWNow6kg'
     'ZGVsIG1hbmlmaWVzdG8gZW4gZXNlIGRpcmVjdG9yaW8uCiMgVXNvOiBjb25maWdfcmVzdW1lbl92bS5zaCA8bWwtZGV0ZWN0b3J8'
     'c25pZmZlcnxmaXJld2FsbC1hY2wtYWdlbnR8ZXRjZC1zZXJ2ZXI+IDxkaXJlY3RvcmlvIGRlbCBiaW5hcmlvPiAgIChlbCBkZSBt'
     'YWtlIDxjb21wb25lbnRlPi1zdGFydCwgc2Vnw7puIFBST0ZJTEUpCnNldCAtdQpDT01QPSR7MTo/dXNvOiBjb25maWdfcmVzdW1l'
     'bl92bS5zaCA8Y29tcG9uZW50ZT4gPGRpcmVjdG9yaW8gZGVsIGJpbmFyaW8+fQpESVI9JHsyOj91c286IGNvbmZpZ19yZXN1bWVu'
     'X3ZtLnNoIDxjb21wb25lbnRlPiA8ZGlyZWN0b3JpbyBkZWwgYmluYXJpbz59ClBSRVBBUkFSPSIiICAjIGxvIHF1ZSBjYW1iaWEg'
     'ZW4gbG9zIGRvcyBKU09OIHBhcmEgcXVlIGxhIHBydWViYSBubyB0b3F1ZSBuYWRhIGRlbCBwaXBlbGluZQpBVklTT1M9MCAgICAg'
     'IyBbQ09ORklHLUFWSVNPXSBxdWUgcHJvdm9jYSBST01QRVIKWyAiJChpZCAtdSkiID0gMCBdIHx8IHsgZWNobyAi4p2MIGhhY2Ug'
     'ZmFsdGEgcm9vdCI7IGV4aXQgMTsgfQpUPSQobWt0ZW1wIC1kKQp0cmFwICdybSAtcmYgIiRUIicgRVhJVApjYXNlICIkQ09NUCIg'
     'aW4KICBtbC1kZXRlY3RvcikKICAgIE9SSUdFTj0vZXRjL21sLWRlZmVuZGVyL21sLWRldGVjdG9yL21sX2RldGVjdG9yX2NvbmZp'
     'Zy5qc29uCiAgICBST01QRVI9J2RbIm1sIl1bImRkb3NfdjIiXS5wb3AoImtfcmF0aW8iKTsgZFsiYnJvbnplX2tleSJdWyJjaGVj'
     'a19pbnRlcnZhbF9zZWNvbmRzIl0gPSA1OyBkWyJtb25pdG9yaW5nIl1bImhlYWRzX2xvZ19pbnRlcnZhbF9zZWNvbmRzIl0gPSAi'
     'NjAiJwogICAgQ0FNUE9TPW1sLmRkb3NfdjIua19yYXRpbyxtb25pdG9yaW5nLmhlYWRzX2xvZ19pbnRlcnZhbF9zZWNvbmRzLGJy'
     'b256ZV9rZXkuY2hlY2tfaW50ZXJ2YWxfc2Vjb25kcwogICAgOzsKICBzbmlmZmVyKQogICAgT1JJR0VOPS9ldGMvbWwtZGVmZW5k'
     'ZXIvc25pZmZlci9zbmlmZmVyLmpzb24KICAgIFBSRVBBUkFSPSdkWyJrZXJuZWxfc3BhY2UiXVsiZGRvc19rZXJuZWxfYWdnX2Nz'
     'dl9wYXRoIl0gPSAiIjsgZFsia2VybmVsX3NwYWNlIl1bImRkb3NfdmljdGltX2VzdGFkb19ydXRhIl0gPSAiL2V0Yy9tbC1kZWZl'
     'bmRlci9jb25maWctcmVzdW1lbi1wcnVlYmEvZXN0YWRvLmNzdiI7ICcKICAgIFJPTVBFUj0nZFsia2VybmVsX3NwYWNlIl1bImRk'
     'b3NfdmljdGltX2V3bWFfa19pbiJdID0gNTAwOyBkWyJmbG93X3RhYmxlIl0ucG9wKCJpZGxlX3RpbWVvdXRfcyIpOyBkWyJtb25p'
     'dG9yaW5nIl1bInN0YXRzX2ludGVydmFsX3NlY29uZHMiXSA9ICIzMCInCiAgICBDQU1QT1M9a2VybmVsX3NwYWNlLmRkb3Nfdmlj'
     'dGltX2V3bWFfa19pbixmbG93X3RhYmxlLmlkbGVfdGltZW91dF9zLG1vbml0b3Jpbmcuc3RhdHNfaW50ZXJ2YWxfc2Vjb25kcwog'
     'ICAgOzsKICBmaXJld2FsbC1hY2wtYWdlbnQpCiAgICBPUklHRU49L2V0Yy9tbC1kZWZlbmRlci9maXJld2FsbC1hY2wtYWdlbnQv'
     'ZmlyZXdhbGwuanNvbgogICAgUFJFUEFSQVI9J3EgPSAiL2V0Yy9tbC1kZWZlbmRlci9jb25maWctcmVzdW1lbi1wcnVlYmEvIjsg'
     'ZFsib3BlcmF0aW9uIl1bImRyeV9ydW4iXSA9IFRydWU7IGRbImxvZ2dpbmciXVsiZmlsZSJdID0gcSArICJmaXJld2FsbC5sb2ci'
     'OyBkWyJjc3ZfYmF0Y2hfbG9nZ2VyIl1bIm91dHB1dF9kaXIiXSA9IHEgKyAiY3N2IjsgZFsicmVjaWRpdmlzbSJdWyJvdmVyZmxv'
     'd19sb2dfcGF0aCJdID0gcSArICJkZXNib3JkZXMubG9nIjsgZFsicHJvdGVnaWRvcyJdWyJtYW5pZmllc3RvX2NhY2hlIl0gPSBx'
     'ICsgInByb3RlZ2lkb3MubWFuaWZpZXN0byI7ICcKICAgIFJPTVBFUj0nZFsiZGRvc19zaGFkb3ciXVsibSJdID0gMDsgZFsiaG1h'
     'Y19rZXkiXS5wb3AoImNoZWNrX2ludGVydmFsX3NlY29uZHMiKTsgZFsicHJvdGVnaWRvcyJdLnBvcCgiaG9zcGl0YWxfaWQiKTsg'
     'ZFsicHJvdGVnaWRvcyJdWyJhdmlzb19zZWMiXSA9ICIzMDAiJwogICAgQVZJU09TPTEKICAgIENBTVBPUz1kZG9zX3NoYWRvdy5t'
     'LGhtYWNfa2V5LmNoZWNrX2ludGVydmFsX3NlY29uZHMscHJvdGVnaWRvcy5ob3NwaXRhbF9pZCxwcm90ZWdpZG9zLmF2aXNvX3Nl'
     'YwogICAgOzsKICBldGNkLXNlcnZlcikKICAgICMgZWwgZGUgbG9zIEFjdG9zIEkgeSBJSUk6IEhUVFAgZW4gMTI3LjAuMC4xLCBy'
     'ZWdpc3RybyB5IGNsYXZlcyBlbiBtZW1vcmlhLiBDb24gb3RybyBwdWVydG8geSBjb24gdW5hIHNlbWlsbGEgcHJvcGlhLCBkZQog'
     'ICAgIyB1c2FyIHkgdGlyYXI6IGNvbiBsYSBkZWwgZGVmZW5kZXIsIEZhbGNvIGRhcsOtYSB1biBDUklUSUNBTCAoYWxsw60gbm8g'
     'aGF5IG5pbmfDum4gZXRjZC1zZXJ2ZXIgZGUgcHJvZHVjY2nDs24gcXVlIGxhIGxlYSkKICAgIE9SSUdFTj0vdmFncmFudC9ldGNk'
     'LXNlcnZlci9jb25maWcvZXRjZC1zZXJ2ZXIuc21va2UtZW50ZXJwcmlzZS5qc29uCiAgICBoZWFkIC1jIDMyIC9kZXYvdXJhbmRv'
     'bSA+ICIkVC9zZWVkLmJpbiIgJiYgY2htb2QgMDQwMCAiJFQvc2VlZC5iaW4iIHx8IHsgZWNobyAi4p2MIG5vIHNlIHB1ZG8gY3Jl'
     'YXIgbGEgc2VtaWxsYSI7IGV4aXQgMTsgfQogICAgUFJFUEFSQVI9ImRbJ3NlcnZlciddWydwb3J0J10gPSAyMzc5MDsgZFsnaWRl'
     'bnRpdHknXVsna2V5c19kaXInXSA9ICckVCc7ICIKICAgIFJPTVBFUj0nZFsic2VydmVyIl1bInBvcnQiXSA9IDgwOyBkWyJzZWNy'
     'ZXRzIl1bImRlZmF1bHRfa2V5X2xlbmd0aF9ieXRlcyJdID0gIjMyIjsgZFsiaGVhcnRiZWF0Il0ucG9wKCJjaGVja19pbnRlcnZh'
     'bF9zZWNvbmRzIik7IGRbInByb3RlZ2lkb3MiXS5wb3AoImhvc3BpdGFsX2lkIiknCiAgICBBVklTT1M9MQogICAgQ0FNUE9TPXNl'
     'cnZlci5wb3J0LHNlY3JldHMuZGVmYXVsdF9rZXlfbGVuZ3RoX2J5dGVzLGhlYXJ0YmVhdC5jaGVja19pbnRlcnZhbF9zZWNvbmRz'
     'LHByb3RlZ2lkb3MuaG9zcGl0YWxfaWQKICAgIDs7CiAgKikgZWNobyAi4p2MIGNvbXBvbmVudGUgZGVzY29ub2NpZG86ICRDT01Q'
     'IjsgZXhpdCAxIDs7CmVzYWMKWyAteCAiJERJUi8kQ09NUCIgXSB8fCB7IGVjaG8gIuKdjCBmYWx0YSAkRElSLyRDT01QOiBjb21w'
     'w61sYWxvIGFudGVzIjsgZXhpdCAxOyB9CmZvciBfIGluICQoc2VxIDMwKTsgZG8gcGdyZXAgLXggIiR7Q09NUDowOjE1fSIgPiAv'
     'ZGV2L251bGwgfHwgYnJlYWs7IHNsZWVwIDAuNTsgZG9uZSAgIyByZWNpw6luIHBhcmFkbywgcHVlZGUgdGFyZGFyIGVuIHNhbGly'
     'CmlmIHBncmVwIC14ICIke0NPTVA6MDoxNX0iID4gL2Rldi9udWxsOyB0aGVuIGVjaG8gIuKdjCAkQ09NUCB5YSBlc3TDoSBlbiBt'
     'YXJjaGE6IG1ha2UgcGlwZWxpbmUtc3RvcCI7IGV4aXQgMTsgZmkKUD0vZXRjL21sLWRlZmVuZGVyL2NvbmZpZy1yZXN1bWVuLXBy'
     'dWViYQpQSUQ9IiIKcGFyYXIoKSB7ICAjIDAgc2kgcGFyw7MgY29uIFNJR1RFUk07IHNpIG5vLCBTSUdLSUxMIHkgMQogIGxvY2Fs'
     'IG9yZGVuPTEKICBbIC1uICIkUElEIiBdIHx8IHJldHVybiAwCiAga2lsbCAtVEVSTSAiJFBJRCIgMj4vZGV2L251bGwKICBmb3Ig'
     'XyBpbiAkKHNlcSAzMCk7IGRvIGtpbGwgLTAgIiRQSUQiIDI+L2Rldi9udWxsIHx8IHsgb3JkZW49MDsgYnJlYWs7IH07IHNsZWVw'
     'IDAuNTsgZG9uZQogIGtpbGwgLUtJTEwgIiRQSUQiIDI+L2Rldi9udWxsCiAgd2FpdCAiJFBJRCIgMj4vZGV2L251bGwKICBQSUQ9'
     'IiIKICByZXR1cm4gJG9yZGVuCn0KbGltcGlhcigpIHsgcGFyYXI7IHJtIC1yZiAiJFQiICIkUCI7IH0KdHJhcCBsaW1waWFyIEVY'
     'SVQKbWtkaXIgLXAgIiRQIgpmYWxsb3M9MAp2ZXIoKSB7IGlmIFsgIiQxIiA9IDAgXTsgdGhlbiBlY2hvICJQQVNBICAkMiI7IGVs'
     'c2UgZWNobyAiRkFMTEEgJDIiOyBmYWxsb3M9JCgoZmFsbG9zICsgMSkpOyBmaTsgfQoKcHJlcGFyYXIoKSB7ICAjIGRlc3Rpbm8g'
     'Y8OzZGlnb19weXRob24KICBweXRob24zIC1JIC0gIiRPUklHRU4iICIkMSIgIiQyIiA8PCdQWScKaW1wb3J0IGpzb24sIHN5cwp3'
     'aXRoIG9wZW4oc3lzLmFyZ3ZbMV0sIGVuY29kaW5nPSJ1dGYtOCIpIGFzIGY6CiAgICBkID0ganNvbi5sb2FkKGYpCmlmICJldGNk'
     'IiBpbiBkOiAgIyBlbCBldGNkLXNlcnZlciBubyB0aWVuZSBlc2UgYmxvcXVlCiAgICBkWyJldGNkIl1bImVuZHBvaW50cyJdID0g'
     'WyJodHRwczovLzEyNy4wLjAuMToxIl0KZXhlYyhzeXMuYXJndlszXSkKd2l0aCBvcGVuKHN5cy5hcmd2WzJdLCAidyIsIGVuY29k'
     'aW5nPSJ1dGYtOCIpIGFzIGY6CiAgICBqc29uLmR1bXAoZCwgZiwgZW5zdXJlX2FzY2lpPUZhbHNlKQpQWQp9CmFycmFuY2FyKCkg'
     'eyAgIyBqc29uIGxvZwogIChjZCAiJERJUiIgJiYgZXhlYyBlbnYgTERfTElCUkFSWV9QQVRIPS91c3IvbG9jYWwvbGliICIuLyRD'
     'T01QIiAtYyAiJDEiKSA+ICIkMiIgMj4mMSA8IC9kZXYvbnVsbCAmCiAgUElEPSQhCn0KcmVzdW1lbmVzKCkgeyBncmVwIC1jICJe'
     'XFtDT05GSUctUkVTVU1FTlxdIGNvbXA9JENPTVAgIiAiJDEiOyB9CgpwcmVwYXJhciAiJFAvYmllbi5qc29uIiAiJHtQUkVQQVJB'
     'Un1kW1wiY29uZmlnX2F2aXNvc1wiXVtcInJlcGV0aXJfc2VndW5kb3NcIl0gPSA2MCIgfHwgeyBlY2hvICLinYwgbm8gc2UgcHVk'
     'byBwcmVwYXJhciBlbCBKU09OIjsgZXhpdCAxOyB9CmFycmFuY2FyICIkUC9iaWVuLmpzb24iICIkVC9iaWVuLmxvZyI7IHNsZWVw'
     'IDEwCmtpbGwgLTAgIiRQSUQiIDI+L2Rldi9udWxsOyB2ZXIgJD8gIkMxICRDT01QIHNpZ3VlIGVuIG1hcmNoYSBhIGxvcyAxMCBz'
     'IGNvbiBzdSBKU09OIgpwYXJhcgpuPSQoZ3JlcCAtYyAiXlxbQ09ORklHXF0gY29tcD0kQ09NUCAuKiBvcmlnZW49anNvbiAiICIk'
     'VC9iaWVuLmxvZyIpOyBbICIkbiIgLWd0IDAgXTsgdmVyICQ/ICJDMSBkaWNlIGRlIGTDs25kZSBzYWxlbiBzdXMgdmFsb3JlcyAo'
     'JG4gbMOtbmVhcyBbQ09ORklHXSBvcmlnZW49anNvbikiCm49JChncmVwIC1jRSAiXlxbQ09ORklHLShERUZBVUxUfEFWSVNPKVxd'
     'IGNvbXA9JENPTVAgIiAiJFQvYmllbi5sb2ciKTsgWyAiJG4iID0gMCBdOyB2ZXIgJD8gIkMxIG5pbmfDum4gdmFsb3IgcG9yIGRl'
     'ZmVjdG8gbmkgYXZpc28gKCRuKSIKbj0kKHJlc3VtZW5lcyAiJFQvYmllbi5sb2ciKTsgWyAiJG4iID0gMCBdOyB2ZXIgJD8gIkMx'
     'IG5pbmfDum4gcmVzdW1lbiAoJG4pIgppZiBbICIkQ09NUCIgIT0gZXRjZC1zZXJ2ZXIgXTsgdGhlbgogIG49JChncmVwIC1jICJe'
     'XFtDT05GSUdcXSBjb21wPSRDT01QIGNhbXBvPWV0Y2RcLi4qIG9yaWdlbj1qc29uICIgIiRUL2JpZW4ubG9nIik7IFsgIiRuIiA9'
     'IDggXTsgdmVyICQ/ICJDMSB5IGVudHJlIGVsbG9zLCBsb3MgOCBkZWwgYmxvcXVlIGV0Y2QgKCRuKSIKZmkKaWYgWyAiJENPTVAi'
     'ID0gZmlyZXdhbGwtYWNsLWFnZW50IF07IHRoZW4KICBuPSQoZ3JlcCAtYyAiXlxbQ09ORklHXF0gY29tcD0kQ09NUCBjYW1wbz1p'
     'c29sYXRlXC4uKiBvcmlnZW49anNvbiAiICIkVC9iaWVuLmxvZyIpOyBbICIkbiIgPSAxNiBdOyB2ZXIgJD8gIkMxIHkgbG9zIDE2'
     'IGRlIGlzb2xhdGUuanNvbiAoJG4pIgogICMgW0NPTkZJRy1SRVRJUkFET1MtRDM2MV0gc3UgSlNPTiB5YSBubyB0cmFlIG5hZGEg'
     'cXVlIGVsIGZpcmV3YWxsIG5vIGxlYQogIG49JChncmVwIC1jICJeXFtDT05GSUctT0JTT0xFVE9cXSBjb21wPSRDT01QICIgIiRU'
     'L2JpZW4ubG9nIik7IFsgIiRuIiA9IDAgXTsgdmVyICQ/ICJDMSBuaW5nw7puIGNhbXBvIG9ic29sZXRvICgkbikiCmZpCmlmIFsg'
     'IiRDT01QIiA9IHNuaWZmZXIgXTsgdGhlbgogICMgW0NPTkZJRy1SRVRJUkFET1MtRDM2Ml0gc3UgSlNPTiB5YSBubyB0cmFlIG5h'
     'ZGEgcXVlIGVsIHNuaWZmZXIgbm8gbGVhCiAgbj0kKGdyZXAgLWMgIl5cW0NPTkZJRy1PQlNPTEVUT1xdIGNvbXA9JENPTVAgIiAi'
     'JFQvYmllbi5sb2ciKTsgWyAiJG4iID0gMCBdOyB2ZXIgJD8gIkMxIG5pbmfDum4gY2FtcG8gb2Jzb2xldG8gKCRuKSIKICAjIFtD'
     'T05GSUctQ0FNUE9TLUQzNjJdIGFkZW3DoXMgZGUgbG9zIDggZGUgZXRjZDogbG9zIDI4IGRlIGFudGVzIHkgbG9zIDQ0IHF1ZSBz'
     'ZSBsZcOtYW4gZW4gZGlyZWN0bywgY29uIGxhIHJlZ2xhIGNvbcO6bgogIG49JChncmVwICJeXFtDT05GSUdcXSBjb21wPSRDT01Q'
     'ICIgIiRUL2JpZW4ubG9nIiB8IGdyZXAgLXZjICIgY2FtcG89ZXRjZFwuIik7IFsgIiRuIiA9IDcyIF07IHZlciAkPyAiQzEgc3Vz'
     'IG90cm9zIDcyIGNhbXBvcywgY2FkYSB1bm8gZGljaG8gKCRuKSIKZmkKCnByZXBhcmFyICIkUC9tYWwuanNvbiIgIiR7UFJFUEFS'
     'QVJ9ZFtcImNvbmZpZ19hdmlzb3NcIl1bXCJyZXBldGlyX3NlZ3VuZG9zXCJdID0gNjA7ICRST01QRVIiIHx8IHsgZWNobyAi4p2M'
     'IG5vIHNlIHB1ZG8gcHJlcGFyYXIgZWwgSlNPTiI7IGV4aXQgMTsgfQphcnJhbmNhciAiJFAvbWFsLmpzb24iICIkVC9tYWwubG9n'
     'Ijsgc2xlZXAgMTAKa2lsbCAtMCAiJFBJRCIgMj4vZGV2L251bGw7IHZlciAkPyAiQzIgJENPTVAgYXJyYW5jYSB5IHNpZ3VlIGNv'
     'biB0cmVzIGNhbXBvcyBtYWwiCm49JChncmVwIC1jICJeXFtDT05GSUctREVGQVVMVFxdIGNvbXA9JENPTVAgIiAiJFQvbWFsLmxv'
     'ZyIpOyBbICIkbiIgPSAzIF07IHZlciAkPyAiQzIgbG9zIHRyZXMsIGRpY2hvcyBjb24gW0NPTkZJRy1ERUZBVUxUXSAoJG4pIgpp'
     'ZiBbICIkQVZJU09TIiAhPSAwIF07IHRoZW4KICBuPSQoZ3JlcCAtYyAiXlxbQ09ORklHLUFWSVNPXF0gY29tcD0kQ09NUCAuKiBv'
     'cmlnZW49bmluZ3VubyAiICIkVC9tYWwubG9nIik7IFsgIiRuIiA9ICIkQVZJU09TIiBdOyB2ZXIgJD8gIkMyIGxvIHF1ZSBubyB0'
     'aWVuZSBkZWZlY3RvLCBkaWNobyBjb24gW0NPTkZJRy1BVklTT10gKCRuKSIKZmkKbj0kKHJlc3VtZW5lcyAiJFQvbWFsLmxvZyIp'
     'OyBbICIkbiIgPSAxIF07IHZlciAkPyAiQzIgdW4gcmVzdW1lbiBhbCBhcnJhbmNhciAoJG4pIgpncmVwIC1xICJeXFtDT05GSUct'
     'UkVTVU1FTlxdIGNvbXA9JENPTVAgZGVmZWN0b3M9MyBhdmlzb3M9JEFWSVNPUyBjYW1wb3M9JENBTVBPUyBpZD1DRkdfUkVTVU1F'
     'TiAiICIkVC9tYWwubG9nIjsgdmVyICQ/ICJDMiBlbCByZXN1bWVuIGxvcyBub21icmEiCnNsZWVwIDcwCmtpbGwgLTAgIiRQSUQi'
     'IDI+L2Rldi9udWxsOyB2ZXIgJD8gIkMzIHNpZ3VlIGVuIG1hcmNoYSBhIGxvcyA4MCBzIgpuPSQocmVzdW1lbmVzICIkVC9tYWwu'
     'bG9nIik7IFsgIiRuIiA9IDIgXTsgdmVyICQ/ICJDMyBlbCByZXN1bWVuIHNlIHJlcGl0ZSBhIGxvcyA2MCBzICgkbikiCm49JChn'
     'cmVwICJeXFtDT05GSUctUkVTVU1FTlxdIGNvbXA9JENPTVAgIiAiJFQvbWFsLmxvZyIgfCBzb3J0IC11IHwgd2MgLWwpOyBbICIk'
     'biIgPSAxIF07IHZlciAkPyAiQzMgeSBlcyBlbCBtaXNtbyIKcGFyYXI7IG9yZGVuPSQ/CmlmIFsgIiRDT01QIiA9IHNuaWZmZXIg'
     'XTsgdGhlbgogIHZlciAkb3JkZW4gIkM0IFNJR1RFUk0gbG8gcGFyYSBzaW4gU0lHS0lMTCIKICBncmVwIC1xICdyZWNpYmlkYTog'
     'cGFyYWRhIG9yZGVuYWRhJyAiJFQvbWFsLmxvZyIgJiYgZ3JlcCAtcSAnQWxsIGNvbXBvbmVudHMgc3RvcHBlZCBjbGVhbmx5JyAi'
     'JFQvbWFsLmxvZyI7IHZlciAkPyAiQzQgeSBsYSBwYXJhZGEgZXMgbGEgb3JkZW5hZGEiCmZpCmdyZXAgLUUgJ15cW0NPTkZJRy0o'
     'REVGQVVMVHxBVklTT3xSRVNVTUVOKVxdJyAiJFQvbWFsLmxvZyIgfCBzb3J0IC11IHwgc2VkICdzL14vICAgICAgLycKaWYgWyAi'
     'JGZhbGxvcyIgPSAwIF07IHRoZW4gZWNobyAiW0NPTkZJRy1SRVNVTUVOLVRFU1RdICRDT01QOiBSRVNVTFRBRE8gUEFTQSI7IGV4'
     'aXQgMDsgZmkKZWNobyAiW0NPTkZJRy1SRVNVTUVOLVRFU1RdICRDT01QOiBSRVNVTFRBRE8gRkFMTEEgKCRmYWxsb3MpIjsgdGFp'
     'bCAtMTUgIiRUL21hbC5sb2ciCmV4aXQgMQo='
    )),
]
def sha(b): return hashlib.sha256(b).hexdigest()
if not (os.path.exists('.git') and os.path.isfile('Makefile') and os.path.isdir('sniffer')):
    sys.exit('ERROR: ejecutalo desde la raiz del repo (no hay .git, Makefile o sniffer/); nada escrito')
errores = []
for ruta, partida, llegada, _ in FICHEROS:
    hay = os.path.exists(ruta)
    actual = sha(open(ruta, 'rb').read()) if hay else None
    if actual == llegada: errores.append(ruta + ': ya tiene el sha256 de llegada (el cambio ya esta en el disco)')
    elif actual != partida: errores.append(ruta + ': sha256 de partida distinto (' + str(actual) + ' en vez de ' + str(partida) + ')')
if errores:
    print('\n'.join(errores)); sys.exit('ERROR: nada escrito')
tmp = []
for ruta, partida, llegada, b64 in FICHEROS:
    datos = base64.b64decode(''.join(b64) if isinstance(b64, tuple) else b64)
    if sha(datos) != llegada: sys.exit('ERROR interno: ' + ruta + ' no da el sha256 de llegada; nada escrito')
    modo = os.stat(ruta).st_mode & 0o7777 if os.path.exists(ruta) else 0o644
    t = ruta + '.d362tmp'
    with open(t, 'wb') as f: f.write(datos)
    os.chmod(t, modo); tmp.append((t, ruta))
for t, ruta in tmp: os.replace(t, ruta)
for ruta, partida, llegada, _ in FICHEROS:
    if sha(open(ruta, 'rb').read()) != llegada: sys.exit('ERROR: ' + ruta + ' no tiene el sha256 de llegada tras escribir')
    print('OK ' + ruta + ' ' + llegada)
print('escritos %d ficheros' % len(FICHEROS))
