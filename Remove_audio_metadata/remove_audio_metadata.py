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
            print(f"Unsupported format or corrupted file: {path}")
            return

        # MP3 files: remove ID3 tags
        if isinstance(audio, MP3):
            try:
                audio.delete()
                audio.save()
                print(f"Cleared tags: {path}")
            except Exception as e:
                print(f"Error clearing MP3 tags for {path}: {e}")

        # M4A files: remove MP4 tags
        elif isinstance(audio, MP4):
            try:
                audio.tags.clear()
                audio.save()
                print(f"Cleared tags: {path}")
            except Exception as e:
                print(f"Error clearing MP4 tags for {path}: {e}")

        else:
            # Generic remove all tags
            audio.delete()
            audio.save()
            print(f"Cleared tags (generic): {path}")

    except ID3NoHeaderError:
        # No ID3 header to remove
        print(f"No ID3 header found for {path}")
    except Exception as e:
        print(f"Failed to process {path}: {e}")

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

    print("Done clearing metadata for all audio files.")
