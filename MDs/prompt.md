# CAMBAY CRYSTAL / GAJANANGEMS – Gemstone Bracelet Cost Calculator (Admin Panel)

## 1. Project Context & Objective

We are developing a **Gemstone Bracelet Cost Calculator & Recipe Manager** integrated directly inside the existing **CAMBAY CRYSTAL / GAJANANGEMS Admin Panel (`admin-page`)**.

### Business Context:
- I am a wholesale reseller and manufacturer of gemstone crystal bracelets.
- I purchase raw gemstone beads in bulk from multiple suppliers. Stones have different qualities (A, AA, AAA, etc.) and varying purchase prices depending on the supplier and batch.
- I manufacture customized bracelets combining multiple gemstone types (e.g., 24-bead Dhanyog bracelet with 6 different stones).
- **Primary Use Case:** **I mostly use this admin panel from my mobile smartphone** (often while chatting with wholesale buyers on WhatsApp or visiting bead suppliers in the gemstone market).

### Core Goals:
1. Maintain raw gemstone bead purchase prices by supplier, quality, and stock status.
2. **Smart Supplier Recommendation & Price Comparison:** Automatically recommend and select the lowest cost-per-bead supplier by default, with transparent price comparison and 1-tap manual override.
3. Build custom bracelet recipes by selecting gemstones and bead quantities.
4. Automatically calculate accurate per-bracelet raw material and manufacturing costs.
5. Instantly calculate wholesale bulk pricing and profit margins (e.g., for 50, 100, 500, 1000 pieces).
6. Save, reload, duplicate, and recalculate recipes with updated stone prices.
7. **Keep it simple, fast, and 100% mobile-friendly** with touch-friendly controls and zero unnecessary complexity.

---

## 2. Existing Codebase & Technology Stack (Strict Requirements)

The feature must be integrated directly into the existing project without introducing new frameworks or separate servers:

- **Repository Root:** `admin-page/`
- **Backend:** Python 3 + **Flask** (`app.py`), using `supabase-py` (`Client`) with `SUPABASE_SERVICE_ROLE_KEY` / `SUPABASE_KEY`.
- **Database:** **Supabase PostgreSQL**.
  - **IMPORTANT:** An active `public.stones` table already exists with 36+ stones (`id`, `name`, `slug`, `image_url`, `description`, `available`). **Do NOT create a redundant stone master table.** Link directly to the existing `stones` table.
- **Frontend:** Single-page Vanilla HTML5, CSS3, and JavaScript in `admin-page/static/index.html`.
  - **No npm build steps, no React, no Vue.** Pure vanilla JS DOM manipulation and `fetch(API + '/api/...')`.
  - Reuse the existing **dark luxury design system**:
    - Colors: `--bg: #0f0e0c`, `--bg2: #181611`, `--bg3: #211e18`, `--border: #2e2a22`, `--gold: #c9a84c`, `--gold-dim: #8a6f2e`, `--text: #e8e0cc`, `--text-dim: #8a8070`.
    - Fonts: `'Cormorant Garamond', serif` for titles/values, `'Inter', sans-serif` for body/inputs.
    - Built-in utilities:
      - `goTo(page)` for view switching (`#page-calculator`).
      - `toast(msg, type)` for notifications (`success` or `error`).
      - `confirm(title, text, callback)` for deletion prompts.
      - Modal overlay structure (`.modal-overlay`, `.modal`).

---

## 3. Simplicity & Mobile-First UX Guidelines (High Priority)

> **CRITICAL REQUIREMENT:** Mostly accessed via mobile phone screens (360px – 480px width). Keep the interface clean, compact, and uncluttered. Avoid overly complex multi-page sub-navigation or wide horizontal data tables.

### Mobile-First Design Principles:
1. **Unified 3-Tab Layout (No Deep Sub-Menus):**
   Instead of 6 separate pages, implement a single sidebar item **`📿 Cost Calculator`** with 3 intuitive top tabs inside `#page-calculator`:
   - **Tab 1: Calculator & Builder** (The active interactive workspace)
   - **Tab 2: Saved Recipes** (Saved bracelet recipes with 1-tap reload)
   - **Tab 3: Stone Prices & Suppliers** (Price list & supplier records)

