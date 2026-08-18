import streamlit as st
import pandas as pd
import os
import re
from datetime import datetime
from difflib import SequenceMatcher

st.set_page_config(page_title="Madina Pansar Kiosk & Billing", layout="wide")

CSV_FILE = "inventory.csv"
TOKEN_FILE = "token_counter.txt"
ORDERS_FILE = "orders.csv"

def get_next_token():
    if not os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "w") as f:
            f.write("100")
    with open(TOKEN_FILE, "r") as f:
        try:
            curr_token = int(f.read().strip())
        except:
            curr_token = 100
    next_token = curr_token + 1
    with open(TOKEN_FILE, "w") as f:
        f.write(str(next_token))
    return next_token

if not os.path.exists(ORDERS_FILE):
    orders_df = pd.DataFrame(columns=["Token", "Time", "Customer", "Items", "Total", "Status"])
    orders_df.to_csv(ORDERS_FILE, index=False)

if not os.path.exists(CSV_FILE):
    data = {
        "Name": [
            "Sharbat Bazoori Motadil", "Arq-e-Gulab", "Jam-e-Shirin 800ml", "Ispaghol Chilka 100g", "Sharbat Unnab",
            "Cinkara Syrup", "Carmina Tablets", "Safi Blood Purifier", "Sharbat Ahmed Shahi", "Khamira Abresham",
            "Sharbat Faulad", "Sharbat Anobar", "Majoon Shabab Awar", "Arq-e-Badiyan", "Jawarish Shahi",
            "Badam Giri (Gurbandi)", "Kaju Roasted", "Pista Makhmi", "Akhrot Giri (Giri Whole)", "Khajoor Ajwa",
            "Kishmish Sundekhani", "Anjeer Premium", "Chilgoza Roasted", "Makhana (Fox Nuts)", "Zeera Siyah"
        ],
        "Company": [
            "Qarshi", "Qarshi", "Qarshi", "Qarshi", "Qarshi",
            "Hamdard", "Hamdard", "Hamdard", "Hamdard", "Hamdard",
            "Ashraf", "Ashraf", "Ashraf", "Ashraf", "Ashraf",
            "Dry Fruit", "Dry Fruit", "Dry Fruit", "Dry Fruit", "Dry Fruit",
            "Dry Fruit", "Dry Fruit", "Dry Fruit", "Dry Fruit", "Dry Fruit"
        ],
        "Price": [
            260, 150, 380, 320, 220,
            340, 180, 290, 250, 450,
            210, 190, 520, 140, 280,
            2800, 3200, 3800, 2400, 2200,
            1400, 2600, 9500, 1800, 2200
        ],
        "Location": [
            "R1-S1", "R1-S2", "R1-S3", "R1-S4", "R1-S5",
            "R2-S1", "R2-S2", "R2-S3", "R2-S4", "R2-S5",
            "R3-S1", "R3-S2", "R3-S3", "R3-S4", "R3-S5",
            "R4-S1", "R4-S2", "R4-S3", "R4-S4", "R5-S5",
            "R5-S1", "R5-S2", "R5-S3", "R5-S4", "R5-S5"
        ],
        "Stock": [
            "15 Bottles", "24 Bottles", "10 Bottles", "30 Packs", "12 Bottles",
            "20 Bottles", "40 Packs", "18 Bottles", "8 Bottles", "10 Jars",
            "14 Bottles", "10 Bottles", "6 Jars", "20 Bottles", "12 Jars",
            "15 kg", "10 kg", "8 kg", "12 kg", "25 kg",
            "20 kg", "10 kg", "5 kg", "8 kg", "15 kg"
        ]
    }
    pd.DataFrame(data).to_csv(CSV_FILE, index=False)

st.title("🌿 Madina Pansar & Dry Fruit")
st.markdown("### 🛒 Self Kiosk & Live Counter Alert System")
st.write("---")

def load_data():
    return pd.read_csv(CSV_FILE)

def reduce_stock_from_csv(cart_items):
    df_curr = pd.read_csv(CSV_FILE)
    for item in cart_items:
        p_name = item['Name']
        p_qty = item['Qty']
        idx = df_curr[df_curr['Name'] == p_name].index
        if not idx.empty:
            curr_stock_str = str(df_curr.loc[idx[0], 'Stock'])
            match = re.search(r'(\d+)\s*(.*)', curr_stock_str)
            if match:
                curr_num = int(match.group(1))
                unit = match.group(2)
                new_num = max(0, curr_num - p_qty)
                df_curr.loc[idx[0], 'Stock'] = f"{new_num} {unit}".strip()
    df_curr.to_csv(CSV_FILE, index=False)

