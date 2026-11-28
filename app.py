import os
import uuid
import re
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder="static")
CORS(app)

SUPABASE_URL = os.getenv("SUPABASE_URL", "")
# Prefer service role key to bypass RLS for admin backend operations
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", os.getenv("SUPABASE_KEY", ""))
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def slugify(text):
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[\s_-]+', '-', text)
    return text

# ─── Serve frontend & page routes ─────────────────────────────────────────────

@app.route("/")
def index():
    return send_from_directory("static", "index.html")

@app.route("/calculator")
@app.route("/calculator/")
@app.route("/calculator.html")
def calculator_page():
    return send_from_directory("static", "index.html")

@app.route("/dashboard")
@app.route("/products")
@app.route("/categories")
@app.route("/stones")
@app.route("/orders")
@app.route("/reviews")
def admin_pages():
    return send_from_directory("static", "index.html")

# ─── Categories ───────────────────────────────────────────────────────────────

@app.route("/api/categories", methods=["GET"])
def get_categories():
    res = supabase.table("categories").select("*").order("created_at", desc=True).execute()
    return jsonify(res.data)

@app.route("/api/categories", methods=["POST"])
def create_category():
    data = request.json
    name = data.get("name", "").strip()
    if not name:
        return jsonify({"error": "Name required"}), 400
    payload = {
        "name": name,
        "slug": data.get("slug") or slugify(name),
        "image_url": data.get("image_url", ""),
    }
    res = supabase.table("categories").insert(payload).execute()
    return jsonify(res.data[0]), 201

@app.route("/api/categories/<int:cat_id>", methods=["PUT"])
def update_category(cat_id):
    data = request.json
    payload = {}
    if "name" in data:
        payload["name"] = data["name"]
        if "slug" not in data:
            payload["slug"] = slugify(data["name"])
    if "slug" in data:
        payload["slug"] = data["slug"]
    if "image_url" in data:
        payload["image_url"] = data["image_url"]
    res = supabase.table("categories").update(payload).eq("id", cat_id).execute()
    return jsonify(res.data[0])

@app.route("/api/categories/<int:cat_id>", methods=["DELETE"])
def delete_category(cat_id):
    supabase.table("categories").delete().eq("id", cat_id).execute()
    return jsonify({"ok": True})

# ─── Stones / Crystals ────────────────────────────────────────────────────────

@app.route("/api/stones", methods=["GET"])
def get_stones():
    try:
        res = supabase.table("stones").select("*").order("name", desc=False).execute()
        return jsonify(res.data)
    except Exception as e:
        print(f"Error fetching stones: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/stones/<int:stone_id>", methods=["GET"])
def get_stone(stone_id):
    try:
        res = supabase.table("stones").select("*").eq("id", stone_id).single().execute()
        if not res.data:
            return jsonify({"error": "Stone not found"}), 404
        return jsonify(res.data)
    except Exception as e:
        print(f"Error fetching stone {stone_id}: {e}")
        return jsonify({"error": str(e)}), 404

@app.route("/api/stones", methods=["POST"])
def create_stone():
    try:
        data = request.json or {}
        name = (data.get("name") or "").strip()
        if not name:
            return jsonify({"error": "Name required"}), 400
        payload = {
            "name": name,
            "slug": (data.get("slug") or "").strip() or slugify(name),
            "image_url": (data.get("image_url") or "").strip() or None,
            "description": (data.get("description") or "").strip() or None,
            "available": data.get("available", True),
        }
        res = supabase.table("stones").insert(payload).execute()
        if not res.data:
            return jsonify({"error": "Failed to create stone"}), 500
        return jsonify(res.data[0]), 201
    except Exception as e:
        print(f"Error creating stone: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/stones/<int:stone_id>", methods=["PUT"])
def update_stone(stone_id):
    try:
        data = request.json or {}
        payload = {}
        if "name" in data:
            name = str(data["name"]).strip()
            if not name:
                return jsonify({"error": "Name cannot be empty"}), 400
            payload["name"] = name
            if "slug" not in data or not str(data.get("slug", "")).strip():
                payload["slug"] = slugify(name)
        if "slug" in data and str(data["slug"]).strip():
            payload["slug"] = str(data["slug"]).strip()
        if "image_url" in data:
            payload["image_url"] = str(data["image_url"]).strip() or None
        if "description" in data:
            payload["description"] = str(data["description"]).strip() or None
        if "available" in data:
            payload["available"] = bool(data["available"])

        if payload:
            res = supabase.table("stones").update(payload).eq("id", stone_id).execute()
            if not res.data:
                return jsonify({"error": "Stone not found"}), 404
            return jsonify(res.data[0])

        res = supabase.table("stones").select("*").eq("id", stone_id).single().execute()
        return jsonify(res.data)
    except Exception as e:
        print(f"Error updating stone {stone_id}: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/stones/<int:stone_id>", methods=["DELETE"])