2. **Responsive Stone Entry Cards (No Cramped Tables on Mobile):**
   - On desktop, stone items can display as a compact table row.
   - On mobile, each stone entry must render as a **stacked touch-card**:
     - Stone selector dropdown (searchable/filtered).
     - Quality selector (`AAA`, `AA`, `A`, etc.).
     - **Auto-selected Best Supplier pill** (e.g., `⭐ Best Price: Supplier A @ ₹5.00/bead`).
     - Quick "Compare Suppliers" tap button to view alternatives.
     - Bead count with large `[-]` and `[+]` tap steppers + direct numeric input (`inputmode="numeric"`).
     - Live row subtotal (`₹XX.XX`) and a clear trash/delete icon.

3. **Sticky Bottom Summary Bar on Mobile:**
   - As the user adds 4–8 stone rows and scrolls down on a smartphone, keep a **sticky bottom bar** fixed to the screen showing:
     - **Bead Count:** e.g., `24 / 24 beads` (green when valid, yellow/red if under/over).
     - **Cost / Piece:** `₹78.50`.
     - **Action Buttons:** Quick `[Bulk Quote]` and `[Save Recipe]`.

4. **1-Tap Wholesale Bulk Quote Chips:**
   - Wholesale buyers ask for quotes for standard quantities on WhatsApp. Provide instant tap chips:
     `[1 Pc]` `[10]` `[25]` `[50]` `[100]` `[250]` `[500]` `[1000]`
   - Tapping any chip immediately displays the total production cost, suggested wholesale selling price, and profit margin.

5. **Quick "Copy Quote to WhatsApp" Button:**
   - Format the recipe breakdown into a clean text summary ready to paste into WhatsApp with 1 tap (e.g., `Dhanyog Bracelet | 24 Beads | Bulk 100 pcs: ₹7,500`).

6. **Touch Ergonomics:**
   - Minimum tap target size: 44px × 44px for buttons and touch controls.
   - Large numeric inputs with `inputmode="decimal"` or `inputmode="numeric"`.
   - Modals styled as smooth bottom sheets on mobile screens (`border-radius: 14px 14px 0 0; max-height: 92vh;`).

---

## 4. Database Schema (Supabase PostgreSQL)

Keep the database structure lean, normalized, and practical. Run this migration script in the Supabase SQL editor:

