#!/usr/bin/env python3
"""Genera el índice de Great Tiny Apps. Python 3.9+, sin dependencias."""
import argparse
from collections import defaultdict
from html import escape, unescape
from pathlib import Path
import re
from urllib.parse import quote

# Orden docente y títulos de sección. Los identificadores no distinguen mayúsculas.
SECTIONS = {
    'introd': 'Introducción',
    'cinema': 'Cinemática',
    'festat': 'Fuerzas y fluidostática',
    'ecufun': 'Ecuaciones fundamentales',
    'fideal': 'Flujo ideal',
    'anadim': 'Análisis dimensional',
    'unidir': 'Flujo unidireccional',
    'fcondu': 'Flujo en conductos',
    'fcanal': 'Flujo en canales',
    'instal': 'Instalaciones de fluidos',
    'lubric': 'Lubricación',
    'claero': 'Aerodinámica y capa límite',
}
# Alias para etiquetas históricas (si se necesitan en el futuro).
ALIASES = {}
EXCLUDED_DIRS = {'tools', 'scripts', 'assets', 'static', 'images', 'img', 'css', 'js',
                 'node_modules', 'vendor', 'venv', '__pycache__', 'tests', 'test',
                 'dist', 'build', '_site', 'coverage', 'outputs', 'work', 'mdf-index',
                 'original', 'backup', 'backups'}
EXCLUDED_FILES = {'index.html', 'index.htm', '404.html', 'readme.html', 'license.html',
                  'template.html', '_ claero - 2d wind tunnel original.html'}
# Una única tarjeta para la aplicación Canal Es-plorer: se mantiene el archivo
# anterior, pero se prefiere la revisión que distingue calados alternos y conjugados.
SUPERSEDED = {'fcanal - Canal Es-plorer.html': 'fcanal-Canal_Es-plorer.html',
              'fcanal - Canal Es-plorer - borrar pppp.html': 'fcanal-Canal_Es-plorer.html'}

# Títulos y descripciones concisos para las apps existentes.
# Para nuevas apps, se usa cardName si existe o, en su defecto, <title>/<h1>.
APP_INFO = {
    'cinema-VxP-Y_ahora_3D.html': ('VxP · Y ahora 3D', 'Una línea de corriente como intersección de superficies.'),
    'cinema-VxP_lineas_fuente_ornamental.html': ('VxP · Fuente ornamental', 'Líneas características de un flujo no estacionario.'),
    'cinema-VxP_punto_de_remanso_caudal_y_velocidad_media.html': ('VxP · Punto de remanso, caudal y velocidad media', 'Visualización de un campo de velocidades en 3D.'),
    'cinema-explora_la_vorticidad.html': ('Explora la vorticidad', 'Campos de velocidad y rotación local en 2D.'),
    'festat-VxP_Fuerzas_y_momentos_sobre_superficies_planas.html': ('VxP · Fuerzas y momentos sobre superficies planas', 'Distribución de presión sobre compuertas sumergidas.'),
    'fideal-football-free-kick.html': ('Tiro libre: efecto Magnus', 'Trayectoria tridimensional de un balón con giro.'),
    'unidir-VxP-Flujo_combinado_entre_dos_cintas.html': ('VxP · Flujo combinado entre dos cintas', 'Flujo de Couette–Poiseuille y presión motriz.'),
    'fcondu-Calculo_de_f.html': ('Cálculo del factor de fricción f', 'Factor de fricción de Darcy y diagrama de Moody.'),
    'fcanal-Canal_Es-plorer.html': ('Canal Es-plorer', 'Energía específica, calados alternos y resalto hidráulico.'),
    'fcanal - Canal Es-plorer.html': ('Canal Es-plorer', 'Energía específica y resalto hidráulico.'),
    'lubric-Cuna_lineal.html': ('Cuña lineal', 'Perfil de velocidad, presión y sustentación.'),
    'claero - 2D Wind Tunnel.html': ('Un túnel de viento virtual', 'Simulación de la aerodinámica de varios objetos.'),
    'claero - Aerogenerador.html': ('Aerogenerador', 'Cargas en las palas, empuje, par y potencia.'),
    'claero-Crisis_de_resistencia.html': ('La crisis de resistencia', 'Separación del flujo y estela en pelotas lisas y rugosas.'),
    'claero-Pelota_de_futbol_3D.html': ('Aerodinámica de una pelota sin giro', 'Exploración del flujo alrededor de un balón en 3D.'),
    'claero-desprendimiento_capa_limite.html': ('Desprendimiento de capa límite', 'Gradiente adverso de presión en un difusor plano.'),
    'claero_capa_limite_al_descubierto.html': ('Capa límite al descubierto', 'Crecimiento, perfiles de velocidad y espesores característicos.'),
}

