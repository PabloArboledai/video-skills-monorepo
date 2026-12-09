<!--
Fuente: https://github.com/jellyfin-archive/jellyfin-docs/blob/master/general/administration/install/synology.md
Descargado: 2026-12-09
Método: git clone --depth 1 https://github.com/jellyfin/jellyfin-docs.git en fleet-1 (mesh.py ssh) + tar + cat por stdout + sha256 verificado
Estado: completo — copia íntegra del .md upstream (repo ARCHIVADO)
AVISO: repo archivado 2023-09, deprecado a favor de jellyfin/jellyfin.org; contenido anterior al sitio actual, solo referencia histórica.
-->
---
uid: admin-install-synology
title: Installing on Synology
---

# Installing on Synology

For [Synology](https://www.synology.com/en-us/dsm), Jellyfin is installed using Docker.

![Installing Synology](~/images/install-synology-1.png)

![Installing Synology](~/images/install-synology-2.png)

![Installing Synology](~/images/install-synology-3.png)

Create the container.

![Installing Synology](~/images/install-synology-4.png)

![Installing Synology](~/images/install-synology-5.png)

Use Advanced Settings to add mount points to your media and config.

![Installing Synology](~/images/install-synology-6.png)

![Installing Synology](~/images/install-synology-7.png)

Host Mode is required for HdHR and DLNA. Use bridge mode if running multiple instances.

![Installing Synology](~/images/install-synology-8.png)

![Installing Synology](~/images/install-synology-9.png)

Browse to `http://SERVER_IP:8096` to access the web client.