```sql
-- 1. Suppliers Table
CREATE TABLE IF NOT EXISTS public.suppliers (
  id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name        text NOT NULL UNIQUE,
  phone       text,
  notes       text,
  created_at  timestamp with time zone NOT NULL DEFAULT now()
);

-- 2. Stone Purchase Prices (Links to existing public.stones)
CREATE TABLE IF NOT EXISTS public.stone_purchase_prices (
  id                bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  stone_id          bigint NOT NULL REFERENCES public.stones(id) ON DELETE CASCADE,
  supplier_id       bigint REFERENCES public.suppliers(id) ON DELETE SET NULL,
  quality           text NOT NULL DEFAULT 'Standard', -- A, AA, AAA, Premium, etc.
  purchase_price    numeric(10, 2) NOT NULL,          -- e.g. 500.00
  purchase_unit     text NOT NULL DEFAULT '100_beads',-- per_bead, 100_beads, per_strand, per_kg
  purchase_quantity numeric(10, 2) NOT NULL DEFAULT 1,-- e.g. 1 packet, 100 beads, etc.
  bead_count        integer,                          -- total beads obtained from this purchase
  cost_per_bead     numeric(10, 4) NOT NULL,          -- computed: e.g. 500 / 100 = 5.0000
  purchase_date     date DEFAULT CURRENT_DATE,
  is_active         boolean NOT NULL DEFAULT true,    -- Active price record
  in_stock          boolean NOT NULL DEFAULT true,    -- Stock availability for recommendations
  notes             text,
  created_at        timestamp with time zone NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_stone_prices_stone_id ON public.stone_purchase_prices(stone_id);
CREATE INDEX IF NOT EXISTS idx_stone_prices_supplier_id ON public.stone_purchase_prices(supplier_id);
CREATE INDEX IF NOT EXISTS idx_stone_prices_lookup ON public.stone_purchase_prices(stone_id, quality, is_active, in_stock);

-- 3. Bracelet Recipes Table
CREATE TABLE IF NOT EXISTS public.bracelet_recipes (
  id                  bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name                text NOT NULL,
  category            text DEFAULT 'Custom',            -- Astrology, Healing, Chakra, Wealth, etc.
  target_beads        integer NOT NULL DEFAULT 24,
  extra_costs         jsonb DEFAULT '{}'::jsonb,        -- { string: 5, labour: 10, packaging: 5, wastage_pct: 0 }
  stone_cost          numeric(10, 2) NOT NULL DEFAULT 0,
  extra_cost          numeric(10, 2) NOT NULL DEFAULT 0,
  total_cost_per_piece numeric(10, 2) NOT NULL DEFAULT 0,
  suggested_price     numeric(10, 2) DEFAULT 0,
  profit_margin_pct   numeric(5, 2) DEFAULT 40.0,
  notes               text,
  created_at          timestamp with time zone NOT NULL DEFAULT now(),
  updated_at          timestamp with time zone NOT NULL DEFAULT now()
);

-- 4. Bracelet Recipe Items (Stone composition)
CREATE TABLE IF NOT EXISTS public.bracelet_recipe_items (
  id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  recipe_id       bigint NOT NULL REFERENCES public.bracelet_recipes(id) ON DELETE CASCADE,
  stone_id        bigint NOT NULL REFERENCES public.stones(id) ON DELETE RESTRICT,
  price_record_id bigint REFERENCES public.stone_purchase_prices(id) ON DELETE SET NULL,
  quality         text,
  supplier_name   text,
  bead_count      integer NOT NULL DEFAULT 1,
  cost_per_bead   numeric(10, 4) NOT NULL DEFAULT 0,
  total_cost      numeric(10, 2) NOT NULL DEFAULT 0,
  sort_order      integer NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_recipe_items_recipe_id ON public.bracelet_recipe_items(recipe_id);

-- Row Level Security (RLS) - Matches existing codebase pattern
ALTER TABLE public.suppliers ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.stone_purchase_prices ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.bracelet_recipes ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.bracelet_recipe_items ENABLE ROW LEVEL SECURITY;

CREATE POLICY "suppliers_all" ON public.suppliers FOR ALL USING (true);
CREATE POLICY "stone_prices_all" ON public.stone_purchase_prices FOR ALL USING (true);
CREATE POLICY "bracelet_recipes_all" ON public.bracelet_recipes FOR ALL USING (true);
CREATE POLICY "bracelet_recipe_items_all" ON public.bracelet_recipe_items FOR ALL USING (true);
```

---

## 5. Feature Breakdown & Logic

### Feature 1: Smart Supplier Recommendation & Price Comparison (High Priority)

I do not want to manually select a supplier every time I build a bracelet. The calculator must automate this intelligence while remaining completely transparent.

#### Business Logic & Rules:
1. **Automatic Best Supplier Selection:**
   - When a gemstone and quality (e.g., Pyrite, AAA) are selected in a row, query all matching price records where `is_active = true` and `in_stock = true`.
   - Automatically sort by `cost_per_bead ASC` and auto-select the supplier with the **lowest cost per bead**.
   - The calculator immediately computes the row subtotal using this recommended best supplier's price.
2. **Apples-to-Apples Comparison Only:**
   - Always compare prices for the **exact same gemstone and quality**. Never compare AAA prices against AA or A prices.
3. **Availability & Stock Filtering:**
   - If a supplier's price record is marked `is_active = false` or `in_stock = false`, exclude it from the automatic recommendation.
4. **Equal Lowest Prices:**
   - If multiple suppliers offer the exact same lowest price, select the first available and badge them as `⭐ Best Price (Tied)`.
