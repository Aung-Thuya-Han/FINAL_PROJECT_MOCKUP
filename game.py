import math
import random
import mysql.connector

# -------------------------------
# MySQL Connection
# -------------------------------
conn = mysql.connector.connect(
    host='127.0.0.1',
    port=3306,
    user='root',  # your MySQL username
    password='password',  # your MySQL password
    database='latest_game',
    autocommit=True
)
cursor = conn.cursor(dictionary=True)


# -------------------------------
# Functions
# -------------------------------

def calculate_distance(coord1, coord2):
    """Euclidean distance for 2D coordinates"""
    x1, y1 = coord1
    x2, y2 = coord2
    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


def get_all_places():
    cursor.execute("SELECT * FROM places")
    return cursor.fetchall()


def get_place(place_id):
    cursor.execute("SELECT * FROM places WHERE id=%s", (place_id,))
    return cursor.fetchone()


def get_events_for_place(place_id, game_id):
    cursor.execute("""
        SELECT el.id AS event_location_id, e.*
        FROM events_location el
        JOIN events e ON el.event_id = e.id
        WHERE el.place_id=%s AND el.game_id=%s AND el.resolved=FALSE
    """, (place_id, game_id))
    return cursor.fetchall()


def create_game(player_name, start_place_id):
    cursor.execute(
        "INSERT INTO game (player_name, money, energy, current_place, key_found) VALUES (%s,%s,%s,%s,%s)",
        (player_name, 20, 20, start_place_id, False)
    )
    return cursor.lastrowid


def get_game(game_id):
    cursor.execute("SELECT * FROM game WHERE id=%s", (game_id,))
    return cursor.fetchone()


def update_game(game_id, money, energy, current_place, key_found):
    cursor.execute(
        "UPDATE game SET money=%s, energy=%s, current_place=%s, key_found=%s WHERE id=%s",
        (money, energy, current_place, key_found, game_id)
    )


def create_random_loot(game_id, start_place_id):
    """Randomly assign events to places for a given game."""

    # Get all places
    cursor.execute("SELECT id FROM places")
    all_places = [row['id'] for row in cursor.fetchall()]

    # Exclude starting place and Home (id=1)
    available_places = [p for p in all_places if p != start_place_id and p != 1]
    random.shuffle(available_places)

    # Get event IDs by name
    cursor.execute("SELECT id, name FROM events")
    events_map = {row['name']: row['id'] for row in cursor.fetchall()}

    # Events to place (event type, how many copies)
    loot_plan = [
        ("Found $10", 3),
        ("Found $20", 2),
        ("Found Energy Drinks", 2),
        ("Bully steals half your money", 2),
        ("You found the hidden key!", 1),
    ]

    events_to_add = []
    for event_name, count in loot_plan:
        for _ in range(count):
            place = available_places.pop()
            event_id = events_map[event_name]
            events_to_add.append((game_id, event_id, place, False))

    # Insert into events_location
    cursor.executemany(
        "INSERT INTO events_location (game_id, event_id, place_id, resolved) VALUES (%s,%s,%s,%s)",
        events_to_add
    )


# -------------------------------
# Game Setup
# -------------------------------
player_name = input("Enter your player name: ").title()
start_place_id = 1  # Always Home

# Create new game
game_id = create_game(player_name, start_place_id)
game = get_game(game_id)

# Clear old event placements for this game (safety)
cursor.execute("DELETE FROM events_location WHERE game_id=%s", (game_id,))

# Randomize loot/events
create_random_loot(game_id, start_place_id)

energy_per_dollar = 2  # conversion rate for buying drinks

# -------------------------------
# Game Loop
# -------------------------------
places = get_all_places()
game_over = False

while not game_over:
    current_place = get_place(game['current_place'])
    print(f"\nYou are at {current_place['name']}")
    print(f"Money: {game['money']}, Energy: {game['energy']:.1f}")

    # --- 1) Process events automatically on arrival ---
    events = get_events_for_place(current_place['id'], game_id)
    if events:
        for event in events:
            if event['is_bully']:
                lost_money = game['money'] // 2
                game['money'] -= lost_money
                print(f"{event['name']}: -{lost_money}$")
            else:
                if event['money_change']:
                    game['money'] += event['money_change']
                    print(f"{event['name']}: +{event['money_change']}$")
                if event['energy_change']:
                    game['energy'] += float(event['energy_change'])
                    print(f"{event['name']}: +{event['energy_change']:.1f} energy")
                if event['is_key']:
                    game['key_found'] = True
                    print("🎉 You found the hidden key! Now return to Home to win!")

            # Mark event as resolved
            cursor.execute("UPDATE events_location SET resolved=TRUE WHERE id=%s", (event['event_location_id'],))

        update_game(game_id, game['money'], game['energy'], game['current_place'], game['key_found'])

        # Immediate win if player is home with key
        if game['key_found'] and current_place['id'] == start_place_id:
            print(f"\n🎉 Congratulations {player_name}, you found the key and you're at Home! You win!")
            game_over = True
            break

    # --- 2) Offer buying energy drinks ---
    if game['money'] > 0 and not game_over:
        buy = input("Do you want to buy energy drinks? 1$ = 2 energy. Enter amount or press Enter to skip: ").strip()
        if buy != '':
            try:
                amount = int(buy)
                if amount > game['money']:
                    print("Not enough money!")
                else:
                    game['money'] -= amount
                    game['energy'] += amount * energy_per_dollar
                    print(
                        f"Bought {amount * energy_per_dollar:.1f} energy. New energy: {game['energy']:.1f}, money left: {game['money']}")
                    update_game(game_id, game['money'], game['energy'], game['current_place'], game['key_found'])
            except ValueError:
                print("Invalid amount. Skipping purchase.")

    # --- 3) Show reachable places ---
    reachable = []
    for place in places:
        if place['id'] == current_place['id']:
            continue
        dist = calculate_distance(
            (current_place['x_coord'], current_place['y_coord']),
            (place['x_coord'], place['y_coord'])
        )
        if dist <= game['energy']:
            reachable.append((place, dist))

    if not reachable:
        print("No reachable places! Game over!")
        game_over = True
        break

    print("\nReachable places:")
    for idx, (place, dist) in enumerate(reachable):
        print(f"{idx}: {place['name']} (distance {dist:.1f})")

    # Choose destination
    while True:
        choice_str = input("Choose your next place by index: ").strip()
        try:
            choice = int(choice_str)
            if 0 <= choice < len(reachable):
                break
            else:
                print("Index out of range. Try again.")
        except ValueError:
            print("Invalid input. Enter a number index.")

    next_place, distance_to_next = reachable[choice]

    # Move player
    game['energy'] -= distance_to_next
    game['current_place'] = next_place['id']
    update_game(game_id, game['money'], game['energy'], game['current_place'], game['key_found'])

    # Win condition after moving
    if game['key_found'] and game['current_place'] == start_place_id:
        print(f"\n🎉 Congratulations {player_name}, you returned Home with the key! You win!")
        game_over = True
        break

    # Lose condition: out of energy
    if game['energy'] <= 0:
        if game['key_found']:
            print("\nYou found the key but ran out of energy before reaching Home. You lose!")
        else:
            print("\nYou ran out of energy before finding the key. You lose!")
        game_over = True
        break

# Final summary
print("\n--- Game Over ---")
print(f"{'You won!' if game.get('key_found') and game.get('current_place') == start_place_id else 'You lost!'}")
print(f"Money: {game['money']}, Energy: {game['energy']:.1f}")
