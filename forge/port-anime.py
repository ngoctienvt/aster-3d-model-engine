"""Port the pinned Three.js shader's renderer-independent kernels into Godot includes."""
from pathlib import Path
import hashlib
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT/'.build/Three-js-Anime-Shader/shaders'
DST = ROOT/'godot/character'
NOTICE = """// Adapted from ZaneAtega/Three-js-Anime-Shader (9fbe00e)
// https://github.com/ZaneAtega/Three-js-Anime-Shader
// Front-end bindings, safety guards, procedural maps and constants for Aster Atelier.
// Regenerate using forge/port-anime.py.
"""


def read(name, digest):
    source = (SRC/(name+'Shader.glsl')).read_text('utf8')
    if hashlib.sha256(source.encode()).hexdigest()!=digest:
        raise ValueError('Unreviewed shader revision: '+name)
    return source.splitlines()


def save(name, contents):
    path = DST/('anime-'+name+'.gdshaderinc')
    source = NOTICE+contents.strip()+'\n'
    if '--check' in sys.argv:
        if path.read_text('utf8')!=source:
            raise ValueError(f'Port drift in {path.name}')
    else:
        path.write_text(source, encoding='utf8')
    print(name, len(source), 'bytes')


def port():
    frag = read('fragment','9a9eefe58e9ff5c0e3b98711891efd22288b266743cd2298c49379217d2f34ae')
    vert = read('vertex','6b0f234ed0d9c3972862ee686215174c1b9cd80f0d894bbc73cc2486a2b91912')

    def lines(first,last,src=frag):
        return '\n'.join('    '+s.strip() if s else '' for s in src[first-1:last])

    save('rim',"""
float animeRim(float facing, float NdotL, float rimLightThreshold, float rimThreshold) {
    float rimIntensity;
"""+lines(620,621)+"""
    return rimIntensity;
}
""")
    face = lines(459,473).replace('texture2D','texture').replace('acos(headLightDir.y)','acos(clamp(headLightDir.y,-1.,1.))')
    save('face-light',"""
float faceShadow(sampler2D faceSdf, vec2 vUv, vec3 lightDir, vec3 headRight, vec3 headForward, float faceShadowWidth) {
    const float EPSILON = 0.000001;
"""+face+"""
    return faceLit;
}

vec2 eyeParallax(vec2 vUv, vec3 vViewDir, vec3 vTangent, vec3 vBitangent, float eyeDepth) {
"""+lines(317,317)+"""
    return eyeUv;
}

vec2 bangDirection(vec3 lightDir, float NdotL) {
"""+lines(476,476).replace("normalize(","(")+"""
    return bangsDir*inversesqrt(max(dot(bangsDir,bangsDir),.000001));
}

const vec3 LUM = """+frag[6].split("LUM ")[1]+""";
"""+lines(278,278).strip()+"""

vec3 bangShade(vec3 color, float ssShadowBrightness, float ssShadowSaturation, float bangsShadowMask) {
"""+lines(698,698)+"""
    return color;
}
""")
    edge=lines(106,110,vert).replace('viewPos.xy +=','return')
    save('outline',"""
vec2 strokeOffset(vec3 viewPos, vec3 vNormal, float outlineInvBaseDistance, float outlineBaseDistance,
                  float outlineWidth, float colorG, float outlineWidthMult, float minOutlineWidth) {
    const float EPSILON = 0.000001;
"""+edge+"""
}

vec3 burnOutline(vec3 baseColor, vec3 finalLighting, float outlineLightInfluence,
                 float outlineBurnStrength, float outlineMaxBrightness) {
    const float EPSILON = 0.000001;
"""+lines(631,637)+"""
    return max(burnOlColor,vec3(0.));
}
""")
    ramp='\n'.join(frag[839:850]).replace('float light)', 'float lit, float bandAdd)').replace('mask * light','mask * lit')
    bands=lines(653,661).replace('viewMatrix','cameraView')
    save('hair-light',"""
float hairShade(float hairHalfNdotL, vec3 hm, vec3 hairOffset, vec2 hairShadow) {
"""+lines(502,503)+"""
    float solid = 1.;
    float lightIntensity;
"""+lines(513,513)+"""
    return lightIntensity;
}

"""+ramp+"""

vec3 strandBands(vec2 uvMap, vec3 normal, vec3 vViewDir, mat4 cameraView, float grazing, float n0, float n1) {
    const float EPSILON = 0.00001;
    vec3 bandFlow = vec3(.23,.12,.1);
    vec3 bandEdge = vec3(.046,-.04,.017);
    vec3 bandPos = vec3(.54,.583,.466);
    vec3 bandArea = vec3(.8,.65,.93);
    vec3 bandScale = vec3(.39,.49,.34);
    vec3 bandWidth = vec3(.079,.026,.024);
    vec3 bandMute = vec3(.84,.78,.77);
    vec3 bandDown = vec3(.049,.025,.024);
    vec3 bandUp = vec3(.031,.015,.011);
    vec3 bandNoiseOffset = vec3(1.,.7,.5);
    vec3 bandUseNoise = vec3(.35,.54,.61);
"""+bands+'\n'+lines(664,666)+"""
    return u;
}
""")


if __name__=='__main__':
    port()