def delete_stone(stone_id):
    try:
        supabase.table("product_stones").delete().eq("stone_id", stone_id).execute()
        supabase.table("stones").delete().eq("id", stone_id).execute()
        return jsonify({"ok": True})
    except Exception as e:
        print(f"Error deleting stone {stone_id}: {e}")
        return jsonify({"error": str(e)}), 500

# ─── Products ─────────────────────────────────────────────────────────────────

@app.route("/api/products", methods=["GET"])
def get_products():
    res = (
        supabase.table("products")
        .select("*, categories(name), product_images(id, image_url, sort_order), product_stones(stone_id, stones(id, name, slug))")
        .order("created_at", desc=True)
        .execute()
    )
    return jsonify(res.data)

@app.route("/api/products/<int:prod_id>", methods=["GET"])
def get_product(prod_id):
    res = (
        supabase.table("products")
        .select("*, categories(name), product_images(id, image_url, sort_order), product_stones(stone_id, stones(id, name, slug))")
        .eq("id", prod_id)
        .single()
        .execute()
    )
    return jsonify(res.data)

@app.route("/api/products", methods=["POST"])
def create_product():
    data = request.json or {}
    title = data.get("title", "").strip()
    if not title:
        return jsonify({"error": "Title required"}), 400
    price = data.get("price")
    if price is None:
        return jsonify({"error": "Price required"}), 400
    payload = {
        "title": title,
        "slug": data.get("slug") or slugify(title),
        "description": data.get("description", ""),
        "price": float(price),
        "old_price": float(data["old_price"]) if data.get("old_price") else None,
        "image_url": data.get("image_url", ""),
        "category_id": data.get("category_id"),
        "available": data.get("available", True),
        "bestseller": data.get("bestseller", False),
    }
    res = supabase.table("products").insert(payload).execute()
    product = res.data[0]

    # Insert extra images
    extra_images = data.get("extra_images", [])
    for i, img_url in enumerate(extra_images):
        if img_url:
            supabase.table("product_images").insert({
                "product_id": product["id"],
                "image_url": img_url,
                "sort_order": i,
            }).execute()

    # Insert product stones
    stone_ids = data.get("stone_ids", [])
    if stone_ids:
        stone_rows = [{"product_id": product["id"], "stone_id": int(sid)} for sid in stone_ids if sid]
        if stone_rows:
            supabase.table("product_stones").insert(stone_rows).execute()

    full_res = (
        supabase.table("products")
        .select("*, categories(name), product_images(id, image_url, sort_order), product_stones(stone_id, stones(id, name, slug))")
        .eq("id", product["id"])
        .single()
        .execute()
    )
    return jsonify(full_res.data), 201

@app.route("/api/products/<int:prod_id>", methods=["PUT"])
def update_product(prod_id):
    try:
        data = request.json or {}
        payload = {}
        for field in ["title", "description", "price", "old_price", "image_url", "category_id", "available", "slug", "bestseller"]:
            if field in data:
                payload[field] = data[field]
        
        if "price" in payload and payload["price"] is not None:
            payload["price"] = float(payload["price"])
        if "old_price" in payload:
            payload["old_price"] = float(payload["old_price"]) if payload["old_price"] is not None and str(payload["old_price"]).strip() != "" else None

        if payload:
            supabase.table("products").update(payload).eq("id", prod_id).execute()

        # Handle extra images replacement
        if "extra_images" in data:
            supabase.table("product_images").delete().eq("product_id", prod_id).execute()
            for i, img_url in enumerate(data["extra_images"]):
                if img_url:
                    supabase.table("product_images").insert({
                        "product_id": prod_id,
                        "image_url": img_url,
                        "sort_order": i,
                    }).execute()

        # Handle stones replacement
        if "stone_ids" in data:
            supabase.table("product_stones").delete().eq("product_id", prod_id).execute()
            stone_ids = data.get("stone_ids") or []
            stone_rows = [{"product_id": prod_id, "stone_id": int(sid)} for sid in stone_ids if sid]
            if stone_rows:
                supabase.table("product_stones").insert(stone_rows).execute()

        res = (
            supabase.table("products")
            .select("*, categories(name), product_images(id, image_url, sort_order), product_stones(stone_id, stones(id, name, slug))")
            .eq("id", prod_id)
            .single()
            .execute()
        )
        return jsonify(res.data)
    except Exception as e:
        print(f"Error updating product: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/products/<int:prod_id>", methods=["DELETE"])
