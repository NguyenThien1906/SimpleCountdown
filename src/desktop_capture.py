from __future__ import annotations

import asyncio
import base64
import ctypes
import queue
import re
import struct
import sys
import threading
import tkinter as tk
import zlib
from ctypes import wintypes
from tkinter import messagebox, ttk


def _png_data(width: int, height: int, pixels: bytes) -> str:
    def chunk(kind: bytes, data: bytes) -> bytes:
        content = kind + data
        return (
            struct.pack(">I", len(data))
            + content
            + struct.pack(">I", zlib.crc32(content) & 0xFFFFFFFF)
        )

    compressor = zlib.compressobj()
    compressed = bytearray()
    row_size = width * 3
    for row in range(height):
        start = row * row_size
        compressed.extend(compressor.compress(b"\x00" + pixels[start : start + row_size]))
    compressed.extend(compressor.flush())
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", bytes(compressed))
        + chunk(b"IEND", b"")
    )
    return base64.b64encode(png).decode("ascii")


def _extract_numbers(text: str) -> str:
    return "\n".join(re.findall(r"[0-9]+", text))


async def _recognize_text(png_data: str) -> str:
    from winrt.windows.graphics.imaging import BitmapDecoder
    from winrt.windows.media.ocr import OcrEngine
    from winrt.windows.storage.streams import DataWriter, InMemoryRandomAccessStream

    stream = InMemoryRandomAccessStream()
    writer = DataWriter(stream)
    writer.write_bytes(base64.b64decode(png_data))
    await writer.store_async()
    await writer.flush_async()
    stream.seek(0)
    decoder = await BitmapDecoder.create_async(stream)
    bitmap = await decoder.get_software_bitmap_async()
    engine = OcrEngine.try_create_from_user_profile_languages()
    if engine is None:
        raise RuntimeError(
            "No Windows OCR language is installed for your user account. "
            "Install an OCR language pack in Windows Language settings."
        )
    result = await engine.recognize_async(bitmap)
    return _extract_numbers(result.text)


def _virtual_screen_bounds() -> tuple[int, int, int, int]:
    if sys.platform != "win32":
        raise OSError("Desktop region capture is only supported on Windows.")
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.GetSystemMetrics.argtypes = [ctypes.c_int]
    user32.GetSystemMetrics.restype = ctypes.c_int
    left, top = user32.GetSystemMetrics(76), user32.GetSystemMetrics(77)
    width, height = user32.GetSystemMetrics(78), user32.GetSystemMetrics(79)
    if width <= 0 or height <= 0:
        raise OSError(ctypes.get_last_error(), "Unable to determine desktop dimensions.")
    return left, top, width, height


def _set_per_monitor_dpi_awareness() -> ctypes.c_void_p:
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    set_context = user32.SetThreadDpiAwarenessContext
    set_context.argtypes = [ctypes.c_void_p]
    set_context.restype = ctypes.c_void_p
    previous_context = set_context(ctypes.c_void_p(-4))
    if not previous_context:
        raise OSError(ctypes.get_last_error(), "Unable to set desktop capture DPI awareness.")
    return previous_context


def _restore_dpi_awareness(previous_context: ctypes.c_void_p) -> None:
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.SetThreadDpiAwarenessContext.argtypes = [ctypes.c_void_p]
    user32.SetThreadDpiAwarenessContext.restype = ctypes.c_void_p
    if not user32.SetThreadDpiAwarenessContext(previous_context):
        raise OSError(ctypes.get_last_error(), "Unable to restore the previous DPI context.")


def _position_selector(
    selector: tk.Toplevel, left: int, top: int, width: int, height: int
) -> None:
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.SetWindowPos.argtypes = [
        wintypes.HWND,
        wintypes.HWND,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        wintypes.UINT,
    ]
    user32.SetWindowPos.restype = wintypes.BOOL
    selector.geometry(f"{width}x{height}+0+0")
    selector.update_idletasks()
    if not user32.SetWindowPos(
        selector.winfo_id(),
        wintypes.HWND(-1),
        left,
        top,
        width,
        height,
        0x0040 | 0x0020,
    ):
        raise OSError(ctypes.get_last_error(), "Unable to cover the full desktop.")


