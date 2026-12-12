-- FoodHub Database Schema & Initial Seed Query

CREATE TABLE IF NOT EXISTS users (
    id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(80) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS menu_items (
    id VARCHAR(40) PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    description VARCHAR(255),
    price INT NOT NULL,
    category VARCHAR(60) NOT NULL,
    image VARCHAR(120) NOT NULL,
    is_veg TINYINT(1) DEFAULT 1,
    spice_level VARCHAR(20),
    tag VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS cart_items (
    user_id VARCHAR(36) NOT NULL,
    item_id VARCHAR(40) NOT NULL,
    qty INT NOT NULL DEFAULT 1,
    PRIMARY KEY (user_id, item_id)
);

CREATE TABLE IF NOT EXISTS orders (
    id VARCHAR(36) PRIMARY KEY,
    order_number VARCHAR(12) NOT NULL UNIQUE,
    user_id VARCHAR(36) NOT NULL,
    subtotal INT, 
    discount INT, 
    delivery_fee INT, 
    tip INT, 
    total INT,
    status VARCHAR(20) DEFAULT 'Preparing',
    address VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS order_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id VARCHAR(36) NOT NULL,
    item_id VARCHAR(40), 
    name VARCHAR(120), 
    price INT, 
    qty INT
);

-- Seed / Insert Menu Data Query
REPLACE INTO menu_items (id, name, description, price, category, image, is_veg, spice_level, tag) VALUES 
('butter_chicken', 'Murgh Makhani (Butter Chicken)', 'Tender chicken simmered in a velvety aromatic butter tomato gravy with fresh cream.', 340, 'Curries & Gravies', 'butter_chicken.png', 0, 'Medium', 'Bestseller'),
('paneer_tikka', 'Tandoori Paneer Tikka Masala', 'Smoky char-grilled cottage cheese cubes immersed in rich Mughlai gravy.', 280, 'Curries & Gravies', 'paneer_tikka.png', 1, 'Spicy', 'Chef Special'),
('paneer_butter_masala', 'Paneer Butter Masala', 'Rich and creamy tomato gravy with soft paneer cubes and butter.', 240, 'Curries & Gravies', 'paneer.png', 1, 'Medium', 'Bestseller'),
('veg_fried_rice', 'Veg Fried Rice', 'Wok-tossed aromatic rice tossed with fresh carrots, beans, spring onions, and soy reduction.', 170, 'Biryani & Rice', 'veg_fried_rice.png', 1, 'Mild', 'Bestseller'),
('chicken_biryani', 'Chicken Biryani', 'Aromatic long-grain basmati rice cooked with tender spiced chicken chunks and traditional herbs.', 280, 'Biryani & Rice', 'chicken_biryani.png', 0, 'Spicy', 'Chef Special'),
('mushroom_biryani', 'Mushroom Biryani', 'Flavorful basmati rice cooked with fresh button mushrooms, fried onions, and aromatic spices.', 260, 'Biryani & Rice', 'mushroom_biryani.png', 1, 'Medium', 'Chef Special'),
('prawn_biryani', 'Prawn Biryani', 'Fragrant basmati rice layered with juicy spiced prawns, coastal herbs, and saffron.', 360, 'Biryani & Rice', 'prawn_biryani.png', 0, 'Spicy', 'Chef Special'),
('mutton_biryani', 'Mutton Biryani', 'Rich and flavorful dum biryani prepared with slow-cooked tender chunks of spiced mutton.', 390, 'Biryani & Rice', 'mutton_biryani.png', 0, 'Extra Spicy', 'Bestseller'),
('tandoori_chicken', 'Tandoori Chicken', 'Juicy chicken marinated in yogurt and fiery spices, charcoal-grilled to smoky perfection.', 350, 'Seafood & Meats', 'tandoori_chicken.png', 0, 'Spicy', 'Bestseller'),
('fish_fry', 'Goan Fish Fry', 'Crispy shallow-fried fish fillet marinated in coastal spices, garlic, and tamarind.', 320, 'Seafood & Meats', 'fish.png', 0, 'Spicy', 'Coastal Special'),
('crab_masala', 'Spicy Crab Masala', 'Fresh river crab slow-cooked in a robust, fiery onion-tomato gravy with traditional spices.', 450, 'Seafood & Meats', 'crab.png', 0, 'Extra Spicy', 'Chef Special'),
('prawns_butter_garlic', 'Butter Garlic Prawns', 'Juicy prawns sautéed in rich garlic butter, aromatic herbs, and a zesty lemon reduction.', 380, 'Seafood & Meats', 'prawns.png', 0, 'Medium', 'Bestseller'),
('mutton_rogan_josh', 'Mutton Rogan Josh', 'Tender chunks of mutton braised in a rich, aromatic gravy flavored with traditional Kashmiri spices.', 420, 'Seafood & Meats', 'mutton.png', 0, 'Spicy', 'Chef Special'),
('manchurian', 'Veg Manchurian in Hot Garlic Gravy', 'Crisp vegetable dumplings tossed in tangy soya, ginger and green chilli reduction.', 220, 'Indo-Chinese', 'manchurian.png', 1, 'Spicy', NULL),
('noodles', 'Wok Hakka Noodles Supreme', 'Classic stir-fried noodles with crunchy bell peppers, cabbage and scallions.', 190, 'Indo-Chinese', 'noodles.png', 1, 'Medium', NULL),
('schezwan_noodles', 'Fiery Schezwan Chilli Noodles', 'Tossed in fiery homemade Schezwan sauce with crushed red chillies and greens.', 210, 'Indo-Chinese', 'schezwan_noodles.png', 1, 'Extra Spicy', 'Chef Special'),
('chicken_noodles', 'Chicken Noodles', 'Stir-fried noodles tossed with tender chicken strips and veggies.', 210, 'Indo-Chinese', 'chicken_noodles.png', 0, 'Medium', 'Popular'),
('chilli_chicken', 'Chilli Chicken', 'Tender chicken chunks tossed in spicy and tangy soy-chilli sauce.', 250, 'Indo-Chinese', 'chilli_chicken.png', 0, 'Spicy', 'Spicy'),
('burger', 'Crispy Veg Maharaja Burger', 'Double spiced patty with crunchy lettuce, melted cheese slice and spicy mayo.', 160, 'Burgers & Fast Food', 'burger.png', 1, 'Mild', 'Bestseller'),
('pizza', 'Farmhouse Feast Pizza (10 inch)', 'Stone baked crust loaded with mozzarella, capsicum, golden corn and black olives.', 360, 'Pizza & Italian', 'pizza.png', 1, 'Mild', 'Bestseller'),
('chicken_pizza', 'Chicken Pizza', 'Loaded with juicy spiced chicken chunks and melted mozzarella.', 290, 'Pizza & Italian', 'chicken_pizza.png', 0, 'Medium', 'Chef Special'),
('garlic_bread', 'Cheesy Stuffed Garlic Breadsticks', 'Freshly baked dough seasoned with roasted garlic butter and molten mozzarella.', 150, 'Sides & Appetizers', 'garlic_bread.png', 1, 'Mild', NULL),
('pasta', 'Creamy Arrabbiata Penne', 'Penne folded through a creamy red sauce with parmesan shavings and fresh basil.', 260, 'Pizza & Italian', 'pasta.png', 1, 'Medium', 'New'),
('dosa', 'Dosa', 'Crispy golden fermented crepe served with fresh chutney and sambar.', 120, 'South Indian', 'dosa.png', 1, 'Mild', 'Traditional'),
('pineapple_cake', 'Pineapple Cake', 'Soft sponge cake layered with sweet pineapple cream and slices.', 110, 'Desserts', 'cake.png', 1, 'Sweet', 'Dessert'),
('chocolate_pastry', 'Chocolate Pastry', 'Rich, decadent chocolate sponge layered with smooth fudge frosting.', 130, 'Desserts', 'pastry.png', 1, 'Sweet', 'Bestseller'),
('ice_cream', 'Vanilla & Choco-Chip Ice Cream', 'Creamy rich vanilla bean ice cream loaded with crunchy dark chocolate chips.', 100, 'Desserts', 'icecream.png', 1, 'Sweet', 'Refreshing'),
('watermelon_juice', 'Watermelon Juice', 'Freshly squeezed, chilled, and refreshing natural watermelon juice.', 90, 'Beverages', 'juice.png', 1, 'Mild', 'Refreshing'),
('oreo_milkshake', 'Oreo Milkshake', 'Creamy blended milkshake loaded with crushed Oreo cookies.', 140, 'Beverages', 'milkshake.png', 1, 'Sweet', 'Sweet Treat');

USE foodhub_db;

SELECT 
    o.id AS order_id,
    o.order_number,
    u.name AS customer_name,
    u.email AS customer_email,
    o.subtotal,
    o.discount,
    o.delivery_fee,
    o.tip,
    o.total,
    o.status,
    o.address,
    o.created_at
FROM orders o
JOIN users u ON o.user_id = u.id
ORDER BY o.created_at DESC;