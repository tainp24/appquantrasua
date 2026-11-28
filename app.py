import streamlit as st
import pandas as pd
from datetime import datetime

# Cấu hình trang ứng dụng
st.set_page_config(
    page_title="Hệ Thống Tính Tiền Quán Trà Sữa",
    page_icon="🧋",
    layout="wide"
)

# Khởi tạo session state lưu trữ giỏ hàng và số hóa đơn
if 'cart' not in st.session_state:
    st.session_state.cart = []
if 'bill_number' not in st.session_state:
    st.session_state.bill_number = 1001

# Danh mục thực đơn & đường liên kết hình ảnh trực tuyến chuẩn món
MENU = {
    "Trà Sữa Truyền Thống": {
        "price": 30000,
        "image": "https://experiences.alma-resort.com/wp-content/uploads/cuisine/in-room/drink-menu/traditional-milk-tea.webp"
    },
    "Trà Sữa Trân Châu Đường Đen": {
        "price": 38000,
        "image": "https://images.unsplash.com/photo-1595981267035-7b04ca84a82d?w=600&auto=format&fit=crop"
    },
    "Trà Đào Cam Sả": {
        "price": 35000,
        "image": "https://images.unsplash.com/photo-1513558161293-cdaf765ed2fd?w=600&auto=format&fit=crop"
    },
    "Matcha Latte Đậu Đỏ": {
        "price": 42000,
        "image": "https://images.unsplash.com/photo-1576092768241-dec231879fc3?w=600&auto=format&fit=crop"
    },
    "Trà Vải Nhiệt Đới": {
        "price": 37000,
        "image": "https://images.unsplash.com/photo-1556679343-c7306c1976bc?w=600&auto=format&fit=crop"
    }
}

SIZES = {
    "Size S": 0,
    "Size M (+5,000đ)": 5000,
    "Size L (+10,000đ)": 10000
}

TOPPINGS = {
    "Trân châu đen (+5.000đ)": 5000,
    "Trân châu trắng (+7.000đ)": 7000,
    "Pudding trứng (+8.000đ)": 8000,
    "Kem Cheese (+10.000đ)": 10000,
    "Thạch dừa (+5.000đ)": 5000
}

SUGAR_LEVELS = ["100% (Chuẩn)", "70%", "50%", "30%", "0% (Không đường)"]
ICE_LEVELS = ["100% (Chuẩn)", "70%", "50%", "30%", "0% (Không đá)"]

# Giao diện chính
st.title("🧋 Hệ Thống Quản Lý & Tính Tiền Quán Trà Sữa")
st.markdown("---")

col_menu, col_bill = st.columns([3, 2])

# ----- CỘT TRÁI: THỰC ĐƠN VÀ TÙY CHỌN -----
with col_menu:
    st.subheader("📋 Chọn Món & Tùy Chọn")
    
    drink_name = st.selectbox("Chọn loại nước:", list(MENU.keys()))
    selected_drink = MENU[drink_name]
    
    # Hiển thị hình ảnh nước uống tương ứng
    st.image(
        selected_drink["image"], 
        caption=f"{drink_name} - Giá gốc: {selected_drink['price']:,} VNĐ", 
        use_container_width=True
    )
    
    col_opt1, col_opt2 = st.columns(2)
    with col_opt1:
        size_choice = st.selectbox("Size:", list(SIZES.keys()))
        sugar_choice = st.selectbox("Mức đường (%):", SUGAR_LEVELS)
        quantity = st.number_input("Số lượng:", min_value=1, value=1, step=1)
        
    with col_opt2:
        ice_choice = st.selectbox("Mức đá (%):", ICE_LEVELS)
        toppings_chosen = st.multiselect("Thêm Topping:", list(TOPPINGS.keys()))

    # Tính toán đơn giá từng ly
    base_price = selected_drink["price"]
    size_price = SIZES[size_choice]
    topping_price = sum(TOPPINGS[t] for t in toppings_chosen)
    
    unit_total = base_price + size_price + topping_price
    item_total = unit_total * quantity

    st.markdown(f"### **Thành tiền món:** `{item_total:,} VNĐ`")

    if st.button("➕ Thêm vào hóa đơn", type="primary", use_container_width=True):
        st.session_state.cart.append({
            "name": drink_name,
            "size": size_choice.split(" ")[1],
            "sugar": sugar_choice.split(" ")[0],
            "ice": ice_choice.split(" ")[0],
            "toppings": ", ".join([t.split(" (")[0] for t in toppings_chosen]) if toppings_chosen else "Không",
            "unit_price": unit_total,
            "quantity": quantity,
            "subtotal": item_total
        })
        st.toast(f"Đã thêm {quantity}x {drink_name} vào giỏ hàng!", icon="✅")

