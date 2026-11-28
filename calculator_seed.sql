-- ==============================================================================
-- CAMBAY CRYSTAL / GAJANANGEMS - Clean Dummy Data & Seed Real Line Rates
-- Run this script in your Supabase SQL Editor:
-- https://supabase.com/dashboard/project/iucgcqwfbpigbnmykjko/sql/new
--
-- Purpose:
--   1. Clean up old dummy/test suppliers ('Supplier A', 'Supplier B', 'Supplier C')
--      and their dummy stone prices.
--   2. Ensure all gemstones from the CSV exist in public.stones.
--   3. Create real suppliers: 'Rahi Gems', 'Jaipur Gems', 'Glass Line', 'Ankit Line'.
--   4. Insert genuine purchase rates from "Line Rates - Cambay Crystal - Sheet1.csv".
--
-- Pricing Rules & Conventions:
--   - Rates in the CSV are per 100 beads (cost_per_bead = purchase_price / 100.00).
--   - Quality grades:
--       * Rahi Gems: Die (Die cut/polished), A, AA, AAA
--       * Jaipur Gems: Single wholesale strand rate (AA / AAA)
--       * Glass Line: Commercial/Glass line rate (A / AA)
--       * Ankit Line: Secondary wholesale line rate (A / AA / AAA)
--
-- Safe & Idempotent: Can be re-run at any time without creating duplicate data.
-- ==============================================================================

-- ==============================================================================
-- 1. ENSURE ALL CSV GEMSTONES EXIST IN public.stones
-- ==============================================================================
INSERT INTO public.stones (name, slug, available)
SELECT 'Black Agate', 'black-agate', true
WHERE NOT EXISTS (SELECT 1 FROM public.stones WHERE name ILIKE '%Black Agate%');

INSERT INTO public.stones (name, slug, available)
SELECT 'Sunstone', 'sunstone', true
WHERE NOT EXISTS (SELECT 1 FROM public.stones WHERE name ILIKE '%Sunstone%');

INSERT INTO public.stones (name, slug, available)
SELECT 'Milky Quartz', 'milky-quartz', true
WHERE NOT EXISTS (SELECT 1 FROM public.stones WHERE name ILIKE '%Milky Quartz%');

INSERT INTO public.stones (name, slug, available)
SELECT 'Dhan Yog Bracelet', 'dhan-yog-bracelet', true
WHERE NOT EXISTS (SELECT 1 FROM public.stones WHERE name ILIKE '%Dhan Yog%');


-- ==============================================================================
-- 2. CLEANUP OLD DUMMY / TEST DATA (Safe & Idempotent)
-- ==============================================================================
-- Remove recipe items linked to old prices if any
DELETE FROM public.bracelet_recipe_items
WHERE price_record_id IN (
  SELECT sp.id FROM public.stone_purchase_prices sp
  JOIN public.suppliers su ON su.id = sp.supplier_id
  WHERE su.name LIKE 'Supplier %' 
     OR su.name IN ('Rahi Gems', 'Jaipur Gems', 'Glass Line', 'Ankit Line')
);

-- Remove old dummy prices (Supplier A/B/C) and existing records from real suppliers
DELETE FROM public.stone_purchase_prices
WHERE supplier_id IN (
  SELECT id FROM public.suppliers 
  WHERE name LIKE 'Supplier %' 
     OR name IN ('Rahi Gems', 'Jaipur Gems', 'Glass Line', 'Ankit Line')
)
OR notes ILIKE '%dummy%'
OR notes ILIKE '%test%';

-- Remove old dummy suppliers
DELETE FROM public.suppliers 
WHERE name LIKE 'Supplier %';


