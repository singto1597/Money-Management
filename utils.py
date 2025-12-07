# ไฟล์ utils.py
import customtkinter as ctk

def enable_scroll(widget, scrollable_frame):
    """
    ฟังก์ชันบังคับให้ Widget (และลูกหลานของมัน) สามารถใช้เมาส์ Scroll ได้
    """
    def _on_scroll(event):
        try:
            # คำสั่งเลื่อน Scrollbar ของ CTkScrollableFrame
            if event.num == 4: # Linux Scroll Up
                scrollable_frame._parent_canvas.yview_scroll(-1, "units")
            elif event.num == 5: # Linux Scroll Down
                scrollable_frame._parent_canvas.yview_scroll(1, "units")
            elif event.delta: # Windows/Mac Scroll
                scrollable_frame._parent_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        except Exception:
            pass

    # ผูก Event การหมุนเมาส์
    # Linux ใช้ Button-4/5, Windows ใช้ MouseWheel
    widget.bind("<Button-4>", _on_scroll)
    widget.bind("<Button-5>", _on_scroll)
    widget.bind("<MouseWheel>", _on_scroll)

    # วนลูปทำให้ลูกหลานของ Widget นี้ (เช่น Label ใน Frame) Scroll ได้ด้วย
    for child in widget.winfo_children():
        enable_scroll(child, scrollable_frame)