from pathlib import Path
import subprocess,base64,json
p=Path(__file__).resolve().parent
def data(k):return base64.b64encode((p/k).read_bytes()).decode()
def read(k):return (p/k).read_text(encoding='utf-8')
js=read('viewer.js')+'\n'+read('exhibit.js')+'\n'+read('actions.js')
(p/'entry.js').write_text(js,encoding='utf8')
subprocess.run([p/'node_modules/@esbuild/win32-x64/esbuild.exe','entry.js','--bundle','--minify','--target=es2020','--outfile=bundle.js','--legal-comments=inline'],cwd=p,check=True)
js=read('bundle.js').replace('__AO__',data('shade.png')).replace('__BASE__',data('plinth.png')).replace('</script','<\\/script')
plates={i:data(f'plate{i}.jpg') for i in range(1,58)}
encoded=json.dumps(plates,separators=(',',':'))
html=read('index.html').replace('__PORTFOLIO__',encoded).replace('__BUNDLE__',js).replace('__SCENE__',data('scene.gz')).replace('__GLOW__',data('glow.png'))
html=html.replace('</body>','<!--\n'+read('node_modules/three/LICENSE')+'-->\n</body>')
(p.parent/'outputs/五山校园沙盘.html').write_text(html,encoding='utf8')
print('HTML bytes',len(html.encode('utf8')))
