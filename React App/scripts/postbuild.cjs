/* Copy manifest.json and assets to dist/ after Vite build, and normalize popup path */
const fs = require('fs');
const path = require('path');

const root = process.cwd();
const distDir = path.join(root, 'dist');
const srcManifest = path.join(root, 'src', 'manifest.json');
const destManifest = path.join(distDir, 'manifest.json');

fs.mkdirSync(path.dirname(destManifest), { recursive: true });
fs.copyFileSync(srcManifest, destManifest);

// Copy icons if present
const iconsDir = path.join(root, 'src', 'assets', 'icons');
if (fs.existsSync(iconsDir)) {
	const destIcons = path.join(distDir, 'assets', 'icons');
	fs.mkdirSync(destIcons, { recursive: true });
	for (const file of fs.readdirSync(iconsDir)) {
		fs.copyFileSync(path.join(iconsDir, file), path.join(destIcons, file));
	}
}

// Ensure popup is available at dist/popup/index.html (Chrome expects this path per manifest)
const builtPopupAtSrcPath = path.join(distDir, 'src', 'popup', 'index.html');
const desiredPopupPath = path.join(distDir, 'popup', 'index.html');
if (fs.existsSync(builtPopupAtSrcPath)) {
	fs.mkdirSync(path.dirname(desiredPopupPath), { recursive: true });
	fs.copyFileSync(builtPopupAtSrcPath, desiredPopupPath);
}

console.log('Postbuild: manifest, icons, and popup path normalized.');