def save_order_to_counter(token, cust_name, cart_items, grand_total):
    items_summary = ", ".join([f"{item['Name']} (x{item['Qty']})" for item in cart_items])
    now_str = datetime.now().strftime("%I:%M %p")

    new_order = {
        "Token": token,
        "Time": now_str,
        "Customer": cust_name,
        "Items": items_summary,
        "Total": grand_total,
        "Status": "Pending"
    }

    df_orders = pd.read_csv(ORDERS_FILE)
    df_orders = pd.concat([df_orders, pd.DataFrame([new_order])], ignore_index=True)
    df_orders.to_csv(ORDERS_FILE, index=False)

def generate_receipt_html(token_no, cust_name, items_str, total_val, time_str):
    now_str = datetime.now().strftime("%d-%b-%Y") + " " + time_str

    items_html = ""
    for item_part in items_str.split(", "):
        items_html += f"<tr><td style='padding: 3px 0;'>{item_part}</td></tr>"

    html_code = f"""
    <div id="receipt" style="font-family: monospace; width: 280px; padding: 10px; border: 2px dashed #000; background-color: #fff; color: #000; margin: auto; text-align: center;">
        <h2 style="margin: 0; background-color: #000; color: #fff; padding: 5px;">TOKEN #{token_no}</h2>
        <h3 style="margin: 5px 0 0 0;">Madina Pansar</h3>
        <p style="margin: 0; font-size: 12px;">& Dry Fruit Store</p>
        <p style="margin: 5px 0; font-size: 10px;">--------------------------------</p>
        <p style="margin: 2px 0; font-size: 11px; text-align: left;"><b>Time:</b> {now_str}</p>
        <p style="margin: 2px 0; font-size: 11px; text-align: left;"><b>Customer:</b> {cust_name}</p>
        <p style="margin: 5px 0; font-size: 10px;">--------------------------------</p>
        <table style="width: 100%; font-size: 12px; text-align: left; border-collapse: collapse;">
            <tr style="border-bottom: 1px solid #ddd;"><th>Items Purchased</th></tr>
            {items_html}
        </table>
        <p style="margin: 5px 0; font-size: 10px;">--------------------------------</p>
        <h4 style="text-align: right; margin: 5px 0;">GRAND TOTAL: Rs. {total_val}</h4>
        <p style="margin-top: 10px; font-size: 11px; font-weight: bold;">Shukriya! Dobara Tashreef Laein.</p>
    </div>
    <script>
        window.onload = function() {{
            window.print();
        }}
    </script>
    <br>
    <button onclick="window.print()" style="width: 100%; padding: 8px; background-color: #28a745; color: white; border: none; border-radius: 5px; font-weight: bold; cursor: pointer;">
        🖨️ Click to Print Receipt
    </button>
    """
    return html_code

def calculate_similarity(query, name, company):
    q = query.lower().strip()
    n = str(name).lower().strip()
    c = str(company).lower().strip()

    if q in n or q in c:
        return 1.0

    scores = []
    for target in [n, c]:
        scores.append(SequenceMatcher(None, q, target).ratio())
        for word in target.split():
            scores.append(SequenceMatcher(None, q, word).ratio())

    return max(scores)

df = load_data()

if 'cart' not in st.session_state:
    st.session_state.cart = []
if 'last_receipt' not in st.session_state:
    st.session_state.last_receipt = None
if 'last_token' not in st.session_state:
    st.session_state.last_token = None
if 'active_print_token' not in st.session_state:
    st.session_state.active_print_token = None

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🛒 Customer Kiosk (Buy)",
    "🛎️ Shopkeeper Live Counter",
    "🚨 Low Stock Alerts",
    "➕ Add Product",
    "✏️ Edit Item"
])

