"""Render a contact sheet, a still or a captioned film with the offline player's own artwork."""
import argparse
from base64 import b64decode
from math import ceil
from pathlib import Path
from shutil import which
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from atelier.cinema import AUDIO
import space

FPS = 16


def export(page, film, target, credits):
    sound = film.get('sound')
    cmd = ['ffmpeg','-v','error','-n','-f','image2pipe','-framerate',str(FPS),
           '-vcodec','png','-i','pipe:0']
    if sound:
        cmd += ['-i',str(AUDIO/(sound+'.mp3')), '-map','0:v','-map','1:a',
                '-af','apad','-c:a','aac','-b:a','192k']
    cmd += ['-t',str(film['duration']),'-metadata','title='+film['title'],
            '-metadata','artist='+credits,'-c:v','libx264','-preset','fast','-crf','16',
            '-pix_fmt','yuv420p','-movflags','+faststart',str(target)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as ffmpeg:
        for frame in range(ceil(film['duration']*FPS)):
            png = page.evaluate('(time)=>Projection.frame(time)',frame/FPS)
            ffmpeg.stdin.write(b64decode(png))
    if ffmpeg.returncode:
        raise RuntimeError('FFmpeg failed to export '+str(target))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('film', help='영화 ID (예: transfer)')
    parser.add_argument('--sheet',type=Path,help='장면을 모아 볼 PNG')
    parser.add_argument('--still',type=Path,help='한 시각을 자막과 함께 그린 PNG')
    parser.add_argument('--at',type=float,help='--still에 쓸 영화 시작부터의 초 (기본 0)')
    parser.add_argument('--movie',type=Path,help='자막을 넣은 MP4')
    args=parser.parse_args()
    if not any((args.sheet,args.still,args.movie)):
        parser.error('--sheet, --still, --movie 중 하나 이상 골라 주세요.')
    if args.at is not None and not args.still:
        parser.error('--at과 함께 --still 경로를 지정하세요.')
    if args.sheet and args.still and args.sheet.resolve()==args.still.resolve():
        parser.error('장면 모음과 한 장면에는 서로 다른 경로를 써 주세요.')
    for target,extension in ((args.sheet,'.png'),(args.still,'.png'),(args.movie,'.mp4')):
        if target and (target.suffix.lower()!=extension or target.exists() or not target.parent.is_dir()):
            parser.error(f'{target} · 저장 폴더가 있고 아직 쓰지 않은 {extension} 경로를 선택하세요.')
    if args.movie and not which('ffmpeg'):
        parser.error('영상 파일에는 FFmpeg가 필요합니다.')
    data,_,_,index=space.entries()
    film=next((f for f in data['films'] if f['id']==args.film),None)
    if not film:
        parser.error('영화 ID를 확인하세요. python3 space.py read theater')
    if args.at is not None and not 0<=args.at<=film['duration']:
        parser.error('상영 시간 안의 시각을 지정하세요.')
    names={a['id']:a['name'] for a in data['authors']}
    credits=' · '.join(names[k] for k in index['theater/'+film['id']]['by'])
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        parser.error('영상 내보내기에는 Python Playwright와 Chromium이 필요합니다.')
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=which('chromium'))
        try:
            page=browser.new_page(offline=True)
            page.evaluate('args=>{window.screenplay=args.film;window.archiveData={wake:args.wake}}',
                          dict(film=film,wake=data['wake']))
            for name in ['pixel','water','hands','mist']:
                page.add_script_tag(path=ROOT/'public/films'/(name+'.js'))
            page.add_script_tag(path=Path(__file__).with_name('export.js'))
            if args.sheet:
                png=page.evaluate('(credits)=>Projection.sheet(credits)',credits)
                with args.sheet.open('xb') as out:
                    out.write(b64decode(png))
                print('장면 모음',args.sheet,flush=True)
            if args.still:
                png=page.evaluate('(time)=>Projection.frame(time)',args.at or 0)
                with args.still.open('xb') as out:
                    out.write(b64decode(png))
                print('한 장면',args.still,flush=True)
            if args.movie:
                export(page,film,args.movie,credits)
                print('영상',args.movie,flush=True)
        finally:
            browser.close()


if __name__=='__main__':
    main()
