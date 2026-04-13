from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from supabase import create_client
import os, json, threading
from datetime import datetime, timedelta, timezone
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from google import genai

app = Flask(__name__)
CORS(app)

# ==== AI CONFIGURATION ====
genai_client = genai.Client(api_key="AIzaSyAMAik51HowNVPQVvbMBg0cA7RYqdCs2-k")

# ==== EMAIL CONFIGURATION ====
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_EMAIL = "PASTE_YOUR_GMAIL_HERE@gmail.com"
SMTP_APP_PASSWORD = "PASTE_YOUR_16_DIGIT_PASSWORD_HERE"

def send_invoice_email(recipient_email, invoice_data, items):
    if not SMTP_EMAIL or SMTP_EMAIL == "PASTE_YOUR_GMAIL_HERE@gmail.com":
        return
        
    try:
        msg = MIMEMultipart()
        msg['From'] = SMTP_EMAIL
        msg['To'] = recipient_email
        msg['Subject'] = f"RetailSys - Invoice #{invoice_data['invoice_id'][:8].upper()}"

        items_html = ""
        for item in items:
            total_price = float(item['price']) * int(item['qty'])
            name = item.get('name', 'Product')
            items_html += f"<tr><td style='padding:10px;border-bottom:1px solid #ddd;'>{name}</td><td style='padding:10px;border-bottom:1px solid #ddd;'>{item['qty']}</td><td style='padding:10px;border-bottom:1px solid #ddd;'>₹{item['price']}</td><td style='padding:10px;border-bottom:1px solid #ddd;'>₹{total_price:.2f}</td></tr>"

        html_body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; background-color: #f4f4f4; padding: 20px;">
                <div style="max-width: 600px; margin: auto; background-color: white; padding: 30px; border-radius: 10px; box-shadow: 0 4px 10px rgba(0,0,0,0.1);">
                    <h2 style="color: #10b981; text-align: center;">RetailSys Invoice</h2>
                    <p style="text-align: center; color: #666;">Thank you for your business!</p>
                    <hr style="border: none; border-top: 1px solid #ddd; margin: 20px 0;">
                    
                    <p><strong>Invoice #:</strong> {invoice_data['invoice_id'][:8].upper()}</p>
                    <p><strong>Date:</strong> {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M')}</p>
                    
                    <table style="width: 100%; border-collapse: collapse; margin-top: 20px;">
                        <thead>
                            <tr style="background-color: #f8f9fa;">
                                <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd;">Item</th>
                                <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd;">Qty</th>
                                <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd;">Price</th>
                                <th style="padding: 10px; text-align: left; border-bottom: 2px solid #ddd;">Total</th>
                            </tr>
                        </thead>
                        <tbody>{items_html}</tbody>
                    </table>
                    
                    <div style="margin-top: 30px; border-top: 2px solid #ddd; padding-top: 20px;">
                        <p style="text-align: right; margin: 5px 0;"><strong>Subtotal:</strong> ₹{invoice_data['subtotal']:.2f}</p>
                        <p style="text-align: right; margin: 5px 0;"><strong>GST (18%):</strong> ₹{invoice_data['gst']:.2f}</p>
                        <p style="text-align: right; margin: 5px 0;"><strong>Discount:</strong> ₹{invoice_data['discount']:.2f}</p>
                        <h3 style="text-align: right; color: #10b981; margin-top: 15px;">Grand Total: ₹{invoice_data['total']:.2f}</h3>
                    </div>
                </div>
            </body>
        </html>
        """
        msg.attach(MIMEText(html_body, 'html'))

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SMTP_EMAIL, SMTP_APP_PASSWORD)
        server.send_message(msg)
        server.quit()
        print(f"Successfully dispatched invoice email to {recipient_email}")
    except Exception as e:
        print(f"Email Dispatch Error: {e}")

SUPABASE_URL = "https://uunizpvqgxxnparqngdb.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InV1bml6cHZxZ3h4bnBhcnFuZ2RiIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzU3NjA3NjQsImV4cCI6MjA5MTMzNjc2NH0.rcMPa7dVM8env957Acsbbz2ltvJUfXm2Gyt6gibjvK4"

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# -------- FRONTEND ROUTES --------
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/pos')
def pos_page():
    return render_template('pos.html')

@app.route('/products')
def products_page():
    return render_template('products.html')

@app.route('/suppliers')
def suppliers_page():
    return render_template('suppliers.html')

@app.route('/procurement')
def procurement_page():
    return render_template('procurement.html')

@app.route('/invoices')
def invoices_page():
    return render_template('invoices.html')

@app.route('/inventory')
def inventory_page():
    return render_template('inventory.html')

@app.route('/staff')
def staff_page():
    return render_template('staff.html')

# -------- API ROUTES --------
# -------- INVENTORY --------
@app.route('/api/inventory/stats', methods=['GET'])
def get_inventory_stats():
    try:
        products_res = supabase.table('products').select('*').execute()
        products = products_res.data if products_res.data else []
        
        total_items = sum(p['stock'] for p in products)
        total_value = sum(p['stock'] * p['price'] for p in products)
        low_stock_count = sum(1 for p in products if p['stock'] < 10)
        
        return jsonify({
            "total_items": total_items,
            "total_value": total_value,
            "low_stock_count": low_stock_count
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# -------- AUTH --------
@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    role = data.get('role', 'staff')
    
    try:
        if role == 'staff':
            allowed_staff = []
            if os.path.exists('allowed_staff.json'):
                with open('allowed_staff.json', 'r') as f:
                    allowed_staff = json.load(f)
            
            if data['email'] not in allowed_staff:
                return jsonify({"error": "Admin has not authorized this email yet. Ask your Admin to add you."}), 403

        res = supabase.auth.sign_up({
            "email": data['email'],
            "password": data['password']
        })
        
        if res.user:
            supabase.table('users').insert({
                "id": res.user.id,
                "email": data['email'],
                "role": role
            }).execute()
            
            return jsonify({"msg": "Registered successfully", "user": res.user.id})
        return jsonify({"error": "Failed to create user"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    try:
        res = supabase.auth.sign_in_with_password({
            "email": data['email'],
            "password": data['password']
        })
        
        # Get user role
        user_db = supabase.table('users').select('*').eq('id', res.user.id).execute()
        role = user_db.data[0]['role'] if user_db.data else 'staff'
        
        return jsonify({
            "access_token": res.session.access_token,
            "user": {
                "id": res.user.id,
                "email": res.user.email,
                "role": role
            }
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 401

# -------- DASHBOARD --------
@app.route('/api/dashboard', methods=['GET'])
def get_dashboard_stats():
    try:
        # Total Revenue (All Time)
        invoices_res = supabase.table('invoices').select('*').execute()
        invoices = invoices_res.data if invoices_res.data else []
        total_revenue = sum(item['total'] for item in invoices)
        
        # Invoices Generated
        invoices_count = len(invoices)
        
        # Low Stock
        products_res = supabase.table('products').select('*').execute()
        products = products_res.data if products_res.data else []
        low_stock_count = sum(1 for p in products if p['stock'] < 10)
        
        # --- Trend Data (Last 7 Days) ---
        import collections
        recent_revenue = collections.defaultdict(float)
        
        for inv in invoices:
            dt = datetime.fromisoformat(inv['date'].replace('Z', '+00:00'))
            date_str = dt.strftime('%Y-%m-%d')
            recent_revenue[date_str] += float(inv['total'])
            
        # Ensure we have the last 7 days even if 0
        trend_labels = []
        trend_data = []
        today = datetime.now(timezone.utc)
        for i in range(6, -1, -1):
            d = today - timedelta(days=i)
            d_str = d.strftime('%Y-%m-%d')
            trend_labels.append(d.strftime('%b %d'))
            trend_data.append(recent_revenue.get(d_str, 0))
            
        # --- Category Data ---
        # Fetch all invoice items with product category
        items_res = supabase.table('invoice_items').select('*, products(category)').execute()
        items = items_res.data if items_res.data else []
        
        category_revenue = collections.defaultdict(float)
        for it in items:
            cat = it['products']['category'] if it.get('products') and it['products'].get('category') else 'Uncategorized'
            category_revenue[cat] += float(it['price']) * int(it['quantity'])
            
        cat_labels = list(category_revenue.keys())
        cat_data = list(category_revenue.values())
        
        # If no sales yet, provide some fallback for UI polish
        if not cat_labels:
            cat_labels = ['No Sales Yet']
            cat_data = [100]

        return jsonify({
            "total_revenue": total_revenue,
            "invoices_count": invoices_count,
            "low_stock_count": low_stock_count,
            "trend_labels": trend_labels,
            "trend_data": trend_data,
            "cat_labels": cat_labels,
            "cat_data": cat_data
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

# -------- PRODUCTS --------
@app.route('/api/products', methods=['GET'])
def get_products():
    res = supabase.table('products').select('*').order('created_at', desc=True).execute()
    return jsonify(res.data)

@app.route('/api/products', methods=['POST'])
def add_product():
    data = request.json
    res = supabase.table('products').insert(data).execute()
    return jsonify({"msg": "Product added", "data": res.data})

@app.route('/api/products/<product_id>', methods=['DELETE'])
def delete_product(product_id):
    supabase.table('products').delete().eq('id', product_id).execute()
    return jsonify({"msg": "Product deleted"})

@app.route('/api/products/<product_id>', methods=['PUT'])
def update_product(product_id):
    data = request.json
    res = supabase.table('products').update(data).eq('id', product_id).execute()
    return jsonify({"msg": "Product updated", "data": res.data})

# -------- SUPPLIERS --------
@app.route('/api/suppliers', methods=['GET'])
def get_suppliers():
    res = supabase.table('suppliers').select('*').order('created_at', desc=True).execute()
    return jsonify(res.data)

@app.route('/api/suppliers', methods=['POST'])
def add_supplier():
    data = request.json
    res = supabase.table('suppliers').insert(data).execute()
    return jsonify({"msg": "Supplier added", "data": res.data})

@app.route('/api/suppliers/<supplier_id>', methods=['DELETE'])
def delete_supplier(supplier_id):
    supabase.table('suppliers').delete().eq('id', supplier_id).execute()
    return jsonify({"msg": "Supplier deleted"})

# -------- PROCUREMENT --------
@app.route('/api/procurement', methods=['GET'])
def get_procurement():
    res = supabase.table('procurement').select('*, suppliers(name), products(name)').order('date', desc=True).execute()
    return jsonify(res.data)

@app.route('/api/procurement', methods=['POST'])
def add_procurement():
    data = request.json
    res = supabase.table('procurement').insert(data).execute()
    return jsonify({"msg": "Procured successfully", "data": res.data})

# -------- BILLING & INVOICES --------
@app.route('/api/pos/checkout', methods=['POST'])
def checkout():
    data = request.json
    items = data.get('items', [])
    
    if not items:
        return jsonify({"error": "No items provided"}), 400

    try:
        subtotal = sum(float(i['price']) * int(i['qty']) for i in items)
        gst = subtotal * 0.18 # Assuming 18% GST
        discount = float(data.get('discount', 0))
        final_total = subtotal + gst - discount

        invoice_res = supabase.table('invoices').insert({
            "total": final_total
        }).execute()
        
        invoice_id = invoice_res.data[0]['id']

        for item in items:
            supabase.table('invoice_items').insert({
                "invoice_id": invoice_id,
                "product_id": item['id'],
                "quantity": item['qty'],
                "price": item['price']
            }).execute()

        response_data = {
            "invoice_id": invoice_id,
            "subtotal": subtotal,
            "gst": gst,
            "discount": discount,
            "total": final_total
        }

        recipient_email = data.get('email', '')
        if recipient_email:
            threading.Thread(target=send_invoice_email, args=(recipient_email, response_data, items)).start()

        return jsonify(response_data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/invoices', methods=['GET'])
def get_invoices():
    res = supabase.table('invoices').select('*').order('date', desc=True).execute()
    return jsonify(res.data)

@app.route('/api/invoices/<invoice_id>', methods=['GET'])
def get_invoice_details(invoice_id):
    invoice = supabase.table('invoices').select('*').eq('id', invoice_id).execute()
    items = supabase.table('invoice_items').select('*, products(name)').eq('invoice_id', invoice_id).execute()
    
    if not invoice.data:
        return jsonify({"error": "Invoice not found"}), 404
        
    return jsonify({
        "invoice": invoice.data[0],
        "items": items.data
    })

def _get_allowed_staff():
    if not os.path.exists('allowed_staff.json'):
        return []
    with open('allowed_staff.json', 'r') as f:
        return json.load(f)

def _save_allowed_staff(staff_list):
    with open('allowed_staff.json', 'w') as f:
        json.dump(staff_list, f)

# -------- STAFF MANAGEMENT --------
@app.route('/api/staff', methods=['GET'])
def get_allowed_staff():
    try:
        staff = _get_allowed_staff()
        # Mock the created_at for frontend
        res = [{"email": email, "created_at": datetime.now(timezone.utc).isoformat()} for email in staff]
        return jsonify(res)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/staff/allow', methods=['POST'])
def add_allowed_staff():
    data = request.json
    try:
        email = data['email']
        staff = _get_allowed_staff()
        if email not in staff:
            staff.append(email)
            _save_allowed_staff(staff)
        return jsonify({"msg": "Email authorized"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/staff/allow/<string:email>', methods=['DELETE'])
def remove_allowed_staff(email):
    try:
        staff = _get_allowed_staff()
        if email in staff:
            staff.remove(email)
            _save_allowed_staff(staff)
        return jsonify({"msg": "Email unauthorized"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# -------- AI CHATBOT --------
@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    user_msg = data.get('message', '')
    if not user_msg:
        return jsonify({"reply": "I didn't catch that."})
        
    try:
        # Augment prompt with live Retail System Database state
        try:
            prd_res = supabase.table('products').select('*').execute()
            inv_res = supabase.table('invoices').select('*').execute()
            products = prd_res.data if prd_res.data else []
            invoices = inv_res.data if inv_res.data else []
            
            total_revenue = sum(inv['total'] for inv in invoices)
            today_str = datetime.now(timezone.utc).strftime('%Y-%m-%d')
            today_revenue = sum(inv['total'] for inv in invoices if inv['date'].startswith(today_str))
            
            product_list_str = ", ".join([f"{p['name']} (Stock: {p['stock']}, Price: ₹{p['price']})" for p in products[:50]])
            if len(products) > 50:
                product_list_str += " ...and more."
                
            db_context = f"""
            [LIVE SYSTEM CONTEXT]
            Total Lifetime Revenue: ₹{total_revenue}
            Revenue Today ({today_str}): ₹{today_revenue}
            Total Unique Products: {len(products)}
            Products List (Name, Stock, Price): {product_list_str}
            """
        except Exception as e:
            db_context = "[SYSTEM CONTEXT - ERROR FETCHING LIVE DB]"

        prompt = f"""
        You are a smart AI Assistant integrated directly into the RetailSys POS Management framework.
        You have real-time access to the live store database using the context provided below. 
        Using ONLY the system context below, answer the user's question clearly, professionally, and accurately.
        Keep your answers incredibly precise and short (1-3 sentences maximum). 
        
        {db_context}
        
        User Prompt: {user_msg}
        """

        response = genai_client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        return jsonify({"reply": response.text})
    except Exception as e:
        return jsonify({"reply": f"AI Engine Encountered an Error: {str(e)}"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
