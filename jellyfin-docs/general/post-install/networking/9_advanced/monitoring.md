<!--
Fuente: https://jellyfin.org/docs/general/post-install/networking/9_advanced/monitoring
Descargado: 2026-12-09
Método: git clone --depth 1 https://github.com/jellyfin/jellyfin.org.git en fleet-1 (mesh.py ssh) + tar + cat por stdout + sha256 verificado
Estado: completo — copia íntegra del .md upstream
Upstream: jellyfin/jellyfin.org @ 9a73aca (2026-12-07 14:05 +0100)
-->
---
uid: monitoring
title: Monitoring
---

Jellyfin has two monitoring and metrics endpoints built-in: a basic health check endpoint and a Prometheus-compatible metrics endpoint.

## Health check endpoint

:::note

The health endpoint will not function as expected while the server is still starting up.
Monitoring/ Watchdog programs could therefore kill the server when its running migrations.

:::

Jellyfin exposes the `/health` endpoint designated for checking the status of the underlying service. Currently this will verify HTTP and database connectivity and return a `200 OK` response if successful. You can see this for yourself by using `curl`:

```sh
curl -i http://myserver:8096/health
```

The `-i` option tells `curl` to also print the HTTP response code and headers.

## Prometheus metrics

Jellyfin can make [Prometheus](https://prometheus.io/) metrics available at `/metrics`, but this is turned off by default to avoid unintentionally leaking this information on the public internet. To enable it, you will need to edit `/etc/jellyfin/system.xml` and change this line from `false` to `true`:

```xml
<EnableMetrics>false</EnableMetrics>
```

If you have a [reverse proxy](../8_reverse-proxy/index.md) configured, you can configure it to block access to the `/metrics` endpoint except for your internal network.
