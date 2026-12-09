# Tutorial #44 — Free Cloud GPU & 330 GB RAM for AI (Step-by-Step Kaggle Tutorial)

- **Video:** https://www.youtube.com/watch?v=W7VwQeaPoN8
- **Canal:** No consta en la descripción verificada
- **Playlist:** Video suelto (sin playlist)
- **Duración:** NO VERIFICADA (último capítulo 4:45)
- **Vistas:** NO VERIFICADAS
- **Nivel:** principiante
- **Skill:** Skill completa: `skills/kaggle-gpu-tpu-gratis/SKILL.md`
- **Estado de la fuente:** ⚠️ Solo descripción verificada (sin transcripción — YouTube bloquea la extracción desde la IP de fleet-1/AWS; ver prueba en `docs/PRUEBA-FRENTE-ANALISIS-2026-12-09.md`)

> Creado a mano siguiendo el patrón STANDALONE del video #43 (descripción
> verificada por `browser.open`), NO por `tools/generate_tutorials.py`:
> el generador tiene la plantilla específica de Jellyfin (playlist, requisitos
> SSH/Jellyfin). Para incluir el #44 en re-ejecuciones del generador hay que
> añadir un STANDALONE2 y parametrizar plantilla/canal. Nada de lo aquí escrito
> va más allá de la descripción verificada.

## Objetivo

Usar Kaggle (gratis, de Google) para desbloquear GPU NVIDIA T4 dual (32 GB VRAM)
y TPU de Google con 330 GB de RAM del sistema, desde el navegador, sin errores
de falta de memoria en un portátil de 8 GB.

## Requisitos

- Cuenta en Kaggle (https://kaggle.com) — el video incluye setup + verificación por teléfono (2:10).
- Navegador: todo corre en Kaggle Notebooks, sin instalar nada en local.
- Si algo pide una API key o contraseña: se lee de la bóveda, nunca se escribe aquí.

## Pasos

Estructura del video (capítulos verificados en la descripción). Los pasos
detallados dentro de cada capítulo NO están verificados (sin transcripción).

1. 0:00 Cómo conseguir 330 GB RAM y GPU gratis en el navegador.
2. 0:48 Qué es Kaggle (cómputo semanal gratis).
3. 1:25 Hardware: GPU T4 x2 vs TPU v5e-8.
4. 2:10 Setup paso a paso + verificación por teléfono.
5. 3:12 GPU vs TPU: cuál elegir.
6. 3:45 5 proyectos gratis: LLMs (Qwen 2.5 Coder, Llama 3); vídeo/imágenes sin marca de agua (SDXL-Turbo, LTX-Video); transcripción rápida con OpenAI Whisper; voces realistas y clonación de voz; fine-tuning de modelos.
7. 4:45 4 reglas importantes (no malgastar la cuota).

## Verificación (con evidencia)

- En Kaggle: Notebook nuevo → Settings → Accelerator → GPU T4 x2 (o TPU).
- La cuota restante se ve en la página de cuenta de Kaggle (~30 h GPU/semana, 20 h TPU/semana, sesión máx. 12 h — frente Kaggle/API, matriz de cuentas verificada).
- Comprobación estándar de Kaggle (no del video): `!nvidia-smi` en una celda confirma las 2× T4.
- Nada se da por hecho: sin evidencia (captura, salida de celda, log) no se marca como hecho.

## Errores comunes

- YouTube bloquea yt-dlp y youtube-transcript-api desde IPs de nube (AWS): "Sign in to confirm you're not a bot" / `RequestBlocked`. No es fallo del pipeline; es bloqueo de IP. Vías: IP residencial, proxy, o descripción por `browser.open`.
- 2×16 GB NO es un solo bloque de 32 GB: el modelo se reparte entre las dos tarjetas.
- Sesión máx. 12 h; la cola GPU es global (no por cuenta); el uso como servidor fijo viola las reglas de Kaggle y puede costar la cuenta.
- Si el video dice algo distinto a la skill, manda lo que se verificó en vivo.

## Reversión

- Nada se instala en local: borrar el notebook de Kaggle revierte todo.
- Si algo se rompe, se deja como estaba y se reporta con el log exacto.

## Fuentes

- Video: https://www.youtube.com/watch?v=W7VwQeaPoN8
- Descripción verificada por `browser.open` 2026-12-09 15:35 MST (22:35 UTC).
- Canal: no consta en la descripción verificada (no se atribuye a ningún canal).

### Descripción del video (textual, verificada)

Stop struggling with out-of-memory errors on an 8 GB laptop! In this step-by-step guide, I'll show you how to use Kaggle—a completely free platform owned by Google—to unlock dual NVIDIA T4 GPUs (32 GB VRAM) and Google TPUs with 330 GB of system RAM right inside your web browser.

🔗 Platform Mentioned: • Kaggle Notebooks: https://kaggle.com

⏱️ Video Chapters:

0:00 How to Get 330 GB RAM & Free GPUs in Browser

0:48 What is Kaggle? (Free Weekly Cloud Compute)

1:25 Free Hardware Specs: GPU T4 x2 vs TPU v5e-8

2:10 Step-by-Step Setup & Phone Verification

3:12 GPU vs TPU: Which One Should You Choose?

3:45 5 Awesome AI Projects You Can Run for Free

4:45 4 Important Rules (Don't Waste Your Quota!)

💡 What You Can Build for Free:

1. Run large local LLMs (Qwen 2.5 Coder, Llama 3)
2. Generate watermark-free AI videos & images (SDXL-Turbo, LTX-Video)
3. Fast audio/video transcription with OpenAI Whisper
4. Realistic AI voiceovers & voice cloning
5. Fine-tune custom AI models on real datasets

If this guide helped you, hit Like and Subscribe for more free AI, coding, and cloud tutorials every week! Drop a comment below telling me what project you're running first 👇

#Kaggle #FreeGPU #AI #ArtificialIntelligence #MachineLearning #Coding #CloudComputing #LLM #TechTutorial #Python

_Creado a mano (frente de análisis, 2026-12-09) siguiendo el patrón STANDALONE del video #43. Si la transcripción aparece después, regenerar con `pipeline.sh` desde una IP no bloqueada por YouTube y re-escribir los pasos con el contenido real._