5. **Transparent Price Comparison (Mobile Bottom-Sheet / Popover):**
   - Provide a clean tap action on the stone row: `📊 Compare (N Suppliers)`.
   - Tapping it opens a compact comparison view showing:
     - Supplier Name
     - Quality (matching selected quality)
     - Purchase Unit & Price (e.g. ₹500 / 100 beads)
     - Cost Per Bead (e.g. ₹5.00)
     - Difference compared to the cheapest supplier (e.g., `⭐ Best Price`, `+₹0.50 (+10%)`, `+₹1.20 (+24%)`)
     - In-Stock status
6. **1-Tap Manual Override:**
   - Although the best supplier is selected by default, the user can tap any alternative supplier from the comparison list to override the recommendation immediately.
   - If overridden, the row updates its calculations to the chosen supplier and displays a subtle `Custom Supplier` tag with an option to revert back to `Reset to Best Price`.

---

### Tab 1: 📿 Calculator & Bracelet Builder (Main View)
1. **Header Inputs:**
   - Bracelet Name (e.g. `Dhanyog Wealth Bracelet`).
   - Category (Select: `Astrology`, `Healing`, `Chakra`, `Wealth`, `Custom`).
   - Target Bead Count (default `24`, easily editable or quick buttons: `21`, `24`, `27`, `108`).
2. **Dynamic Stone Rows:**
   - Button: `＋ Add Stone`.
   - Each row allows:
     - Stone dropdown (from existing `stones` table).
     - Quality dropdown/pills (`AAA`, `AA`, `A`, `Premium`).
     - **Supplier Display:** Shows the auto-recommended `⭐ Best Price: [Supplier Name] (₹X.XX/bead)` with a `Compare (N) ▾` button for 1-tap manual override.
     - Bead count stepper `[-]` `[ 4 ]` `[+]`.
     - Live subtotal: `Bead Count × Cost Per Bead`.
     - Remove row button `✕`.
3. **Optional Additional Costs (Collapsible Accordion on Mobile):**
   - Elastic / String Cost (e.g., ₹5).
   - Spacer Beads / Accessories Cost (e.g., ₹0).
   - Labour Cost (e.g., ₹10).
   - Packaging / Pouch Cost (e.g., ₹5).
   - Wastage Percentage (e.g., 0% or 5%).
4. **Live Calculation Summary:**
   - Raw Stone Cost = Sum of stone row costs.
   - Additional Cost = String + Accessories + Labour + Packaging + (Wastage % of stones).
   - **Total Manufacturing Cost Per Bracelet = Raw Stone Cost + Additional Cost**.
5. **Bulk Quantity & Margin Calculator:**
   - Quick quantity chips: `[10]` `[25]` `[50]` `[100]` `[500]` `[1000]` + custom quantity input.
   - Profit Margin slider or input (e.g., 40%).
   - Displays:
     - Total Manufacturing Cost for N pieces.
     - Suggested Wholesale Selling Price per piece & total.
     - Projected Net Profit.
6. **Action Buttons:**
   - `💾 Save Recipe` (Saves to `bracelet_recipes` and `bracelet_recipe_items`).
   - `📋 Copy Quote for WhatsApp` (Generates formatted text).
   - `🔄 Reset Calculator`.

---

### Tab 2: 📋 Saved Recipes
1. List of saved recipes rendered as clean, touch-friendly mobile cards.
2. Each card displays:
   - Bracelet Name & Category tag.
   - Total beads and stone count (e.g., `24 Beads • 6 Stones`).
   - Cost per piece: `₹75.00` | Suggested Selling Price: `₹150.00`.
   - Updated date.
3. Actions on each card:
   - **Load in Calculator:** Populates Tab 1 instantly with full stone list & settings.
   - **Recalculate:** Checks if current stone prices have changed, shows the old vs new cost, and updates with user confirmation.
   - **Duplicate:** Creates a copy for quick customization.
   - **Delete:** Prompts confirm dialog and removes recipe.

---

### Tab 3: 🏷️ Stone Prices & Suppliers
1. **Stone Prices List:**
   - Filter by stone name (search input).
   - Card/table showing: Stone Name, Quality (AAA/AA/A), Supplier, Purchase Price, Unit, Calculated Cost/Bead, and Stock Status.
   - In-Stock (`in_stock`) toggle switch & Active/Inactive toggle switch.
   - `＋ Add Purchase Price` modal button.