# ----- CỘT PHẢI: CHI TIẾT HÓA ĐƠN & IN BILL -----
with col_bill:
    st.subheader(f"🧾 Hóa Đơn Bán Hàng (#{st.session_state.bill_number})")
    
    if not st.session_state.cart:
        st.info("Chưa có món nào trong hóa đơn hiện tại.")
    else:
        df_cart = pd.DataFrame(st.session_state.cart)
        st.dataframe(
            df_cart[["name", "size", "toppings", "quantity", "subtotal"]],
            column_config={
                "name": "Tên món",
                "size": "Size",
                "toppings": "Topping",
                "quantity": "SL",
                "subtotal": "Thành tiền"
            },
            hide_index=True,
            use_container_width=True
        )

        total_bill = sum(item["subtotal"] for item in st.session_state.cart)
        st.markdown(f"## **TỔNG TIỀN: {total_bill:,} VNĐ**")

        if st.button("🗑️ Xóa hóa đơn làm lại", use_container_width=True):
            st.session_state.cart = []
            st.rerun()

        st.markdown("---")
        st.subheader("🖨️ Xuất File & Kết Nối Máy In")

        # 1. Tạo File Dạng Text cho máy in POS (Khổ 80mm)
        now_str = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        receipt_text = f"{'QUÁN TRÀ SỮA BOBBA TEA':^40}\n"
        receipt_text += f"{'Đ/c: 123 Đường ABC, Q.1, TP.HCM':^40}\n"
        receipt_text += f"{'SĐT: 0909 123 456':^40}\n"
        receipt_text += "=" * 40 + "\n"
        receipt_text += f"HÓA ĐƠN BÁN HÀNG - #{st.session_state.bill_number}\n"
        receipt_text += f"Thời gian: {now_str}\n"
        receipt_text += "-" * 40 + "\n"
        receipt_text += f"{'Tên món':<18}{'SL':<4}{'Đ.Giá':<8}{'T.Tiền':>10}\n"
        receipt_text += "-" * 40 + "\n"

        for item in st.session_state.cart:
            name_line = f"{item['name']} ({item['size']})"
            receipt_text += f"{name_line:<40}\n"
            receipt_text += f" + {item['sugar']} Đường | {item['ice']} Đá\n"
            if item['toppings'] != "Không":
                receipt_text += f" + Topping: {item['toppings']}\n"
            receipt_text += f"{'':<18}{item['quantity']:<4}{item['unit_price']:<8,}{item['subtotal']:>10,}\n"

        receipt_text += "=" * 40 + "\n"
        receipt_text += f"TỔNG CỘNG: {total_bill:>28,} VNĐ\n"
        receipt_text += "=" * 40 + "\n"
        receipt_text += f"{'Cảm ơn quý khách & Hẹn gặp lại!':^40}\n"

        # Nút xuất file hoá đơn (.txt)
        st.download_button(
            label="📥 Tải file Hóa Đơn (.txt) cho máy in POS",
            data=receipt_text,
            file_name=f"bill_{st.session_state.bill_number}.txt",
            mime="text/plain",
            use_container_width=True
        )

        # 2. Khung xem trước & Nút kích hoạt máy in trình duyệt
        st.markdown("#### Khung xem trước hóa đơn in:")
        receipt_html = f"""
        <div id="printableArea" style="font-family: monospace; width: 300px; padding: 12px; border: 1px dashed #333; background: #fff; margin: auto;">
            <h3 style="text-align: center; margin: 4px 0;">BOBBA TEA</h3>
            <p style="text-align: center; font-size: 11px; margin: 0;">Đơn hàng: #{st.session_state.bill_number}</p>
            <p style="text-align: center; font-size: 10px; margin: 0 0 8px 0;">{now_str}</p>
            <hr style="border-top: 1px dashed #000;">
            <table style="width: 100%; font-size: 11px; border-collapse: collapse;">
        """
        for item in st.session_state.cart:
            receipt_html += f"""
                <tr>
                    <td colspan="2"><b>{item['name']}</b> ({item['size']})</td>
                </tr>
                <tr style="font-size: 10px; color: #444;">
                    <td colspan="2">Đường: {item['sugar']} | Đá: {item['ice']}<br>Top: {item['toppings']}</td>
                </tr>
                <tr>
                    <td>{item['quantity']} x {item['unit_price']:,}đ</td>
                    <td style="text-align: right;">{item['subtotal']:,}đ</td>
                </tr>
                <tr><td colspan="2"><hr style="border-top: 1px dotted #ccc; margin: 2px 0;"></td></tr>
            """
        
        receipt_html += f"""
            </table>
            <hr style="border-top: 1px dashed #000;">
            <h3 style="text-align: right; margin: 6px 0;">Tổng: {total_bill:,} VNĐ</h3>
            <p style="text-align: center; font-size: 10px; margin-top: 10px;">Xin cảm ơn quý khách!</p>
        </div>
        <br>
        <button onclick="window.print()" style="width: 100%; padding: 10px; background-color: #28a745; color: white; border: none; border-radius: 5px; font-weight: bold; cursor: pointer;">
            🖨️ In Hóa Đơn Trực Tiếp
        </button>
        """

        st.components.v1.html(receipt_html, height=420, scrolling=True)

        if st.button("✅ Hoàn tất đơn hàng & Tạo bill mới", use_container_width=True):
            st.session_state.bill_number += 1
            st.session_state.cart = []
            st.success("Đã hoàn tất thanh toán!")
            st.rerun()
