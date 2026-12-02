"""Create real CAB-based Windows theme packs from native-resolution imagegen artwork."""
import json,uuid,datetime,hashlib,configparser,subprocess
from pathlib import Path
from cabarchive import CabArchive,CabFile
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
def create(theme):
 slug=theme['slug'];name=theme['name'];accent=theme['accent'].lstrip('#');folder=ROOT/slug
 paths=[ROOT/p for p in theme['wallpapers']]
 assert len(paths)==4 and len(set(paths))==4
 for image in paths:
  assert image.resolve().is_relative_to(folder.resolve())
  with Image.open(image) as im:assert im.width>=1600 and im.height>=900 and im.format=='PNG',(image,im.size,im.format)
 files=[f'DesktopBackground\\{i+1:02}.png' for i in range(len(paths))]
 theme_id=str(uuid.uuid5(uuid.NAMESPACE_URL,'https://github.com/tanphuccgl/windows-themes/'+slug)).upper()
 text='\r\n'.join([
  '[Theme]',f'DisplayName={name}',f'ThemeId={{{theme_id}}}','',
  '[Control Panel\\Desktop]',f'Wallpaper={files[0]}','WallpaperStyle=10','TileWallpaper=0','Pattern=','',
  '[Slideshow]','Interval=1800000','Shuffle=1','ImagesRootPath=DesktopBackground',
  *[f'Item{i}Path={f}' for i,f in enumerate(files)],'',
  '[VisualStyles]','Path=%SystemRoot%\\resources\\Themes\\Aero\\Aero.msstyles','ColorStyle=NormalColor','Size=NormalSize',f'ColorizationColor=0xFF{accent.upper()}','AutoColorization=0','Transparency=1','',
  '[MasterThemeSelector]','MTSM=DABJDKT','',
 ])
 parsed=configparser.ConfigParser(interpolation=None);parsed.read_string(text)
 assert set(parsed.sections())=={'Theme','Control Panel\\Desktop','Slideshow','VisualStyles','MasterThemeSelector'}
 for key in ['Wallpaper',*[f'Item{i}Path' for i in range(4)]]:
  section='Control Panel\\Desktop' if key=='Wallpaper' else 'Slideshow';assert parsed[section][key] in files
 stage=folder/'package';stage.mkdir(exist_ok=True);(stage/'DesktopBackground').mkdir(exist_ok=True)
 theme_name=slug+'.theme';theme_bytes=text.encode('utf-16')
 (stage/theme_name).write_bytes(theme_bytes)
 cab=CabArchive();cab[theme_name]=CabFile(theme_bytes,mtime=datetime.datetime(2026,12,2))
 expected={theme_name:theme_bytes}
 for source,entry in zip(paths,files):
  contents=source.read_bytes();cab[entry]=CabFile(contents,mtime=datetime.datetime(2026,12,2));expected[entry]=contents
  (stage/'DesktopBackground'/Path(entry.replace('\\','/')).name).write_bytes(contents)
 release=folder/'release';release.mkdir(exist_ok=True);artifact=release/(slug+'-2.0.0.themepack');blob=cab.save(compress=True)
 assert blob[:4]==b'MSCF';artifact.write_bytes(blob)
 back=CabArchive(blob);assert set(back)==set(expected)
 for key,data in expected.items():assert back[key].buf==data
 check=subprocess.run(['/usr/bin/bsdtar','-tf',str(artifact)],capture_output=True,text=True)
 assert check.returncode==0,check.stderr
 return {'slug':slug,'name':name,'version':'2.0.0','package':str(artifact.relative_to(ROOT)),'bytes':len(blob),'sha256':hashlib.sha256(blob).hexdigest(),'wallpapers':4,'resolution':theme['dimensions'],'cab_magic':True,'roundtrip_byte_match':True,'independent_libarchive_list':check.stdout.splitlines(),'scripts':False,'external_assets':False,'native_windows_test':'pending'}

def main():
 catalog=json.loads((ROOT/'catalog.json').read_text());catalog=catalog['themes'] if isinstance(catalog,dict) else catalog
 assert len(catalog)==5
 results=[create(t) for t in catalog]
 (ROOT/'reports/package-validation.json').write_text(json.dumps({'checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'themes':results},indent=2)+'\n')
 for t in results:print(t['slug']+': real CAB validated, four native-resolution AI wallpapers',flush=True)
if __name__=='__main__':main()
