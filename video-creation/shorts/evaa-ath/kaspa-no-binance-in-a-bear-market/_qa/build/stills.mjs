// evaa-ath clip 4: layout check stills (ONE bundle, many frames) before the one full render. Not a render of the video.
//   node stills.mjs <frame> [<frame> ...]   -> still-<frame>.png here
import { createRequire } from 'module';
import path from 'path';
import { fileURLToPath } from 'url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const REM = path.resolve(HERE, '../../../../../remotion');
const require = createRequire(path.join(REM, 'package.json'));
const { bundle } = require('@remotion/bundler');
const { renderStill, selectComposition } = require('@remotion/renderer');
const publicDir = path.resolve(HERE, '../../../render-assets');
const serveUrl = await bundle({ entryPoint: path.join(REM, 'src/index.ts'), publicDir });
const composition = await selectComposition({ serveUrl, id: 'EvaaAthKaspaNoBinance' });
for (const f of process.argv.slice(2).map(Number)) {
  await renderStill({ composition, serveUrl, output: path.join(HERE, `still-${f}.png`), frame: f });
  console.log('still', f);
}
