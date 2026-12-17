import tkinter as tk
from tkinter import filedialog, messagebox

import cv2
import numpy as np
from PIL import Image, ImageTk


def find_page(image):
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    edges = cv2.Canny(cv2.GaussianBlur(gray, (5, 5), 0), 40, 130)
    contours, _ = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    for contour in sorted(contours, key=cv2.contourArea, reverse=True):
        if cv2.contourArea(contour) < gray.size * 0.1:
            break
        poly = cv2.approxPolyDP(contour, 0.02 * cv2.arcLength(contour, True), True)
        if len(poly) == 4 and cv2.isContourConvex(poly):
            return poly.reshape(4, 2)
    raise ValueError("Click the four page corners and scan again.")


def rectify(image, points):
    points = cv2.convexHull(np.float32(points)).reshape(-1, 2)
    if len(points) != 4:
        raise ValueError("Choose four distinct outer corners.")
    points = np.roll(points, -points.sum(axis=1).argmin(), axis=0)
    edges = np.linalg.norm(points - np.roll(points, -1, axis=0), axis=1)
    w, h = int(max(edges[::2])), int(max(edges[1::2]))
    if min(w, h) < 32:
        raise ValueError("Page too small.")
    dst = np.float32([[0, 0], [w-1, 0], [w-1, h-1], [0, h-1]])
    matrix = cv2.getPerspectiveTransform(points, dst)
    page = cv2.warpPerspective(image, matrix, (w, h))
    gray = cv2.cvtColor(page, cv2.COLOR_RGB2GRAY)
    return cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                 cv2.THRESH_BINARY, 31, 10)


class Scanner:
    def __init__(self, root):
        self.image = self.result = None
        self.points = []
        tools = tk.Frame(root)
        tools.pack(anchor="w")
        for text, action in [("Open", self.open), ("Scan", self.scan), ("Save", self.save)]:
            tk.Button(tools, text=text, command=action).pack(side="left")
        self.left, self.right = [tk.Canvas(root, width=440, height=520, bg="white")
                                 for _ in range(2)]
        for canvas in (self.left, self.right):
            canvas.pack(side="left", padx=3, pady=3)
        self.left.bind("<Button-1>", self.click)

    @staticmethod
    def preview(canvas, data):
        view = Image.fromarray(data)
        view.thumbnail((440, 520))
        canvas.delete("all")
        canvas.photo = ImageTk.PhotoImage(view)
        canvas.create_image(0, 0, image=canvas.photo, anchor="nw")

    def open(self):
        path = filedialog.askopenfilename()
        if not path:
            return
        try:
            with Image.open(path) as source:
                self.image = np.array(source.convert("RGB"))
        except OSError as error:
            messagebox.showerror("Open", str(error))
            return
        self.result = None
        self.points.clear()
        self.right.delete("all")
        self.preview(self.left, self.image)

    def click(self, event):
        if self.image is None:
            return
        w, h = self.left.photo.width(), self.left.photo.height()
        x, y = event.x, event.y
        if not (0 <= x < w and 0 <= y < h):
            return
        if len(self.points) == 4:
            self.points.clear()
            self.left.delete("corner")
        self.result = None
        self.right.delete("all")
        self.points.append((x*self.image.shape[1]/w, y*self.image.shape[0]/h))
        self.left.create_oval(x-4, y-4, x+4, y+4, fill="red", tags="corner")

    def scan(self):
        if self.image is None:
            return
        try:
            if 0 < len(self.points) < 4:
                raise ValueError("Select all four corners.")
            self.result = rectify(self.image, self.points or find_page(self.image))
            self.preview(self.right, self.result)
        except (ValueError, cv2.error) as error:
            messagebox.showwarning("Scan", str(error))

    def save(self):
        if self.result is None:
            return
        path = filedialog.asksaveasfilename(defaultextension=".png",
                                            filetypes=[("PNG", "*.png"), ("PDF", "*.pdf")])
        if path:
            try:
                Image.fromarray(self.result).save(path)
            except (OSError, ValueError) as error:
                messagebox.showerror("Save", str(error))


if __name__ == "__main__":
    window = tk.Tk()
    window.title("Document Scanner")
    Scanner(window)
    window.mainloop()
