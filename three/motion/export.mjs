// node motion/export.mjs <folder of a game>  Copies the runtime into <folder>, with a note of the version it came from.
import { copyFile, mkdir, readFile, writeFile } from 'node:fs/promises'
import { createHash } from 'node:crypto'
import { join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const FILES = ['index.js', 'index.d.ts', 'animator.js', 'acting.js', 'acts.js', 'combat-acts.js', 'library.js', 'rig.js', 'rig-names.js', 'skeleton.js', 'springs.js', 'library.bin']
const target = process.argv[2]
if (!target) throw new Error('Name the folder to copy the runtime into')
const from = fileURLToPath(new URL('.', import.meta.url)), to = resolve(target), hash = createHash('sha256')
await mkdir(to, { recursive: true })
for (const name of FILES) {
  hash.update(await readFile(join(from, name)))
  await copyFile(join(from, name), join(to, name))
}
await writeFile(join(to, 'SOURCE.txt'), `Copied from Aster Atelier, three/motion. Do not edit here: change it there and export again.\nVersion ${hash.digest('hex').slice(0, 12)}\nMotion clips: Quaternius Universal Animation Library 1 and 2, CC0 1.0.\n`)
process.stdout.write(`MOTION_EXPORT_OK files=${FILES.length} to=${to}\n`)
