"""Extract a single performer's landmarks locally. Use a clear front view, not mirrored."""
import argparse
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('video',type=Path)
parser.add_argument('model',type=Path)
parser.add_argument('out',type=Path)
args=parser.parse_args()
if not args.video.is_file() or not args.model.is_file() or args.out.suffix!='.npz':
    parser.error('Expected local video, pose_landmarker model and .npz destination')
vision=mp.tasks.vision
options=vision.PoseLandmarkerOptions(base_options=mp.tasks.BaseOptions(model_asset_buffer=args.model.read_bytes()),
    running_mode=vision.RunningMode.VIDEO,num_poses=1)
reader=cv2.VideoCapture(str(args.video))
fps=reader.get(cv2.CAP_PROP_FPS)
if not 1<=fps<=120 or reader.get(cv2.CAP_PROP_FRAME_COUNT)>min(60*fps,3600):
    parser.error('Use up to 60 s and 3600 frames')
frames=[]
with vision.PoseLandmarker.create_from_options(options) as detector:
    while True:
        ok,image=reader.read()
        if not ok:
            break
        if len(frames)>=min(60*fps,3600):
            parser.error('Video too long')
        rgb=cv2.cvtColor(image,cv2.COLOR_BGR2RGB)
        result=detector.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=rgb),round(len(frames)*1000/fps))
        frame=np.full((33,4),np.nan)
        if result.pose_world_landmarks:
            for i,p in enumerate(result.pose_world_landmarks[0]):
                frame[i]=(p.x,-p.y,-p.z,p.visibility)
        frames.append(frame)
reader.release()
if len(frames)<3:
    parser.error('No usable video')
data=np.array(frames)
seen=np.isfinite(data[:,0,0])
print('POSE frames',len(data),'detected',int(seen.sum()),'fps',fps)
if seen.mean()<.85:
    parser.error('Insufficient tracking. Use a clearer full-body shot')
np.savez_compressed(args.out,landmarks=data,fps=fps)