def _capture_screen(left: int, top: int, width: int, height: int) -> bytes:
    class BitmapInfoHeader(ctypes.Structure):
        _fields_ = [
            ("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG),
            ("biHeight", wintypes.LONG), ("biPlanes", wintypes.WORD),
            ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
            ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", wintypes.LONG),
            ("biYPelsPerMeter", wintypes.LONG), ("biClrUsed", wintypes.DWORD),
            ("biClrImportant", wintypes.DWORD),
        ]

    class RgbQuad(ctypes.Structure):
        _fields_ = [(name, wintypes.BYTE) for name in (
            "rgbBlue", "rgbGreen", "rgbRed", "rgbReserved"
        )]

    class BitmapInfo(ctypes.Structure):
        _fields_ = [("bmiHeader", BitmapInfoHeader), ("bmiColors", RgbQuad * 1)]

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)
    user32.GetDC.argtypes = [wintypes.HWND]
    user32.GetDC.restype = wintypes.HDC
    user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
    user32.ReleaseDC.restype = ctypes.c_int
    gdi32.CreateCompatibleDC.argtypes = [wintypes.HDC]
    gdi32.CreateCompatibleDC.restype = wintypes.HDC
    gdi32.CreateCompatibleBitmap.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int]
    gdi32.CreateCompatibleBitmap.restype = wintypes.HBITMAP
    gdi32.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
    gdi32.SelectObject.restype = wintypes.HGDIOBJ
    gdi32.BitBlt.argtypes = [
        wintypes.HDC, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
        wintypes.HDC, ctypes.c_int, ctypes.c_int, wintypes.DWORD,
    ]
    gdi32.BitBlt.restype = wintypes.BOOL
    gdi32.GetDIBits.argtypes = [
        wintypes.HDC, wintypes.HBITMAP, wintypes.UINT, wintypes.UINT,
        ctypes.c_void_p, ctypes.POINTER(BitmapInfo), wintypes.UINT,
    ]
    gdi32.GetDIBits.restype = ctypes.c_int
    gdi32.DeleteObject.argtypes = [wintypes.HGDIOBJ]
    gdi32.DeleteDC.argtypes = [wintypes.HDC]

    screen_dc = user32.GetDC(None)
    if not screen_dc:
        raise OSError(ctypes.get_last_error(), "Unable to access the desktop.")
    memory_dc = bitmap = previous_bitmap = None
    try:
        memory_dc = gdi32.CreateCompatibleDC(screen_dc)
        bitmap = gdi32.CreateCompatibleBitmap(screen_dc, width, height)
        if not memory_dc or not bitmap:
            raise OSError(ctypes.get_last_error(), "Unable to prepare desktop capture.")
        previous_bitmap = gdi32.SelectObject(memory_dc, bitmap)
        if not previous_bitmap or previous_bitmap == ctypes.c_void_p(-1).value:
            raise OSError(ctypes.get_last_error(), "Unable to prepare desktop capture.")
        if not gdi32.BitBlt(
            memory_dc, 0, 0, width, height, screen_dc, left, top,
            0x00CC0020 | 0x40000000,
        ):
            raise OSError(ctypes.get_last_error(), "Unable to capture the desktop.")
        gdi32.SelectObject(memory_dc, previous_bitmap)
        previous_bitmap = None

        bitmap_info = BitmapInfo()
        bitmap_info.bmiHeader = BitmapInfoHeader(
            ctypes.sizeof(BitmapInfoHeader), width, -height, 1, 32, 0, 0,
            0, 0, 0, 0,
        )
        pixels = ctypes.create_string_buffer(width * height * 4)
        rows = gdi32.GetDIBits(
            memory_dc, bitmap, 0, height, pixels, ctypes.byref(bitmap_info), 0
        )
        if rows != height:
            raise OSError(ctypes.get_last_error(), "Unable to read the desktop capture.")
        bgra = pixels.raw
        rgb = bytearray(width * height * 3)
        rgb[0::3], rgb[1::3], rgb[2::3] = bgra[2::4], bgra[1::4], bgra[0::4]
        return bytes(rgb)
    finally:
        if previous_bitmap:
            gdi32.SelectObject(memory_dc, previous_bitmap)
        if bitmap:
            gdi32.DeleteObject(bitmap)
        if memory_dc:
            gdi32.DeleteDC(memory_dc)
        user32.ReleaseDC(None, screen_dc)


