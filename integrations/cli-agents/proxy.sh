#!/bin/sh
# Send this network namespace's HTTP(S) to mitmproxy, except mitmproxy's own (uid 4242).
# IPv6 is refused so that nothing goes around the proxy. / 이 네트워크의 HTTP(S)를 mitmproxy 로 보낸다.
set -e
for p in 80 443; do
  iptables -t nat -A OUTPUT -p tcp --dport $p -m owner ! --uid-owner 4242 -j REDIRECT --to-ports 8080
done
# QUIC would bypass the redirect.
iptables -A OUTPUT -p udp --dport 443 -j REJECT
ip6tables -A OUTPUT -p tcp -m owner ! --uid-owner 4242 -j REJECT 2>/dev/null || true
mkdir -p /ca && chown spy /ca /out
exec setpriv --reuid 4242 --regid 4242 --clear-groups env HOME="$(getent passwd spy | cut -d: -f6)" mitmdump --mode transparent --showhost -q \
  --set confdir=/ca --set connection_strategy=lazy -s /spy/spy.py
