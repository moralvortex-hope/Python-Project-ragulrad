import pandas as pd
import sys
import os
import random

class MovieBot:
    def __init__(self, filepath = "C:/Users/ragulrad/Desktop/Py + VS + training/Python training/movies.csv"
):
        self.filepath = filepath
        self.df = None
        self.available_genres = []
        self.last_recommendations = []  # Store last recommendations for "more like this"
        self.load_data()

    def load_data(self):
        """Load dataset and prepare genres."""
        if not os.path.exists(self.filepath):
            print(f"Oops! Couldn’t find {self.filepath}. Did you put the file next to me?")
            sys.exit(1)

        try:
            self.df = pd.read_csv(self.filepath)

            required_columns = {"original_title", "year", "genre", "avg_vote", "description", "director", "actors"}
            missing = required_columns - set(self.df.columns)
            if missing:
                print(f"Uh oh… your CSV is missing these columns: {', '.join(missing)}")
                sys.exit(1)

            self.df["genre"] = self.df["genre"].fillna("").apply(
                lambda g: [x.strip().lower() for x in g.split(",")]
            )
            self.available_genres = sorted(set(g for sub in self.df["genre"] for g in sub if g))

        except Exception as e:
            print("Error loading movies:", str(e))
            sys.exit(1)

    def recommend_movies(self, genre, limit=5):
        """Suggest top movies in a genre."""
        genre = genre.lower()
        if genre not in self.available_genres:
            print(f"⚠️  '{genre}' doesn’t seem to be on my movie shelf. Try another!")
            return

        filtered = self.df[self.df["genre"].apply(lambda g: genre in g)]
        if filtered.empty:
            print(f"😕 No movies found for '{genre}'. Are we sure it’s a real genre?")
            return

        top = filtered.nlargest(limit, "avg_vote")
        self.last_recommendations = top  # Save for "more like this"

        print(f"\n🍿 Grab your popcorn! Here are {limit} must-watch {genre.capitalize()} movies:")
        print("-" * 80)
        for idx, row in enumerate(top.itertuples(), 1):
            title = row.original_title or "Unknown Title"
            year = row.year if pd.notnull(row.year) else "N/A"
            rating = row.avg_vote if pd.notnull(row.avg_vote) else "N/A"
            desc = row.description if pd.notnull(row.description) else "No description available."
            genres = ", ".join(row.genre)

            print(f"{idx}. {title} ({year})")
            print(f"   🎬 Genre: {genres}")
            print(f"   🎥 Director: {row.director if pd.notnull(row.director) else 'Unknown'}")
            print(f"   ⭐ Rating: {rating}/10")
            print(f"   📝 {desc}")
            print("-" * 80)

        print("💡 Tip: type 'more <number>' to get a similar recommendation!")

    def more_like_this(self, index):
        """Find a related movie by same director or actor."""
        try:
            movie = self.last_recommendations.iloc[index - 1]
        except (IndexError, AttributeError):
            print("⚠️ No recent recommendation list to use. Try picking a genre first!")
            return

        director = str(movie["director"]).split(",")[0].strip() if pd.notnull(movie["director"]) else None
        actors = str(movie["actors"]).split(",") if pd.notnull(movie["actors"]) else []

        # Priority: same director > same actor
        related = pd.DataFrame()
        if director and director.lower() != "nan":
            related = self.df[(self.df["director"].str.contains(director, na=False)) &
                              (self.df["original_title"] != movie["original_title"])]
        if related.empty and actors:
            actor = actors[0].strip()
            related = self.df[self.df["actors"].str.contains(actor, na=False)]

        if related.empty:
            print(f"😅 Sorry, I couldn’t find anything else like '{movie['original_title']}'.")
            return

        suggestion = related.sample(1).iloc[0]
        print(f"\n🎬 Since you liked *{movie['original_title']}*, you might also enjoy:")
        print("-" * 80)
        print(f"{suggestion['original_title']} ({suggestion['year']})")
        print(f"   🎥 Director: {suggestion['director']}")
        print(f"   ⭐ Rating: {suggestion['avg_vote']}/10")
        print(f"   📝 {suggestion['description']}")
        print("-" * 80)

    def show_genres(self):
        """Show genres in a friendly way."""
        print("\n🎭 Available genres on the menu:")
        for idx, g in enumerate(self.available_genres, 1):
            print(f"   {idx}. {g.capitalize()}")
        print("   🎲 Surprise (let me pick a random genre for you!)")


def main():
    print("🎬 Welcome to MovieBot — your quirky movie recommender!\n")
    print("I’ll help you find top-rated films by genre. Let’s dive in!\n")

    bot = MovieBot()

    if len(sys.argv) > 1:
        arg = " ".join(sys.argv[1:])
        if arg.lower() == "surprise":
            random_genre = random.choice(bot.available_genres)
            print(f"\n🎲 Surprise! I’ve picked the genre: {random_genre.capitalize()}")
            bot.recommend_movies(random_genre)
        elif arg.lower().startswith("more "):
            try:
                num = int(arg.split()[1])
                bot.more_like_this(num)
            except:
                print("⚠️ Usage: python movie_bot.py more <number>")
        else:
            bot.recommend_movies(arg)
    else:
        while True:
            bot.show_genres()
            choice = input("\n👉 Type a genre, 'surprise', 'more <num>', or 'quit': ").strip().lower()
            if choice == "quit":
                print(random.choice([
                    "🍿 Movie night over — see you soon!",
                    "🎥 That’s a wrap. Lights out!",
                    "👋 Bye cinephile, go binge something!"
                ]))
                break
            elif choice == "surprise":
                random_genre = random.choice(bot.available_genres)
                print(f"\n🎲 Surprise! I’ve picked the genre: {random_genre.capitalize()}")
                bot.recommend_movies(random_genre)
            elif choice.startswith("more "):
                try:
                    num = int(choice.split()[1])
                    bot.more_like_this(num)
                except:
                    print("⚠️ Usage: more <number>")
            else:
                bot.recommend_movies(choice)


if __name__ == "__main__":
    main()
