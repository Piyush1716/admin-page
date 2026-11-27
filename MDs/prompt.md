# CAMBAY CRYSTAL – Advanced Bracelet Cost Calculator (Admin Panel)

## 1. Objective

We need to develop an advanced **Gemstone Bracelet Cost Calculator** inside the existing CAMBAY CRYSTAL Admin Panel.

The purpose of this feature is to calculate the accurate manufacturing cost of customized gemstone bracelets using raw gemstone beads purchased from different suppliers, with different qualities and purchase prices.

I am a wholesale reseller/manufacturer. I purchase raw gemstone beads in bulk from multiple suppliers. Different stones have different qualities (A, AA, AAA, etc.) and different purchase prices depending on the supplier.

I manufacture customized bracelets using combinations of multiple gemstones.

I want a calculator where I can:
1. Save gemstone purchase prices.
2. Maintain different prices for different suppliers.
3. Maintain different qualities for each gemstone.
4. Create customized bracelet recipes using multiple gemstones.
5. Automatically calculate the cost of one bracelet.
6. Calculate the total cost for any bulk quantity (N bracelets).
7. Save bracelet recipes for future use.
8. Update raw material prices without manually modifying every bracelet recipe.

## 2. Feature 1: Gemstone Price Management

Create a section called **Stone Price Master**.

I should be able to add, edit, delete, and view gemstone price records.

Each record should contain:

- Stone Name (Pyrite, Rose Quartz, Citrine, Green Aventurine, Tiger Eye, Clear Quartz, Green Jade, etc.)
- Quality (A, AA, AAA, Premium, etc.)
- Supplier Name
- Purchase Price
- Purchase Unit (per bead / per gram / per kg / per strand / per packet)
- Quantity Purchased
- Number of Beads (if applicable)
- Calculated Cost Per Bead
- Purchase Date
- Notes

Important functionality:

- The same gemstone can have multiple qualities.
- The same gemstone and quality can have multiple suppliers.
- Different suppliers can have different prices for the same gemstone.
- Allow multiple price records for historical purchases.
- Allow me to select which supplier's price should be used for calculations.
- Allow me to mark a price record as Active/Inactive.
- Do not overwrite historical purchase prices when a new price is added.

Example:

| Stone | Quality | Supplier | Price | Unit |
|---|---|---|---:|---|
| Pyrite | AAA | Supplier A | ₹500 | 100 beads |
| Pyrite | AA | Supplier B | ₹350 | 100 beads |
| Citrine | AAA | Supplier A | ₹800 | 100 beads |
| Rose Quartz | AA | Supplier C | ₹200 | 100 beads |

Automatically calculate the per-bead price.

## 3. Feature 2: Custom Bracelet Builder

Create a section called **Bracelet Cost Calculator**.

I should be able to create a custom bracelet by adding multiple gemstones.

Inputs:

- Bracelet Name
- Bracelet Category (Astrology, Healing, Chakra, Numerology, Customized, etc.)
- Bracelet Size (optional)
- Total Bead Count
- Stone Selection
- Stone Quality
- Supplier Selection
- Number of Beads for Each Stone

The stone selection must be dynamic.

I should be able to add unlimited stone rows using an "Add Stone" button and remove rows whenever required.

Each row should contain:

| Field | Description |
|---|---|
| Stone | Select from saved Stone Master |
| Quality | Select available qualities |
| Supplier | Select supplier's available price record |
| Bead Quantity | Number of beads used |
| Cost Per Bead | Automatically fetched |
| Total Stone Cost | Automatically calculated |

Whenever I change the stone, quality, supplier, or bead quantity, recalculate the total automatically.

## 4. Feature 3: Practical Example – Dhanyog Bracelet

Use this as the initial example and test case.

Bracelet Name: Dhanyog Bracelet

Total Beads: 24

Stone composition:

| Stone | Quantity |
|---|---:|
| Pyrite | 4 |
| Citrine | 4 |
| Green Aventurine | 4 |
| Tiger Eye | 4 |
| Clear Quartz | 4 |
| Green Jade | 4 |
| **Total** | **24** |

For each gemstone, I should independently select:
- Quality
- Supplier
- Price record

The system should automatically calculate:

- Pyrite Cost = 4 × Pyrite Cost Per Bead
- Citrine Cost = 4 × Citrine Cost Per Bead
- Green Aventurine Cost = 4 × Green Aventurine Cost Per Bead
- Tiger Eye Cost = 4 × Tiger Eye Cost Per Bead
- Clear Quartz Cost = 4 × Clear Quartz Cost Per Bead
- Green Jade Cost = 4 × Green Jade Cost Per Bead

**Total Raw Material Cost Per Bracelet = Sum of All Stone Costs**

The bead count should be validated. In this example, the total must equal 24.

## 5. Feature 4: Additional Manufacturing Costs

Design the calculator so that additional costs can optionally be included.

Additional cost fields:

- Elastic/String Cost
- Bracelet Accessories Cost
- Spacer Beads Cost
- Labour/Manufacturing Cost
- Packaging Cost
- Other Expenses
- Wastage Percentage (optional)

Calculate:

Raw Stone Cost  
+ Accessories Cost  
+ String Cost  
+ Labour Cost  
+ Packaging Cost  
+ Other Expenses  
+ Wastage Cost  
= **Total Manufacturing Cost Per Bracelet**

All additional costs should be optional and configurable.

## 6. Feature 5: Bulk Quantity Calculator

After calculating the cost of one bracelet, provide an input:

**Enter Required Quantity: [ 100 ]**

Automatically calculate:

- Cost Per Bracelet
- Total Raw Material Cost
- Total Additional Manufacturing Cost
- Total Manufacturing Cost
- Cost for N Bracelets

Example:

If manufacturing cost per bracelet is ₹75:

| Quantity | Total Cost |
|---:|---:|
| 1 | ₹75 |
| 10 | ₹750 |
| 50 | ₹3,750 |
| 100 | ₹7,500 |
| 500 | ₹37,500 |
| 1000 | ₹75,000 |

Also show an optional selling price calculator:

- Manufacturing Cost Per Bracelet
- Desired Profit Margin (%)
- Suggested Selling Price
- Profit Per Bracelet
- Total Profit for N Bracelets

Clearly distinguish markup from profit margin.

## 7. Feature 6: Save Bracelet Recipes

I want to save custom bracelet configurations.

For example:
- Dhanyog Bracelet
- Seven Chakra Bracelet
- Pyrite Bracelet
- Citrine Bracelet
- Wealth Attraction Bracelet
- Custom Healing Bracelet

Saved recipes should contain:

- Bracelet Name
- Stone Composition
- Stone Quantities
- Selected Qualities
- Supplier Selections
- Manufacturing Cost Settings
- Last Calculated Cost
- Created Date
- Updated Date

I should be able to:
- Create a new recipe.
- Edit an existing recipe.
- Duplicate a recipe.
- Delete a recipe.
- Recalculate an existing recipe using updated prices.
- View historical cost calculations.

**Important:** When stone prices change, do not silently change previously saved cost calculations. Provide a Recalculate option and preserve previous calculation snapshots.

## 8. Feature 7: Dashboard and Cost Breakdown

Create a professional calculation summary.

Display:

- Bracelet Name
- Total Beads
- Total Stone Types
- Total Stone Cost
- Additional Manufacturing Cost
- Wastage Cost
- Total Manufacturing Cost
- Cost Per Bracelet
- Bulk Quantity
- Total Bulk Manufacturing Cost
- Suggested Selling Price
- Expected Profit

Use a clear cost breakdown with individual stone-wise contributions.

Provide a clean printable report/export option (PDF or Excel).

## 9. Database Integration

First inspect the existing project architecture, database schema, authentication system, UI components, and coding conventions.

