import sqlite3
import random

class PokemonLogic:
    def __init__(self, db_file="pokemon.db"):
        self.db_file = db_file
        self.setup_score_table()

    def setup_score_table(self):
        # Membuat tabel scores jika belum ada
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS scores 
                          (user_id TEXT PRIMARY KEY, points INTEGER DEFAULT 0)''')
        conn.commit()
        conn.close()

    def get_random_quiz(self):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute("SELECT Name, Type1, Type2, Generation FROM data ORDER BY RANDOM() LIMIT 1")
        target = cursor.fetchone()
        
        cursor.execute("SELECT Name FROM data WHERE Name != ? ORDER BY RANDOM() LIMIT 3", (target[0],))
        others = cursor.fetchall()
        conn.close()

        options = [target[0]] + [o[0] for o in others]
        random.shuffle(options)

        return {
            "name": target[0],
            "type1": target[1],
            "type2": target[2] if target[2] else "None",
            "gen": target[3],
            "options": options
        }

    def update_score(self, user_id, amount):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        # Ambil skor lama atau mulai dari 0
        cursor.execute("SELECT points FROM scores WHERE user_id = ?", (str(user_id),))
        result = cursor.fetchone()
        
        if result:
            new_score = result[0] + amount
            cursor.execute("UPDATE scores SET points = ? WHERE user_id = ?", (new_score, str(user_id)))
        else:
            new_score = amount
            cursor.execute("INSERT INTO scores (user_id, points) VALUES (?, ?)", (str(user_id), new_score))
        
        conn.commit()
        conn.close()
        return new_score

    def get_user_score(self, user_id):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute("SELECT points FROM scores WHERE user_id = ?", (str(user_id),))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else 0