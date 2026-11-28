// The World on Friday - entrypoint for the news-image-20261127 bounty.
//
// The grader runs this program as `node /bot/main.ts` in a node:22-slim
// image with no Python and the repository mounted read-only at /bot, so
// this file draws nothing and spawns nothing: it reads the committed
// entry.png beside it, validates the PNG bytes thoroughly, and writes them
// to the output directory. draw_image.py stays in the repo for provenance;
// it is run by the builder locally, never by this program.

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { inflateSync } from "node:zlib";

const HERE = dirname(fileURLToPath(import.meta.url));
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const OUT_PATH = join(OUT_DIR, "entry.png");

// ---------------------------------------------------------------------------
// CRC-32 (the PNG chunk checksum), implemented here so the validation does
// not depend on any particular Node version's zlib helpers.
// ---------------------------------------------------------------------------

const CRC_TABLE: number[] = (() => {
  const table: number[] = [];
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) {
      c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    }
    table.push(c >>> 0);
  }
  return table;
})();

function crc32(buf: Buffer): number {
  let c = 0xffffffff;
  for (let i = 0; i < buf.length; i++) {
    c = CRC_TABLE[(c ^ buf[i]) & 0xff] ^ (c >>> 8);
  }
  return (c ^ 0xffffffff) >>> 0;
}

// ---------------------------------------------------------------------------
// PNG validation
// ---------------------------------------------------------------------------

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

interface PngInfo {
  width: number;
  height: number;
  bitDepth: number;
  colourType: number;
  idatBytes: number;
  idatParts: Buffer[];
}

function fail(msg: string): never {
  throw new Error("entry.png validation failed: " + msg);
}

function parsePng(buf: Buffer): PngInfo {
  if (buf.length < 8 || !buf.subarray(0, 8).equals(PNG_MAGIC)) {
    fail("bad magic bytes - not a PNG file");
  }
  let offset = 8;
  let info: PngInfo | null = null;
  let sawIend = false;

  while (offset < buf.length) {
    if (offset + 8 > buf.length) fail("truncated chunk header");
    const length = buf.readUInt32BE(offset);
    const type = buf.toString("ascii", offset + 4, offset + 8);
    const dataStart = offset + 8;
    const dataEnd = dataStart + length;
    if (dataEnd + 4 > buf.length) fail(`truncated chunk ${type}`);
    const storedCrc = buf.readUInt32BE(dataEnd);
    const actualCrc = crc32(buf.subarray(offset + 4, dataEnd));
    if (storedCrc !== actualCrc) {
      fail(`CRC mismatch in chunk ${type}`);
    }

    if (type === "IHDR") {
      if (length !== 13) fail("IHDR length is not 13");
      if (info !== null) fail("second IHDR chunk");
      info = {
        width: buf.readUInt32BE(dataStart),
        height: buf.readUInt32BE(dataStart + 4),
        bitDepth: buf[dataStart + 8],
        colourType: buf[dataStart + 9],
        idatBytes: 0,
        idatParts: [],
      };
      const compression = buf[dataStart + 10];
      const filter = buf[dataStart + 11];
      const interlace = buf[dataStart + 12];
      if (compression !== 0) fail("unknown IHDR compression method");
      if (filter !== 0) fail("unknown IHDR filter method");
      if (interlace !== 0 && interlace !== 1) fail("bad IHDR interlace byte");
    } else if (type === "IDAT") {
      if (!info) fail("IDAT appears before IHDR");
      info.idatBytes += length;
      info.idatParts.push(buf.subarray(dataStart, dataEnd));
    } else if (type === "IEND") {
      if (length !== 0) fail("IEND chunk is not empty");
      sawIend = true;
      offset = dataEnd + 4;
      break;
    }
    offset = dataEnd + 4;
  }

  if (!info) fail("no IHDR chunk found");
  if (!sawIend) fail("no IEND chunk found");
  if (offset !== buf.length) fail("trailing bytes after IEND");
  if (info.idatBytes === 0) fail("no IDAT data");
  return info;
}

function validateEntry(buf: Buffer): void {
  const info = parsePng(buf);
  if (info.width !== 1024 || info.height !== 1024) {
    fail(`dimensions are ${info.width}x${info.height}, expected 1024x1024`);
  }
  if (info.bitDepth !== 8) fail(`bit depth is ${info.bitDepth}, expected 8`);
  if (info.colourType !== 2 && info.colourType !== 6) {
    fail(`colour type is ${info.colourType}, expected 2 (RGB) or 6 (RGBA)`);
  }
  if (buf.length > 1024 * 1024) {
    fail(`file is ${buf.length} bytes, over the 1 MiB cap`);
  }
  // The image data must inflate cleanly to exactly the raw scanlines the
  // header describes: one filter byte plus width * channels bytes a row.
  const channels = info.colourType === 6 ? 4 : 3;
  const expectedRaw = info.height * (1 + info.width * channels);
  let raw: Buffer;
  try {
    raw = inflateSync(Buffer.concat(info.idatParts));
  } catch {
    fail("IDAT data does not inflate");
  }
  if (raw.length !== expectedRaw) {
    fail(`inflated image data is ${raw.length} bytes, expected ${expectedRaw}`);
  }
  // Every scanline's filter byte must be a legal PNG filter (0-4), and
  // the file must end with a well-formed, empty IEND chunk.
  const rowBytes = 1 + info.width * channels;
  for (let row = 0; row < info.height; row++) {
    const filterByte = raw[row * rowBytes];
    if (filterByte > 4) {
      fail(`scanline ${row} has illegal filter byte ${filterByte}`);
    }
  }
  const tail = buf.subarray(buf.length - 12);
  if (tail.readUInt32BE(0) !== 0 || tail.toString("ascii", 4, 8) !== "IEND") {
    fail("missing IEND trailer");
  }
}

// ---------------------------------------------------------------------------
// Copy the shipped image to the output directory, after validating it.
// ---------------------------------------------------------------------------

function main(): void {
  const shipped = join(HERE, "entry.png");
  const bytes = readFileSync(shipped);
  validateEntry(bytes);
  mkdirSync(OUT_DIR, { recursive: true });
  writeFileSync(OUT_PATH, bytes);
  console.log(`entry.png ready: ${bytes.length} bytes, PNG checks passed`);
}

main();