def delete_product(prod_id):
    supabase.table("product_stones").delete().eq("product_id", prod_id).execute()
    supabase.table("product_images").delete().eq("product_id", prod_id).execute()
    supabase.table("products").delete().eq("id", prod_id).execute()
    return jsonify({"ok": True})

# ─── Image Upload ─────────────────────────────────────────────────────────────

@app.route("/api/upload", methods=["POST"])
def upload_image():
    bucket = request.form.get("bucket", "products")  # 'products', 'categories', or 'stones'
    file = request.files.get("file")
    if not file:
        return jsonify({"error": "No file"}), 400

    allowed = {"image/jpeg", "image/png", "image/webp", "image/gif"}
    if file.content_type not in allowed:
        return jsonify({"error": "Invalid file type"}), 400

    ext = file.filename.rsplit(".", 1)[-1].lower()
    filename = f"{uuid.uuid4()}.{ext}"
    file_bytes = file.read()

    try:
        supabase.storage.from_(bucket).upload(
            filename,
            file_bytes,
            file_options={"content-type": file.content_type},
        )
        public_url = supabase.storage.from_(bucket).get_public_url(filename)
        return jsonify({"url": public_url})
    except Exception as e:
        print(f"Error uploading image: {e}")
        return jsonify({"error": str(e)}), 500

# ─── Orders ───────────────────────────────────────────────────────────────────

@app.route("/api/orders", methods=["GET"])
def get_orders():
    try:
        # Fetch orders along with their order items
        res = (
            supabase.table("orders")
            .select("*, order_items(*)")
            .order("created_at", desc=True)
            .execute()
        )
        return jsonify(res.data)
    except Exception as e:
        print(f"Error fetching orders: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/orders/<int:order_id>", methods=["PUT"])
def update_order(order_id):
    try:
        data = request.json
        if "status" not in data:
            return jsonify({"error": "Status is required"}), 400
            
        res = supabase.table("orders").update({"status": data["status"]}).eq("id", order_id).execute()
        
        if not res.data:
            return jsonify({"error": "Order not found"}), 404
            
        return jsonify(res.data[0])
    except Exception as e:
        print(f"Error updating order: {e}")
        return jsonify({"error": str(e)}), 500

# ─── Stats ────────────────────────────────────────────────────────────────────

@app.route("/api/stats", methods=["GET"])
def get_stats():
    products = supabase.table("products").select("id, available").execute()
    categories = supabase.table("categories").select("id").execute()
    stones = supabase.table("stones").select("id, available").execute()
    orders = supabase.table("orders").select("id, total, status").execute()
    total_products = len(products.data)
    active_products = sum(1 for p in products.data if p.get("available"))
    total_categories = len(categories.data)
    total_stones = len(stones.data)
    active_stones = sum(1 for s in stones.data if s.get("available"))
    total_orders = len(orders.data)
    total_revenue = sum(float(o.get("total", 0)) for o in orders.data if o.get("status") not in ("cancelled", "failed"))
    return jsonify({
        "total_products": total_products,
        "active_products": active_products,
        "total_categories": total_categories,
        "total_stones": total_stones,
        "active_stones": active_stones,
        "total_orders": total_orders,
        "total_revenue": total_revenue,
    })

# ─── Reviews ──────────────────────────────────────────────────────────────────

@app.route("/api/reviews", methods=["GET"])
def get_admin_reviews():
    try:
        product_id = request.args.get("product_id")
        query = (
            supabase.table("reviews")
            .select("*, products(id, title, image_url), review_images(id, image_url, sort_order)")
            .order("created_at", desc=True)
        )
        if product_id:
            query = query.eq("product_id", int(product_id))
        res = query.execute()
        return jsonify(res.data)
    except Exception as e:
        print(f"Error fetching reviews: {e}")
        return jsonify([]), 200

