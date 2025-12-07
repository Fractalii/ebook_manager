import base64
import io
import os
import shutil
from bs4 import BeautifulSoup
import css_parser as cssutils
from PIL import Image
from lxml import etree

def extract(book):
    if book.format == "epub":
        os.rename("tempfiles/" + book.filename, "tempfiles/" + book.name + ".zip")
        shutil.unpack_archive("tempfiles/" + book.name + ".zip", "tempfiles/" + book.name)
        #os.rename("tempfiles/" + book.name + ".zip", "tempfiles/" + book.filename)
        os.remove("tempfiles/" + book.name + ".zip")
    else:
        shutil.unpack_archive("tempfiles/" + book.filename, 'tempfiles')
        book.format = "fb2"
        os.remove("tempfiles/" + book.filename)
        book.filename = book.filename.replace("fb2.zip", "fb2")

def remove_text_style(book, text, just, rbody):
    if book.format == "epub":
        class_names = find_main_classes(book)
        for root, dirs, files in os.walk("tempfiles/" + book.name):
            for file in files:

                if file.endswith(".css"):
                    style = cssutils.parseFile(os.path.join(root, file))
                    body = None
                    for rule in style:
                        if not isinstance(rule, cssutils.css.CSSStyleRule):
                            continue
                        if rule.selectorText == "body" and rbody:
                            print("боди записан")
                            body = rule
                        for x in class_names:
                            if "." + x + "!*!" in "!*!".join(rule.selectorText.split()) + "!*!" or (x == "None" and rule.selectorText == "p"):
                                print(rule.selectorText)
                                print("Найдено правило")
                                if text:
                                    print("Стили удалены")
                                    rule.style.removeProperty("font-size")
                                    rule.style.removeProperty("font-weight")
                                    rule.style.removeProperty("line-height")
                                if just:
                                    print("Текст выровнен")
                                    rule.style.setProperty("text-align", value="justify")

                    if body:
                        style.deleteRule(body)
                        print("Теперь боди удалѐн")
                        body = None
                    with open(os.path.join(root, file), "w") as new_style:
                        new_style.write(style.cssText.decode('UTF-8'))

def find_main_classes(book):
    class_dict = {'None': 0}
    file_counter = 0
    for root, dirs, files in os.walk("tempfiles/" + book.name):
        for file in files:
            if file.endswith((".xhtml", ".html", ".htm")):
                with open(os.path.join(root, file), encoding='utf-8') as book_text:
                    src = book_text.read()
                soup = BeautifulSoup(src, "lxml")
                strings = soup.find_all("p")
                if len(strings) > 1:
                    file_counter += 1
                for string in strings:
                    try:
                        for clas in string['class']:
                            if clas not in class_dict.keys():
                                class_dict[clas] = 1
                            else:
                                class_dict[clas] += 1
                    except:
                        class_dict['None'] += 1
    class_names = []
    if file_counter > 30:
        file_counter -= 4
    for i in class_dict:
        if class_dict[i] >= file_counter - 1:
            class_names.append(i)
    print(file_counter)
    print(class_names)
    print(class_dict)
    return class_names

def png_jpeg(im):
    old_im = im
    old_data = io.BytesIO()
    im.save(old_data, im.format)
    print(im.mode)
    try:
        jpg_im = io.BytesIO()
        if im.mode == "P":
            im = im.convert('RGBA')
        if im.mode == "RGBA":
            new_image = Image.new("RGBA", im.size, "WHITE")
            new_image.paste(im, (0, 0), im)
            im = new_image
            im = im.convert('RGB')
        else:
            im = im.convert('RGB')
        im.save(jpg_im, format='jpeg')
        im_data = jpg_im.getvalue()
        im = Image.open(io.BytesIO(im_data))
        if jpg_im.tell() > old_data.tell():
            return old_im
        return im
    except Exception:
        print("Проблема при конвертации в jpg", old_im.mode)
        import traceback
        traceback.print_exc()
        return old_im

def resize(im, w, h):
    width, height = im.size
    forma = im.format
    if width > w or height > h:
        # percent1 = w / width
        # percent2 = h / height
        # percent = (percent1, percent2)[percent1 > percent2] # ШОК
        # print(percent)
        # width = int(width * percent)
        # height = int(height * percent)
        width1 = width
        height1 = height
        i = 1
        while width1 > w or height1 > h:
            i += 1
            width1 = int(width / i)
            height1 = int(height / i)
        print("Множитель компрессии:", i)
        im = im.resize((width1, height1), Image.LANCZOS)
        im.format = forma
        print("Вроде ресайз")
    return im


def get_im_data(im):
    im_data = io.BytesIO()
    im.save(im_data, im.format)
    im_data = im_data.getvalue()
    return im_data

def do_compress_images(book, jpg, compr, size, w, h, wei):
    if book.format == "fb2":
        file = open("tempfiles/" + book.filename, encoding='utf8')
        file_xml = etree.XML(file.read().encode())
        binaries = file_xml.xpath("//*[local-name()='binary']")
        for binary in binaries:
            im_data = base64.b64decode(binary.text.encode())
            im = Image.open(io.BytesIO(im_data))
            print(im.format)
            content_type = binary.attrib['content-type']
            if jpg and im.format == 'PNG':
                im = png_jpeg(im)
                content_type = 'image/' + im.format.lower()
                im_data = get_im_data(im)
                print(content_type, "чѐта вот")
            if compr:
                if size:
                    im = resize(im, w, h)
                    im_data = get_im_data(im)
                else:
                    pass
            binary.attrib['content-type'] = content_type
            binary.text = base64.b64encode(im_data)
        file.close()
        tree = etree.ElementTree(file_xml)
        tree.write("tempfiles/" + book.filename, xml_declaration=True, encoding='utf-8')
        print("бляу")

    elif book.format == "epub":
        for root, dirs, files in os.walk("tempfiles/" + book.name):
            for file in files:
                if file.endswith((".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".gif")):
                    im = Image.open(os.path.join(root, file))
                    if jpg and im.format == 'PNG':
                        im = png_jpeg(im)
                    if compr:
                        if size:
                            im = resize(im, w, h)
                        else:
                            pass
                    im.save(os.path.join(root, file), im.format)


def pack(book):
    if book.format == "epub":
        shutil.make_archive("tempfiles/" + book.name, format='zip', root_dir="tempfiles/"+book.name)
        os.rename("tempfiles/" + book.name + ".zip", "tempfiles/" + book.filename)
        shutil.rmtree("tempfiles/" + book.name)
    else:
        shutil.make_archive("tempfiles/" + book.filename, 'zip', "tempfiles", book.filename)
        os.remove("tempfiles/" + book.name + ".fb2")
