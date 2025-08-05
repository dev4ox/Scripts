import os
import sys
from mutagen import File
from mutagen.mp3 import MP3
from mutagen.mp4 import MP4
from mutagen.id3 import ID3, ID3NoHeaderError

def clear_metadata(path):
    try:
        audio = File(path, easy=False)
        if audio is None:
            print(f"Неподдерживаемый формат файла: {path}")
            return

        # MP3 files: remove ID3 tags
        if isinstance(audio, MP3):
            try:
                audio.delete()
                audio.save()
                print(f"Очищены теги: {path}")
            except Exception as e:
                print(f"Ошибка очистки тегов в MP3 {path}: {e}")

        # M4A files: remove MP4 tags
        elif isinstance(audio, MP4):
            try:
                audio.tags.clear()
                audio.save()
                print(f"Очищенны теги: {path}")
            except Exception as e:
                print(f"Ошибка очистки тегов в MP4 {path}: {e}")

        else:
            # Generic remove all tags
            audio.delete()
            audio.save()
            print(f"Очищены теги (generic): {path}")

    except ID3NoHeaderError:
        # No ID3 header to remove
        print(f"ID3 header не найден в {path}")
    except Exception as e:
        print(f"Ошибка обработки в {path}: {e}")

if __name__ == "__main__":
    # Current directory
    folder = os.path.dirname(os.path.abspath(__file__))

    # Supported extensions
    exts = ('.mp3', '.m4a')

    # Iterate files
    for filename in os.listdir(folder):
        if filename.lower().endswith(exts):
            filepath = os.path.join(folder, filename)
            clear_metadata(filepath)

    print("Все метаданные в данной папке удалены.")