2. **Add / Edit Price Modal (Mobile Bottom-Sheet):**
   - Stone (dropdown from existing `stones`).
   - Supplier (dropdown with option to `+ Add Supplier`).
   - Quality (text or quick pills: `A`, `AA`, `AAA`, `Premium`).
   - Purchase Price (₹).
   - Purchase Unit dropdown:
     - `Per Bead` → Cost/Bead = Price.
     - `Per 100 Beads` → Cost/Bead = Price ÷ 100.
     - `Per Strand (specify beads)` → Cost/Bead = Price ÷ Bead Count.
     - `Per Gram / Kg` → Price ÷ Total Beads obtained.
   - In Stock checkbox / toggle (defaults to checked).
   - Automatically shows **Calculated Cost Per Bead** in real time.
3. **Simple Supplier Management:**
   - Quick modal or section to add/edit suppliers (`name`, `phone`, `notes`).

---

## 6. Practical Verification Example: Dhanyog Bracelet

Use this exact configuration to test and verify the calculator and smart supplier selection:

- **Bracelet Name:** Dhanyog Bracelet
- **Target Beads:** 24

### Stone Composition & Supplier Comparison Test:
1. **Pyrite (AAA):**
   - Supplier A: ₹500 / 100 beads = ₹5.00/bead (In Stock) → **AUTO-SELECTED (Best Price)**
   - Supplier B: ₹550 / 100 beads = ₹5.50/bead (+₹0.50)
   - 4 beads × ₹5.00 = **₹20.00**
2. **Citrine (AAA):**
   - Supplier A: ₹800 / 100 beads = ₹8.00/bead → **AUTO-SELECTED (Best Price)**
   - Supplier C: ₹900 / 100 beads = ₹9.00/bead (+₹1.00)
   - 4 beads × ₹8.00 = **₹32.00**
3. **Green Aventurine (AA):**
   - Supplier B: ₹250 / 100 beads = ₹2.50/bead → **AUTO-SELECTED (Best Price)**
   - 4 beads × ₹2.50 = **₹10.00**
4. **Tiger Eye (AA):**
   - Supplier A: ₹250 / 100 beads = ₹2.50/bead → **AUTO-SELECTED (Best Price)**
   - 4 beads × ₹2.50 = **₹10.00**
5. **Clear Quartz (AA):**
   - Supplier B: ₹200 / 100 beads = ₹2.00/bead → **AUTO-SELECTED (Best Price)**
   - 4 beads × ₹2.00 = **₹8.00**
6. **Green Jade (AA):**
   - Supplier C: ₹250 / 100 beads = ₹2.50/bead → **AUTO-SELECTED (Best Price)**
   - 4 beads × ₹2.50 = **₹10.00**

- **Total Stone Cost:** ₹90.00
- **Additional Costs:**
  - Elastic String: ₹4.00
  - Labour: ₹6.00
  - Velvet Pouch / Packaging: ₹5.00
- **Total Manufacturing Cost Per Bracelet:** **₹105.00**
- **Bulk Cost for 100 bracelets:** ₹10,500.00
- **Wholesale Price @ 40% Margin:** ₹175.00 / piece (Total: ₹17,500 | Profit: ₹7,000)

---

## 7. Backend API Endpoints to Implement (`admin-page/app.py`)

Add the following standard REST routes to `app.py`:

```python
# ─── Suppliers ─────────────────────────────────────────────────────────────
@app.route("/api/suppliers", methods=["GET"])
@app.route("/api/suppliers", methods=["POST"])
@app.route("/api/suppliers/<int:supp_id>", methods=["PUT", "DELETE"])

# ─── Stone Prices & Comparison ─────────────────────────────────────────────
# Supports ?stone_id=<id>&quality=<quality>&in_stock=true&active=true (auto-ordered by cost_per_bead ASC)
@app.route("/api/stone-prices", methods=["GET"])
@app.route("/api/stone-prices", methods=["POST"])
@app.route("/api/stone-prices/<int:price_id>", methods=["PUT", "DELETE"])

# ─── Bracelet Recipes ──────────────────────────────────────────────────────
@app.route("/api/recipes", methods=["GET"])
@app.route("/api/recipes/<int:recipe_id>", methods=["GET"])
@app.route("/api/recipes", methods=["POST"])               # Saves recipe + recipe_items in transaction/batch
@app.route("/api/recipes/<int:recipe_id>", methods=["PUT", "DELETE"])
@app.route("/api/recipes/<int:recipe_id>/recalculate", methods=["POST"]) # Recalculates with latest active prices
```

