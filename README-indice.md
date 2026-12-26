# Great Tiny Apps · Fluidos!

Índice de aplicaciones de Mecánica de Fluidos para https://nfueyo.github.io/MdF/.
El sitio es estático y puede abrirse localmente con el navegador, sin servidor ni librerías externas.

## Actualizar el landing page

Desde la raíz del repositorio:

```sh
python3 tools/mdf-index/generate.py
```

Se necesita Python 3.9 o posterior. El script crea o actualiza `index.html`.
También se puede usar `python3 generate.py` desde la carpeta que contiene las GTAs.
Ambos admiten `--root /ruta/al/repositorio`.

Si GitHub Pages se publica mediante el workflow de índice automático, este
debe ejecutar `tools/mdf-index/generate.py` antes de desplegar.
**Sube tanto el índice generado como el generador y su plantilla** para que
la publicación automática no restaure el diseño anterior. Si Pages publica
directamente desde una rama, es suficiente subir el índice actualizado junto
con las aplicaciones y conservar los scripts para regenerarlo localmente.

Los archivos `generate.py` y `template.html` de la raíz, las copias de
`mdf-index/` y las de `tools/mdf-index/` contienen el mismo generador y
plantilla por compatibilidad con las distintas ubicaciones previas.
No se debe editar a mano el índice generado; los siguientes cambios lo
reemplazarán.

## Añadir o editar una GTA

La sección se puede especificar en el título o encabezado de la aplicación
con la etiqueta entre corchetes, por ejemplo:

```html
<title>[unidir] GTA: Flujo entre dos placas</title>
```

También se puede usar un metadato explícito (tiene prioridad):

```html
<meta name="gta-section" content="unidir">
<meta name="gta-title" content="Flujo entre dos placas">
<meta name="description" content="Explora los perfiles de Couette y Poiseuille.">
```

Se admite la variable JavaScript `cardName` para especificar el título de
tarjeta. Una etiqueta en ella, en el título, en el primer h1 o en el nombre
del archivo también se reconoce. En ausencia de etiqueta, se usa el prefijo
del nombre del archivo. Si no se reconoce ninguna sección, el generador
emite un aviso y muestra la GTA en Introducción, para no perderla del índice.

| Etiqueta | Sección |
|---|---|
| `[introd]` | Introducción |
| `[cinema]` | Cinemática |
| `[festat]` | Fuerzas y fluidostática |
| `[ecufun]` | Ecuaciones fundamentales |
| `[fideal]` | Flujo ideal |
| `[anadim]` | Análisis dimensional |
| `[unidir]` | Flujo unidireccional |
| `[fcondu]` | Flujo en conductos |
| `[fcanal]` | Flujo en canales |
| `[instal]` | Instalaciones de fluidos |
| `[lubric]` | Lubricación |
| `[Claero]` | Aerodinámica y capa límite |

Las etiquetas no distinguen mayúsculas de minúsculas.
Solo se muestran las secciones con aplicaciones.

Los títulos y descripciones de las aplicaciones actuales se han normalizado
en el diccionario `APP_INFO`. Una nueva aplicación puede proporcionar
`cardName`/ `gta-title` y su descripción como metadato, sin editar ese
diccionario.

Se omiten archivos auxiliares (como `index.html`, `template.html` y las
copias en `original/`, `tools/` y `mdf-index/`), enlaces simbólicos y
formatos distintos de HTML/HTM. Si están presentes las dos versiones de
Canal Es-plorer, el índice muestra la versión revisada
`fcanal-Canal_Es-plorer.html`; no elimina el archivo anterior.

## Personalización

- `template.html`: cabecera, tipografía, colores y diseño adaptable.
- `generate.py`: secciones y orden docente, dibujos vectoriales, clasificación
  y metadatos de las tarjetas.
- `index.html`: resultado listo para publicar, con los dibujos integrados.
