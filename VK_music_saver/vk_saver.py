import re
import argparse
from pathlib import Path
from yt_dlp import YoutubeDL

# ─── ПУТЬ ДЛЯ СОХРАНЕНИЯ ─────────────────────────────────────────────────────
DOWNLOAD_DIR = Path(r"C:\Users\dev4ox\Music\download\vk")
# ────────────────────────────────────────────────────────────────────────────

def normalize_vk_url(url: str) -> str:
    """
    Конвертирует новые /music/playlist/ ссылки
    в классический формат audios{owner}?z=audio_playlist{owner}_{playlist}
    """
    m = re.match(r'https?://vk\.com/music/playlist/(\d+)_(\d+)_', url)
    if m:
        owner, pid = m.group(1), m.group(2)
        return f'https://vk.com/audios{owner}?z=audio_playlist{owner}_{pid}'
    return url

def progress_hook(d):
    status = d.get('status')
    fn = d.get('filename', '')
    if status == 'downloading':
        total = d.get('total_bytes') or d.get('total_bytes_estimate') or 0
        downloaded = d.get('downloaded_bytes', 0)
        if total:
            pct = downloaded / total * 100
            print(f"\rСкачивание {fn}: {pct:5.1f}% ", end='', flush=True)
    elif status == 'finished':
        print(f"\nГотово: {fn}")

def download_vk(url: str, is_playlist: bool, cookies: str, user_agent: str):
    url = normalize_vk_url(url)

    headers = {
        'User-Agent': user_agent,
        'Referer': 'https://vk.com/'  # <- добавляем вручную
    }

    ydl_opts = {
        'outtmpl': str(
            DOWNLOAD_DIR / ('%(playlist_index>3s)s%(title)s.%(ext)s' if is_playlist else '%(title)s.%(ext)s')
        ),
        'format': 'bestaudio/best',
        'noplaylist': not is_playlist,
        'ignoreerrors': True,
        'progress_hooks': [progress_hook],
        'quiet': True,
        'no_warnings': True,
        'http_headers': headers,
    }

    if cookies:
        ydl_opts['cookiefile'] = cookies

    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
    with YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])


def main():
    parser = argparse.ArgumentParser(
        description="Скачивает трек или плейлист из VK (работает с новыми ссылками)")
    parser.add_argument('url', help="Ссылка на трек или плейлист VK")
    parser.add_argument('-p', '--playlist', action='store_true',
                        help="Скачать весь плейлист")
    parser.add_argument('-c', '--cookies', default=None,
                        help="Путь к cookies.txt для вашей сессии VK")
    parser.add_argument('-ua', '--user-agent', default=None,
                        help="Кастомный User-Agent для обхода блокировок")
    args = parser.parse_args()

    print("Начинаем загрузку…")
    download_vk(args.url, args.playlist, args.cookies, args.user_agent)

if __name__ == "__main__":
    main()
