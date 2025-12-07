import shutil
from file_functions import *
from Book import *
from config import *


book_adress = input("Введите адрес файла: ")
#book_adress = 'C:\\Users\\Fractalis\\Desktop\\Dragon Keeper - Robin Hobb.epub'

book = Book(book_adress)

shutil.copy2(book_adress, "tempfiles/" + os.path.basename(book_adress))

if book.format == "epub" or book.format == "fb2.zip":
    extract(book)

if remove_extra_text_style or justify_text or remove_body_style:
    remove_text_style(book, remove_extra_text_style, justify_text, remove_body_style)

if compress_images or try_convert_to_jpeg:
    do_compress_images(book, try_convert_to_jpeg, compress_images, compress_by_size, compress_width, compress_height, compress_weight)

pack(book)

input()