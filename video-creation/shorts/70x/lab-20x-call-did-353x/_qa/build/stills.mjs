// Pre-render layout QA: ONE bundle, then renderStill for a handful of frames (run under the `render` stage lock).
// usage: node stills.mjs <remotionDir> <publicDir> <compId> <outDir> <frame,frame,...>
import path from 'node:path';
import { createRequire } from 'node:module';
const [, , remotionDir, publicDir, compId, outDir, frameList] = process.argv;
const req = createRequire(path.join(remotionDir, 'package.json'));
const { bundle } = req('@remotion/bundler');
const { selectComposition, renderStill } = req('@remotion/renderer');
const serveUrl = await bundle({ entryPoint: path.join(remotionDir, 'src', 'index.ts'), publicDir });
const composition = await selectComposition({ serveUrl, id: compId, inputProps: {} });
for (const f of frameList.split(',').map(Number)) {
  const output = path.join(outDir, `still-${String(f).padStart(4, '0')}.png`);
  await renderStill({ serveUrl, composition, frame: f, output, inputProps: {} });
  console.log('STILL', f, output);
}