# Un esquema vectorial original por tema, incluso para los temas aún vacíos.
# El tamaño de referencia común permite mantener trazo y escala visual uniformes.
DRAWINGS = {
    'introd': '''
      <path class="faint" d="M17 15H200V83H17Z" stroke-dasharray="3 4"/>
      <g class="dot">
        <circle cx="29" cy="27" r="3"/><circle cx="49" cy="59" r="3"/>
        <circle cx="33" cy="75" r="3"/><circle cx="62" cy="32" r="3"/>
        <circle cx="79" cy="72" r="3"/><circle cx="83" cy="21" r="3"/>
        <circle cx="94" cy="46" r="3"/><circle cx="107" cy="30" r="3"/>
        <circle cx="109" cy="66" r="3"/><circle cx="126" cy="22" r="3"/>
        <circle cx="129" cy="48" r="3"/><circle cx="133" cy="78" r="3"/>
        <circle cx="149" cy="31" r="3"/><circle cx="152" cy="59" r="3"/>
        <circle cx="169" cy="18" r="3"/><circle cx="169" cy="47" r="3"/>
        <circle cx="168" cy="75" r="3"/><circle cx="188" cy="33" r="3"/>
        <circle cx="190" cy="57" r="3"/><circle cx="193" cy="77" r="3"/>
      </g><path class="accent" d="M31 94H186m-8-4 8 4-8 4"/>''',
    'cinema': '''
      <path class="flow" d="M8 12H49C69 12 77 5 102 5H140C168 5 174 12 207 12
        M8 28H49C69 28 77 12 102 12H140C168 12 174 28 207 28
        M8 44H49C69 44 77 20 102 20H140C168 20 174 44 207 44
        M8 60H49C69 60 77 86 102 86H140C168 86 174 60 207 60
        M8 77H49C69 77 77 94 102 94H140C168 94 174 77 207 77"/>
      <path class="solid" d="M87 35 118 26 146 37V72L115 80 87 69Z"/>
      <path d="M87 35 115 45 146 37M115 45V80M98 49 105 51V59L98 57ZM124 49 135 46V54L124 57Z"/>
      <path class="flow" d="M155 51C164 45 183 45 189 51C194 59 171 65 157 58C153 56 152 54 155 51Z"/>
      <path class="flow" d="M36 9l6 3-6 3M36 25l6 3-6 3M36 41l6 3-6 3M36 57l6 3-6 3M36 74l6 3-6 3"/>''',
    'festat': '''
      <path class="water" d="M28 34H143V84H28Z"/>
      <path d="M27 13V84H144V15M143 31V85" stroke-width="2.5"/>
      <path class="flow" d="M28 34H143M56 34l-5 5h10z"/>
      <path class="faint" d="M31 44H138M31 58H138M31 72H138" stroke-dasharray="2 4"/>
      <path class="solid" d="M144 25H153V84H144Z"/>
      <circle cx="148.5" cy="82" r="3" fill="white"/>
      <path class="flow" d="M127 44H143m-5-3 5 3-5 3M115 58H143m-5-3 5 3-5 3M96 75H143m-5-3 5 3-5 3"/>
      <path class="accent" d="M153 26V80H195Z"/>
      <path class="faint" d="M25 14h-5m5 70h-5m137 0h5"/>''',
    'ecufun': '''
      <path class="water" d="M38 31H130V76H38Z"/>
      <path d="M38 12V77H130V68M130 53V12M130 53h15v15h-15" stroke-width="2.5"/>
      <path class="flow" d="M38 31H130M72 31l-5 5h10z"/>
      <path class="faint" d="M38 48H130" stroke-dasharray="5 4"/>
      <path class="flow" d="M146 56Q179 56 196 85M146 65Q174 65 187 88M161 60l9 1-5 6"/>
      <path class="accent" d="M84 12V25m-4-5 4 5 4-5M60 34V51m-4-6 4 6 4-6"/>
      <path class="faint" d="M18 31H33M18 60H33M21 31V60m-3-5 3 5 3-5"/>''',
    'fideal': '''
      <path class="water" d="M12 47H52L90 57H128L166 47H205V78H166L128 68H90L52 78H12Z"/>
      <path d="M12 47H52L90 57H128L166 47H205M12 78H52L90 68H128L166 78H205" stroke-width="2.4"/>
      <path d="M36 47V13H44V47M104 57V13H112V57"/>
      <path class="flow" d="M37 29H43M105 44H111M40 29V47M108 44V57"/>
      <path class="flow" d="M15 61H55Q75 61 91 62H128Q151 62 170 61H201m-6-4 6 4-6 4"/>
      <path class="accent" d="M46 23H102" stroke-dasharray="3 4"/>
      <path class="faint" d="M15 84H204"/>''',
    'anadim': '''
      <g class="solid"><path d="M12 48 32 45 48 36 53 36 48 45 69 47 80 42 84 42 81 49 84 54 80 54 69 51 48 53 53 63 48 63 32 54 12 51Z"/>
      <path d="M100 48 125 43 152 27 161 27 151 43 184 45 201 36 207 36 202 49 207 58 201 58 184 51 151 54 161 71 152 71 125 56 100 52Z"/></g>
      <path class="flow" d="M14 75H83m-7-4 7 4-7 4M101 84H206m-7-4 7 4-7 4"/>
      <text x="48" y="24" text-anchor="middle" font-weight="600">M</text><text x="154" y="16" text-anchor="middle" font-weight="600">P</text>''',
    'unidir': '''
      <path class="water" d="M21 28H195V75H21Z"/><path d="M21 28H195M21 75H195" stroke-width="3"/>
      <path class="faint" d="M21 23l8-6m7 6 8-6m7 6 8-6m7 6 8-6m7 6 8-6m7 6 8-6m7 6 8-6m7 6 8-6m7 6 8-6m7 6 8-6m7 6 8-6m7 6 8-6"/>
      <path class="faint" d="M21 80l8 6m7-6 8 6m7-6 8 6m7-6 8 6m7-6 8 6m7-6 8 6m7-6 8 6m7-6 8 6m7-6 8 6m7-6 8 6m7-6 8 6"/>
      <path class="flow" d="M50 68H60m-4-3 4 3-4 3M50 60H77m-5-3 5 3-5 3M50 52H94m-5-3 5 3-5 3M50 44H111m-5-3 5 3-5 3M50 36H128m-5-3 5 3-5 3"/>
      <path class="accent" d="M43 10H120m-6-4 6 4-6 4M50 75 145 28" stroke-width="1.7"/>''',
    'fcondu': '''
      <path class="water" d="M23 23H184V77H23Z"/>
      <path d="M23 23H185M23 77H185" stroke-width="2.6"/>
      <ellipse cx="23" cy="50" rx="8" ry="27"/><ellipse cx="185" cy="50" rx="8" ry="27"/>
      <path class="faint" d="M23 50H194" stroke-dasharray="4 4"/>
      <path class="flow" d="M42 31H66m-5-3 5 3-5 3M42 40H93m-5-3 5 3-5 3M42 50H103m-5-3 5 3-5 3M42 60H93m-5-3 5 3-5 3M42 69H66m-5-3 5 3-5 3"/>
      <path class="accent" d="M42 23Q162 50 42 77"/>
      <path class="flow" d="M141 50H170m-6-4 6 4-6 4"/>''',
    'fcanal': '''
      <path class="water" d="M12 66H72Q84 66 90 54L97 46Q104 35 115 38T134 37Q144 34 153 37H205V85H12Z"/>
      <path d="M12 85H205" stroke-width="2.6"/>
      <path class="faint" d="M15 90l7-5m9 5 7-5m9 5 7-5m9 5 7-5m9 5 7-5m9 5 7-5m9 5 7-5m9 5 7-5m9 5 7-5m9 5 7-5m9 5 7-5m9 5 7-5"/>
      <path class="flow" d="M12 66H72Q84 66 90 54L97 46Q104 35 115 38T134 37Q144 34 153 37H205" stroke-width="2"/>
      <path class="flow" d="M19 75H65m-6-4 6 4-6 4M155 61H180m-6-4 6 4-6 4"/>
      <path class="accent" d="M130 53C125 43 105 43 102 53S114 66 123 61Q130 57 130 53m-23-4-5 4-2-6"/>
      <path class="faint" d="M18 65V85m-4-19h8m-8 19h8M196 37V85m-4-48h8m-8 48h8"/>
      <text x="26" y="58">y₁</text><text x="183" y="31">y₂</text>''',
    'instal': '''
      <path class="water" d="M14 29H89V65H14Z"/>
      <path d="M14 12V65H89V59M89 46V12M89 46H123Q135 46 135 58V70Q135 76 142 76H201M89 59H120Q122 59 122 62V72Q122 89 140 89H201" stroke-width="2.3"/>
      <path class="flow" d="M14 29H89M29 29l-4 4h8zM93 52H119m-5-3 5 3-5 3M143 82H185m-6-4 6 4-6 4"/>
      <path class="solid" d="M154 74 168 90V74L154 90Z"/>
      <path d="M161 82V66M153 66H169"/>
      <path class="accent" d="M201 79H212M201 87H212"/>''',
    'lubric': '''
      <path class="water" d="M23 26 195 56V78H23Z"/>
      <path class="solid" d="M23 17 195 47V56L23 26Z"/>
      <path class="solid" d="M23 78H195V85H23Z"/>
      <path class="flow" d="M34 65H62m-5-3 5 3-5 3M70 66H98m-5-3 5 3-5 3M112 68H140m-5-3 5 3-5 3M151 68H185m-5-3 5 3-5 3"/>
      <path class="accent" d="M35 94H112m-6-4 6 4-6 4M57 35V9m-4 6 4-6 4 6M112 44V20m-4 6 4-6 4 6M162 52V33m-4 6 4-6 4 6"/>
      <path class="faint" d="M9 26V78m-3-46 3-6 3 6m-6 40 3 6 3-6M207 56V78m-3-16 3-6 3 6m-6 10 3 6 3-6"/>''',
    'claero': '''
      <path class="flow" d="M9 13H29C47 13 48 6 72 6C91 6 94 4 113 4H139C160 4 172 13 207 13
        M9 28H29C47 28 48 19 72 19C91 19 94 11 113 11H139C160 11 172 28 207 28
        M9 43H29C47 43 48 32 72 32C91 32 94 18 113 18H139C160 18 172 43 207 43
        M9 60H29C47 60 48 45 72 45C91 45 94 25 113 25H139C160 25 172 58 207 58"/>
      <path class="solid" d="M45 70 49 59Q57 53 72 52L97 35Q108 30 134 35L154 49 167 52 174 63V73H45Z"/>
      <path d="M81 51 102 37H126L146 51ZM118 37V51"/>
      <circle cx="74" cy="73" r="10" fill="white"/><circle cx="148" cy="73" r="10" fill="white"/>
      <circle cx="74" cy="73" r="3"/><circle cx="148" cy="73" r="3"/>
      <path class="faint" d="M12 84H207"/>
      <path class="flow" d="M179 67C185 62 196 62 202 67C195 72 185 73 179 67Z"/>
      <path class="flow" d="M16 10l6 3-6 3M16 25l6 3-6 3M16 40l6 3-6 3M16 57l6 3-6 3"/>''',
}


