<!--
Fuente: https://jellyfin.org/docs/general/post-install/networking/9_advanced/ipban
Descargado: 2026-12-09
Método: git clone --depth 1 https://github.com/jellyfin/jellyfin.org.git en fleet-1 (mesh.py ssh) + tar + cat por stdout + sha256 verificado
Estado: completo — copia íntegra del .md upstream
Upstream: jellyfin/jellyfin.org @ 9a73aca (2026-12-07 14:05 +0100)
-->
---
uid: network-ipban
title: IPBan
---

[IPBan](https://github.com/DigitalRuby/IPBan) is an intrusion prevention much like fail2ban, but multi-platform

Install with one command on windows (elevated powershell prompt)

```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; iex ((New-Object System.Net.WebClient).DownloadString('https://raw.githubusercontent.com/DigitalRuby/IPBan/master/IPBanCore/Windows/Scripts/install_latest.ps1'))
```

Config

```config
<LogFile>

        <Source>Jellyfin</Source>
        <PathAndMask>
          C:/ProgramData/Jellyfin/Server/log/log_{year-local}{month-local}{day-local}.log
        </PathAndMask>
        <FailedLoginRegex>
          <![CDATA[
              Authentication\s+request\s+for\s+\S+?(?<username>[^\s]+)\S+\s+has\s+been\s+(?<log>denied)\s+\(IP:\s+"(?<ipaddress>[^,"\s]+)"\)
          ]]>
        </FailedLoginRegex>
        <SuccessfulLoginRegex>
          <![CDATA[
              Authentication\s+request\s+for\s+\S+?(?<username>[^\s]+)\S+\s+has\s+succeeded
          ]]>
        </SuccessfulLoginRegex>
        <PlatformRegex>Windows</PlatformRegex>
        <PingInterval>10000</PingInterval>
        <MaxFileSize>16777216</MaxFileSize>
        <FailedLoginThreshold>0</FailedLoginThreshold>

</LogFile>
```
