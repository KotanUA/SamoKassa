import barcode
from barcode.writer import ImageWriter

# Переименовали аргумент в barcode_value
def barcode_gen(barcode_value):
    # Теперь модуль barcode вызывается корректно
    code_class = barcode.get_barcode_class('code128')
    
    # Передаем переименованную переменную
    generated_barcode = code_class(f"{barcode_value}", writer=ImageWriter())

    filename = generated_barcode.save(f'barcode_{barcode_value}')
    print(f'Штрихкод сохранен в файл: {filename}')
    return filename