def start_region_capture(root: tk.Tk) -> None:
    if sys.platform != "win32":
        messagebox.showerror(
            "Unable to capture desktop",
            "Desktop region capture is only supported on Windows.",
            parent=root,
        )
        return
    root.withdraw()
    root.update_idletasks()
    root.after(200, lambda: _begin_region_capture(root))


def _begin_region_capture(root: tk.Tk) -> None:
    previous_context = None
    try:
        previous_context = _set_per_monitor_dpi_awareness()
        left, top, width, height = _virtual_screen_bounds()
        pixels = _capture_screen(left, top, width, height)
    except OSError as error:
        if previous_context is not None:
            _restore_dpi_awareness(previous_context)
        root.deiconify()
        messagebox.showerror("Unable to capture desktop", str(error), parent=root)
        return

    selector = tk.Toplevel(root)
    selector.overrideredirect(True)
    selector.attributes("-topmost", True)
    try:
        _position_selector(selector, left, top, width, height)
    except OSError as error:
        selector.destroy()
        _restore_dpi_awareness(previous_context)
        root.deiconify()
        messagebox.showerror("Unable to cover desktop", str(error), parent=root)
        return
    canvas = tk.Canvas(
        selector, width=width, height=height, highlightthickness=0, cursor="crosshair"
    )
    canvas.pack(fill="both", expand=True)
    try:
        background = tk.PhotoImage(
            master=canvas, data=_png_data(width, height, pixels), format="PNG"
        )
    except tk.TclError as error:
        selector.destroy()
        _restore_dpi_awareness(previous_context)
        root.deiconify()
        messagebox.showerror("Unable to display desktop", str(error), parent=root)
        return
    canvas.create_image(0, 0, image=background, anchor="nw")
    canvas.create_rectangle(
        0, 0, width, 42, fill="#111827", stipple="gray50", outline=""
    )
    canvas.create_text(
        width // 2, 21, text="Drag to select a desktop region  |  Esc to cancel",
        fill="white", font=("Segoe UI", 12, "bold"),
    )
    selection: dict[str, int | None] = {"x": None, "y": None, "rectangle": None}

    def cancel(_event: object = None) -> None:
        selector.destroy()
        _restore_dpi_awareness(previous_context)
        root.deiconify()

    def begin_selection(event: tk.Event) -> None:
        selection["x"], selection["y"] = event.x, event.y
        if selection["rectangle"] is not None:
            canvas.delete(selection["rectangle"])
        selection["rectangle"] = canvas.create_rectangle(
            event.x, event.y, event.x, event.y, outline="#2563eb", width=2
        )

    def update_selection(event: tk.Event) -> None:
        if selection["rectangle"] is not None:
            canvas.coords(
                selection["rectangle"], selection["x"], selection["y"],
                event.x, event.y,
            )

    def finish_selection(event: tk.Event) -> None:
        start_x, start_y = selection["x"], selection["y"]
        if start_x is None or start_y is None:
            return
        x1, x2 = sorted((start_x, event.x))
        y1, y2 = sorted((start_y, event.y))
        crop_width, crop_height = x2 - x1, y2 - y1
        if crop_width < 2 or crop_height < 2:
            return
        crop = bytearray(crop_width * crop_height * 3)
        for row in range(crop_height):
            source = ((y1 + row) * width + x1) * 3
            target = row * crop_width * 3
            crop[target : target + crop_width * 3] = pixels[source : source + crop_width * 3]
        selector.destroy()
        _restore_dpi_awareness(previous_context)
        _show_capture(root, crop_width, crop_height, bytes(crop))

    selector.bind("<Escape>", cancel)
    selector.bind("<Button-3>", cancel)
    canvas.bind("<ButtonPress-1>", begin_selection)
    canvas.bind("<B1-Motion>", update_selection)
    canvas.bind("<ButtonRelease-1>", finish_selection)
    canvas.image = background
    selector.focus_force()