@app.route("/api/reviews", methods=["POST"])
def create_admin_review():
    try:
        data = request.json or {}
        product_id = data.get("product_id")
        reviewer_name = (data.get("reviewer_name") or "").strip()
        rating = data.get("rating")
        title = (data.get("title") or "").strip()
        body = (data.get("body") or "").strip()
        verified = bool(data.get("verified", True))
        image_urls = data.get("image_urls") or []

        if not product_id or not reviewer_name or not rating:
            return jsonify({"error": "product_id, reviewer_name, and rating are required"}), 400

        try:
            rating = int(rating)
            if rating < 1 or rating > 5:
                return jsonify({"error": "rating must be between 1 and 5"}), 400
        except (ValueError, TypeError):
            return jsonify({"error": "invalid rating"}), 400

        payload = {
            "product_id": int(product_id),
            "reviewer_name": reviewer_name,
            "rating": rating,
            "title": title or None,
            "body": body or None,
            "verified": verified,
            "source": "admin",
        }

        res = supabase.table("reviews").insert(payload).execute()
        if not res.data:
            return jsonify({"error": "Failed to create review"}), 500

        review = res.data[0]

        # Insert review images
        if image_urls:
            image_rows = [
                {
                    "review_id": review["id"],
                    "image_url": url,
                    "sort_order": idx,
                }
                for idx, url in enumerate(image_urls)
                if url
            ]
            if image_rows:
                supabase.table("review_images").insert(image_rows).execute()

        # Fetch complete review record
        full_res = (
            supabase.table("reviews")
            .select("*, products(id, title, image_url), review_images(id, image_url, sort_order)")
            .eq("id", review["id"])
            .single()
            .execute()
        )
        return jsonify(full_res.data), 201
    except Exception as e:
        print(f"Error creating review: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/reviews/<int:review_id>", methods=["GET"])
def get_single_admin_review(review_id):
    try:
        res = (
            supabase.table("reviews")
            .select("*, products(id, title, image_url), review_images(id, image_url, sort_order)")
            .eq("id", review_id)
            .single()
            .execute()
        )
        if not res.data:
            return jsonify({"error": "Review not found"}), 404
        return jsonify(res.data)
    except Exception as e:
        print(f"Error fetching review: {e}")
        return jsonify({"error": str(e)}), 404

@app.route("/api/reviews/<int:review_id>", methods=["PUT"])
def update_admin_review(review_id):
    try:
        data = request.json or {}
        payload = {}

        if "product_id" in data and data["product_id"]:
            payload["product_id"] = int(data["product_id"])
        if "reviewer_name" in data:
            reviewer_name = str(data["reviewer_name"]).strip()
            if not reviewer_name:
                return jsonify({"error": "reviewer_name cannot be empty"}), 400
            payload["reviewer_name"] = reviewer_name
        if "rating" in data and data["rating"]:
            try:
                rating = int(data["rating"])
                if rating < 1 or rating > 5:
                    return jsonify({"error": "rating must be between 1 and 5"}), 400
                payload["rating"] = rating
            except (ValueError, TypeError):
                return jsonify({"error": "invalid rating"}), 400
        if "title" in data:
            payload["title"] = str(data["title"]).strip() or None
        if "body" in data:
            payload["body"] = str(data["body"]).strip() or None
        if "verified" in data:
            payload["verified"] = bool(data["verified"])

        if payload:
            supabase.table("reviews").update(payload).eq("id", review_id).execute()

        # Handle images replacement if provided
        if "image_urls" in data:
            image_urls = data.get("image_urls") or []
            supabase.table("review_images").delete().eq("review_id", review_id).execute()
            if image_urls:
                image_rows = [
                    {
                        "review_id": review_id,
                        "image_url": url,
                        "sort_order": idx,
                    }
                    for idx, url in enumerate(image_urls)
                    if url
                ]
                if image_rows:
                    supabase.table("review_images").insert(image_rows).execute()

        full_res = (
            supabase.table("reviews")
            .select("*, products(id, title, image_url), review_images(id, image_url, sort_order)")
            .eq("id", review_id)
            .single()
            .execute()
        )
        return jsonify(full_res.data)
    except Exception as e:
        print(f"Error updating review: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/reviews/<int:review_id>", methods=["DELETE"])
def delete_admin_review(review_id):
    try:
        supabase.table("review_images").delete().eq("review_id", review_id).execute()
        supabase.table("reviews").delete().eq("id", review_id).execute()
        return jsonify({"ok": True})
    except Exception as e:
        print(f"Error deleting review: {e}")
        return jsonify({"error": str(e)}), 500


# ─── Suppliers ─────────────────────────────────────────────────────────────

@app.route("/api/suppliers", methods=["GET"])
def get_suppliers():
    try:
        res = supabase.table("suppliers").select("*").order("name", desc=False).execute()
        return jsonify(res.data or [])
    except Exception as e:
        print(f"Error fetching suppliers: {e}")
        return jsonify([]), 200

@app.route("/api/suppliers", methods=["POST"])
def create_supplier():
    try:
        data = request.json or {}
        name = (data.get("name") or "").strip()
        if not name:
            return jsonify({"error": "Supplier name is required"}), 400
        payload = {
            "name": name,
            "phone": (data.get("phone") or "").strip() or None,
            "notes": (data.get("notes") or "").strip() or None,
        }
        res = supabase.table("suppliers").insert(payload).execute()
        if not res.data:
            return jsonify({"error": "Failed to create supplier"}), 500
        return jsonify(res.data[0]), 201
    except Exception as e:
        print(f"Error creating supplier: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/suppliers/<int:supp_id>", methods=["PUT"])