def drawing(section):
    return (f'<svg class="topic-figure" viewBox="0 0 216 100" aria-hidden="true" '
            f'focusable="false" fill="none" stroke="currentColor" stroke-width="1.55" '
            f'stroke-linecap="round" stroke-linejoin="round">{DRAWINGS[section]}</svg>')


def clean(text):
    return ' '.join(unescape(re.sub(r'<[^>]+>', '', text)).split())


def section_key(value):
    key = value.strip().strip('[]').casefold()
    key = ALIASES.get(key, key)
    return key if key in SECTIONS else None


def explicit_tag(text):
    for match in re.finditer(r'\[([a-z]+)\]', text, re.I):
        key = section_key(match.group(1))
        if key:
            return key
    return None


def get_metadata(path):
    # Se buscan etiquetas únicamente en los metadatos/título/cabecera y el
    # nombre de archivo, no en el código matemático de las aplicaciones.
    source = path.read_text(encoding='utf-8-sig', errors='replace')
    meta = {}
    for match in re.finditer(r'<meta\b[^>]*>', source, re.I):
        attrs = {m.group(1).lower(): unescape(m.group(3))
                 for m in re.finditer(r'([\w:-]+)\s*=\s*(["\'])(.*?)\2', match.group(), re.S)}
        if 'name' in attrs and 'content' in attrs:
            meta[attrs['name'].casefold()] = attrs['content']
    def elem(tag):
        match = re.search(fr'<{tag}\b[^>]*>(.*?)</{tag}>', source, re.I | re.S)
        return clean(match.group(1)) if match else ''
    title, heading = elem('title'), elem('h1')
    # Se admite la variable cardName, usada por GTAs que especifican su tarjeta.
    match = re.search(r'\bcardName\s*=\s*(["\x27])([^\n]*?)\1', source)
    card_name = clean(match.group(2)) if match else meta.get('gta-title', '')
    section = (section_key(meta.get('gta-section', '')) or
               explicit_tag(card_name) or explicit_tag(title) or
               explicit_tag(heading) or explicit_tag(path.stem))
    if not section:
        prefix = re.match(r'^([a-z]+)[\s_-]', path.stem, re.I)
        section = section_key(prefix.group(1)) if prefix else None
    if not section:
        section = 'introd'
        print(f'Aviso: {path.name} no tiene etiqueta; se incluye en Introducción.')
    def strip_label(value):
        return re.sub(r'^\s*GTA\s*[:·–—-]\s*', '', re.sub(r'\[[a-z]+\]\s*', '', value, flags=re.I), flags=re.I).strip()
    if card_name:
        app_title = strip_label(card_name)
        description = meta.get('description', APP_INFO.get(path.name, ('', ''))[1])
    elif path.name in APP_INFO:
        app_title, description = APP_INFO[path.name]
    else:
        app_title = strip_label(title or heading) or re.sub(r'[-_]+', ' ', path.stem).strip()
        app_title = re.sub(r'^(?:' + '|'.join((*SECTIONS, *ALIASES)) + r')[\s_-]+', '', app_title, flags=re.I)
        description = meta.get('description', '')
    return section, app_title, description


