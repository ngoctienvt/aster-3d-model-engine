"""One-time local authoring dependencies. No image leaves the machine."""
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
from urllib.request import urlopen

DEST = Path(__file__).resolve().parents[1]/'.build'/'anime-tools'
FILES = {
    'face.onnx': ('deepghs/anime_face_detection/resolve/784dc4c0bb692351ddcdbe6131a050b17d3025d5/face_detect_v1.4_n/model.onnx',
                  12102558, 'fd860b650a4377046842c3cd80d01b0b408bdfbdb4acee5759630f82c6ef04a9'),
    'points.safetensors': ('hysts/anime-face-detector-hrnetv2/resolve/9b3435248b26aeb82e2a8578fe9d86d5d57158af/model.safetensors',
                           38917560, 'e71271376406a743c01528a0460637fcc06e72aeeea583f85007cc72dc8b7a4a'),
}


def fetch(name, path, size, checksum):
    target = DEST/name
    if target.is_file() and target.stat().st_size==size and sha256(target.read_bytes()).hexdigest()==checksum:
        print('Verified',name)
        return
    with urlopen('https://huggingface.co/'+path,timeout=100) as resp:
        if not resp.geturl().startswith('https://'):
            raise ValueError('Insecure model redirect')
        data = resp.read(size+1)
    if len(data)!=size or sha256(data).hexdigest()!=checksum:
        raise ValueError('Checksum mismatch: '+name)
    tmp = target.with_suffix('.part')
    with tmp.open('xb') as out:
        out.write(data)
    os.replace(tmp,target)
    print('Installed',name,size)


if __name__=='__main__':
    if sys.version_info<(3,12):
        raise SystemExit('Use Python 3.12+ for the optional image workflow.')
    DEST.mkdir(exist_ok=True,parents=True)
    if not (DEST/'anime_face_detector').is_dir():
        requirement = ('anime-face-detector==0.1.0 --hash=sha256:'
                       '9a6a8c1384b7a57fab8ce9988f814271ff88bac52a9dd871490a28b61dff7692')
        manifest = DEST/'requirements.txt'
        manifest.write_text(requirement+'\n',encoding='ascii')
        subprocess.run([sys.executable,'-m','pip','install','--no-deps','--only-binary=:all:',
                        '--require-hashes','-r',str(manifest),'--target',str(DEST)],check=True)
    for key, row in FILES.items():
        fetch(key,*row)
