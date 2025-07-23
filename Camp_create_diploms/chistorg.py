import os
import sys
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from openpyxl import load_workbook

BASE_DIR = Path(__file__).resolve().parent
print(BASE_DIR)

# Директория для сохранения билетов
PDF_TICKET_DIRECTORY = os.path.join(BASE_DIR, 'created')
A4 = (818, 1158)
MULTIPLY = 0.33

# Шаблон на фоне (путь через Path)
TEMPLATE_JPG = os.path.join(BASE_DIR, 'templates', 'Макет_грамота_чисторг_2_смена_2025_818x1158.jpg')

# Шрифты (путь через Path)
FONT_PATH_REGULAR = os.path.join(BASE_DIR, 'fonts', 'DejaVuSans.ttf')
FONT_PATH_BOLD = os.path.join(BASE_DIR, 'fonts', 'DejaVuSans-Bold.ttf')


def draw_centered_string(p, x_center, y, text, font_name, font_size, color_rgb):
    p.setFont(font_name, font_size)
    text_width = p.stringWidth(text, font_name, font_size)
    p.setFillColorRGB(*color_rgb)
    p.drawString(x_center - text_width / 2, y, text)


def read_excel_data(file_path: str):
    wb = load_workbook(file_path)
    sheet = wb.active
    data = []

    # Пропускаем заголовок (первая строка), читаем начиная со второй
    for row in sheet.iter_rows(min_row=2, values_only=True):
        if row[0] is None or row[1] is None:
            continue  # пропускаем пустые строки
        squad_number = str(row[0])
        full_name = str(row[1])
        data.append((squad_number, full_name))

    return data


# Функция для генерации общего PDF
def generate_pdf_from_excel(excel_path: str, filename: str):
    if not os.path.exists(PDF_TICKET_DIRECTORY):
        os.makedirs(PDF_TICKET_DIRECTORY)

    file_path = os.path.join(PDF_TICKET_DIRECTORY, filename)

    # Регистрация шрифтов
    pdfmetrics.registerFont(TTFont('DejaVuSans', FONT_PATH_REGULAR))
    pdfmetrics.registerFont(TTFont('DejaVuSans-Bold', FONT_PATH_BOLD))

    # Чтение данных из Excel
    entries = read_excel_data(excel_path)

    p = canvas.Canvas(file_path, pagesize=A4)
    width, height = A4
    template_image = ImageReader(TEMPLATE_JPG)

    for squad_number, full_name in entries:
        # Рисуем фон
        p.drawImage(template_image, 0, 0, width=width, height=height, mask='auto')
        # Номер отряда
        draw_centered_string(p, 1655 * MULTIPLY, 1760 * MULTIPLY, squad_number, "DejaVuSans-Bold", 44, (0 / 255, 145 / 255, 188 / 255))
        # ФИО
        draw_centered_string(p, 1240 * MULTIPLY, 1328 * MULTIPLY, full_name, "DejaVuSans-Bold", 26, (0, 0, 0))
        p.showPage()  # Переход на новую страницу

    p.save()
    print(f"Общий PDF создан: {file_path}")
    return file_path


if __name__ == "__main__":
    # Укажи путь к Excel-файлу как аргумент
    excel_file = sys.argv[1]
    out_filename = sys.argv[2]
    result = generate_pdf_from_excel(excel_file, out_filename)
