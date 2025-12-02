-- This is a table where all the places/ locations in this game are put into.
-- And also x and y coordinates of each place so we can know its position and calculate distance
-- between two points
CREATE TABLE places (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    x_coord FLOAT NOT NULL,
    y_coord FLOAT NOT NULL
);

-- This is for letting the player know what is happening in what places.
-- Player can get bonus, sometimes can lose some money to bully.
-- Finding the key is also an event so it is in this table.
CREATE TABLE events (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    money_change INT DEFAULT 0,
    energy_change INT DEFAULT 0,
    is_key BOOLEAN DEFAULT FALSE,
    is_bully BOOLEAN DEFAULT FALSE
);

-- This table is all about the player. How much energy or money the player has?
-- Current place, key status, etc.
CREATE TABLE game (
    id INT AUTO_INCREMENT PRIMARY KEY,
    player_name VARCHAR(100) NOT NULL,
    money INT DEFAULT 50,
    energy FLOAT DEFAULT 50,
    current_place INT,
    key_found BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (current_place) REFERENCES places(id)
);

-- This table links games, places, and events.
-- UNIQUE constraint ensures: Only ONE event per place per game.
CREATE TABLE events_location (
    id INT AUTO_INCREMENT PRIMARY KEY,
    game_id INT NOT NULL,
    event_id INT NOT NULL,
    place_id INT NOT NULL,
    resolved BOOLEAN DEFAULT FALSE,

    FOREIGN KEY (game_id) REFERENCES game(id) ON DELETE CASCADE,
    FOREIGN KEY (event_id) REFERENCES events(id),
    FOREIGN KEY (place_id) REFERENCES places(id),

    UNIQUE (game_id, place_id)  -- 🔥 prevents multiple events at same place for same game
);

-- Insert exactly 25 places, Home at (5,5)
INSERT INTO places (name, x_coord, y_coord) VALUES
('Home', 5, 5),
('Park', 2, 3),
('Mall', 8, 7),
('School', 10, 2),
('Beach', 1, 9),
('Library', 3, 10),
('Hospital', 7, 4),
('Stadium', 6, 6),
('Supermarket', 4, 8),
('Cinema', 9, 4),
('Restaurant', 2, 7),
('Cafe', 9, 9),
('Bank', 4, 6),
('Bus Station', 1, 2),
('Train Station', 7, 7),
('Hotel', 3, 9),
('Museum', 8, 2),
('Zoo', 6, 9),
('Amusement Park', 2, 5),
('Gym', 8, 3),
('Pharmacy', 10, 8),
('Factory', 6, 2),
('Warehouse', 5, 9),
('Office', 3, 6),
('Tower', 10, 3);

-- Events that can occur
INSERT INTO events (name, money_change, energy_change, is_key, is_bully) VALUES
('Found $10', 10, 0, FALSE, FALSE),
('Found $20', 20, 0, FALSE, FALSE),
('Found Energy Drinks', 0, 20, FALSE, FALSE),
('Bully steals half your money', 0, 0, FALSE, TRUE),
('You found the hidden key!', 0, 0, TRUE, FALSE);

