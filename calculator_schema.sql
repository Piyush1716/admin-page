-- ==============================================================================
-- CAMBAY CRYSTAL / GAJANANGEMS - Gemstone Bracelet Cost Calculator Schema
-- Run this script in your Supabase SQL Editor:
-- https://supabase.com/dashboard/project/iucgcqwfbpigbnmykjko/sql/new
--
-- This script creates the core database tables, indexes, and RLS policies:
--   1. public.suppliers
--   2. public.stone_purchase_prices
--   3. public.bracelet_recipes
--   4. public.bracelet_recipe_items
--
-- Note:
--   To clean up old dummy data and seed genuine rates from
--   "Line Rates - Cambay Crystal - Sheet1.csv", run "calculator_seed.sql".
-- ==============================================================================

-- 1. Suppliers Table
CREATE TABLE IF NOT EXISTS public.suppliers (
  id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name        text NOT NULL UNIQUE,
  phone       text,
  notes       text,
  created_at  timestamp with time zone NOT NULL DEFAULT now()
);

-- 2. Stone Purchase Prices Table (Links directly to existing public.stones)
CREATE TABLE IF NOT EXISTS public.stone_purchase_prices (
  id                bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  stone_id          bigint NOT NULL REFERENCES public.stones(id) ON DELETE CASCADE,
  supplier_id       bigint REFERENCES public.suppliers(id) ON DELETE SET NULL,
  quality           text NOT NULL DEFAULT 'Standard', -- Die, A, AA, AAA
  purchase_price    numeric(10, 2) NOT NULL,          -- e.g. 185.00 (per 100 beads)
  purchase_unit     text NOT NULL DEFAULT '100_beads',-- per_bead, 100_beads, per_strand, per_kg
  purchase_quantity numeric(10, 2) NOT NULL DEFAULT 1,
  bead_count        integer,                          -- total beads obtained from this purchase
  cost_per_bead     numeric(10, 4) NOT NULL,          -- computed: purchase_price / 100
  purchase_date     date DEFAULT CURRENT_DATE,
  is_active         boolean NOT NULL DEFAULT true,
  in_stock          boolean NOT NULL DEFAULT true,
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
  category            text DEFAULT 'Custom',
  target_beads        integer NOT NULL DEFAULT 24,
  extra_costs         jsonb DEFAULT '{"string": 4, "labour": 6, "packaging": 5, "wastage_pct": 0}'::jsonb,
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

-- 5. Row Level Security (RLS)
ALTER TABLE public.suppliers ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.stone_purchase_prices ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.bracelet_recipes ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.bracelet_recipe_items ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "suppliers_all" ON public.suppliers;
CREATE POLICY "suppliers_all" ON public.suppliers FOR ALL USING (true);

DROP POLICY IF EXISTS "stone_prices_all" ON public.stone_purchase_prices;
CREATE POLICY "stone_prices_all" ON public.stone_purchase_prices FOR ALL USING (true);

DROP POLICY IF EXISTS "bracelet_recipes_all" ON public.bracelet_recipes;
CREATE POLICY "bracelet_recipes_all" ON public.bracelet_recipes FOR ALL USING (true);

DROP POLICY IF EXISTS "bracelet_recipe_items_all" ON public.bracelet_recipe_items;
CREATE POLICY "bracelet_recipe_items_all" ON public.bracelet_recipe_items FOR ALL USING (true);