def update_supplier(supp_id):
    try:
        data = request.json or {}
        payload = {}
        if "name" in data:
            name = str(data["name"]).strip()
            if not name:
                return jsonify({"error": "Name cannot be empty"}), 400
            payload["name"] = name
        if "phone" in data:
            payload["phone"] = str(data["phone"]).strip() or None
        if "notes" in data:
            payload["notes"] = str(data["notes"]).strip() or None
        if payload:
            res = supabase.table("suppliers").update(payload).eq("id", supp_id).execute()
            if not res.data:
                return jsonify({"error": "Supplier not found"}), 404
            return jsonify(res.data[0])
        res = supabase.table("suppliers").select("*").eq("id", supp_id).single().execute()
        return jsonify(res.data)
    except Exception as e:
        print(f"Error updating supplier: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/suppliers/<int:supp_id>", methods=["DELETE"])
def delete_supplier(supp_id):
    try:
        supabase.table("suppliers").delete().eq("id", supp_id).execute()
        return jsonify({"ok": True})
    except Exception as e:
        print(f"Error deleting supplier: {e}")
        return jsonify({"error": str(e)}), 500


# ─── Stone Purchase Prices & Smart Recommendation ─────────────────────────

def calculate_cost_per_bead(price, unit, quantity=1, bead_count=None):
    price = float(price or 0)
    quantity = float(quantity or 1)
    if unit == "per_bead":
        return round(price / max(quantity, 1), 4)
    elif unit == "100_beads":
        return round(price / (100.0 * max(quantity, 1)), 4)
    elif unit in ("per_strand", "per_packet", "per_kg", "per_gram"):
        if bead_count and float(bead_count) > 0:
            return round(price / float(bead_count), 4)
        return round(price / (100.0 * max(quantity, 1)), 4)
    return round(price, 4)

@app.route("/api/stone-prices", methods=["GET"])
def get_stone_prices():
    try:
        stone_id = request.args.get("stone_id")
        quality = request.args.get("quality")
        active = request.args.get("active")
        in_stock = request.args.get("in_stock")

        query = supabase.table("stone_purchase_prices").select(
            "*, stones(id, name, slug, image_url), suppliers(id, name, phone)"
        )
        if stone_id:
            query = query.eq("stone_id", int(stone_id))
        if quality:
            query = query.eq("quality", quality)
        if active is not None and active.lower() in ("true", "1"):
            query = query.eq("is_active", True)
        if in_stock is not None and in_stock.lower() in ("true", "1"):
            query = query.eq("in_stock", True)

        query = query.order("cost_per_bead", desc=False)
        res = query.execute()
        return jsonify(res.data or [])
    except Exception as e:
        print(f"Error fetching stone prices: {e}")
        return jsonify([]), 200

@app.route("/api/stone-prices", methods=["POST"])
def create_stone_price():
    try:
        data = request.json or {}
        stone_id = data.get("stone_id")
        if not stone_id:
            return jsonify({"error": "stone_id is required"}), 400
        purchase_price = float(data.get("purchase_price") or 0)
        purchase_unit = data.get("purchase_unit") or "100_beads"
        purchase_quantity = float(data.get("purchase_quantity") or 1)
        bead_count = int(data["bead_count"]) if data.get("bead_count") else None

        cost_per_bead = float(data.get("cost_per_bead")) if data.get("cost_per_bead") is not None else calculate_cost_per_bead(
            purchase_price, purchase_unit, purchase_quantity, bead_count
        )

        payload = {
            "stone_id": int(stone_id),
            "supplier_id": int(data["supplier_id"]) if data.get("supplier_id") else None,
            "quality": (data.get("quality") or "Standard").strip(),
            "purchase_price": purchase_price,
            "purchase_unit": purchase_unit,
            "purchase_quantity": purchase_quantity,
            "bead_count": bead_count,
            "cost_per_bead": cost_per_bead,
            "purchase_date": data.get("purchase_date") or None,
            "is_active": bool(data.get("is_active", True)),
            "in_stock": bool(data.get("in_stock", True)),
            "notes": (data.get("notes") or "").strip() or None,
        }

        res = supabase.table("stone_purchase_prices").insert(payload).execute()
        if not res.data:
            return jsonify({"error": "Failed to create price record"}), 500

        full_res = (
            supabase.table("stone_purchase_prices")
            .select("*, stones(id, name, slug, image_url), suppliers(id, name, phone)")
            .eq("id", res.data[0]["id"])
            .single()
            .execute()
        )
        return jsonify(full_res.data), 201
    except Exception as e:
        print(f"Error creating stone price: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/stone-prices/<int:price_id>", methods=["PUT"])