with tab1:
    col_left, col_right = st.columns([2, 1])

    with col_left:
        st.subheader("Product Search Engine (Smart Autocorrect)")
        search_query = st.text_input("🔎 Search Medicine / Dry Fruit Name or Company:", placeholder="E.g. kajoor, badm, cinakra...")

        if search_query:
            df_search = df.copy()
            df_search['Score'] = df_search.apply(lambda r: calculate_similarity(search_query, r['Name'], r['Company']), axis=1)
            filtered_df = df_search[df_search['Score'] >= 0.45].sort_values(by='Score', ascending=False)

            if not filtered_df.empty:
                st.success(f"Total Matches Found: {len(filtered_df)}")
                for idx, row in filtered_df.iterrows():
                    with st.expander(f"📌 {row['Name']} ({row['Company']}) - Rs. {row['Price']}", expanded=True):
                        c1, c2, c3 = st.columns(3)
                        c1.write(f"**Rack Location:** `{row['Location']}`")
                        c2.write(f"**Stock:** {row['Stock']}")
                        qty = c3.number_input(f"Qty for {row['Name']}", min_value=1, value=1, key=f"qty_{idx}")

                        if c3.button("➕ Add to Bill", key=f"btn_{idx}"):
                            st.session_state.cart.append({
                                "Name": row['Name'],
                                "Price": int(row['Price']),
                                "Qty": int(qty),
                                "Total": int(row['Price']) * int(qty)
                            })
                            st.toast(f"✅ {row['Name']} bill mein add ho gaya!")
            else:
                st.warning("❌ Koi milta julta item nahi mila.")
        else:
            st.info(f"💡 Total Items in System: **{len(df)}**")
            st.dataframe(df, use_container_width=True)

    with col_right:
        st.subheader("🧾 Customer Bill / Order Cart")
        cust_name = st.text_input("👤 Customer Name:", value="Cash Customer")

        if st.session_state.cart:
            cart_df = pd.DataFrame(st.session_state.cart)
            st.dataframe(cart_df[['Name', 'Qty', 'Price', 'Total']], use_container_width=True)

            grand_total = cart_df['Total'].sum()
            st.markdown(f"### 💰 **Grand Total: Rs. {grand_total}**")

            col_b1, col_b2 = st.columns(2)

            if col_b1.button("🔔 Send Order to Shopkeeper & Print", type="primary"):
                token_no = get_next_token()
                st.session_state.last_token = token_no

                reduce_stock_from_csv(st.session_state.cart)
                save_order_to_counter(token_no, cust_name, st.session_state.cart, grand_total)

                items_summary = ", ".join([f"{item['Name']} (x{item['Qty']})" for item in st.session_state.cart])
                now_time = datetime.now().strftime("%I:%M %p")
                st.session_state.last_receipt = generate_receipt_html(token_no, cust_name, items_summary, grand_total, now_time)

                st.session_state.cart = []
                st.balloons()
                st.rerun()

            if col_b2.button("🗑️ Clear Bill", type="secondary"):
                st.session_state.cart = []
                st.rerun()

        else:
            st.write("Abhi koi item bill mein add nahi hua.")

        if st.session_state.last_receipt and not st.session_state.cart:
            st.success(f"🎉 **ORDER SENT! TOKEN NO: #{st.session_state.last_token}**")
            st.components.v1.html(st.session_state.last_receipt, height=450, scrolling=True)

with tab2:
    st.subheader("🛎️ Shopkeeper Live Order Alert Screen")
    st.caption("Yeh screen dukan ke laptop/tablet par khuli rakhein. Orders aane par direct Print Bill par click karein.")

    if st.button("🔄 Refresh Live Orders Now"):
        st.rerun()

    if os.path.exists(ORDERS_FILE):
        orders_df = pd.read_csv(ORDERS_FILE)
        pending_orders = orders_df[orders_df['Status'] == 'Pending']

        if not pending_orders.empty:
            st.error(f"🚨 **{len(pending_orders)} Naye Customer Orders Aaye Hain!**")

            st.components.v1.html("""
                <audio autoplay>
                    <source src="https://assets.mixkit.co/active_storage/sfx/2869/2869-preview.mp3" type="audio/mpeg">
                </audio>
            """, height=0)

            for idx, o_row in pending_orders.iterrows():
                t_num = o_row['Token']
                with st.container():
                    st.markdown(f"""
                    <div style="background-color: #fff3cd; padding: 15px; border-radius: 10px; border-left: 8px solid #ffc107; margin-bottom: 10px; color: #000;">
                        <h2 style="margin: 0; color: #d39e00;">TOKEN #{t_num} <span style="font-size: 16px; color: #555;">({o_row['Time']})</span></h2>
                        <p style="margin: 5px 0;"><b>Customer:</b> {o_row['Customer']} | <b>Grand Total:</b> Rs. {o_row['Total']}</p>
                        <p style="margin: 5px 0; font-size: 16px; background-color: #fff; padding: 8px; border-radius: 5px;">🛒 <b>Items:</b> {o_row['Items']}</p>
                    </div>
                    """, unsafe_allow_html=True)

                    btn_col1, btn_col2 = st.columns(2)

                    if btn_col1.button(f"🖨️ Print Bill Token #{t_num}", key=f"print_btn_{t_num}"):
                        st.session_state.active_print_token = t_num

                    if btn_col2.button(f"✅ Mark Order #{t_num} as Prepared & Handed Over", key=f"done_{t_num}"):
                        df_up = pd.read_csv(ORDERS_FILE)
                        df_up.loc[df_up['Token'] == t_num, 'Status'] = 'Completed'
                        df_up.to_csv(ORDERS_FILE, index=False)
                        if st.session_state.active_print_token == t_num:
                            st.session_state.active_print_token = None
                        st.toast(f"Order #{t_num} complete ho gaya!")
                        st.rerun()

                    if st.session_state.active_print_token == t_num:
                        st.info(f"🖨️ **Printing Bill for Token #{t_num}...**")
                        print_html = generate_receipt_html(t_num, o_row['Customer'], o_row['Items'], o_row['Total'], str(o_row['Time']))
                        st.components.v1.html(print_html, height=450, scrolling=True)

                    st.write("---")

        else:
            st.success("✅ Filhal koi naya pending order nahi hai.")

        with st.expander("📜 Completed Orders History"):
            completed_df = orders_df[orders_df['Status'] == 'Completed']
            st.dataframe(completed_df, use_container_width=True)

