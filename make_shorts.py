import asyncio, json, pathlib, subprocess
from PIL import Image, ImageOps, ImageDraw, ImageFont
import edge_tts
from mutagen.mp3 import MP3
R=pathlib.Path(__file__).resolve().parent
O=R/'output'; O.mkdir(exist_ok=True)
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
VOICE='ko-KR-InJoonNeural'
def ff(*args): subprocess.run(['ffmpeg','-y','-loglevel','error',*map(str,args)],check=True)
async def generate(key, story):
    images=sorted((R/'assets'/key).glob('*.jpg'))
    if len(images)!=16: raise RuntimeError(f'{key}: 16 images required (00.jpg..15.jpg). Found {len(images)}')
    if len(story['scenes'])!=16: raise RuntimeError('Exactly 16 scene narration lines required')
    wd=O/key; wd.mkdir(exist_ok=True)
    durations=[]
    for i,(sentence,source) in enumerate(zip(story['scenes'],images)):
        voice=wd/f'{i:02d}.mp3'
        await edge_tts.Communicate(sentence,VOICE).save(str(voice))
        durations.append(MP3(voice).info.length)
        img=ImageOps.fit(Image.open(source).convert('RGB'),(720,1280))
        dr=ImageDraw.Draw(img,'RGBA'); dr.rounded_rectangle((20,1010,700,1190),radius=22,fill=(0,0,0,190))
        font=ImageFont.truetype(FONT,33)
        words=sentence.split(); lines=[]; line=''
        for w in words:
            test=(line+' '+w).strip()
            if dr.textbbox((0,0),test,font=font)[2]>650 and line:
                lines.append(line);line=w
            else:line=test
        if line:lines.append(line)
        for j,part in enumerate(lines[:3]):
            width=dr.textbbox((0,0),part,font=font)[2]
            dr.text(((720-width)//2,1030+48*j),part,font=font,fill='white',stroke_width=2,stroke_fill='black')
        img.save(wd/f'{i:02d}.jpg',quality=90)
    with (wd/'pictures.txt').open('w') as f:
        for i,t in enumerate(durations):f.write(f"file '{i:02d}.jpg'\\nduration {t:.6f}\\n".replace('\\n','\n'))
        f.write("file '15.jpg'\n")
    with (wd/'sounds.txt').open('w') as f:
        for i in range(16):f.write(f"file '{i:02d}.mp3'\n")
    ff('-f','concat','-safe','0','-i',wd/'pictures.txt','-vf','fps=24,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','24',wd/'silent.mp4')
    ff('-f','concat','-safe','0','-i',wd/'sounds.txt','-c:a','libmp3lame',wd/'full.mp3')
    ff('-i',wd/'silent.mp4','-i',wd/'full.mp3','-c:v','copy','-c:a','aac','-shortest','-movflags','+faststart',O/f'{key}.mp4')
async def main():
    for key,story in json.loads((R/'stories.json').read_text(encoding='utf-8')).items():await generate(key,story)
if __name__=='__main__':asyncio.run(main())
