#!/usr/bin/env bash
# Baja las 7 tomas V4 de ElevenLabs (flow BtteZltSQ0le7IlC3xku) y las corta en una voz por línea.
# Correr en el Mac desde la raíz del repo: bash katie/pipeline/bajar_voces_v4.sh
# Los enlaces firmados vencen el 2026-12-09 12:00 UTC. Si ya vencieron, baja los 7 mp3 a mano desde
# https://elevenlabs.io/app/flows/BtteZltSQ0le7IlC3xku con los nombres de abajo y corre solo la última línea.
set -euo pipefail
D=katie/episodios/01_bus/voces/fuente
B=https://elevenlabsusercontent.com/database/workspace/aa5a2ea53a63465b85631da73fad9ef7/content_generation
Q="Expires=1796817600&KeyName=assets-cdn-key-1"
curl -sf -o $D/narrador_V4.mp3    "$B/9XEFGWvQEbmvVHaU7wcm/AwC1mBtMqOQseiYT5UxP/content.mp3?$Q&Signature=qkinkPcq18Zxu7a67NJ1P_pGI58="
curl -sf -o $D/katie_V4.mp3       "$B/Bj5YYx0v9MSkgLXHeMXW/vraI559RdUkagkasyx7T/content.mp3?$Q&Signature=-PqT8498gTZIS3tMVPGRyCGn7JI="
curl -sf -o $D/conductor_V4.mp3   "$B/jau6KiCsEYMkwpa2Tr0T/DfTN22kHVliZ1EBdHM92/content.mp3?$Q&Signature=upNH16DhURVraRI1RtbEiSS0uWI="
curl -sf -o $D/supervisor_V4.mp3  "$B/GB7tdqdza49eUTq5Nagm/Brahsfrjipdcjoj7kQfe/content.mp3?$Q&Signature=pv279ZvFqCuuZtU_iiA9rzwbPms="
curl -sf -o $D/presentador_V4.mp3 "$B/kPdE5rxXNsqTwtGxALQ0/LXShGmJnkj8E8FdNrgZf/content.mp3?$Q&Signature=DhW5U2lX2ZudsiCMVyy871VNrBw="
curl -sf -o $D/esposa_V4.mp3      "$B/yIFlkzZQ4o78HMk8NBtT/VJ1XsPJwSwSrY8ybMcV8/content.mp3?$Q&Signature=2fL2kzRZa1-DFnH81l_9FU9dh_0="
curl -sf -o $D/hijo_V4.mp3        "$B/cW0hyWDviq6JZpAypmXW/qoGZ4QNlVwjO65T10JCL/content.mp3?$Q&Signature=gS7x-pVBDcgE1354ngTYhFl-pmE="
python3 katie/pipeline/cortar_voces.py katie/episodios/01_bus
