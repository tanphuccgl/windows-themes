"""Import generated originals, describe actual resolution, build a local review gallery."""
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw
import json, shutil, hashlib, html

ROOT = Path(__file__).resolve().parents[1]

def main():
    design = json.loads((ROOT / 'design-v2.json').read_text())
    generated = json.loads((ROOT / 'reports/generated-files.json').read_text())
    assert len(generated) == 20
    for entry in generated:
        source = Path(entry['path'])
        target = ROOT / entry['slug'] / 'wallpapers' / f"{entry['slug']}-{entry['index']:02}.png"
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    catalog = []
    sections = []
    readme = ['# Phuc Apps — Windows Themes', '',
              'Five new AI-assisted Windows wallpaper collections, replacing the previous procedural designs. Each collection has four distinct images and matching Windows accent colors.', '',
              '**These are creator-distributed theme packs, not certified Microsoft Store listings.** Microsoft contributor onboarding is separate.', '',
              'Artwork generated with the built-in imagegen tool. Images retain their native output resolution, recorded below; they are not advertised as native 4K. No upscaling, third-party stock photos, franchise characters, logos or code in the packs.', '']
    for theme in design['themes']:
        slug = theme['slug']
        paths = [f'{slug}/wallpapers/{slug}-{i:02}.png' for i in range(1, 5)]
        files = []
        for path in paths:
            p = ROOT / path
            with Image.open(p) as im:
                im.verify()
            with Image.open(p) as im:
                size = im.size
                assert im.format == 'PNG' and size[0] >= 1600 and size[1] >= 900
            files.append({'path': path, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest(), 'bytes': p.stat().st_size, 'dimensions': list(size)})
        sheet = Image.new('RGB', (1600, 980), '#0b0f19')
        draw = ImageDraw.Draw(sheet)
        draw.text((24, 16), theme['name'], fill='white', font_size=30)
        for n, path in enumerate(paths):
            with Image.open(ROOT / path) as im:
                thumb = ImageOps.contain(im.convert('RGB'), (772, 435))
            x, y = 18 + (n % 2) * 790, 68 + (n // 2) * 455
            sheet.paste(thumb, (x, y))
            draw.text((x, y + 436), f'Scene {n+1:02}', fill='#b9c7dc', font_size=16)
        preview = f'{slug}/previews/{slug}-contact-sheet.jpg'
        (ROOT / preview).parent.mkdir(exist_ok=True)
        sheet.save(ROOT / preview, quality=92)
        catalog.append({'name': theme['name'], 'slug': slug, 'accent': theme['accent'], 'description': theme['desc'],
                        'wallpapers': paths, 'preview': preview, 'dimensions': dict(zip(['width', 'height'], files[0]['dimensions'])),
                        'files': files, 'artwork': 'AI-generated with built-in imagegen; art direction and selection by Phuc Apps.',
                        'prompt_source': 'design-v2.json', 'format': 'PNG, native output resolution', 'version': '2.0.0'})
        figures = ''.join(f'<figure><a href="{p}"><img src="{p}" alt="{html.escape(theme["name"])} scene {i}"></a><figcaption>{i:02} · {files[i-1]["dimensions"][0]} × {files[i-1]["dimensions"][1]}</figcaption></figure>' for i, p in enumerate(paths, 1))
        sections.append(f'<section id="{slug}"><h2>{html.escape(theme["name"])}</h2><p>{html.escape(theme["desc"])}</p><div class="grid">{figures}</div></section>')
        readme += [f'## {theme["name"]}', '', theme['desc'], '', f'![{theme["name"]}]({paths[0]})', '',
                   f'[Download Windows theme](https://github.com/tanphuccgl/windows-themes/releases/download/v2.0.0/{slug}-2.0.0.themepack)', '',
                   ' | '.join(f'[Scene {i}]({p})' for i, p in enumerate(paths, 1)), '',
                   'Native image dimensions: ' + ', '.join(f'{f["dimensions"][0]}×{f["dimensions"][1]}' for f in files) + '.', '']
    readme += ['## Installation', '', 'Download a `.themepack` and open it on Windows. It contains only four PNG wallpapers and a native `.theme` configuration. The slideshow changes every 30 minutes.', '',
               '## Build and provenance', '', '`design-v2.json` contains all 20 final prompts and research sources. `catalog.json` records original image sizes and SHA-256 checksums. `tools/package_themes.py` creates genuine CAB-based `.themepack` files and verifies their contents with both cabarchive and libarchive.', '',
               'The earlier five collections and their release were retired at the creator’s request. No native Windows installation test is claimed for this new edition.', '']
    css = 'body{margin:0;background:#0b0f19;color:#f4f6fc;font:16px system-ui}main{max-width:1440px;margin:auto;padding:32px}h1{font-size:36px}p,figcaption{color:#abb4c8}section{margin:44px 0}a{color:#a4ccff}img{display:block;width:100%;height:auto;border-radius:12px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}figure{margin:0}figcaption{padding:8px}@media(max-width:800px){.grid{grid-template-columns:1fr}}'
    (ROOT / 'preview.html').write_text('<!doctype html><html lang="vi"><meta charset="utf-8"><title>Phuc Apps — New Windows Themes</title><style>' + css + '</style><main><h1>Windows Themes · Bộ mới</h1><p>20 ảnh mới tạo bằng imagegen. Bấm ảnh để xem bản gốc.</p>' + ''.join(sections) + '</main></html>')
    (ROOT / 'README.md').write_text('\n'.join(readme))
    (ROOT / 'catalog.json').write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + '\n')
    hashes = [f'{f["sha256"]}  {f["path"]}' for t in catalog for f in t['files']]
    (ROOT / 'checksums.sha256').write_text('\n'.join(hashes) + '\n')
    print('Imported and validated 20 native images; gallery, catalog and portfolio updated.')

if __name__ == '__main__':
    main()
