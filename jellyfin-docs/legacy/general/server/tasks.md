<!--
Fuente: https://github.com/jellyfin-archive/jellyfin-docs/blob/master/general/server/tasks.md
Descargado: 2026-12-09
Método: git clone --depth 1 https://github.com/jellyfin/jellyfin-docs.git en fleet-1 (mesh.py ssh) + tar + cat por stdout + sha256 verificado
Estado: completo — copia íntegra del .md upstream (repo ARCHIVADO)
AVISO: repo archivado 2023-09, deprecado a favor de jellyfin/jellyfin.org; contenido anterior al sitio actual, solo referencia histórica.
-->
---
uid: server-tasks
title: Tasks
---

# Tasks

Tasks include any operations that are either too time consuming to always run within a library scan or not directly related to scanning media. One such example of a task is the option to clean out old log files. They can either be run on demand by clicking the run button on the right of a task or at specific times by creating a trigger.

The triggers can be set daily or weekly to run at a set time or on a specific interval if the former two are insufficient. There is also an option to simply run the task every time the server starts running. You can add more than one trigger depending on how often you want to run the task.

Plugins can add their own tasks if they include operations that need to be run at specified intervals. These will also show up in the settings for you to configure.