def update_stone_price(price_id):
    try:
        data = request.json or {}
        payload = {}
        for field in ["stone_id", "supplier_id", "quality", "purchase_price", "purchase_unit", 
                      "purchase_quantity", "bead_count", "cost_per_bead", "purchase_date", "is_active", "in_stock", "notes"]:
            if field in data:
                payload[field] = data[field]

        if "purchase_price" in payload and payload["purchase_price"] is not None:
            payload["purchase_price"] = float(payload["purchase_price"])
        if "purchase_quantity" in payload and payload["purchase_quantity"] is not None:
            payload["purchase_quantity"] = float(payload["purchase_quantity"])
        if "bead_count" in payload:
            payload["bead_count"] = int(payload["bead_count"]) if payload["bead_count"] else None

        if "cost_per_bead" not in payload and "purchase_price" in payload:
            unit = payload.get("purchase_unit") or data.get("purchase_unit") or "100_beads"
            qty = payload.get("purchase_quantity") or data.get("purchase_quantity") or 1
            bc = payload.get("bead_count")
            payload["cost_per_bead"] = calculate_cost_per_bead(payload["purchase_price"], unit, qty, bc)

        if payload:
            supabase.table("stone_purchase_prices").update(payload).eq("id", price_id).execute()

        full_res = (
            supabase.table("stone_purchase_prices")
            .select("*, stones(id, name, slug, image_url), suppliers(id, name, phone)")
            .eq("id", price_id)
            .single()
            .execute()
        )
        return jsonify(full_res.data)
    except Exception as e:
        print(f"Error updating stone price: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/stone-prices/<int:price_id>", methods=["DELETE"])
def delete_stone_price(price_id):
    try:
        supabase.table("stone_purchase_prices").delete().eq("id", price_id).execute()
        return jsonify({"ok": True})
    except Exception as e:
        print(f"Error deleting stone price: {e}")
        return jsonify({"error": str(e)}), 500


# ─── Bracelet Recipes ──────────────────────────────────────────────────────

@app.route("/api/recipes", methods=["GET"])
def get_recipes():
    try:
        res = (
            supabase.table("bracelet_recipes")
            .select("*, bracelet_recipe_items(*, stones(id, name, slug, image_url))")
            .order("created_at", desc=True)
            .execute()
        )
        return jsonify(res.data or [])
    except Exception as e:
        print(f"Error fetching recipes: {e}")
        return jsonify([]), 200

@app.route("/api/recipes/<int:recipe_id>", methods=["GET"])
def get_recipe(recipe_id):
    try:
        res = (
            supabase.table("bracelet_recipes")
            .select("*, bracelet_recipe_items(*, stones(id, name, slug, image_url))")
            .eq("id", recipe_id)
            .single()
            .execute()
        )
        if not res.data:
            return jsonify({"error": "Recipe not found"}), 404
        return jsonify(res.data)
    except Exception as e:
        print(f"Error fetching recipe: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/recipes", methods=["POST"])
def create_recipe():
    try:
        data = request.json or {}
        name = (data.get("name") or "").strip()
        if not name:
            return jsonify({"error": "Recipe name is required"}), 400

        target_beads = int(data.get("target_beads") or 24)
        items = data.get("items") or []
        extra_costs = data.get("extra_costs") or {}
        profit_margin_pct = float(data.get("profit_margin_pct") or 40.0)

        # Compute costs
        stone_cost = 0.0
        for it in items:
            bc = int(it.get("bead_count") or 1)
            cpb = float(it.get("cost_per_bead") or 0)
            stone_cost += (bc * cpb)

        # Extra costs
        string_cost = float(extra_costs.get("string") or 0)
        labour_cost = float(extra_costs.get("labour") or 0)
        packaging_cost = float(extra_costs.get("packaging") or 0)
        accessories_cost = float(extra_costs.get("accessories") or 0)
        wastage_pct = float(extra_costs.get("wastage_pct") or 0)
        wastage_cost = round((stone_cost * (wastage_pct / 100.0)), 2)

        extra_cost = round(string_cost + labour_cost + packaging_cost + accessories_cost + wastage_cost, 2)
        total_cost = round(stone_cost + extra_cost, 2)

        # Suggested price
        margin_frac = min(max(profit_margin_pct / 100.0, 0), 0.95)
        suggested_price = round(total_cost / max(1.0 - margin_frac, 0.05), 2) if total_cost > 0 else 0

        recipe_payload = {
            "name": name,
            "category": data.get("category") or "Custom",
            "target_beads": target_beads,
            "extra_costs": extra_costs,
            "stone_cost": round(stone_cost, 2),
            "extra_cost": extra_cost,
            "total_cost_per_piece": total_cost,
            "suggested_price": suggested_price,
            "profit_margin_pct": profit_margin_pct,
            "notes": data.get("notes") or None,
        }

        res = supabase.table("bracelet_recipes").insert(recipe_payload).execute()
        recipe = res.data[0]

        # Insert items
        if items:
            item_rows = []
            for idx, it in enumerate(items):
                bc = int(it.get("bead_count") or 1)
                cpb = float(it.get("cost_per_bead") or 0)
                item_rows.append({
                    "recipe_id": recipe["id"],
                    "stone_id": int(it["stone_id"]),
                    "price_record_id": int(it["price_record_id"]) if it.get("price_record_id") else None,
                    "quality": it.get("quality") or "Standard",
                    "supplier_name": it.get("supplier_name") or None,
                    "bead_count": bc,
                    "cost_per_bead": cpb,
                    "total_cost": round(bc * cpb, 2),
                    "sort_order": idx,
                })
            supabase.table("bracelet_recipe_items").insert(item_rows).execute()

        full_res = (
            supabase.table("bracelet_recipes")
            .select("*, bracelet_recipe_items(*, stones(id, name, slug, image_url))")
            .eq("id", recipe["id"])
            .single()
            .execute()
        )
        return jsonify(full_res.data), 201
    except Exception as e:
        print(f"Error creating recipe: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/recipes/<int:recipe_id>", methods=["PUT"])