The project already has an existing backend and database. Reuse the current technology stack and database connection.

Do not create a separate backend or database.

Design suitable tables/entities for:

1. `gemstone_master`
   - id
   - stone_name
   - category
   - description
   - created_at

2. `suppliers`
   - id
   - supplier_name
   - contact_details
   - created_at

3. `gemstone_purchase_prices`
   - id
   - gemstone_id
   - supplier_id
   - quality
   - purchase_price
   - purchase_unit
   - purchase_quantity
   - bead_count
   - cost_per_bead
   - purchase_date
   - is_active
   - notes
   - created_at

4. `bracelet_recipes`
   - id
   - bracelet_name
   - category
   - total_beads
   - description
   - created_at
   - updated_at

5. `bracelet_recipe_items`
   - id
   - recipe_id
   - gemstone_id
   - quality
   - supplier_id
   - price_record_id
   - bead_quantity
   - cost_per_bead

6. `bracelet_cost_snapshots`
   - id
   - recipe_id
   - quantity
   - stone_cost
   - additional_cost
   - wastage_cost
   - total_cost_per_bracelet
   - total_bulk_cost
   - selling_price
   - profit
   - calculation_details (JSON)
   - created_at

Adjust the schema according to the existing database conventions. Add appropriate foreign keys, indexes, and validation.

## 10. UI/UX Requirements

The calculator must look like a professional business management tool.

Design requirements:

- Follow the existing CAMBAY CRYSTAL Admin Panel design system.
- Reuse existing sidebar, navigation, buttons, cards, tables, modals, and form components.
- Make it fully responsive.
- Use clean, minimal, premium UI.
- Provide searchable dropdowns for stones and suppliers.
- Use dynamic rows for adding/removing gemstones.
- Show automatic calculations without requiring page refreshes.
- Provide proper loading, empty, success, and error states.
- Use currency formatting in INR (₹).
- Include confirmation dialogs before deleting records.

Suggested navigation:

Admin Panel
  └── Cost Calculator
       ├── Dashboard
       ├── Stone Price Master
       ├── Supplier Management
       ├── Bracelet Builder
       ├── Saved Recipes
       └── Cost History

## 11. Important Business Logic and Validations

1. A gemstone can have multiple qualities and multiple suppliers.
2. Never assume all suppliers have the same price.
3. The calculator must use the exact selected price record.
4. Cost per bead must be calculated from the purchase unit correctly.
5. If the purchase is priced per 100 beads, divide by 100.
6. If the purchase is per bead, use the direct price.
7. For weight-based purchases, support conversion to per-bead costing only when the required bead count or measured average bead weight is available.
8. Validate that the total number of selected beads matches the bracelet's total bead count.
9. Use decimal-safe monetary calculations; avoid floating-point rounding errors.
10. Save historical calculation snapshots.
11. When a price record is changed, historical calculations must remain unchanged.
12. Display a warning if a selected price record is inactive or unavailable.
13. Never use hardcoded gemstone prices in production.
14. All calculations should happen dynamically based on database records.

## 12. Development Instructions

Before coding:

1. Inspect the existing repository.
2. Understand the current Admin Panel structure.
3. Understand the database schema and existing API conventions.
4. Identify reusable components.
5. Prepare the implementation plan.

Then implement the feature end-to-end.

Do not redesign or break existing admin features.

Do not replace existing technologies.

Do not introduce unnecessary dependencies.

Ensure all CRUD operations work with the actual database.

Test the calculator with the Dhanyog Bracelet example and verify all calculations.

Finally, provide:
- Files created/modified.
- Database migrations or SQL scripts.
- API endpoints added.
- Features implemented.
- Testing results.
- Any remaining limitations.

**Final Goal:** I want CAMBAY CRYSTAL to have a reusable gemstone costing system where I can maintain my raw material prices, build any customized bracelet from multiple stones, calculate accurate per-piece manufacturing costs, and instantly calculate bulk production costs for any quantity.