<!--
Fuente: https://jellyfin.org/docs/general/server/media/_video-3d
Descargado: 2026-12-09
Método: git clone --depth 1 https://github.com/jellyfin/jellyfin.org.git en fleet-1 (mesh.py ssh) + tar + cat por stdout + sha256 verificado
Estado: completo — copia íntegra del .md upstream
Upstream: jellyfin/jellyfin.org @ 9a73aca (2026-12-07 14:05 +0100)
-->
<!-- markdownlint-disable MD041 -->

## 3D Videos

3D Videos are identified using flags in the file name. To identify 3D content by filename, the first tag is `3D`, which must be combined with one of the following tags to specify the specific 3D format:

| Format                 | Flag          |
| ---------------------- | ------------- |
| half side by side      | `hsbs`        |
| full side by side      | `fsbs`        |
| half top and bottom    | `htab`        |
| full top and bottom    | `ftab`        |
| Multiview Video Coding | `mvc`         |
| Anaglyph               | Not Supported |

The tags are case-insensitive and must be surrounded by either a space, hyphen `-`, dot `.`, or underscore `_`.

import Tabs from '@theme/Tabs';
import TabItem from '@theme/TabItem';

<Tabs defaultValue={props.defaultTab} queryString="libType">
<TabItem value="movies" label="Movies">
```txt
Awesome 3D Movie (2022).3D.FTAB.mp4
Awesome 3D Movie (2022)_3D_htab.mp4
Awesome 3D Movie (2022)-3d-hsbs.mp4
```

Additionally, 3D filename tags can be combined with the grouping functionality in movie and music video libraries. All text before the hyphen must match the folder name.

```txt
Movies
└── Awesome 3D Movie (2022)
    ├── Awesome 3D Movie (2022) - 3D_FTAB.mp4
    ├── Awesome 3D Movie (2022) - 3D.hsbs.mp4
    └── Awesome 3D Movie (2022) - 1080p.mp4
```

</TabItem>
<TabItem value="shows" label="Shows">
```txt
Series Name A (2022) S01E01 Some Episode.3d.ftab.mp4
Series Name A (2022) S01E02 Some Other Episode.3d.ftab.mp4
Series Name A (2022) S01E03 Yet another episode.3d.hsbs.mp4
```
</TabItem>
</Tabs>