def update_recipe(recipe_id):
    try:
        data = request.json or {}
        payload = {}
        for field in ["name", "category", "target_beads", "extra_costs", "profit_margin_pct", "notes"]:
            if field in data:
                payload[field] = data[field]

        items = data.get("items")
        if items is not None:
            # Recompute costs
            stone_cost = 0.0
            for it in items:
                bc = int(it.get("bead_count") or 1)
                cpb = float(it.get("cost_per_bead") or 0)
                stone_cost += (bc * cpb)

            extra_costs = payload.get("extra_costs") or data.get("extra_costs") or {}
            string_cost = float(extra_costs.get("string") or 0)
            labour_cost = float(extra_costs.get("labour") or 0)
            packaging_cost = float(extra_costs.get("packaging") or 0)
            accessories_cost = float(extra_costs.get("accessories") or 0)
            wastage_pct = float(extra_costs.get("wastage_pct") or 0)
            wastage_cost = round((stone_cost * (wastage_pct / 100.0)), 2)

            extra_cost = round(string_cost + labour_cost + packaging_cost + accessories_cost + wastage_cost, 2)
            total_cost = round(stone_cost + extra_cost, 2)
            margin_pct = float(payload.get("profit_margin_pct") or data.get("profit_margin_pct") or 40.0)
            margin_frac = min(max(margin_pct / 100.0, 0), 0.95)
            suggested_price = round(total_cost / max(1.0 - margin_frac, 0.05), 2) if total_cost > 0 else 0

            payload["stone_cost"] = round(stone_cost, 2)
            payload["extra_cost"] = extra_cost
            payload["total_cost_per_piece"] = total_cost
            payload["suggested_price"] = suggested_price

            # Replace items
            supabase.table("bracelet_recipe_items").delete().eq("recipe_id", recipe_id).execute()
            if items:
                item_rows = []
                for idx, it in enumerate(items):
                    bc = int(it.get("bead_count") or 1)
                    cpb = float(it.get("cost_per_bead") or 0)
                    item_rows.append({
                        "recipe_id": recipe_id,
                        "stone_id": int(it["stone_id"]),
                        "price_record_id": int(it["price_record_id"]) if it.get("price_record_id") else None,
                        "quality": it.get("quality") or "Standard",
                        "supplier_name": it.get("supplier_name") or None,
                        "bead_count": bc,
                        "cost_per_bead": cpb,
                        "total_cost": round(bc * cpb, 2),
                        "sort_order": idx,
                    })
                supabase.table("bracelet_recipe_items").insert(item_rows).execute()

        payload["updated_at"] = "now()"
        if payload:
            supabase.table("bracelet_recipes").update(payload).eq("id", recipe_id).execute()

        full_res = (
            supabase.table("bracelet_recipes")
            .select("*, bracelet_recipe_items(*, stones(id, name, slug, image_url))")
            .eq("id", recipe_id)
            .single()
            .execute()
        )
        return jsonify(full_res.data)
    except Exception as e:
        print(f"Error updating recipe: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/recipes/<int:recipe_id>", methods=["DELETE"])