---

## 8. Frontend Integration Details (`admin-page/static/index.html`)

1. **Sidebar Navigation:**
   - In `<nav class="sidebar-nav">`, under a new or existing section label, add:
     ```html
     <div class="nav-item" onclick="goTo('calculator')">
       <span class="icon">📿</span> Calculator
     </div>
     ```
2. **Page Container:**
   - In `<div class="content">`, add:
     ```html
     <div class="page" id="page-calculator">
       <!-- 3 Tabs Navigation -->
       <div class="calc-tabs">
         <button class="calc-tab-btn active" onclick="switchCalcTab('builder')">📿 Calculator</button>
         <button class="calc-tab-btn" onclick="switchCalcTab('recipes')">📋 Saved Recipes (<span id="calc-recipe-count">0</span>)</button>
         <button class="calc-tab-btn" onclick="switchCalcTab('prices')">🏷️ Stone Prices</button>
       </div>
       ...
     </div>
     ```
3. **Smart Supplier Selection & Comparison UI (Mobile-Optimized):**
   - Each stone card has a recommendation badge:
     ```html
     <div class="best-supplier-pill">
       <span class="badge-gold">⭐ Best Price</span>
       <span class="supplier-title" id="supp-name-0">Supplier A (₹5.00/bead)</span>
       <button class="btn btn-ghost btn-sm" onclick="openSupplierCompareModal(0)">Compare (3) ▾</button>
     </div>
     ```
   - When tapped, a mobile bottom-sheet opens displaying a list of all suppliers for that stone & quality, showing price per bead, difference (`+₹0.50`), stock status, and a button to select/override.
4. **Responsive Mobile Styles:**
   - Add targeted styles inside the existing `@media (max-width: 768px)` block:
     - Touch buttons and steppers (`.stepper-btn { width: 38px; height: 38px; font-size: 1.2rem; }`).
     - Stone row mobile cards (`.stone-card-row { display: flex; flex-direction: column; gap: 8px; padding: 12px; background: var(--bg3); border-radius: 8px; }`).
     - Mobile sticky bottom summary bar (`.mobile-calc-bar { position: sticky; bottom: 0; background: var(--bg2); border-top: 1px solid var(--border); padding: 12px 16px; display: flex; justify-content: space-between; align-items: center; z-index: 40; }`).
5. **JavaScript Implementation:**
   - Follow the existing vanilla JS patterns in `index.html`:
     - Global state variables: `allStones = []`, `allPrices = []`, `savedRecipes = []`, `currentRecipeRows = []`.
     - Smart Recommendation Helper:
       ```javascript
       function getBestSupplierPrice(stoneId, quality) {
         const matching = allPrices.filter(p => p.stone_id == stoneId && p.quality === quality && p.is_active && p.in_stock);
         matching.sort((a, b) => a.cost_per_bead - b.cost_per_bead);
         return matching.length > 0 ? matching[0] : null;
       }
       ```
     - Live calculations triggered on stone/quality change events, automatically applying the best supplier.
     - Toast notifications (`toast('Recipe saved successfully!')`) and confirmation prompts (`confirm('Delete Recipe', ...)`).

---

## 9. Deliverables Expected

When implementing this prompt, provide:
1. The **Supabase SQL migration script** ready to run in the SQL editor (with `in_stock` column and indexes).
2. The exact code additions to `admin-page/app.py`.
3. The exact HTML, CSS, and JavaScript additions to `admin-page/static/index.html` (including the automatic best supplier selector and mobile comparison sheet).
4. Verification confirmation using the **Dhanyog Bracelet** test case with multiple competing suppliers.
5. Confirmation that none of the existing admin panels (Products, Categories, Stones, Orders, Reviews) were broken or altered.
