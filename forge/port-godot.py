"""Rebuild the Godot shader adaptations from the reviewed, pinned source files."""
import argparse
import base64
import hashlib
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / '.build/toon-sources'
TARGET = ROOT / 'godot/character'
# Revisions and digests are intentionally explicit. No branch head is executed.
SOURCES = {
    'face': ('evident0/Face_Toon_Shader', 'bb2a3bf9c1ab5ad297f0763233babe19c0f00ac6', 'face.gd'),
    'mtoon': ('V-Sekai/Godot-MToon-Shader', '7aaabd21eb7ac9734c82053bad69f16fce6c33ea', 'mtoon_common.gdshaderinc'),
    'flex': ('atzuk4451/FlexibleToonShaderGD-4.0', 'f397a8d9d1e7416501910725b001c3a14bfd5d38',
             'addons/flexible_toon_shader/flexible_toon.gdshader'),
    'gdquest': ('gdquest-demos/godot-shaders', '158a4905165afc27cd8f91e4b296aa7ba41c1df0',
                'godot/Shaders/pixel_perfect_outline3D.gdshader'),
    'embyr': ('EMBYRDEV/godot-toon-outline', 'eb5c63fc137b53bf9a3461ab9570880982f8dd98',
              'post_process_outline.gdshader'),
}
DIGESTS = {
    'face': 'da224e4ff21ebc784d2a033e8a6e0b3229a9720f20a148d34a242209a4c8c103',
    'mtoon': '78237ef8ce05c140f99bc669d52d12a2541acfc81ccd19d44aa672779eccf766',
    'flex': 'd39d60890de4d3ed731bc97b98d57068d34d9485cb605d9073e2622517ea64ee',
    'gdquest': 'bc84e9978989a5bf4caa4f58bd8472a7cd94bb5f0a5b281a6ed93b756aaf7500',
    'embyr': '4b081042d4c62a9f41a7fa08bfe577b6e0b87748fc8c5468427f0f7f028fec6f',
}


def read(key, fetch):
    repo, commit, filename = SOURCES[key]
    folder = SOURCE / key
    files = []
    for name in [filename, 'LICENSE']:
        path = folder / name.replace('/', '_')
        if not path.is_file():
            if not fetch:
                raise FileNotFoundError(f'{path} absent. Use --fetch to obtain pinned sources via gh.')
            url = f'repos/{repo}/contents/{name}?ref={commit}'
            result = subprocess.run(['gh','api',url,'--jq','.content'], capture_output=True, check=True, timeout=60)
            data = base64.b64decode(b''.join(result.stdout.split()),validate=True)
        else:
            data = path.read_bytes()
        if len(data)>200000:
            raise ValueError('Unexpected source size')
        files.append((path,data))
    digest = hashlib.sha256(b'\0'.join(content for _,content in files)).hexdigest()
    if digest!=DIGESTS[key]:
        raise ValueError(f'Unreviewed revision for {repo}')
    for path,content in files:
        if not path.is_file():
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(content)
    return [content.decode('utf8').replace('\r\n','\n') for _,content in files]


def excerpt(text, start, end):
    return '\n'.join(s.rstrip().expandtabs(4) for s in text.splitlines()[start-1:end])


def convert(src):
    mtoon = excerpt(src['mtoon'],144,152).replace('mix(1,','mix(1.,')
    flex = excerpt(src['flex'],56,60).replace('0f','0').replace('0.0f','0.0')
    flex = '\n'.join(line for line in flex.splitlines() if not line.strip().startswith('//'))
    spec = excerpt(src['flex'],34,36).replace('0.5f','0.5')
    surface = f"""// MIT adaptations from V-Sekai/Godot-MToon-Shader and atzuk4451/FlexibleToonShaderGD-4.0.
// See anime-licenses.txt. Regenerate with forge/port-godot.py.
float mtoonShade(float dotNL, float lightAttenuation, float shadingGrade, float _ShadeShift, float _ShadeToony) {{
    const float EPS_COL = 0.00001;
    float lightIntensity;
{mtoon}
    return lightIntensity;
}}

float fabricBands(float NdotL, float attenuation, float wrap, float steepness, int cuts) {{
{flex}
    return diffuse_stepped;
}}

{spec}
"""
    pixel = excerpt(src['gdquest'],11,13).replace('VIEWPORT_SIZE','viewport')
    pixel = pixel.replace('normalize(clip_normal.xy)','clip_normal.xy / max(length(clip_normal.xy),.00001)')
    edge = f"""// MIT adaptation from GDQuest's pixel_perfect_outline3D.gdshader.
// See anime-licenses.txt. Regenerate with forge/port-godot.py.
vec4 pixelOutline(vec4 clip_position, vec3 clip_normal, vec2 viewport, float outline_width) {{
{pixel}
    return clip_position;
}}
"""
    embyr = src['embyr']
    neighbors = excerpt(embyr,60,87).replace('float aspect','vec2 texel')
    neighbors = neighbors.replace('width * aspect * 0.001','width * texel.x').replace('width * 0.001','width * texel.y')
    depth = excerpt(embyr,92,111)
    normal = excerpt(embyr,209,232).replace(', vec3 camDirWorld','')
    post = f"""// MIT adaptation from EMBYRDEV/godot-toon-outline, Forward+.
// See anime-licenses.txt. Regenerate with forge/port-godot.py.
{neighbors}
{depth}

{normal}
"""
    return {'anime-toon.gdshaderinc':surface,'anime-pixel.gdshaderinc':edge,'anime-neighbors.gdshaderinc':post}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--fetch',action='store_true',help='Fetch absent pinned code and licenses using gh')
    args=parser.parse_args()
    sources={}
    notes=['Aster Atelier | Anime shaders',
           'Three-js-Anime-Shader by ZaneAtega. Adapted GLSL math. No demo assets.',
           'https://github.com/ZaneAtega/Three-js-Anime-Shader/tree/9fbe00ebf16449e38cf55a1db37dca3fb1b2c879',
           'README, License section: Just show me what you\'re making with it! (credits appreciated)']
    for key,(repo,revision,path) in SOURCES.items():
        sources[key],license_text=read(key,args.fetch)
        if key=='gdquest':
            license_text=license_text.split('## MIT License',1)[1].split('## Creative Commons',1)[0]
            license_text='MIT License\n'+license_text
        notes.extend(['',f'https://github.com/{repo}/blob/{revision}/{path}',license_text.strip()])
    generated=convert(sources)
    generated['anime-licenses.txt']='\n'.join(notes)+'\n'
    for name,text in generated.items():
        path=TARGET/name
        if args.check:
            if path.read_text(encoding='utf8')!=text:
                raise ValueError(f'Port drift in {name}')
        else:
            path.write_text(text,encoding='utf8')
        print(name,len(text))


if __name__=='__main__':
    main()
