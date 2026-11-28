import streamlit as st
import pandas as pd
from datetime import datetime
from io import BytesIO
from html import escape
import os

from reportlab.lib import colors
from reportlab.lib.pagesizes import A5
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# =========================================================
# CẤU HÌNH
# =========================================================
st.set_page_config(
    page_title="Milk Tea POS - Tính tiền",
    page_icon="🧋",
    layout="wide"
)

SHOP_NAME = "MILK TEA HOUSE"
SHOP_ADDRESS = "Địa chỉ: ........................................"
SHOP_PHONE = "Điện thoại: ...................................."

# Dán URL ảnh trực tiếp vào image_url.
# Google Images: mở ảnh gốc -> chuột phải -> Sao chép địa chỉ hình ảnh.
# Không dùng URL trang kết quả tìm kiếm Google Images.
MENU = {
    "Trà sữa truyền thống": {
        "price": 30000,
        "image_url": "https://images.unsplash.com/photo-1558857563-b371033873b8?w=700"
    },
    "Trà sữa matcha": {
        "price": 35000,
        "image_url": "https://images.unsplash.com/photo-1515823064-d6e0c04616a7?w=700"
    },
    "Trà sữa socola": {
        "price": 35000,
        "image_url": "https://images.unsplash.com/photo-1541658016709-82535e94bc69?w=700"
    },
    "Trà đào": {
        "price": 30000,
        "image_url": "https://images.unsplash.com/photo-1556679343-c7306c1976bc?w=700"
    },
    "Trà vải": {
        "price": 30000,
        "image_url": "https://images.unsplash.com/photo-1544145945-f90425340c7e?w=700"
    },
    "Trà ô long": {
        "price": 28000,
        "image_url": "https://images.unsplash.com/photo-1576092768241-dec231879fc3?w=700"
    },
}

SIZE_EXTRA = {"M": 0, "L": 5000, "XL": 10000}
TOPPINGS = {
    "Không topping": 0,
    "Trân châu đen": 5000,
    "Trân châu trắng": 7000,
    "Thạch trái cây": 7000,
    "Pudding trứng": 8000,
    "Kem cheese": 10000,
}

# =========================================================
# SESSION STATE
# =========================================================
if "cart" not in st.session_state:
    st.session_state.cart = []
if "last_bill" not in st.session_state:
    st.session_state.last_bill = None
if "bill_counter" not in st.session_state:
    st.session_state.bill_counter = 1

# =========================================================
# HÀM TIỆN ÍCH
# =========================================================
def money(value):
    return f"{int(value):,}".replace(",", ".") + " đ"

def add_item(name, size, topping, sugar, ice, quantity, note):
    base = MENU[name]["price"]
    unit_price = base + SIZE_EXTRA[size] + TOPPINGS[topping]
    st.session_state.cart.append({
        "Tên món": name,
        "Size": size,
        "Topping": topping,
        "Đường": f"{sugar}%",
        "Đá": f"{ice}%",
        "Số lượng": int(quantity),
        "Đơn giá": int(unit_price),
        "Thành tiền": int(unit_price * quantity),
        "Ghi chú": note.strip()
    })

def find_vietnamese_font():
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None

def create_pdf(bill):
    buffer = BytesIO()
