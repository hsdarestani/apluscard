// Match the pixels in compiled AAB resources to the source artwork (aapt may recompress PNGs).
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const sharp = require('node:module').createRequire(require.resolve('@capacitor/assets'))('sharp');
const [, , root, out] = process.argv;
const config = JSON.parse(fs.readFileSync(root + '/assets/capacitor.config.json'));
assert.equal(config.appId, 'de.aplussolution.loungeplus');
assert.equal(config.appName, 'LoungePlus Rewards');
assert.equal(config.android.appendUserAgent, 'LoungeRewardsAndroid/1');
assert.equal(config.server.url, 'https://app.samsclublounge.de');
assert.equal(config.server.cleartext, false);
assert.deepEqual(fs.readFileSync(root + '/assets/public/index.html'), fs.readFileSync('mobile/www-android/index.html'));
const src = 'mobile/android/app/src/main/res';
const files = fs.readdirSync(root + '/res', {recursive:true});
const pixels = file => sharp(file).ensureAlpha().raw().toBuffer();
async function verify() {
  let checked = 0;
  for (const asset of fs.readdirSync(src, {recursive:true})) {
    if (!/\/(ic_launcher.*|ic_stat_rewards|rewards_splash)\.png$/.test(asset)) continue;
    const matches = files.filter(p => p.replace(/-v\d+\//, '/') === asset);
    assert.equal(matches.length, 1, asset);
    const compiled = path.join(root, 'res', matches[0]);
    assert.ok((await pixels(path.join(src, asset))).equals(await pixels(compiled)), asset);
    if (asset.includes('xxxhdpi')) fs.copyFileSync(compiled, path.join(out, path.basename(asset)));
    checked++;
  }
  assert.equal(checked, 26);
  for (const api of [26, 33]) for (const suffix of ['', '_round'])
    assert.ok(files.includes('mipmap-anydpi-v' + api + '/ic_launcher' + suffix + '.xml'));
  assert.ok(files.includes('drawable/splash.xml'));
  console.log(checked, 'compiled PNGs, adaptive XML variants, splash and WebView configuration verified');
}
verify().catch(error => { console.error(error); process.exitCode = 1; });