with tab3:
    st.subheader("🚨 Low Stock Alert System")
    df['Stock_Num'] = df['Stock'].str.extract(r'(\d+)').astype(float).fillna(0)
    low_stock_df = df[df['Stock_Num'] <= 5]

    if not low_stock_df.empty:
        st.error(f"⚠️ **{len(low_stock_df)} Items** ka stock khatam hone wala hai!")
        st.dataframe(low_stock_df[['Name', 'Company', 'Stock', 'Location', 'Price']], use_container_width=True)
    else:
        st.success("✅ Tamam items ka stock filhal munasib hai!")

with tab4:
    st.subheader("➕ Naya Product System Mein Daalein")
    with st.form("add_form", clear_on_submit=True):
        new_name = st.text_input("Product Name")
        new_company = st.selectbox("Company", ["Qarshi", "Hamdard", "Ashraf", "Dry Fruit", "Other"])
        if new_company == "Other":
            new_company = st.text_input("Custom Company Name")
        new_price = st.number_input("Price (PKR)", min_value=0, value=200, step=10)
        new_location = st.text_input("Rack Location Code")
        new_stock = st.text_input("Stock Amount")

        submit_btn = st.form_submit_button("Save New Product")

        if submit_btn and new_name and new_location:
            new_row = {
                "Name": new_name,
                "Company": new_company,
                "Price": new_price,
                "Location": new_location,
                "Stock": new_stock
            }
            updated_df = pd.concat([df.drop(columns=['Stock_Num'], errors='ignore'), pd.DataFrame([new_row])], ignore_index=True)
            updated_df.to_csv(CSV_FILE, index=False)
            st.success(f"✅ '{new_name}' permanently save ho gaya hai!")
            st.rerun()

with tab5:
    st.subheader("✏️ Existing Item Ki Price Ya Location Update Karein")
    selected_item_name = st.selectbox("Ji item ko edit karna hai woh select karein:", df['Name'].tolist())

    if selected_item_name:
        item_row = df[df['Name'] == selected_item_name].iloc[0]

        with st.form("edit_form"):
            st.write(f"Editing: **{selected_item_name}** ({item_row['Company']})")
            updated_price = st.number_input("Update Price (PKR)", min_value=0, value=int(item_row['Price']), step=10)
            updated_location = st.text_input("Update Rack Location", value=str(item_row['Location']))
            updated_stock = st.text_input("Update Stock", value=str(item_row['Stock']))

            update_btn = st.form_submit_button("Update Details")

            if update_btn:
                clean_df = df.drop(columns=['Stock_Num'], errors='ignore')
                clean_df.loc[clean_df['Name'] == selected_item_name, 'Price'] = updated_price
                clean_df.loc[clean_df['Name'] == selected_item_name, 'Location'] = updated_location
                clean_df.loc[clean_df['Name'] == selected_item_name, 'Stock'] = updated_stock
                clean_df.to_csv(CSV_FILE, index=False)
                st.success(f"✅ '{selected_item_name}' ki details update ho gayi hain!")
                st.rerun()
          
