FROM mitmproxy/mitmproxy:12.3.2
USER root
RUN apt-get update && apt-get install -y --no-install-recommends iptables && rm -rf /var/lib/apt/lists/* && useradd -m -u 4242 spy
COPY spy.py proxy.sh /spy/
ENTRYPOINT ["sh", "/spy/proxy.sh"]
