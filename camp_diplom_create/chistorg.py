import os
import sys
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from openpyxl import load_workbook


# Директория для сохранения билетов
TICKET_DIRECTORY = Path('created')
A4 = (818, 1158)
MULTIPLY = 0.33


def draw_centered_string(p, x_center, y, text, font_name, font_size, colorRGB):
    p.setFont(font_name, font_size)
    text_width = p.stringWidth(text, font_name, font_size)
    p.setFillColorRGB(*colorRGB)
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
def generate_pdf_from_excel(excel_path: str, out_filename: str):
    if not os.path.exists(TICKET_DIRECTORY):
        os.makedirs(TICKET_DIRECTORY)

    file_path = os.path.join(TICKET_DIRECTORY, out_filename)

    # Регистрация шрифтов
    font_path_regular = os.path.join('fonts', 'DejaVuSans.ttf')
    font_path_bold = os.path.join('fonts', 'DejaVuSans-Bold.ttf')
    pdfmetrics.registerFont(TTFont('DejaVuSans', font_path_regular))
    pdfmetrics.registerFont(TTFont('DejaVuSans-Bold', font_path_bold))

    # Чтение данных из Excel
    entries = read_excel_data(excel_path)

    p = canvas.Canvas(file_path, pagesize=A4)
    width, height = A4
    template_image = ImageReader(os.path.join('templates', 'Макет_грамота_чисторг_818x1158.jpg'))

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
    # Укажи путь к Excel-файлу (можно передавать как аргумент или прописать напрямую)
    excel_file = sys.argv[1]
    out_filename = sys.argv[2]
    result = generate_pdf_from_excel(excel_file, out_filename)