def delete_recipe(recipe_id):
    try:
        supabase.table("bracelet_recipe_items").delete().eq("recipe_id", recipe_id).execute()
        supabase.table("bracelet_recipes").delete().eq("id", recipe_id).execute()
        return jsonify({"ok": True})
    except Exception as e:
        print(f"Error deleting recipe: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/recipes/<int:recipe_id>/recalculate", methods=["POST"])
def recalculate_recipe(recipe_id):
    try:
        # Fetch current recipe
        rec_res = (
            supabase.table("bracelet_recipes")
            .select("*, bracelet_recipe_items(*)")
            .eq("id", recipe_id)
            .single()
            .execute()
        )
        if not rec_res.data:
            return jsonify({"error": "Recipe not found"}), 404
        recipe = rec_res.data
        items = recipe.get("bracelet_recipe_items") or []

        changes = []
        new_stone_cost = 0.0

        for it in items:
            s_id = it.get("stone_id")
            qual = it.get("quality")
            old_cpb = float(it.get("cost_per_bead") or 0)
            bc = int(it.get("bead_count") or 1)

            # Query best active & in-stock price
            price_res = (
                supabase.table("stone_purchase_prices")
                .select("*, suppliers(name)")
                .eq("stone_id", s_id)
                .eq("quality", qual)
                .eq("is_active", True)
                .eq("in_stock", True)
                .order("cost_per_bead", desc=False)
                .limit(1)
                .execute()
            )
            if price_res.data and len(price_res.data) > 0:
                best_price = price_res.data[0]
                new_cpb = float(best_price.get("cost_per_bead") or 0)
                supp_name = best_price.get("suppliers", {}).get("name") if best_price.get("suppliers") else None
                price_rec_id = best_price.get("id")
            else:
                new_cpb = old_cpb
                supp_name = it.get("supplier_name")
                price_rec_id = it.get("price_record_id")

            new_stone_cost += (bc * new_cpb)
            changes.append({
                "item_id": it.get("id"),
                "stone_id": s_id,
                "quality": qual,
                "bead_count": bc,
                "old_cost_per_bead": old_cpb,
                "new_cost_per_bead": new_cpb,
                "old_total": round(bc * old_cpb, 2),
                "new_total": round(bc * new_cpb, 2),
                "supplier_name": supp_name,
                "price_record_id": price_rec_id,
                "diff": round((new_cpb - old_cpb) * bc, 2),
            })

        extra_costs = recipe.get("extra_costs") or {}
        string_cost = float(extra_costs.get("string") or 0)
        labour_cost = float(extra_costs.get("labour") or 0)
        packaging_cost = float(extra_costs.get("packaging") or 0)
        accessories_cost = float(extra_costs.get("accessories") or 0)
        wastage_pct = float(extra_costs.get("wastage_pct") or 0)
        wastage_cost = round((new_stone_cost * (wastage_pct / 100.0)), 2)

        new_extra_cost = round(string_cost + labour_cost + packaging_cost + accessories_cost + wastage_cost, 2)
        new_total_cost = round(new_stone_cost + new_extra_cost, 2)
        margin_pct = float(recipe.get("profit_margin_pct") or 40.0)
        margin_frac = min(max(margin_pct / 100.0, 0), 0.95)
        new_suggested_price = round(new_total_cost / max(1.0 - margin_frac, 0.05), 2) if new_total_cost > 0 else 0

        req_body = request.json or {}
        apply_update = bool(req_body.get("apply", False))
        if apply_update:
            supabase.table("bracelet_recipes").update({
                "stone_cost": round(new_stone_cost, 2),
                "extra_cost": new_extra_cost,
                "total_cost_per_piece": new_total_cost,
                "suggested_price": new_suggested_price,
                "updated_at": "now()",
            }).eq("id", recipe_id).execute()

            for ch in changes:
                supabase.table("bracelet_recipe_items").update({
                    "cost_per_bead": ch["new_cost_per_bead"],
                    "total_cost": ch["new_total"],
                    "supplier_name": ch["supplier_name"],
                    "price_record_id": ch["price_record_id"],
                }).eq("id", ch["item_id"]).execute()

        return jsonify({
            "recipe_id": recipe_id,
            "old_total_cost": float(recipe.get("total_cost_per_piece") or 0),
            "new_total_cost": new_total_cost,
            "cost_difference": round(new_total_cost - float(recipe.get("total_cost_per_piece") or 0), 2),
            "new_suggested_price": new_suggested_price,
            "applied": apply_update,
            "item_changes": changes,
        })
    except Exception as e:
        print(f"Error recalculating recipe: {e}")
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    os.makedirs("static", exist_ok=True)
    app.run(debug=True, host="0.0.0.0", port=5000)