-- ==============================================================================
-- 3. INSERT REAL SUPPLIERS (from Line Rates CSV)
-- ==============================================================================
INSERT INTO public.suppliers (name, phone, notes)
VALUES
  ('Rahi Gems',    NULL, 'Primary supplier from Khambhat. Provides Die, A, AA, AAA quality grades.'),
  ('Jaipur Gems',  NULL, 'Jaipur-based supplier. Single rate per stone line.'),
  ('Glass Line',   NULL, 'Glass/low-cost bead supplier. Good for commercial mixing.'),
  ('Ankit Line',   NULL, 'Secondary line rate supplier.')
ON CONFLICT (name) DO UPDATE 
  SET notes = EXCLUDED.notes;


-- ==============================================================================
-- 4. INSERT REAL STONE PRICES (from Line Rates CSV)
-- All purchase_price values are per 100 beads (cost_per_bead = purchase_price / 100).
-- ==============================================================================
DO $$
DECLARE
  supp_rahi   bigint;
  supp_jaipur bigint;
  supp_glass  bigint;
  supp_ankit  bigint;

  s_amethyst     bigint;
  s_black_agate  bigint;
  s_black_obsid  bigint;
  s_carnelian    bigint;
  s_citrine      bigint;
  s_clear_quartz bigint;
  s_dhanyog      bigint;
  s_grn_aventur  bigint;
  s_grn_jade     bigint;
  s_gold_hematit bigint;
  s_howlite      bigint;
  s_lapis        bigint;
  s_malachite    bigint;
  s_pyrite       bigint;
  s_red_jasper   bigint;
  s_rose_quartz  bigint;
  s_sodalite     bigint;
  s_sunstone     bigint;
  s_tiger_eye    bigint;
  s_milky_quartz bigint;
  s_amazonite    bigint;
  s_blue_agate   bigint;
