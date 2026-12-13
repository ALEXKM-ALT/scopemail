# Rspamd container for scopemail
FROM ubuntu:24.04

RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y \
    rspamd \
    redis-tools \
    && rm -rf /var/lib/apt/lists/*

# Create Rspamd directories
RUN mkdir -p /var/lib/rspamd /var/log/rspamd /etc/dkim

# Copy local configuration overrides
COPY local.d/ /etc/rspamd/local.d/
COPY rspamd.local.lua /etc/rspamd/rspamd.local.lua

COPY entrypoint.sh /entrypoint.sh
COPY sync-plugins.sh /usr/local/bin/scopemail-rspamd-sync
COPY log-rotate.sh /usr/local/bin/scopemail-log-rotate
RUN chmod +x /usr/local/bin/scopemail-rspamd-sync /usr/local/bin/scopemail-log-rotate && mkdir -p /var/lib/scopemail-rspamd
RUN chmod +x /entrypoint.sh

EXPOSE 11332 11333 11334

ENTRYPOINT ["/entrypoint.sh"]
