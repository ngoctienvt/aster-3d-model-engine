// MIT adaptation from GDQuest's pixel_perfect_outline3D.gdshader.
// See anime-licenses.txt. Regenerate with forge/port-godot.py.
vec4 pixelOutline(vec4 clip_position, vec3 clip_normal, vec2 viewport, float outline_width) {
    vec2 offset = clip_normal.xy / max(length(clip_normal.xy),.00001) / viewport * clip_position.w * outline_width * 2.0;

    clip_position.xy += offset;
    return clip_position;
}
