from flask import Flask, render_template, request, redirect, url_for, flash
import uuid # For generating unique IDs for playlists and songs

app = Flask(__name__)
app.secret_key = 'your_music_secret_key'

# In-memory database for playlists and songs
# Each playlist is a dictionary with a list of songs
playlists_data = [
    {
        "id": str(uuid.uuid4()),
        "name": "Morning Chill",
        "genre": "Acoustic Pop",
        "description": "Relaxing tunes to start your day.",
        "songs": [
            {"id": str(uuid.uuid4()), "title": "Somewhere Only We Know", "artist": "Keane", "album_art": "keane_somewhere.jpg"},
            {"id": str(uuid.uuid4()), "title": "Riptide", "artist": "Vance Joy", "album_art": "vance_riptide.jpg"},
            {"id": str(uuid.uuid4()), "title": "Budapest", "artist": "George Ezra", "album_art": "george_budapest.jpg"},
        ]
    },
    {
        "id": str(uuid.uuid4()),
        "name": "Workout Mix",
        "genre": "Electronic",
        "description": "High-energy beats for your gym session.",
        "songs": [
            {"id": str(uuid.uuid4()), "title": "Blinding Lights", "artist": "The Weeknd", "album_art": "weeknd_blinding.jpg"},
            {"id": str(uuid.uuid4()), "title": "Levels", "artist": "Avicii", "album_art": "avicii_levels.jpg"},
        ]
    },
    {
        "id": str(uuid.uuid4()),
        "name": "Road Trip Anthems",
        "genre": "Rock",
        "description": "Classic rock hits for the open road.",
        "songs": [
            {"id": str(uuid.uuid4()), "title": "Bohemian Rhapsody", "artist": "Queen", "album_art": "queen_bohemian.jpg"},
            {"id": str(uuid.uuid4()), "title": "Sweet Child o' Mine", "artist": "Guns N' Roses", "album_art": "gnr_sweetchild.jpg"},
        ]
    }
]

@app.route('/')
def index():
    genre_filter = request.args.get('genre', '').strip()
    
    filtered_playlists = []
    if genre_filter:
        filtered_playlists = [p for p in playlists_data if p['genre'].lower() == genre_filter.lower()]
    else:
        filtered_playlists = playlists_data
    
    # Get unique genres for the filter dropdown
    all_genres = sorted(list(set(p['genre'] for p in playlists_data)))
    
    return render_template('index.html', 
                           playlists=filtered_playlists, 
                           all_genres=all_genres, 
                           selected_genre=genre_filter)

@app.route('/playlist/<playlist_id>')
def playlist_detail(playlist_id):
    playlist = next((p for p in playlists_data if p['id'] == playlist_id), None)
    if not playlist:
        flash("Playlist not found.", 'danger')
        return redirect(url_for('index'))
    return render_template('playlist_detail.html', playlist=playlist)

@app.route('/add_song/<playlist_id>', methods=['POST'])
def add_song(playlist_id):
    playlist = next((p for p in playlists_data if p['id'] == playlist_id), None)
    if not playlist:
        flash("Playlist not found.", 'danger')
        return redirect(url_for('index'))

    title = request.form.get('title', '').strip()
    artist = request.form.get('artist', '').strip()
    album_art = request.form.get('album_art', '').strip()

    if not title or not artist:
        flash("Song title and artist are required!", 'danger')
        return render_template('playlist_detail.html', playlist=playlist, 
                               song_title_input=title, song_artist_input=artist, song_album_input=album_art)

    new_song = {
        "id": str(uuid.uuid4()),
        "title": title,
        "artist": artist,
        "album_art": album_art if album_art else "default_album.png" # Use a default image if none provided
    }
    playlist['songs'].append(new_song)
    flash(f"'{title}' by {artist} added to '{playlist['name']}'!", 'success')
    return redirect(url_for('playlist_detail', playlist_id=playlist_id))

@app.route('/create_playlist', methods=['GET', 'POST'])
def create_playlist():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        genre = request.form.get('genre', '').strip()
        description = request.form.get('description', '').strip()

        if not name or not genre:
            flash("Playlist name and genre are required!", 'danger')
            return render_template('add_playlist.html', name=name, genre=genre, description=description)

        new_playlist = {
            "id": str(uuid.uuid4()),
            "name": name,
            "genre": genre,
            "description": description,
            "songs": []
        }
        playlists_data.append(new_playlist)
        flash(f"Playlist '{name}' created successfully!", 'success')
        return redirect(url_for('playlist_detail', playlist_id=new_playlist['id']))
    return render_template('add_playlist.html')

@app.route('/delete_playlist/<playlist_id>')
def delete_playlist(playlist_id):
    global playlists_data
    initial_len = len(playlists_data)
    playlists_data = [p for p in playlists_data if p['id'] != playlist_id]
    if len(playlists_data) < initial_len:
        flash("Playlist deleted successfully!", 'success')
    else:
        flash("Playlist not found.", 'danger')
    return redirect(url_for('index'))

@app.route('/delete_song/<playlist_id>/<song_id>')
def delete_song(playlist_id, song_id):
    playlist = next((p for p in playlists_data if p['id'] == playlist_id), None)
    if not playlist:
        flash("Playlist not found.", 'danger')
        return redirect(url_for('index'))
    
    initial_song_count = len(playlist['songs'])
    playlist['songs'] = [s for s in playlist['songs'] if s['id'] != song_id]

    if len(playlist['songs']) < initial_song_count:
        flash("Song deleted successfully!", 'success')
    else:
        flash("Song not found in this playlist.", 'danger')
    return redirect(url_for('playlist_detail', playlist_id=playlist_id))

if __name__ == '__main__':
    app.run(debug=True, port=5030)