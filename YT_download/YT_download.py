import os
import sys
from yt_dlp import YoutubeDL
import imageio_ffmpeg

ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()

def list_formats(url):
    ydl_opts = {
        'quiet': True,
        'skip_download': True,
    }

    with YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        formats = info.get('formats', [])
        video_formats = [f for f in formats if f.get('vcodec') != 'none' and f.get('acodec') == 'none']
        audio_formats = [f for f in formats if f.get('acodec') != 'none' and f.get('vcodec') == 'none']
        return video_formats, audio_formats

def format_filesize(bytes_size):
    if bytes_size is None:
        return "?"
    return f"{bytes_size / (1024 ** 2):.2f} MiB"

def choose_format(formats):
    print("\n📺 Доступные видео форматы:")
    for i, f in enumerate(formats):
        height = f.get('height', '?')
        ext = f.get('ext', '')
        fmt_id = f['format_id']
        codec = f.get('vcodec', '')
        filesize = format_filesize(f.get('filesize'))
        print(f"{i+1}. ID: {fmt_id} | {height}p | {ext} | {codec} | {filesize}")

    choice = input("\nВыбери номер нужного видео формата: ")
    idx = int(choice) - 1
    return formats[idx]['format_id']

def choose_audio(audio_formats):
    filtered = [f for f in audio_formats if f.get('abr') is not None]
    best_audio = sorted(filtered, key=lambda f: f.get('abr', 0), reverse=True)
    if not best_audio:
        return audio_formats[0]['format_id']
    return best_audio[0]['format_id']

def download_selected(url, video_id, audio_id, output_dir="YT_download/download"):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    format_string = f"{video_id}+{audio_id}"

    ydl_opts = {
        'format': format_string,
        'outtmpl': os.path.join(output_dir, '%(title)s.%(ext)s'),
        'merge_output_format': 'mp4',
        'ffmpeg_location': ffmpeg_path,
        'postprocessors': [{
            'key': 'FFmpegVideoConvertor',
            'preferedformat': 'mp4',
        }]
    }

    print(f"\n⬇️ Скачиваем: {format_string}\n")
    with YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("Использование: python yt_download.py <YouTube URL>")
        sys.exit(1)

    video_url = sys.argv[1]

    v_formats, a_formats = list_formats(video_url)
    video_format_id = choose_format(v_formats)
    audio_format_id = choose_audio(a_formats)
    download_selected(video_url, video_format_id, audio_format_id)