def scan(root):
    groups = defaultdict(list)
    for path in sorted(root.rglob('*'), key=lambda p: p.as_posix().casefold()):
        rel = path.relative_to(root)
        if any(part.startswith('.') or part.lower() in EXCLUDED_DIRS for part in rel.parts[:-1]):
            continue
        if path.is_symlink() or any((root / parent).is_symlink() for parent in rel.parents):
            continue
        if not path.is_file() or path.name.startswith('.'):
            continue
        if path.name.lower() in EXCLUDED_FILES or path.suffix.lower() not in {'.html', '.htm'}:
            continue
        if path.name in SUPERSEDED and path.with_name(SUPERSEDED[path.name]).is_file():
            continue
        section, name, description = get_metadata(path)
        groups[section].append((rel, name, description))
    return groups


def generate(root):
    groups = scan(root)
    active = [key for key in SECTIONS if groups[key]]
    count = sum(len(groups[key]) for key in active)
    parts = []
    if active:
        links = ''.join(f'<li><a href="#{key}">{escape(SECTIONS[key])}</a></li>' for key in active)
        count_text = f'{count} aplicación' if count == 1 else f'{count} aplicaciones'
        parts.append(f'<nav class="contents" aria-label="Secciones"><span class="contents-label">{count_text}</span><ul>{links}</ul></nav>')
    for key in active:
        cards = []
        for rel, name, description in groups[key]:
            href = './' + quote(rel.as_posix(), safe='/')
            desc = f'<p>{escape(description)}</p>' if description else ''
            cards.append(f'      <a class="card" href="{escape(href, quote=True)}"><div><h3>{escape(name)}</h3>{desc}</div><span class="card-arrow" aria-hidden="true">→</span></a>')
        parts.append(f'''<section class="topic" id="{key}" aria-labelledby="heading-{key}">
    <div class="topic-heading">
      <h2 id="heading-{key}">{escape(SECTIONS[key])}</h2>
      {drawing(key)}
    </div>
    <div class="grid">
{chr(10).join(cards)}
    </div>
  </section>''')
    if not parts:
        parts.append('<p class="empty">Todavía no hay aplicaciones disponibles.</p>')
    template = Path(__file__).with_name('template.html').read_text(encoding='utf-8')
    (root / 'index.html').write_text(template.replace('{{CONTENT}}', '\n  '.join(parts)), encoding='utf-8')
    print(f'index.html generado: {count} aplicaciones, {len(active)} secciones.')


def default_root():
    parent = Path(__file__).resolve().parent
    if parent.name == 'mdf-index':
        return parent.parent.parent if parent.parent.name == 'tools' else parent.parent
    return parent


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=default_root(), help='Raíz que contiene las GTAs')
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        parser.error('La raíz debe ser una carpeta existente')
    generate(root)
