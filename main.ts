// news-image-20261206 entry — Node 22, standard library only.
//
// The judged image is the front page this repository ships as entry.png
// (drawn by draw.py from the verified 6 December 2026 news brief). This
// program's whole job is to put an exact copy of it at
// $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png), then print a
// gate self-check to stderr so a picture that breaks the bounty limits
// (1 MiB, 1024x1024, PNG-or-JPEG) is caught locally instead of being
// refused by the gate.
//
// Run it the way the grader does:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const IMAGE = "entry.png";
const BYTE_LIMIT = 1024 * 1024;
const SIDE_LIMIT = 1024;

// Resolve paths relative to this file, not the working directory: the
// grader runs the program from wherever it likes, and the image sits
// next to the program in the repository.
const repoDir = dirname(fileURLToPath(import.meta.url));
const imagePath = join(repoDir, IMAGE);
const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const outputPath = join(outputDir, IMAGE);

// Copy first, then verify the copy — the read-back below is what proves
// the file the grader sees is the file we meant to ship.
mkdirSync(outputDir, { recursive: true });
copyFileSync(imagePath, outputPath);

const original = readFileSync(imagePath);
const delivered = readFileSync(outputPath);
if (!delivered.equals(original)) {
  console.error(
    `entry failed: ${outputPath} does not match ${imagePath} ` +
      `after copying; refusing to report success.`,
  );
  process.exit(1);
}

// --- Gate self-check -------------------------------------------------
// The gate reads the picture's kind and size from its first bytes, so
// this check does the same: a PNG's width and height live in its IHDR
// chunk, a JPEG's in its first frame (SOF) segment. Anything else is
// neither, and the gate would refuse it.

type Dims = { w: number; h: number };

function u16(buf: Buffer, i: number): number {
  return (buf[i]! << 8) | buf[i + 1]!;
}

function u32(buf: Buffer, i: number): number {
  return (
    ((buf[i]! << 24) | (buf[i + 1]! << 16) | (buf[i + 2]! << 8) | buf[i + 3]!) >>>
    0
  );
}

function measure(buf: Buffer): Dims | null {
  const pngSig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (
    buf.length >= 24 &&
    pngSig.every((b, i) => buf[i] === b) &&
    buf.toString("latin1", 12, 16) === "IHDR"
  ) {
    return { w: u32(buf, 16), h: u32(buf, 20) };
  }
  if (buf.length < 3 || buf[0] !== 0xff || buf[1] !== 0xd8 || buf[2] !== 0xff) {
    return null;
  }
  // JPEG: step through the segments until a frame header turns up.
  // SOF0-SOF15 carry the size, except DHT (0xc4), JPG (0xc8) and DAC
  // (0xcc), which do not.
  let at = 2;
  while (at + 9 <= buf.length && buf[at] === 0xff) {
    const marker = buf[at + 1]!;
    const len = u16(buf, at + 2);
    const frame =
      marker >= 0xc0 &&
      marker <= 0xcf &&
      marker !== 0xc4 &&
      marker !== 0xc8 &&
      marker !== 0xcc;
    if (frame) return { w: u16(buf, at + 7), h: u16(buf, at + 5) };
    at += 2 + len;
  }
  return null;
}

// Gate-check the delivered copy, not the source: the grader only ever
// sees the copy, so a source that passes while the copy is corrupt (or
// truncated, or written to the wrong place) must be caught here instead
// of being waved through on the strength of the original.
const byteCount = statSync(outputPath).size;
const dims = measure(delivered);
const violations: string[] = [];

if (byteCount > BYTE_LIMIT) {
  violations.push(
    `file is ${byteCount.toLocaleString("en-US")} bytes, ` +
      `over the ${BYTE_LIMIT.toLocaleString("en-US")}-byte limit`,
  );
}
if (dims === null) {
  violations.push("file is neither a PNG nor a JPEG by its first bytes");
} else if (dims.w > SIDE_LIMIT || dims.h > SIDE_LIMIT) {
  violations.push(
    `image is ${dims.w}x${dims.h} pixels, over the ` +
      `${SIDE_LIMIT}x${SIDE_LIMIT} limit`,
  );
}

// Report the verdict, and fail the run when the picture breaks the
// gate: a copy that violates the limits must never be reported as a
// success, or a broken entry would sail through unnoticed.
const summary =
  `${IMAGE} — ${byteCount.toLocaleString("en-US")} bytes` +
  `${dims ? `, ${dims.w}x${dims.h} pixels` : ", unreadable size"}` +
  ` — copied to ${outputPath}`;
if (violations.length > 0) {
  console.error(`entry copied (${summary}), but it breaks the gate:`);
  for (const v of violations) console.error(`  - ${v}`);
  process.exitCode = 1;
} else {
  console.error(`entry ok: ${summary} — inside the gate limits.`);
}