def _show_capture(root: tk.Tk, width: int, height: int, pixels: bytes) -> None:
    window = tk.Toplevel(root)
    window.title(f"Snapped image ({width} x {height})")
    window.configure(background="#f3f5f9")
    container = ttk.Frame(window, padding=8)
    container.grid(row=0, column=0, sticky="nsew")
    canvas = tk.Canvas(container, highlightthickness=0, background="#24292f")
    horizontal = ttk.Scrollbar(container, orient="horizontal", command=canvas.xview)
    vertical = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
    canvas.configure(xscrollcommand=horizontal.set, yscrollcommand=vertical.set)
    canvas.grid(row=0, column=0, sticky="nsew")
    vertical.grid(row=0, column=1, sticky="ns")
    horizontal.grid(row=1, column=0, sticky="ew")
    container.rowconfigure(0, weight=1)
    container.columnconfigure(0, weight=1)
    ocr_panel = ttk.LabelFrame(window, text="Detected numbers", padding=8)
    ocr_panel.grid(row=1, column=0, sticky="ew", padx=8, pady=(0, 8))
    ocr_panel.columnconfigure(0, weight=1)
    ocr_text = tk.Text(ocr_panel, height=5, wrap="word", state="disabled")
    ocr_scrollbar = ttk.Scrollbar(ocr_panel, command=ocr_text.yview)
    ocr_text.configure(yscrollcommand=ocr_scrollbar.set)
    ocr_text.grid(row=0, column=0, sticky="ew")
    ocr_scrollbar.grid(row=0, column=1, sticky="ns")
    window.rowconfigure(0, weight=1)
    window.rowconfigure(1, weight=0)
    window.columnconfigure(0, weight=1)
    png_data = _png_data(width, height, pixels)
    try:
        image = tk.PhotoImage(
            master=canvas, data=png_data, format="PNG"
        )
    except tk.TclError as error:
        window.destroy()
        root.deiconify()
        messagebox.showerror("Unable to display capture", str(error), parent=root)
        return
    canvas.create_image(0, 0, image=image, anchor="nw")
    canvas.configure(scrollregion=(0, 0, width, height))
    canvas.image = image
    max_width = max(320, root.winfo_screenwidth() - 120)
    max_height = max(360, root.winfo_screenheight() - 160)
    window.geometry(
        f"{min(width + 32, max_width)}x{min(height + 220, max_height)}"
    )
    root.deiconify()

    results: queue.Queue[tuple[bool, str]] = queue.Queue()

    def recognize() -> None:
        try:
            results.put((True, asyncio.run(_recognize_text(png_data))))
        except (ImportError, OSError, RuntimeError, ValueError) as error:
            results.put((False, str(error)))

    def show_text(success: bool, text: str) -> None:
        ocr_text.configure(state="normal")
        ocr_text.delete("1.0", "end")
        if success:
            ocr_text.insert("1.0", text or "No numbers detected.")
        else:
            ocr_text.insert("1.0", f"OCR unavailable: {text}")
        ocr_text.configure(state="disabled")

    after_id: str | None = None

    def poll_results() -> None:
        nonlocal after_id
        after_id = None
        try:
            success, text = results.get_nowait()
        except queue.Empty:
            after_id = window.after(100, poll_results)
        else:
            show_text(success, text)

    def close_window() -> None:
        if after_id is not None:
            window.after_cancel(after_id)
        window.destroy()

    ocr_text.configure(state="normal")
    ocr_text.insert("1.0", "Reading numbers...")
    ocr_text.configure(state="disabled")
    window.protocol("WM_DELETE_WINDOW", close_window)
    threading.Thread(target=recognize, daemon=True).start()
    after_id = window.after(100, poll_results)