BEGIN
  -- Supplier IDs
  SELECT id INTO supp_rahi   FROM public.suppliers WHERE name = 'Rahi Gems'   LIMIT 1;
  SELECT id INTO supp_jaipur FROM public.suppliers WHERE name = 'Jaipur Gems' LIMIT 1;
  SELECT id INTO supp_glass  FROM public.suppliers WHERE name = 'Glass Line'  LIMIT 1;
  SELECT id INTO supp_ankit  FROM public.suppliers WHERE name = 'Ankit Line'  LIMIT 1;

  -- Stone IDs (look up by name, case-insensitive)
  SELECT id INTO s_amethyst     FROM public.stones WHERE name ILIKE '%Amethyst%'        LIMIT 1;
  SELECT id INTO s_black_agate  FROM public.stones WHERE name ILIKE '%Black Agate%'     LIMIT 1;
  SELECT id INTO s_black_obsid  FROM public.stones WHERE name ILIKE '%Obsidian%'        LIMIT 1;
  SELECT id INTO s_carnelian    FROM public.stones WHERE name ILIKE '%Carnelian%'        LIMIT 1;
  SELECT id INTO s_citrine      FROM public.stones WHERE name ILIKE '%Citrine%'          LIMIT 1;
  SELECT id INTO s_clear_quartz FROM public.stones WHERE name ILIKE '%Clear Quartz%'    LIMIT 1;
  SELECT id INTO s_dhanyog      FROM public.stones WHERE name ILIKE '%Dhan Yog%'        LIMIT 1;
  SELECT id INTO s_grn_aventur  FROM public.stones WHERE name ILIKE '%Aventurine%'      LIMIT 1;
  SELECT id INTO s_grn_jade     FROM public.stones WHERE name ILIKE '%Jade%'            LIMIT 1;
  SELECT id INTO s_gold_hematit FROM public.stones WHERE name ILIKE '%Hematite%'        LIMIT 1;
  SELECT id INTO s_howlite      FROM public.stones WHERE name ILIKE '%Howlite%'         LIMIT 1;
  SELECT id INTO s_lapis        FROM public.stones WHERE name ILIKE '%Lapis%'           LIMIT 1;
  SELECT id INTO s_malachite    FROM public.stones WHERE name ILIKE '%Malachite%'       LIMIT 1;
  SELECT id INTO s_pyrite       FROM public.stones WHERE name ILIKE '%Pyrite%'          LIMIT 1;
  SELECT id INTO s_red_jasper   FROM public.stones WHERE name ILIKE '%Red Jasper%'      LIMIT 1;
  SELECT id INTO s_rose_quartz  FROM public.stones WHERE name ILIKE '%Rose Quartz%'     LIMIT 1;
  SELECT id INTO s_sodalite     FROM public.stones WHERE name ILIKE '%Sodalite%'        LIMIT 1;
  SELECT id INTO s_sunstone     FROM public.stones WHERE name ILIKE '%Sunstone%'        LIMIT 1;
  SELECT id INTO s_tiger_eye    FROM public.stones WHERE name ILIKE '%Tiger%'           LIMIT 1;
  SELECT id INTO s_milky_quartz FROM public.stones WHERE name ILIKE '%Milky Quartz%'   LIMIT 1;
  SELECT id INTO s_amazonite    FROM public.stones WHERE name ILIKE '%Amazonite%'       LIMIT 1;
  SELECT id INTO s_blue_agate   FROM public.stones WHERE name ILIKE '%Blue Agate%'     LIMIT 1;

  -- ── 1. AMETHYST ──────────────────────────────────────────────────────────────
  -- Rahi: Die=120, A=260, AA=280, AAA=350 | Jaipur=210
  IF s_amethyst IS NOT NULL THEN
    INSERT INTO public.stone_purchase_prices
      (stone_id, supplier_id, quality, purchase_price, purchase_unit, bead_count, cost_per_bead, is_active, in_stock, notes)
    VALUES
      (s_amethyst, supp_rahi,   'Die', 120, '100_beads', 100, 1.2000, true, true, 'Rahi Gems - Die cut grade'),
      (s_amethyst, supp_rahi,   'A',   260, '100_beads', 100, 2.6000, true, true, 'Rahi Gems - A grade'),
      (s_amethyst, supp_rahi,   'AA',  280, '100_beads', 100, 2.8000, true, true, 'Rahi Gems - AA grade'),
      (s_amethyst, supp_rahi,   'AAA', 350, '100_beads', 100, 3.5000, true, true, 'Rahi Gems - AAA grade'),
      (s_amethyst, supp_jaipur, 'AA',  210, '100_beads', 100, 2.1000, true, true, 'Jaipur Gems rate');
  END IF;

  -- ── 2. BLACK AGATE ───────────────────────────────────────────────────────────
  -- Rahi: A=50, AA=100 | Glass=50
  IF s_black_agate IS NOT NULL THEN
    INSERT INTO public.stone_purchase_prices
      (stone_id, supplier_id, quality, purchase_price, purchase_unit, bead_count, cost_per_bead, is_active, in_stock, notes)
    VALUES
      (s_black_agate, supp_rahi,  'A',  50,  '100_beads', 100, 0.5000, true, true, 'Rahi Gems - A grade'),
      (s_black_agate, supp_rahi,  'AA', 100, '100_beads', 100, 1.0000, true, true, 'Rahi Gems - AA grade'),
      (s_black_agate, supp_glass, 'A',  50,  '100_beads', 100, 0.5000, true, true, 'Glass Line rate');
  END IF;

  -- ── 3. BLACK OBSIDIAN ────────────────────────────────────────────────────────
  -- Rahi: AAA=100 | Jaipur=70
  IF s_black_obsid IS NOT NULL THEN
    INSERT INTO public.stone_purchase_prices
      (stone_id, supplier_id, quality, purchase_price, purchase_unit, bead_count, cost_per_bead, is_active, in_stock, notes)
    VALUES
      (s_black_obsid, supp_rahi,   'AAA', 100, '100_beads', 100, 1.0000, true, true, 'Rahi Gems - AAA grade'),
      (s_black_obsid, supp_jaipur, 'AA',  70,  '100_beads', 100, 0.7000, true, true, 'Jaipur Gems rate');
  END IF;

  -- ── 4. CARNELIAN ─────────────────────────────────────────────────────────────
  -- Rahi: AA=100, AAA=120 | Jaipur=110
  IF s_carnelian IS NOT NULL THEN
    INSERT INTO public.stone_purchase_prices
      (stone_id, supplier_id, quality, purchase_price, purchase_unit, bead_count, cost_per_bead, is_active, in_stock, notes)
    VALUES
      (s_carnelian, supp_rahi,   'AA',  100, '100_beads', 100, 1.0000, true, true, 'Rahi Gems - AA grade'),
      (s_carnelian, supp_rahi,   'AAA', 120, '100_beads', 100, 1.2000, true, true, 'Rahi Gems - AAA grade'),
      (s_carnelian, supp_jaipur, 'AA',  110, '100_beads', 100, 1.1000, true, true, 'Jaipur Gems rate');
  END IF;

  -- ── 5. CITRINE ───────────────────────────────────────────────────────────────
  -- Rahi: Die=90, A=110, AA=320, AAA=400 | Jaipur=336 | Ankit=260
  IF s_citrine IS NOT NULL THEN
    INSERT INTO public.stone_purchase_prices
      (stone_id, supplier_id, quality, purchase_price, purchase_unit, bead_count, cost_per_bead, is_active, in_stock, notes)
    VALUES
      (s_citrine, supp_rahi,   'Die', 90,  '100_beads', 100, 0.9000, true, true, 'Rahi Gems - Die cut grade'),
      (s_citrine, supp_rahi,   'A',   110, '100_beads', 100, 1.1000, true, true, 'Rahi Gems - A grade'),
      (s_citrine, supp_rahi,   'AA',  320, '100_beads', 100, 3.2000, true, true, 'Rahi Gems - AA grade'),
      (s_citrine, supp_rahi,   'AAA', 400, '100_beads', 100, 4.0000, true, true, 'Rahi Gems - AAA grade'),
      (s_citrine, supp_jaipur, 'AAA', 336, '100_beads', 100, 3.3600, true, true, 'Jaipur Gems rate'),
      (s_citrine, supp_ankit,  'AA',  260, '100_beads', 100, 2.6000, true, true, 'Ankit Line rate');
  END IF;

  -- ── 6. CLEAR QUARTZ ──────────────────────────────────────────────────────────
  -- Rahi: AA=250, AAA=280 | Glass=35 | Ankit=235
  IF s_clear_quartz IS NOT NULL THEN
    INSERT INTO public.stone_purchase_prices
      (stone_id, supplier_id, quality, purchase_price, purchase_unit, bead_count, cost_per_bead, is_active, in_stock, notes)
    VALUES
      (s_clear_quartz, supp_rahi,  'AA',  250, '100_beads', 100, 2.5000, true, true, 'Rahi Gems - AA grade'),
      (s_clear_quartz, supp_rahi,  'AAA', 280, '100_beads', 100, 2.8000, true, true, 'Rahi Gems - AAA grade'),
      (s_clear_quartz, supp_glass, 'A',   35,  '100_beads', 100, 0.3500, true, true, 'Glass Line rate'),
      (s_clear_quartz, supp_ankit, 'AA',  235, '100_beads', 100, 2.3500, true, true, 'Ankit Line rate');
  END IF;

  -- ── 7. DHAN YOG BRACELET (READY PIECE) ───────────────────────────────────────
  -- Rahi: AAA=75 | Glass=Home Ready 30
  IF s_dhanyog IS NOT NULL THEN
    INSERT INTO public.stone_purchase_prices
      (stone_id, supplier_id, quality, purchase_price, purchase_unit, bead_count, cost_per_bead, is_active, in_stock, notes)
    VALUES
      (s_dhanyog, supp_rahi,  'AAA', 75, '100_beads', 100, 0.7500, true, true, 'Rahi Gems - Ready piece / AAA batch'),
      (s_dhanyog, supp_glass, 'A',   30, '100_beads', 100, 0.3000, true, true, 'Glass Line - Home Ready 30');
  END IF;

  -- ── 8. GREEN AVENTURINE ──────────────────────────────────────────────────────
  -- Rahi: A=110, AA=128, AAA=170 | Ankit=85
  IF s_grn_aventur IS NOT NULL THEN
    INSERT INTO public.stone_purchase_prices
      (stone_id, supplier_id, quality, purchase_price, purchase_unit, bead_count, cost_per_bead, is_active, in_stock, notes)
    VALUES
      (s_grn_aventur, supp_rahi,  'A',   110, '100_beads', 100, 1.1000, true, true, 'Rahi Gems - A grade'),
      (s_grn_aventur, supp_rahi,  'AA',  128, '100_beads', 100, 1.2800, true, true, 'Rahi Gems - AA grade'),
      (s_grn_aventur, supp_rahi,  'AAA', 170, '100_beads', 100, 1.7000, true, true, 'Rahi Gems - AAA grade'),
      (s_grn_aventur, supp_ankit, 'A',   85,  '100_beads', 100, 0.8500, true, true, 'Ankit Line rate');
  END IF;

  -- ── 9. GREEN JADE ────────────────────────────────────────────────────────────
  -- Rahi: AA=110
  IF s_grn_jade IS NOT NULL THEN
    INSERT INTO public.stone_purchase_prices
      (stone_id, supplier_id, quality, purchase_price, purchase_unit, bead_count, cost_per_bead, is_active, in_stock, notes)
    VALUES
      (s_grn_jade, supp_rahi, 'AA', 110, '100_beads', 100, 1.1000, true, true, 'Rahi Gems - AA grade');
  END IF;

  -- ── 10. GOLDEN HEMATITE ──────────────────────────────────────────────────────
  -- Rahi: AAA=45
  IF s_gold_hematit IS NOT NULL THEN
    INSERT INTO public.stone_purchase_prices
      (stone_id, supplier_id, quality, purchase_price, purchase_unit, bead_count, cost_per_bead, is_active, in_stock, notes)
    VALUES
      (s_gold_hematit, supp_rahi, 'AAA', 45, '100_beads', 100, 0.4500, true, true, 'Rahi Gems - AAA grade');
  END IF;

  -- ── 11. HOWLITE ──────────────────────────────────────────────────────────────
  -- Jaipur=125
  IF s_howlite IS NOT NULL THEN
    INSERT INTO public.stone_purchase_prices
      (stone_id, supplier_id, quality, purchase_price, purchase_unit, bead_count, cost_per_bead, is_active, in_stock, notes)
    VALUES
      (s_howlite, supp_jaipur, 'AA', 125, '100_beads', 100, 1.2500, true, true, 'Jaipur Gems rate');
  END IF;

  -- ── 12. LAPIS LAZULI ─────────────────────────────────────────────────────────
  -- Rahi: AAA=280 | Glass=260
  IF s_lapis IS NOT NULL THEN
    INSERT INTO public.stone_purchase_prices
      (stone_id, supplier_id, quality, purchase_price, purchase_unit, bead_count, cost_per_bead, is_active, in_stock, notes)
    VALUES
      (s_lapis, supp_rahi,  'AAA', 280, '100_beads', 100, 2.8000, true, true, 'Rahi Gems - AAA grade'),
      (s_lapis, supp_glass, 'AA',  260, '100_beads', 100, 2.6000, true, true, 'Glass Line rate');
  END IF;

  -- ── 13. MALACHITE ────────────────────────────────────────────────────────────
  -- Rahi: AAA=800
  IF s_malachite IS NOT NULL THEN
    INSERT INTO public.stone_purchase_prices
      (stone_id, supplier_id, quality, purchase_price, purchase_unit, bead_count, cost_per_bead, is_active, in_stock, notes)
    VALUES
      (s_malachite, supp_rahi, 'AAA', 800, '100_beads', 100, 8.0000, true, true, 'Rahi Gems - AAA premium grade');
  END IF;

  -- ── 14. PYRITE ───────────────────────────────────────────────────────────────
  -- Rahi: A=100, AAA=185 | Ankit=170
  IF s_pyrite IS NOT NULL THEN
    INSERT INTO public.stone_purchase_prices
      (stone_id, supplier_id, quality, purchase_price, purchase_unit, bead_count, cost_per_bead, is_active, in_stock, notes)
    VALUES
      (s_pyrite, supp_rahi,  'A',   100, '100_beads', 100, 1.0000, true, true, 'Rahi Gems - A grade'),
      (s_pyrite, supp_rahi,  'AAA', 185, '100_beads', 100, 1.8500, true, true, 'Rahi Gems - AAA grade'),
      (s_pyrite, supp_ankit, 'AAA', 170, '100_beads', 100, 1.7000, true, true, 'Ankit Line rate');
  END IF;

  -- ── 15. RED JASPER ───────────────────────────────────────────────────────────
  -- Rahi: AAA=140 | Jaipur=130
  IF s_red_jasper IS NOT NULL THEN
    INSERT INTO public.stone_purchase_prices
      (stone_id, supplier_id, quality, purchase_price, purchase_unit, bead_count, cost_per_bead, is_active, in_stock, notes)
    VALUES
      (s_red_jasper, supp_rahi,   'AAA', 140, '100_beads', 100, 1.4000, true, true, 'Rahi Gems - AAA grade'),
      (s_red_jasper, supp_jaipur, 'AAA', 130, '100_beads', 100, 1.3000, true, true, 'Jaipur Gems rate');
  END IF;

  -- ── 16. ROSE QUARTZ ──────────────────────────────────────────────────────────
  -- Rahi: A=90, AA=110, AAA=120 | Jaipur=90 | Glass=35
  IF s_rose_quartz IS NOT NULL THEN
    INSERT INTO public.stone_purchase_prices
      (stone_id, supplier_id, quality, purchase_price, purchase_unit, bead_count, cost_per_bead, is_active, in_stock, notes)
    VALUES
      (s_rose_quartz, supp_rahi,   'A',   90,  '100_beads', 100, 0.9000, true, true, 'Rahi Gems - A grade'),
      (s_rose_quartz, supp_rahi,   'AA',  110, '100_beads', 100, 1.1000, true, true, 'Rahi Gems - AA grade'),
      (s_rose_quartz, supp_rahi,   'AAA', 120, '100_beads', 100, 1.2000, true, true, 'Rahi Gems - AAA grade'),
      (s_rose_quartz, supp_jaipur, 'A',   90,  '100_beads', 100, 0.9000, true, true, 'Jaipur Gems rate'),
      (s_rose_quartz, supp_glass,  'A',   35,  '100_beads', 100, 0.3500, true, true, 'Glass Line rate');
  END IF;

  -- ── 17. SODALITE ─────────────────────────────────────────────────────────────
  -- Rahi: AA=95
  IF s_sodalite IS NOT NULL THEN
    INSERT INTO public.stone_purchase_prices
      (stone_id, supplier_id, quality, purchase_price, purchase_unit, bead_count, cost_per_bead, is_active, in_stock, notes)
    VALUES
      (s_sodalite, supp_rahi, 'AA', 95, '100_beads', 100, 0.9500, true, true, 'Rahi Gems - AA grade');
  END IF;

  -- ── 18. SUNSTONE ─────────────────────────────────────────────────────────────
  -- Jaipur=140
  IF s_sunstone IS NOT NULL THEN
    INSERT INTO public.stone_purchase_prices
      (stone_id, supplier_id, quality, purchase_price, purchase_unit, bead_count, cost_per_bead, is_active, in_stock, notes)
    VALUES
      (s_sunstone, supp_jaipur, 'AA', 140, '100_beads', 100, 1.4000, true, true, 'Jaipur Gems rate');
  END IF;

  -- ── 19. TIGER EYE ────────────────────────────────────────────────────────────
  -- Rahi: AA=105, AAA=130 | Glass=97
  IF s_tiger_eye IS NOT NULL THEN
    INSERT INTO public.stone_purchase_prices
      (stone_id, supplier_id, quality, purchase_price, purchase_unit, bead_count, cost_per_bead, is_active, in_stock, notes)
    VALUES
      (s_tiger_eye, supp_rahi,  'AA',  105, '100_beads', 100, 1.0500, true, true, 'Rahi Gems - AA grade'),
      (s_tiger_eye, supp_rahi,  'AAA', 130, '100_beads', 100, 1.3000, true, true, 'Rahi Gems - AAA grade'),
      (s_tiger_eye, supp_glass, 'AA',  97,  '100_beads', 100, 0.9700, true, true, 'Glass Line rate');
  END IF;

  -- ── 20. MILKY QUARTZ ─────────────────────────────────────────────────────────
  -- Jaipur=80
  IF s_milky_quartz IS NOT NULL THEN
    INSERT INTO public.stone_purchase_prices
      (stone_id, supplier_id, quality, purchase_price, purchase_unit, bead_count, cost_per_bead, is_active, in_stock, notes)
    VALUES
      (s_milky_quartz, supp_jaipur, 'AA', 80, '100_beads', 100, 0.8000, true, true, 'Jaipur Gems rate');
  END IF;

  -- ── 21. AMAZONITE ────────────────────────────────────────────────────────────
  -- Jaipur=84
  IF s_amazonite IS NOT NULL THEN
    INSERT INTO public.stone_purchase_prices
      (stone_id, supplier_id, quality, purchase_price, purchase_unit, bead_count, cost_per_bead, is_active, in_stock, notes)
    VALUES
      (s_amazonite, supp_jaipur, 'AA', 84, '100_beads', 100, 0.8400, true, true, 'Jaipur Gems rate');
  END IF;

  -- ── 22. BLUE AGATE ───────────────────────────────────────────────────────────
  -- Jaipur=120
  IF s_blue_agate IS NOT NULL THEN
    INSERT INTO public.stone_purchase_prices
      (stone_id, supplier_id, quality, purchase_price, purchase_unit, bead_count, cost_per_bead, is_active, in_stock, notes)
    VALUES
      (s_blue_agate, supp_jaipur, 'AA', 120, '100_beads', 100, 1.2000, true, true, 'Jaipur Gems rate');
  END IF;

END $$;


-- ==============================================================================
-- 5. VERIFICATION QUERIES
-- ==============================================================================
-- Summary Count by Supplier:
SELECT 
  su.name AS supplier,
  COUNT(sp.id) AS total_rates_loaded,
  MIN(sp.cost_per_bead) AS min_bead_cost,
  MAX(sp.cost_per_bead) AS max_bead_cost
FROM public.suppliers su
LEFT JOIN public.stone_purchase_prices sp ON sp.supplier_id = su.id
GROUP BY su.name
ORDER BY total_rates_loaded DESC;

-- Detailed Rate List:
-- SELECT 
--   s.name AS stone,
--   sp.quality,
--   su.name AS supplier,
--   sp.purchase_price AS price_per_100,
--   sp.cost_per_bead,
--   sp.notes
-- FROM public.stone_purchase_prices sp
-- JOIN public.stones s ON s.id = sp.stone_id
-- JOIN public.suppliers su ON su.id = sp.supplier_id
-- ORDER BY s.name, sp.quality, sp.cost_per_bead;
