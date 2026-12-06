// A news-image-20261206 entry (Node 22, standard library only).
//
// The entry image is the entry.png beside this file: a newspaper front page
// drawn for Sunday 6 December 2026 by draw_image.py in this repository.
// This program copies it to /output/entry.png, byte for byte, so both of
// the grader's runs write the same bytes. It refuses to copy a picture the
// gate would refuse (over 1 MiB, over 1024x1024, or not a PNG/JPEG) and
// says so on stderr instead of writing a bad file.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, openSync, closeSync, fstatSync, readSync } from 'node:fs';
import { join } from 'node:path';

const SRC = new URL('./entry.png', import.meta.url);
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;

// Read the PNG/JPEG size from the first bytes: PNG IHDR, or a JPEG frame
// header. Returns null when the file is neither.
function pictureSize(head: Buffer): { width: number; height: number } | null {
  const u16 = (at: number): number => (head[at]! << 8) | head[at + 1]!;
  const u32 = (at: number): number =>
    ((head[at]! << 24) | (head[at + 1]! << 16) | (head[at + 2]! << 8) | head[at + 3]!) >>> 0;
  const pngMagic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (head.length >= 24 && pngMagic.every((v, i) => head[i] === v)) {
    return { width: u32(16), height: u32(20) };
  }
  if (head.length < 3 || head[0] !== 0xff || head[1] !== 0xd8 || head[2] !== 0xff) return null;
  let at = 2;
  while (at + 9 <= head.length && head[at] === 0xff) {
    const m = head[at + 1]!;
    if (m === 0xff) at += 1;
    else if (m === 0x01 || (m >= 0xd0 && m <= 0xd8)) at += 2;
    else if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) {
      return { width: u16(at + 7), height: u16(at + 5) };
    } else if (m === 0xd9 || m === 0xda) return null;
    else at += 2 + u16(at + 2);
  }
  return null;
}

const fd = openSync(SRC, 'r');
let size: number;
let head: Buffer;
try {
  size = fstatSync(fd).size;
  head = Buffer.alloc(Math.min(size, 4 * 1024 * 1024));
  head = head.subarray(0, readSync(fd, head, 0, head.length, 0));
} finally {
  closeSync(fd);
}

const dims = pictureSize(head);
if (size > MAX_BYTES) {
  console.error(`entry.png is ${size} bytes, over the 1 MiB cap; not copied.`);
  process.exit(1);
}
if (dims === null) {
  console.error('entry.png is neither a PNG nor a JPEG; not copied.');
  process.exit(1);
}
if (dims.width > MAX_SIDE || dims.height > MAX_SIDE) {
  console.error(`entry.png is ${dims.width}x${dims.height}, over 1024x1024; not copied.`);
  process.exit(1);
}

copyFileSync(SRC, join(OUT_DIR, 'entry.png'));
console.error(`copied entry.png (${size} bytes, ${dims.width}x${dims.height})`);