doc = SimpleDocTemplate(
        buffer,
        pagesize=A5,
        rightMargin=28,
        leftMargin=28,
        topMargin=24,
        bottomMargin=24
    )

    font_path = find_vietnamese_font()
    font_name = "Helvetica"
    if font_path:
        try:
            pdfmetrics.registerFont(TTFont("Vietnamese", font_path))
            font_name = "Vietnamese"
        except Exception:
            pass

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ShopTitle", parent=styles["Title"], fontName=font_name,
        fontSize=16, leading=20, alignment=TA_CENTER, spaceAfter=4
    )
    center_style = ParagraphStyle(
        "Center", parent=styles["Normal"], fontName=font_name,
        fontSize=8, leading=11, alignment=TA_CENTER
    )
    normal_style = ParagraphStyle(
        "NormalVN", parent=styles["Normal"], fontName=font_name,
        fontSize=8, leading=11
    )
    total_style = ParagraphStyle(
        "Total", parent=styles["Normal"], fontName=font_name,
        fontSize=11, leading=14, alignment=TA_RIGHT
    )

    story = [
        Paragraph(escape(bill["shop_name"]), title_style),
        Paragraph(escape(bill["shop_address"]), center_style),
        Paragraph(escape(bill["shop_phone"]), center_style),
        Spacer(1, 10),
        Paragraph("<b>HÓA ĐƠN THANH TOÁN</b>", center_style),
        Spacer(1, 5),
        Paragraph(f"Mã hóa đơn: {escape(bill['code'])}", normal_style),
        Paragraph(f"Thời gian: {escape(bill['time'])}", normal_style),
        Paragraph(f"Khách hàng: {escape(bill['customer'])}", normal_style),
        Spacer(1, 8),
    ]

    data = [["Món / tùy chọn", "SL", "Thành tiền"]]
    for item in bill["items"]:
        detail = (
            f"{item['Tên món']} - Size {item['Size']}<br/>"
            f"{item['Topping']} | Đường {item['Đường']} | Đá {item['Đá']}"
        )
        if item["Ghi chú"]:
            detail += f"<br/>Ghi chú: {escape(item['Ghi chú'])}"
        data.append([
            Paragraph(detail, normal_style),
            str(item["Số lượng"]),
            money(item["Thành tiền"])
        ])

    table = Table(data, colWidths=[220, 28, 75], repeatRows=1)
    table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), font_name),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EFE6DD")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#49372B")),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D8CEC5")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN", (1, 1), (1, -1), "CENTER"),
        ("ALIGN", (2, 1), (2, -1), "RIGHT"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.extend([
        table,
        Spacer(1, 10),
        Paragraph(f"Tạm tính: {money(bill['subtotal'])}", total_style),
        Paragraph(f"Giảm giá: {money(bill['discount'])}", total_style),
        Paragraph(f"<b>TỔNG THANH TOÁN: {money(bill['total'])}</b>", total_style),
        Spacer(1, 14),
        Paragraph("Cảm ơn quý khách và hẹn gặp lại!", center_style),
    ])
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

def create_printable_html(bill):
    rows = ""
    for item in bill["items"]:
        rows += f"""
        <tr>
          <td>{escape(item['Tên món'])}<br>
          <small>Size {escape(item['Size'])} · {escape(item['Topping'])}<br>
          Đường {escape(item['Đường'])} · Đá {escape(item['Đá'])}</small></td>
          <td style="text-align:center">{item['Số lượng']}</td>
          <td style="text-align:right">{money(item['Thành tiền'])}</td>
        </tr>"""
    return f"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8">
<title>Hóa đơn {escape(bill['code'])}</title>
<style>
body{{font-family:Arial,sans-serif;max-width:420px;margin:20px auto;color:#222}}
h2,p{{text-align:center;margin:5px}}
table{{width:100%;border-collapse:collapse;margin-top:18px}}
th,td{{border-bottom:1px solid #ddd;padding:8px 4px;text-align:left;vertical-align:top}}
th{{background:#f4eee8}} .right{{text-align:right}} .total{{font-size:19px;font-weight:bold}}
small{{color:#555}} .print{{margin-top:18px;padding:10px 18px}}
@media print{{.print{{display:none}} body{{margin:0 auto}}}}
</style></head><body>
<h2>{escape(bill['shop_name'])}</h2>
<p>{escape(bill['shop_address'])}</p><p>{escape(bill['shop_phone'])}</p>
<hr><h3 style="text-align:center">HÓA ĐƠN THANH TOÁN</h3>
<p>Mã: {escape(bill['code'])}</p><p>{escape(bill['time'])}</p>
<p>Khách hàng: {escape(bill['customer'])}</p>
<table><thead><tr><th>Món</th><th>SL</th><th class="right">Tiền</th></tr></thead>
<tbody>{rows}</tbody></table>
<p class="right">Tạm tính: {money(bill['subtotal'])}</p>
<p class="right">Giảm giá: {money(bill['discount'])}</p>
<p class="right total">TỔNG: {money(bill['total'])}</p>
<hr><p>Cảm ơn quý khách và hẹn gặp lại!</p>
<button class="print" onclick="window.print()">In hóa đơn</button>
</body></html>"""

# =========================================================
# GIAO DIỆN
# =========================================================
st.markdown("""
<style>
.stApp {background-color: #FFFDF9;}
h1, h2, h3 {color: #543D2E;}
div[data-testid="stMetric"] {
    background: #F5EDE5; padding: 14px; border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

st.title("🧋 MILK TEA HOUSE")
st.caption("Hệ thống gọi món · tính tiền · xuất hóa đơn")

with st.sidebar:
    st.header("⚙️ Thông tin cửa hàng")
    shop_name = st.text_input("Tên quán", SHOP_NAME)
    shop_address = st.text_input("Địa chỉ", SHOP_ADDRESS)
    shop_phone = st.text_input("Điện thoại", SHOP_PHONE)
    st.divider()
    page = st.radio(
        "Điều hướng",
        ["Bán hàng", "Hóa đơn gần nhất", "Cài đặt hình ảnh"]
    )

# =========================================================
# BÁN HÀNG
# =========================================================
if page == "Bán hàng":
    st.subheader("1. Chọn thức uống")

    product_cols = st.columns(3)
    product_names = list(MENU.keys())
    for idx, name in enumerate(product_names):
        with product_cols[idx % 3]:
            st.image(MENU[name]["image_url"], use_container_width=True)
            st.markdown(f"**{name}**")
            st.write(money(MENU[name]["price"]))

    st.divider()
    st.subheader("2. Tùy chỉnh món")

    with st.form("add_to_cart_form", clear_on_submit=False):
        customer = st.text_input("Tên khách hàng", value="Khách lẻ")
        c1, c2 = st.columns(2)
        with c1:
            drink = st.selectbox("Loại nước", product_names)
            size = st.selectbox("Size", list(SIZE_EXTRA.keys()))
            topping = st.selectbox("Topping", list(TOPPINGS.keys()))
        with c2:
            sugar = st.select_slider(
                "Đường (%)", options=[0, 25, 50, 75, 100], value=100
            )
            ice = st.select_slider(
                "Đá (%)", options=[0, 25, 50, 75, 100], value=100
            )
            quantity = st.number_input(
                "Số lượng", min_value=1, max_value=50, value=1, step=1
            )
        note = st.text_input("Ghi chú (nếu có)")
        add_clicked = st.form_submit_button(
            "➕ THÊM VÀO GIỎ", type="primary", use_container_width=True
        )

        if add_clicked:
            add_item(
                drink, size, topping, sugar, ice, quantity, note
            )
            st.session_state.current_customer = customer.strip() or "Khách lẻ"
            st.success(f"Đã thêm {quantity} × {drink} vào giỏ hàng.")

    st.divider()
    st.subheader("3. Giỏ hàng")                    "time": now.strftime("%d/%m/%Y %H:%M:%S"),
                    "customer": st.session_state.get("current_customer", "Khách lẻ"),
                    "shop_name": shop_name,
                    "shop_address": shop_address,
                    "shop_phone": shop_phone,
                    "items": [dict(x) for x in st.session_state.cart],
                    "subtotal": subtotal,
                    "discount": discount,
                    "total": total,
                }
                st.session_state.last_bill = bill
                st.session_state.bill_counter += 1
                st.session_state.cart = []
                st.success("Đã tạo hóa đơn. Mở mục 'Hóa đơn gần nhất' để tải hoặc in.")
                st.rerun()
        with b2:
            if st.button("🗑️ XÓA GIỎ HÀNG", use_container_width=True):
                st.session_state.cart = []
                st.rerun()
    else:
        st.info("Chưa có món trong giỏ hàng. Hãy chọn đồ uống ở phía trên.")

# =========================================================
# HÓA ĐƠN GẦN NHẤT
# =========================================================
elif page == "Hóa đơn gần nhất":
    st.subheader("🧾 Hóa đơn gần nhất")
    bill = st.session_state.last_bill
    if bill:
        st.markdown(f"**{bill['shop_name']}**")
        st.write(f"Mã hóa đơn: {bill['code']} · {bill['time']}")
        st.write(f"Khách hàng: {bill['customer']}")
        st.dataframe(pd.DataFrame(bill["items"]), use_container_width=True,
                     hide_index=True)
        st.metric("TỔNG THANH TOÁN", money(bill["total"]))

        pdf_bytes = create_pdf(bill)
        st.download_button(
            "📄 TẢI HÓA ĐƠN PDF",
            data=pdf_bytes,
            file_name=f"{bill['code']}.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True
        )

        html_bill = create_printable_html(bill)
        st.download_button(
            "🖨️ TẢI HÓA ĐƠN HTML ĐỂ IN",
            data=html_bill.encode("utf-8"),
            file_name=f"{bill['code']}.html",
            mime="text/html",
            use_container_width=True
        )
        st.caption(
            "Mở file HTML bằng trình duyệt rồi nhấn 'In hóa đơn' "
            "hoặc Ctrl/Cmd + P để chọn máy in."
        )
    else:
        st.info("Chưa có hóa đơn. Hãy tạo đơn hàng và thanh toán trước.")

# =========================================================
# CÀI ĐẶT ẢNH
# =========================================================
elif page == "Cài đặt hình ảnh":
    st.subheader("🖼️ Cài đặt hình ảnh sản phẩm")
    st.write(
        "Bạn có thể thay ảnh mẫu bằng đường dẫn ảnh trực tiếp lấy từ Google Images. "
        "Mở Google Images, chọn ảnh, mở ảnh gốc trong tab mới rồi sao chép địa chỉ ảnh."
    )
    st.warning(
        "Hãy dùng URL trực tiếp kết thúc bằng .jpg, .png hoặc .webp nếu có. "
        "Không dán URL trang tìm kiếm Google hoặc URL trang web chứa ảnh."
    )

    for name, details in MENU.items():
        with st.expander(name):
            new_url = st.text_input(
                f"URL hình ảnh - {name}",
                value=details["image_url"],
                key=f"image_{name}"
            )
            if new_url.strip():
                st.image(new_url.strip(), width=220)
                st.code(f'"{name}": {{\n    "price": {details["price"]},\n    "image_url": "{new_url.strip()}"\n}}', language="python")
    st.caption(
        "Sao chép đoạn cấu hình đã chỉnh sửa và thay thế mục tương ứng trong biến MENU "
        "ở đầu file app.py để lưu ảnh cố định."
    )

st.divider()
st.caption("Milk Tea POS · Bản demo Streamlit. Dữ liệu giỏ hàng/hóa đơn lưu trong phiên chạy.")
