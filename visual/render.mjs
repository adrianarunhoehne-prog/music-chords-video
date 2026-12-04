// Render entry point (called by `lbe render` / engine/lbe/render/__init__.py).
//
//   node visual/render.mjs video  <manifest.json> <out.mp4> [--frames a-b] [--png] [--crf N] [--x264 preset]
//   node visual/render.mjs stills <manifest.json> <outDir> <frame,frame,...>
//   node visual/render.mjs logo   <variant> <out.png>
//
// Video is rendered silent; the approved WAV is muxed afterwards with ffmpeg so the audio in
// the MP4 is bit-identical to the QA'd reconstruction.
import {bundle} from '@remotion/bundler';
import {renderMedia, renderStill, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const presets = JSON.parse(fs.readFileSync(path.join(root, 'config/rendering/presets.json'), 'utf8'));
const browserExecutable = fs.existsSync(presets.browserExecutable) ? presets.browserExecutable : undefined;
const [mode, ...rest] = process.argv.slice(2);
const flag = (name, def) => {
  const i = rest.indexOf(name);
  return i >= 0 ? rest[i + 1] ?? true : def;
};

const getBundle = async () => {
  const t0 = Date.now();
  const serveUrl = await bundle({entryPoint: path.join(here, 'src/index.ts'), publicDir: path.join(here, 'public')});
  console.log(`[render] bundled in ${((Date.now() - t0) / 1000).toFixed(1)} s`);
  return serveUrl;
};

const main = async () => {
  if (mode === 'video' || mode === 'stills') {
    const manifest = JSON.parse(fs.readFileSync(rest[0], 'utf8'));
    const serveUrl = await getBundle();
    const inputProps = {manifest};
    const composition = await selectComposition({serveUrl, id: 'Episode', inputProps, browserExecutable});
    if (mode === 'stills') {
      const outDir = rest[1];
      fs.mkdirSync(outDir, {recursive: true});
      for (const f of rest[2].split(',').map(Number)) {
        await renderStill({composition, serveUrl, inputProps, frame: f, output: path.join(outDir, `frame_${String(f).padStart(5, '0')}.png`), browserExecutable});
      }
      console.log(`[render] stills written to ${outDir}`);
      return;
    }
    const range = flag('--frames', null);
    const frameRange = range ? range.split('-').map(Number) : null;
    const t0 = Date.now();
    let last = -1;
    await renderMedia({
      composition,
      serveUrl,
      inputProps,
      codec: 'h264',
      outputLocation: rest[1],
      browserExecutable,
      muted: true,
      concurrency: presets.concurrency ?? 4,
      imageFormat: flag('--png', false) ? 'png' : 'jpeg',
      jpegQuality: 95,
      crf: Number(flag('--crf', 18)),
      x264Preset: flag('--x264', 'medium'),
      pixelFormat: 'yuv420p',
      colorSpace: 'bt709',
      frameRange: frameRange ?? undefined,
      onProgress: ({progress, renderedFrames}) => {
        const pct = Math.floor(progress * 10);
        if (pct !== last) {
          last = pct;
          console.log(`[render] ${(progress * 100).toFixed(0)}% (${renderedFrames} frames, ${((Date.now() - t0) / 1000).toFixed(0)} s)`);
        }
      },
    });
    console.log(`[render] done in ${((Date.now() - t0) / 1000).toFixed(1)} s -> ${rest[1]}`);
    return;
  }
  if (mode === 'logo') {
    const serveUrl = await getBundle();
    const inputProps = {variant: rest[0]};
    const composition = await selectComposition({serveUrl, id: 'LogoSheet', inputProps, browserExecutable});
    await renderStill({composition, serveUrl, inputProps, output: rest[1], imageFormat: 'png', browserExecutable});
    console.log(`[render] logo ${rest[0]} -> ${rest[1]}`);
    return;
  }
  console.error('usage: render.mjs video|stills|logo ...');
  process.exit(2);
};

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
