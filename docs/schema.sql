PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
PRAGMA busy_timeout = 5000;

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
    category TEXT NOT NULL DEFAULT 'Other',
    default_store_id INTEGER REFERENCES stores(id) ON DELETE SET NULL
);

-- Pantry Status (Status-based, no complex quantities)
CREATE TABLE inventory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ingredient_id INTEGER UNIQUE NOT NULL REFERENCES ingredients(id) ON DELETE CASCADE,
    status TEXT NOT NULL CHECK(status IN ('in_stock', 'running_low', 'out_of_stock')) DEFAULT 'in_stock',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX ix_inventory_status ON inventory(status);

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
    image_path TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tags (Adult, Baby, Quick, etc.)
CREATE TABLE tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    is_category_tag BOOLEAN DEFAULT FALSE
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
    display_amount TEXT
);
CREATE INDEX ix_recipe_ingredients_recipe_id ON recipe_ingredients(recipe_id);
CREATE INDEX ix_recipe_ingredients_ingredient_id ON recipe_ingredients(ingredient_id);

-- Freezer Inventory (Discrete count tracking)
CREATE TABLE freezer_inventory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    recipe_id INTEGER REFERENCES recipes(id) ON DELETE SET NULL,
    quantity INTEGER NOT NULL DEFAULT 1,
    date_frozen DATE NOT NULL DEFAULT (CURRENT_DATE)
);

-- Weekly Meal Plans (audience-aware)
CREATE TABLE meal_plans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plan_date DATE NOT NULL,
    meal_type TEXT NOT NULL CHECK(meal_type IN ('breakfast', 'lunch', 'dinner', 'snack')),
    target_audience TEXT NOT NULL DEFAULT 'all' CHECK(target_audience IN ('all', 'adult', 'child', 'baby')),
    recipe_id INTEGER REFERENCES recipes(id) ON DELETE SET NULL,
    freezer_item_id INTEGER REFERENCES freezer_inventory(id) ON DELETE SET NULL,
    is_freezer_meal BOOLEAN DEFAULT FALSE,
    status TEXT CHECK(status IN ('planned', 'reviewed')) DEFAULT 'planned',
    UNIQUE(plan_date, meal_type, target_audience)
);
CREATE INDEX ix_meal_plans_plan_date ON meal_plans(plan_date);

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
CREATE INDEX ix_grocery_list_store_id ON grocery_list(store_id);
CREATE INDEX ix_grocery_list_is_checked ON grocery_list(is_checked);

-- Household Family Members
CREATE TABLE family_members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    member_type TEXT NOT NULL DEFAULT 'adult' CHECK(member_type IN ('adult', 'child', 'baby')),
    daily_meals_count INTEGER NOT NULL DEFAULT 3,
    notes TEXT
);

-- Ad-hoc Daily Visitors
CREATE TABLE daily_visitors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    visit_date DATE NOT NULL UNIQUE,
    adult_visitors INTEGER DEFAULT 0,
    child_visitors INTEGER DEFAULT 0,
    baby_visitors INTEGER DEFAULT 0,
    notes TEXT
);
