PRAGMA foreign_keys = ON;

-- Store definitions
CREATE TABLE stores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    icon TEXT DEFAULT '🛒',
    is_default BOOLEAN DEFAULT FALSE
);

-- Ingredients catalog
CREATE TABLE ingredients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL DEFAULT 'Other', -- Produce, Dairy, Meat, Household, etc.
    default_store_id INTEGER REFERENCES stores(id) ON DELETE SET NULL
);

-- Pantry Status (Status-based, no complex quantities)
CREATE TABLE inventory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ingredient_id INTEGER UNIQUE NOT NULL REFERENCES ingredients(id) ON DELETE CASCADE,
    status TEXT CHECK(status IN ('in_stock', 'running_low', 'out_of_stock')) DEFAULT 'in_stock',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Store Staples for Quick-Add Drawer
CREATE TABLE store_staples (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    store_id INTEGER NOT NULL REFERENCES stores(id) ON DELETE CASCADE,
    item_name TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'General',
    UNIQUE(store_id, item_name)
);

-- Recipes
CREATE TABLE recipes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    prep_time_min INTEGER DEFAULT 0,
    cook_time_min INTEGER DEFAULT 0,
    instructions TEXT, -- Markdown
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tags (Adult, Baby, Quick, etc.)
CREATE TABLE tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    is_category_tag BOOLEAN DEFAULT FALSE -- TRUE for 'Adult', 'Baby', 'Child'
);

CREATE TABLE recipe_tags (
    recipe_id INTEGER NOT NULL REFERENCES recipes(id) ON DELETE CASCADE,
    tag_id INTEGER NOT NULL REFERENCES tags(id) ON DELETE CASCADE,
    PRIMARY KEY (recipe_id, tag_id)
);

-- Recipe Ingredients
CREATE TABLE recipe_ingredients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    recipe_id INTEGER NOT NULL REFERENCES recipes(id) ON DELETE CASCADE,
    ingredient_id INTEGER NOT NULL REFERENCES ingredients(id) ON DELETE CASCADE,
    display_amount TEXT -- Informational string, e.g. "2 cloves", "1 tbsp"
);

-- Freezer Inventory (Discrete count tracking)
CREATE TABLE freezer_inventory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    recipe_id INTEGER REFERENCES recipes(id) ON DELETE SET NULL,
    quantity INTEGER NOT NULL DEFAULT 1,
    date_frozen DATE NOT NULL DEFAULT (CURRENT_DATE)
);

-- Weekly Meal Plans
CREATE TABLE meal_plans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plan_date DATE NOT NULL,
    meal_type TEXT NOT NULL, -- 'lunch', 'dinner', 'snack'
    recipe_id INTEGER REFERENCES recipes(id) ON DELETE SET NULL,
    freezer_item_id INTEGER REFERENCES freezer_inventory(id) ON DELETE SET NULL,
    is_freezer_meal BOOLEAN DEFAULT FALSE,
    status TEXT CHECK(status IN ('planned', 'reviewed')) DEFAULT 'planned',
    UNIQUE(plan_date, meal_type)
);

-- Meal Review Audit Logs
CREATE TABLE meal_reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    meal_plan_id INTEGER NOT NULL REFERENCES meal_plans(id) ON DELETE CASCADE,
    review_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    outcome TEXT CHECK(outcome IN ('cooked', 'freezer', 'takeout', 'leftovers', 'skipped')) NOT NULL,
    notes TEXT,
    extra_portions_frozen INTEGER DEFAULT 0
);

-- Active Shopping List
CREATE TABLE grocery_list (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    store_id INTEGER NOT NULL REFERENCES stores(id) ON DELETE CASCADE,
    item_name TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'Other',
    is_checked BOOLEAN DEFAULT FALSE,
    source TEXT CHECK(source IN ('recipe', 'manual', 'staple')) DEFAULT 'manual',
    recipe_id INTEGER REFERENCES recipes(id) ON DELETE SET NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);