# Portafolio · Edgar David Velasco Pinzón

Portafolio interactivo de un **Senior Backend Engineer** (Java · Spring Boot · microservicios · AWS / Azure).

**🌐 En vivo: [cv.edgarvelasco.workers.dev](https://cv.edgarvelasco.workers.dev)**

![Vista previa](public/og-image.png)

## Qué tiene

- **VELA, asistente con voz:** recorrido guiado de 6 pasos que narra el perfil en español e inglés y reacciona a lo que hace el visitante.
- **Terminal interactiva:** `help`, `whoami`, `skills`, `projects`, `experience`, `contact`, `views`, `share`… y un comando secreto.
- **Rumi en vivo:** la app de finanzas personales ([App Store](https://apps.apple.com/app/id6834433231) · [Google Play](https://play.google.com/store/apps/details?id=com.sotico91.rumiapp)) corre dentro de un celular en la página, compilada para web desde [RumiApp](https://github.com/sotico91/RumiApp).
- **Contador de visitas** de perfil: visitantes únicos por día, sin guardar IPs (solo un hash diario).
- Bilingüe (ES/EN), modo claro y oscuro, fondo animado con red de nodos, vista previa para WhatsApp/LinkedIn.
- Página estática en un solo `index.html`, sin frameworks ni dependencias en el navegador.

## Arquitectura

```
Navegador ──► Cloudflare Worker (worker.js)
               ├── /api/views  ──► D1 (SQLite): contador + hashes diarios
               └── todo lo demás ─► assets estáticos (public/)
```

| Ruta | Contenido |
|---|---|
| `public/index.html` | La página completa: HTML, CSS, JS y las frases de VELA (bloque `voice-data`) |
| `public/audio/` | 56 audios del recorrido y las reacciones (formal y modo guerrero, ES/EN) |
| `public/rumi/` | Capturas de Rumi |
| `public/rumi-app/` | Demo web de Rumi (generada, no versionada) |
| `worker.js` | Worker: API del contador y entrega de los assets |
| `schema.sql` | Esquema de D1 |
| `wrangler.jsonc` | Configuración de despliegue |
| `tools/` | Generadores de voz, imagen de vista previa y demo de Rumi |

## Desarrollo

```bash
# Vista local (sin el contador, que necesita el Worker)
python -m http.server 5500 --directory public

# Vista local con el Worker y una D1 local
npx wrangler d1 execute cv-views --local --file schema.sql
npx wrangler dev
```

### Regenerar contenido

```bash
python tools/edge_voces.py          # audios de VELA (voces neuronales de Microsoft, pip install edge-tts)
python tools/og_image.py            # imagen de vista previa (pip install pillow)
bash tools/build_rumi_web.sh        # demo web de Rumi -> public/rumi-app/
```

Las frases de VELA están en `public/index.html`, dentro del bloque `<script id="voice-data">`: los scripts de voz leen de ahí, así que el texto en pantalla y el audio nunca se desincronizan.

## Despliegue

```bash
bash tools/build_rumi_web.sh        # solo si public/rumi-app/ no existe o Rumi cambió
npx wrangler deploy
```

Primera vez en una cuenta nueva: `npx wrangler d1 create cv-views`, poner el `database_id` en `wrangler.jsonc` y aplicar `schema.sql` con `--remote`.

## Contacto

[LinkedIn](https://www.linkedin.com/in/edgar-david-velasco-pinzon-5a85a579) · [edavidvelascop@gmail.com](mailto:edavidvelascop@gmail.com)
