// Run from mobile. The copy hook also runs on cap add and cap sync.
if (process.argv.includes('--hook') && process.env.CAPACITOR_PLATFORM_NAME !== 'android') process.exit(0);

const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
// Use the renderer already shipped with the pinned @capacitor/assets tool.
const sharp = require('node:module').createRequire(require.resolve('@capacitor/assets'))('sharp');
const main = 'android/app/src/main';
const res = main + '/res/';
const assets = main + '/assets/';
const name = 'LoungePlus Rewards';
const background = '#201329';
const svg = fs.readFileSync('assets-android/ticket.svg', 'utf8');
const read = file => fs.readFileSync(file, 'utf8');
function write(file, value) {
  fs.mkdirSync(path.dirname(file), {recursive: true});
  fs.writeFileSync(file, value);
}

function render(size, {mono = false, tile = false, round = false, scale = 1} = {}) {
  const shape = round ? '<circle cx="54" cy="54" r="54"' : '<rect width="108" height="108"';
  const base = tile ? shape + ' fill="' + background + '"/>' : '';
  const drawing = svg
    .replace('<defs>', base + '<g transform="translate(54 54) scale(' + scale + ') translate(-54 -54)"><defs>')
    .replace('</svg>', '</g></svg>');
  const source = mono ? drawing.replace(/fill="[^"]+"/g, 'fill="#ffffff"') : drawing;
  return sharp(Buffer.from(source), {density: 1152}).resize(size, size).png().toBuffer();
}

async function generate() {
  if (process.argv.includes('--store')) {
    write('assets-android/play-icon.png', await render(512, {tile: true, scale: 1.32}));
    return;
  }
  const config = JSON.parse(read(assets + 'capacitor.config.json'));
  assert.equal(config.appId, 'de.aplussolution.loungeplus');
  assert.equal(config.server.url, 'https://app.samsclublounge.de');
  Object.assign(config, {appName: name, webDir: 'www-android', backgroundColor: background});
  config.android.appendUserAgent = 'LoungeRewardsAndroid/1';
  write(assets + 'capacitor.config.json', JSON.stringify(config, null, 2));
  write(assets + 'public/index.html', read('www-android/index.html'));
  const strings = res + 'values/strings.xml';
  const labels = read(strings).replace(/(<string name="(?:app_name|title_activity_main)">)[^<]*/g, '$1' + name);
  assert.equal(labels.split('>' + name + '</string>').length, 3);
  write(strings, labels);

  // Remove only launch art, including template orientation, night and API overrides.
  for (const dir of fs.readdirSync(res)) {
    if (!/^(mipmap|drawable|values)(-|$)/.test(dir)) continue;
    for (const file of fs.readdirSync(res + dir)) {
      if (/^(ic_launcher(_round|_background|_foreground|_monochrome)?|splash|ic_stat_rewards)\.(xml|webp|png)$/.test(file))
        fs.unlinkSync(res + dir + '/' + file);
    }
  }
  for (const [density, ratio] of Object.entries({mdpi: 1, hdpi: 1.5, xhdpi: 2, xxhdpi: 3, xxxhdpi: 4})) {
    const prefix = res + 'mipmap-' + density + '/ic_launcher';
    write(prefix + '.png', await render(48 * ratio, {tile: true, scale: 1.32}));
    write(prefix + '_round.png', await render(48 * ratio, {tile: true, round: true, scale: 1.32}));
    write(prefix + '_foreground.png', await render(108 * ratio));
    write(prefix + '_monochrome.png', await render(108 * ratio, {mono: true}));
    write(res + 'drawable-' + density + '/ic_stat_rewards.png', await render(24 * ratio, {mono: true, scale: 1.7}));
  }
  write(res + 'values/ic_launcher_background.xml',
    '<resources><color name="ic_launcher_background">' + background + '</color></resources>\n');
  for (const api of [26, 33]) {
    const themed = api === 33 ? '  <monochrome android:drawable="@mipmap/ic_launcher_monochrome"/>\n' : '';
    const icon = '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n' +
      '  <background android:drawable="@color/ic_launcher_background"/>\n' +
      '  <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n' + themed + '</adaptive-icon>\n';
    for (const key of ['ic_launcher', 'ic_launcher_round'])
      write(res + 'mipmap-anydpi-v' + api + '/' + key + '.xml', icon);
  }

  // A single centered drawable avoids stretching in landscape and night mode.
  write(res + 'drawable-xxxhdpi/rewards_splash.png', await render(1152));
  write(res + 'drawable/splash.xml', `<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
  <item android:drawable="@color/ic_launcher_background"/>
  <item><bitmap android:gravity="center" android:src="@drawable/rewards_splash"/></item>
</layer-list>
`);
  const styles = res + 'values/styles.xml';
  const theme = read(styles).replace(/(<style name="AppTheme.NoActionBarLaunch"[^>]*>)[\s\S]*?<\/style>/,
    `$1
        <item name="android:windowBackground">@drawable/splash</item>
        <item name="windowSplashScreenBackground">@color/ic_launcher_background</item>
        <item name="windowSplashScreenAnimatedIcon">@drawable/rewards_splash</item>
        <item name="postSplashScreenTheme">@style/AppTheme.NoActionBar</item>
    </style>`);
  assert.ok(theme.includes('windowSplashScreenAnimatedIcon'));
  write(styles, theme);
  const manifest = main + '/AndroidManifest.xml';
  const fcm = 'com.google.firebase.messaging.default_notification_icon';
  let xml = read(manifest);
  if (!xml.includes(fcm)) xml = xml.replace('</application>',
    '    <meta-data android:name="' + fcm + '" android:resource="@drawable/ic_stat_rewards"/>\n    </application>');
  assert.ok(xml.includes('@drawable/ic_stat_rewards'));
  write(manifest, xml);
}
generate().catch(error => { console.error(error); process.exitCode = 1; });
