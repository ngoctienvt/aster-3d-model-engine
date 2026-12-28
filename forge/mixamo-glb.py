"""Blender background script. Convert one local T-pose Mixamo FBX with skin to GLB."""
import sys
from pathlib import Path
import bpy

source,dest=map(Path,sys.argv[sys.argv.index('--')+1:])
if source.suffix.lower()!='.fbx' or not source.is_file() or dest.suffix!='.glb' or dest.exists():
    raise ValueError('Use an existing FBX and a new GLB destination')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(source),use_anim=True)
actors=[o for o in bpy.context.scene.objects if o.type=='ARMATURE']
if len(actors)!=1 or not actors[0].animation_data or not actors[0].animation_data.action:
    raise ValueError('Expected one animated armature')
actors[0].animation_data.action.name='MixamoAction'
bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',export_animations=True,
                          export_animation_mode='ACTIONS',export_force_sampling=True)
print('FBX converted',dest)
