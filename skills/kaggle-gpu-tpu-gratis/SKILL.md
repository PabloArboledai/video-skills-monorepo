---
name: kaggle-gpu-tpu-gratis
description: "Kaggle gratis: GPU T4 x2 (32 GB) y TPU con 330 GB RAM desde el navegador, sin instalar nada local. Úsala para correr LLMs y notebooks con GPU/TPU gratis."
---

# Kaggle GPU/TPU gratis (video suelto)

Fuente: video "Free Cloud GPU & 330 GB RAM for AI (Step-by-Step Kaggle Tutorial)"
(https://www.youtube.com/watch?v=W7VwQeaPoN8) — descripción verificada
2026-12-09 por `browser.open`. Sin transcripción: YouTube bloquea la
extracción desde la IP de fleet-1/AWS (ver prueba en
`docs/PRUEBA-FRENTE-ANALISIS-2026-12-09.md`).

> Los pasos detallados dentro de cada capítulo NO están verificados
> (sin transcripción). Lo que sigue es la estructura del video + los
> límites de Kaggle verificados por el frente Kaggle/API. Nada inventado.

## Cuándo usarla
- Correr un LLM (Qwen, Llama) o un notebook con GPU/TPU sin pagar ni instalar nada local.
- Cuando el portátil se queda sin RAM (el video va dirigido a 8 GB).

## Qué ofrece Kaggle gratis (verificado)
- GPU: 2× NVIDIA T4 (16 GB cada una, 32 GB en total, NO un solo bloque de 32 GB).
- TPU: Google TPU v5e-8, 330 GB de RAM del sistema.
- Todo en el navegador (Kaggle Notebooks), sin instalar nada local.
- Cuota: ~30 h GPU/semana, 20 h TPU/semana, sesión máx. 12 h (frente
  Kaggle/API, matriz de cuentas verificada; corroborado por tutoriales
  independientes de Kaggle GPU).
- Verificación por teléfono obligatoria para activar GPU/TPU.
- La cola GPU es global (no por cuenta): un push fresco no reordena la cola.

## Pasos (estructura del video, capítulos verificados)
1. 0:00 Cómo conseguir 330 GB RAM y GPU gratis en el navegador.
2. 0:48 Qué es Kaggle (cómputo semanal gratis).
3. 1:25 Hardware: GPU T4 x2 vs TPU v5e-8.
4. 2:10 Setup paso a paso + verificación por teléfono.
5. 3:12 GPU vs TPU: cuál elegir.
6. 3:45 5 proyectos gratis: LLMs (Qwen 2.5 Coder, Llama 3); vídeo/imágenes sin marca de agua (SDXL-Turbo, LTX-Video); transcripción con OpenAI Whisper; voces realistas y clonación de voz; fine-tuning.
7. 4:45 4 reglas importantes (no malgastar la cuota).

## Verificación
- En Kaggle: Notebook nuevo → Settings → Accelerator → GPU T4 x2 (o TPU).
- La cuota restante se ve en la página de cuenta de Kaggle.
- Comprobación estándar de Kaggle (no del video): `!nvidia-smi` en una celda confirma las 2× T4.

## Errores comunes
- YouTube bloquea yt-dlp y youtube-transcript-api desde IPs de nube (AWS):
  "Sign in to confirm you're not a bot" / `RequestBlocked`. No es fallo del
  pipeline; es bloqueo de IP. Vías: IP residencial, proxy, cookies (no
  recomendado, riesgo de baneo de cuenta) o descripción por `browser.open`.
- 2×16 GB NO es un bloque de 32 GB: el modelo se reparte entre las dos tarjetas.
- Sesión máx. 12 h; la cola GPU es global; el uso como servidor fijo viola las
  reglas de Kaggle y puede costar la cuenta.

## Reversión
- Nada se instala en local: borrar el notebook de Kaggle revierte todo.
