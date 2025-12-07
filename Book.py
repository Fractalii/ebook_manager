import os

class Book:
    def __init__(self, book_path):
        self.format = os.path.basename(book_path).split(".")[-1]
        if self.format == "zip":
            format2 = os.path.basename(book_path).split(".")[-2]
            if format2 == "fb2":
                self.format = "fb2.zip"
        self.name = os.path.basename(book_path).replace("." + self.format, "")
        self.filename = os.path.basename(book_path)
